"""Build models: tessellate, unwrap, bake light, write GLB / STEP / manifest.

python build.py hall            hall.glb + light maps + manifest
python build.py detail          station2.glb + light map
python build.py step            all STEP files
options: --fast (few rays, small light maps)
"""
import json, math, os, struct, sys, time
from multiprocessing import Pool
import numpy as np
import cadquery as cq
from OCP.BRep import BRep_Tool
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StdPrs import StdPrs_ToolTriangulatedShape
from OCP.TopLoc import TopLoc_Location
from OCP.TopAbs import TopAbs_REVERSED
import lib, layout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, TMP = ROOT + "/public/models", ROOT + "/.cache"
FAST = "--fast" in sys.argv


def curve_radius(solid):
    r = 0
    for f in solid.Faces():
        a, t = BRepAdaptor_Surface(f.wrapped), f.geomType()
        if t == "CYLINDER":
            r = max(r, a.Cylinder().Radius())
        elif t == "TORUS":
            r = max(r, a.Torus().MinorRadius())
        elif t == "CONE":
            r = max(r, f.BoundingBox().DiagonalLength / 2 / math.sqrt(3))
    return r or 20


def tessellate(shape, scale=1.0):
    """Positions (mm), exact surface normals, triangles; edges stay sharp."""
    P, N, F, base = [], [], [], 0
    for solid in shape.Solids() or [shape]:
        r = curve_radius(solid)
        ang = (0.19 if r > 300 else 0.26 if r > 140 else 0.36 if r > 70 else 0.55 if r > 28 else 0.8 if r > 12 else 1.05) * scale
        lin = max(0.4, r / 60) * scale
        BRepMesh_IncrementalMesh(solid.wrapped, lin, False, ang, True)
        for f in solid.Faces():
            loc = TopLoc_Location()
            tri = BRep_Tool.Triangulation_s(f.wrapped, loc)
            if tri is None:
                continue
            StdPrs_ToolTriangulatedShape.ComputeNormals_s(f.wrapped, tri)
            T, rev = loc.Transformation(), f.wrapped.Orientation() == TopAbs_REVERSED
            n = tri.NbNodes()
            for i in range(1, n + 1):
                p, d = tri.Node(i).Transformed(T), tri.Normal(i).Transformed(T)
                P.append((p.X(), p.Y(), p.Z()))
                N.append((-d.X(), -d.Y(), -d.Z()) if rev else (d.X(), d.Y(), d.Z()))
            for i in range(1, tri.NbTriangles() + 1):
                a, b_, c = tri.Triangle(i).Get()
                F.append((base + a - 1, base + (c if rev else b_) - 1, base + (b_ if rev else c) - 1))
            base += n
    P, N, F = np.array(P, np.float64), np.array(N, np.float64), np.array(F, np.int64)
    # drop zero-area triangles, make winding agree with the normals
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    keep = np.linalg.norm(fn, axis=1) > 1e-6
    F, fn = F[keep], fn[keep]
    flip = np.einsum("ij,ij->i", fn, N[F].mean(1)) < 0
    F[flip] = F[flip][:, ::-1]
    # undersides standing on the floor can never be seen
    down = (N[F].mean(1)[:, 2] < -0.99) & (P[F][:, :, 2].max(1) < 1.0)
    return P, N, F[~down]


def to_hall(sid, P, N):
    """Station CAD coordinates (mm, z up) to hall coordinates (m, y up)."""
    x, z, rot = layout.placement(sid) if sid in layout.PLACE else (0, 0, 0)
    s = -1 if rot == 180 else 1
    f = lambda a, k: np.stack([a[:, 0] * s * k, a[:, 2] * k, -a[:, 1] * s * k], 1)
    return f(P, 1e-3) + np.array([x, 0, z]), f(N, 1)


def unwrap(meshes, size, pad):
    import xatlas
    at = xatlas.Atlas()
    for m in meshes:
        key = np.round(m["P"], 5)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        m["inv"], m["first"] = inv.reshape(-1), first
        area = np.linalg.norm(np.cross(m["P"][m["F"][:, 1]] - m["P"][m["F"][:, 0]], m["P"][m["F"][:, 2]] - m["P"][m["F"][:, 0]]), axis=1).sum() / 2
        glow = m["mat"] in lib.TRANSPARENT or lib.MATERIALS[m["mat"]][4] > 0.45
        k = m.get("texel", 0.12 if glow else 1.0 if area > 1 else 0.8)
        at.add_mesh((m["P"][first] * k).astype(np.float32), m["inv"][m["F"]].astype(np.uint32))
    co, po = xatlas.ChartOptions(), xatlas.PackOptions()
    co.max_iterations = 1
    co.normal_deviation_weight = 1.2
    po.padding, po.bilinear, po.bruteForce = pad, True, False
    lo, hi, best = 10.0, 600.0, None
    at.generate(co, _pack(po, 60.0, size))
    for _ in range(9):  # find the texel density that just fills one page
        mid = math.sqrt(lo * hi)
        at.generate(co, _pack(po, mid, 0))
        if at.width <= size and at.height <= size and at.atlas_count == 1:
            lo, best = mid, mid
        else:
            hi = mid
    at.generate(co, _pack(po, best, 0))
    w, h = at.width, at.height
    for i, m in enumerate(meshes):
        vmap, idx, uv = at[i]
        # xatlas keeps the triangle order: give every corner its own sharp normal back, then join equal corners
        idx, F = idx.astype(np.int64).reshape(-1), m["F"].reshape(-1)
        rows = np.concatenate([m["P"][F], m["N"][F], uv[idx] * np.array([w, h]) / size], 1)
        uni, inv = np.unique(np.round(rows, 6), axis=0, return_inverse=True)
        m["P"], m["N"], m["uv"], m["F"] = uni[:, :3], uni[:, 3:6], uni[:, 6:], inv.reshape(-1, 3)
    print(f"  atlas {w}x{h} of {size}, {best:.0f} texels/m, {at.chart_count} charts, use {at.utilization:.2f}")


def _pack(po, t, res):
    po.texels_per_unit, po.resolution = t, res
    return po


def raster(meshes, size, half=0.75):
    """Texel -> position and normal, slightly grown so bilinear filtering never reads empty texels."""
    pos = np.zeros((size, size, 3), np.float32); nor = np.zeros_like(pos); own = np.full((size, size), -1, np.int32)
    best = np.full((size, size), -9.0, np.float32)
    for mi, m in enumerate(meshes):
        uv = m["uv"] * size - 0.5
        for f in m["F"]:
            t = uv[f]
            x0, y0 = np.floor(t.min(0) - half).astype(int).clip(0, size - 1)
            x1, y1 = np.ceil(t.max(0) + half).astype(int).clip(0, size - 1)
            d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
            if abs(d) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
            b1 = ((gx - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (gy - t[0, 1])) / d
            b2 = ((t[1, 0] - t[0, 0]) * (gy - t[0, 1]) - (gx - t[0, 0]) * (t[1, 1] - t[0, 1])) / d
            b = np.stack([1 - b1 - b2, b1, b2], -1)
            e = np.linalg.norm(np.stack([t[2] - t[1], t[0] - t[2], t[1] - t[0]]), axis=1) / abs(d)  # texels^-1 per barycentric
            dist = (b / e).min(-1)  # signed distance to the nearest edge in texels
            sub = best[y0:y1 + 1, x0:x1 + 1]
            take = (dist > -half) & (dist > sub)
            if not take.any():
                continue
            bc = b[take].clip(0, 1); bc /= bc.sum(1, keepdims=True)
            sub[take] = dist[take]
            pos[y0:y1 + 1, x0:x1 + 1][take] = bc @ m["P"][f]
            nor[y0:y1 + 1, x0:x1 + 1][take] = bc @ m["N"][f]
            own[y0:y1 + 1, x0:x1 + 1][take] = mi
    return pos, nor, own


SUN = np.array([-0.42, 0.80, 0.43]); SUN = SUN / np.linalg.norm(SUN)
_occ = None


def _init(V, F):
    global _occ
    from embreex import rtcore_scene
    from embreex.mesh_construction import TriangleMesh
    _occ = rtcore_scene.EmbreeScene()
    TriangleMesh(_occ, V[F].astype(np.float32))


def _light(job):
    P, N, seed, rays, suns = job
    rng = np.random.default_rng(seed)
    n = len(P)
    N = N / np.linalg.norm(N, axis=1, keepdims=True).clip(1e-9)
    up = np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1, 0]], [[1, 0, 0]])
    T = np.cross(up, N); T /= np.linalg.norm(T, axis=1, keepdims=True)
    B = np.cross(N, T)
    O = P + N * 0.0025
    acc, side = np.zeros(n), int(math.sqrt(rays))
    for i in range(side * side):
        u = (i % side + rng.random(n)) / side; v = (i // side + rng.random(n)) / side
        r, a = np.sqrt(u), 2 * np.pi * v
        d = T * (r * np.cos(a))[:, None] + B * (r * np.sin(a))[:, None] + N * np.sqrt(1 - u)[:, None]
        hit = _occ.run(O.astype(np.float32), d.astype(np.float32), query="DISTANCE")
        sky = 0.45 + 0.55 * d[:, 1].clip(-0.6, 1)
        free = hit > 1e5
        acc += np.where(free, sky, 0.10 + 0.12 * (hit / 1.2).clip(0, 1))
    acc /= side * side
    s = np.zeros(n)
    ndl = (N @ SUN).clip(0, 1)
    for i in range(suns):
        d = SUN + 0.13 * rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True)
        s += _occ.run(O.astype(np.float32), d.astype(np.float32), query="DISTANCE") > 1e5
    return (0.72 * acc + 0.62 * s / suns * ndl).astype(np.float32)


def opened(meshes, movers):
    """The same meshes with every moving part in its open position."""
    out = []
    for m in meshes:
        d, P, N = movers.get((m["name"].split("/")[0], m["mover"])), m["P"], m["N"]
        if d and d["turn"]:
            (x, y, z), deg = d["turn"]; k = np.array([x, y, z]) / np.linalg.norm([x, y, z]); a = math.radians(deg)
            K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
            p = np.array(d["pivot"]); P, N = (P - p) @ R.T + p, N @ R.T
        if d and d["slide"]:
            P = P + np.array(d["slide"])
        out.append({**m, "P": P, "N": N})
    return out


def bake(meshes, occluders, size, name, rays, suns, movers=None):
    """movers: also bake with opened covers; inner sides that are dark when shut take the light they get when open."""
    from PIL import Image
    from scipy import ndimage
    t = time.time()
    pos, nor, own = raster(meshes, size)
    mask = own >= 0
    jobs = [(pos[mask].astype(np.float64), nor[mask].astype(np.float64))]
    if movers:
        p2, n2, _ = raster(opened(meshes, movers), size)
        jobs.append((p2[mask].astype(np.float64), n2[mask].astype(np.float64)))
    V, F, k = [], [], 0
    for m in occluders:
        V.append(m["P"]); F.append(m["F"] + k); k += len(m["P"])
    V, F = np.concatenate(V), np.concatenate(F)
    print(f"  {name}: {mask.sum()/1e6:.2f} M texels, {len(F)} occluder triangles, raster {time.time()-t:.0f} s", flush=True)
    chunks, val = np.array_split(np.arange(mask.sum()), max(1, mask.sum() // 40000)), []
    with Pool(4, _init, (V, F)) as pool:
        for P, N in jobs:
            val.append(np.concatenate(pool.map(_light, [(P[c], N[c], i, rays, suns) for i, c in enumerate(chunks)], chunksize=1)))
    L = np.zeros((size, size), np.float32); L[mask] = val[0] if len(val) == 1 else np.maximum(val[0], 0.85 * val[1])
    # noise filter inside each part, then grow into the padding
    w = mask.astype(np.float32)
    for _ in range(1):
        num, den = ndimage.gaussian_filter(L * w, 1.1), ndimage.gaussian_filter(w, 1.1)
        L = np.where(mask, num / den.clip(1e-4), 0)
    idx = ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    L = L[idx[0], idx[1]]
    img = Image.fromarray((np.sqrt((L / 1.5).clip(0, 1)) * 255).astype(np.uint8))
    img.save(f"{OUT}/{name}.webp", quality=88, method=6)
    img.resize((size // 2, size // 2), Image.BOX).save(f"{OUT}/{name}_s.webp", quality=85, method=6)
    print(f"  {name}: baked in {time.time()-t:.0f} s, {os.path.getsize(f'{OUT}/{name}.webp')//1024} KB", flush=True)


def write_glb(path, meshes):
    """One named node per CAD part, one glTF material per CAD material."""
    mats = list(lib.MATERIALS)
    lin = lambda h: [((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 3294.6 for i in (1, 3, 5)]
    g = dict(asset=dict(version="2.0", generator="sand-to-mood cad"), scene=0, scenes=[dict(nodes=list(range(len(meshes))))], nodes=[], meshes=[],
             accessors=[], bufferViews=[], buffers=[], materials=[])
    for m in mats:
        h, me, ro, fi, em = lib.MATERIALS[m]
        d = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=lin(h) + [lib.TRANSPARENT.get(m, 1)], metallicFactor=me, roughnessFactor=ro))
        if m in lib.TRANSPARENT:
            d["alphaMode"] = "BLEND"
        if em:
            d["emissiveFactor"] = [min(1, c * em) for c in lin(h)]
        g["materials"].append(d)
    blob = b""
    def acc(a, ct, ty, target):
        nonlocal blob
        blob += b"\0" * (-len(blob) % 4)
        g["bufferViews"].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target))
        d = dict(bufferView=len(g["bufferViews"]) - 1, componentType=ct, count=len(a), type=ty)
        if ty == "VEC3":
            d["min"], d["max"] = a.min(0).tolist(), a.max(0).tolist()
        blob += a.tobytes()
        g["accessors"].append(d)
        return len(g["accessors"]) - 1
    for m in meshes:
        P, N, F = m["Pl"].astype(np.float32), m["Nl"].astype(np.float32), m["F"].astype(np.uint32).reshape(-1)
        a = dict(POSITION=acc(P, 5126, "VEC3", 34962), NORMAL=acc(N, 5126, "VEC3", 34962), TEXCOORD_0=acc(m["uv"].astype(np.float32), 5126, "VEC2", 34962))
        g["meshes"].append(dict(name=m["name"], primitives=[dict(attributes=a, indices=acc(F.reshape(-1, 1), 5125, "SCALAR", 34963), material=mats.index(m["mat"]))]))
        g["nodes"].append(dict(name=m["name"], mesh=len(g["meshes"]) - 1))
    g["buffers"].append(dict(byteLength=len(blob)))
    j = json.dumps(g, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); blob += b"\0" * (-len(blob) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 28 + len(j) + len(blob)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(blob), 0x004E4942) + blob)


def meshes_of(st, scale=1.0):
    out = []
    for p in st.parts:
        P, N, F = tessellate(p["shape"], scale * p["tess"])
        Ph, Nh = to_hall(st.id, P, N)
        out.append(dict(name=f"{st.id}/{p['name']}", mat=p["mat"], ghost=p["ghost"], mover=p["mover"], P=Ph, N=Nh, F=F))
    return out


def describe(st, meshes):
    """Everything the page needs besides triangles, already in hall metres."""
    x, z, rot = layout.placement(st.id) if st.id in layout.PLACE else (0, 0, 0)
    s = -1 if rot == 180 else 1
    pt = lambda p: [round(x + p[0] * s / 1000, 4), round(p[2] / 1000, 4), round(z - p[1] * s / 1000, 4)]
    vec = lambda v: [round(v[0] * s, 4), round(v[2], 4), round(-v[1] * s, 4)]
    A = np.concatenate([m["P"] for m in meshes])
    return dict(id=st.id, title=st.title, placement=[x, z, rot], min=A.min(0).round(3).tolist(), max=A.max(0).round(3).tolist(),
                triangles=int(sum(len(m["F"]) for m in meshes)), parts=[dict(name=p["name"], mat=p["mat"], mover=p["mover"]) for p in st.parts],
                movers={k: dict(slide=[c / 1000 for c in vec(m["slide"])] if m["slide"] else None,
                                turn=[vec(m["turn"][0]), m["turn"][1]] if m["turn"] else None, pivot=pt(m["pivot"]), t=m["t"],
                                spin=[vec(m["spin"][0]), m["spin"][1]] if m["spin"] else None) for k, m in st.movers.items()},
                points={k: pt(p) for k, p in st.points.items()})


def stations():
    import stations_1_5 as a, stations_6_10 as b
    return [getattr(a if i < 6 else b, f"s{i:02d}")() for i in range(1, 11)]


def hall():
    from building import building
    from traveller import traveller
    t = time.time()
    st = stations(); bl = building(); tr = traveller()
    print(f"CAD {time.time()-t:.0f} s")
    per = {s.id: meshes_of(s) for s in st}
    floor = meshes_of(bl)
    item = meshes_of(tr)
    for m in item:
        m['uv'] = np.zeros((len(m['P']), 2))
    man = dict(hall=layout.HALL, area=round(layout.HALL[0] * layout.HALL[1], 1), rail=dict(back=layout.RAIL_BACK, front=layout.RAIL_FRONT, y=layout.RAIL_Z, left=layout.LOOP_L, right=layout.LOOP_R),
               materials={k: dict(zip(("color", "metal", "rough", "finish", "glow"), v)) | dict(alpha=lib.TRANSPARENT.get(k, 1)) for k, v in lib.MATERIALS.items()},
               building=describe(bl, floor), traveller=describe(tr, item), stations=[describe(s, per[s.id]) for s in st])
    for s in man["stations"] + [man["building"]]:
        print(f"  {s['id']} parts {len(s['parts']):3d} triangles {s['triangles']}")
    allm = [m for s in st for m in per[s.id]]
    print("total", sum(len(m["F"]) for m in allm + floor), flush=True)
    size = 1024 if FAST else 2048
    unwrap(allm, size, 2); unwrap(floor, size, 2)
    solid = [m for m in allm + floor if not m["ghost"] and m["mat"] not in lib.TRANSPARENT]
    closed = [m for m in allm + floor if m["mat"] not in lib.TRANSPARENT and lib.MATERIALS[m["mat"]][4] < 0.85]
    r, q = (16, 6) if FAST else (256, 32)
    bake(allm, solid, size, "hall_light", r, q, {(d["id"], k): v for d in man["stations"] for k, v in d["movers"].items()})
    bake(floor, closed, size, "floor_light", r, q)
    for m in allm + floor + item:
        m["Pl"], m["Nl"] = m["P"], m["N"]
    write_glb(TMP + "/hall.glb", allm + floor + item)
    json.dump(man, open(ROOT + "/src/manifest.json", "w"), separators=(",", ":"))


def detail():
    from s02_detail import s02_detail
    s = s02_detail(); s.id = "s02"
    ms = meshes_of(s, 0.92)
    d = describe(s, ms); d['growth'] = s.growth
    print("detail parts", len(s.parts), "triangles", d["triangles"])
    size = 1024 if FAST else 2048
    unwrap(ms, size, 2)
    solid = [m for m in ms if not m["ghost"] and m["mat"] not in lib.TRANSPARENT]
    bake(ms, solid, size, "station2_light", 16 if FAST else 256, 6 if FAST else 24, {("s02", k): v for k, v in d["movers"].items()})
    for m in ms:
        m["Pl"], m["Nl"] = m["P"], m["N"]
    write_glb(TMP + "/station2.glb", ms)
    json.dump(d, open(ROOT + "/src/station2.json", "w"), separators=(",", ":"))


def step():
    from building import building
    from traveller import traveller
    jobs = stations() + [building(), traveller()]
    try:
        from s02_detail import s02_detail
        jobs.append(s02_detail())
    except ImportError:
        pass
    os.makedirs(ROOT + "/step", exist_ok=True)
    for s in jobs:
        a = cq.Assembly(name=s.id)
        for p in s.parts:
            h = lib.MATERIALS[p["mat"]][0]
            a.add(cq.Workplane(obj=p["shape"]), name=p["name"], color=cq.Color(*[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], lib.TRANSPARENT.get(p["mat"], 1)))
        a.export(f"{ROOT}/step/{s.id}.step")
        print(s.id, len(s.parts), "parts", os.path.getsize(f"{ROOT}/step/{s.id}.step") // 1024, "KB")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    {"hall": hall, "detail": detail, "step": step}[sys.argv[1]]()
