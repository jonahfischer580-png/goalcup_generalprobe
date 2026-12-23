"""Small parametric CAD vocabulary on top of CadQuery.

Units are millimetres, z is up. Every station has its origin on the floor at the centre of
its footprint; the operator side (the clean aisle) is -y, the service chase is +y.
A "part" is one named solid (or one named group of equal solids such as a bolt ring).
"""
import math
import cadquery as cq

# name: (sRGB hex, metalness, roughness, finish 0 plain / 1 brushed / 2 fine grain, emission)
MATERIALS = {
    "panel":    ("#eceeed", 0.0, 0.42, 2, 0.0),
    "panel2":   ("#c9cfd1", 0.0, 0.48, 2, 0.0),
    "graphite": ("#33393d", 0.0, 0.55, 2, 0.0),
    "carbon":   ("#202326", 0.15, 0.62, 2, 0.0),
    "steel":    ("#b4babd", 1.0, 0.33, 1, 0.0),
    "darksteel": ("#70787d", 1.0, 0.36, 1, 0.0),
    "alu":      ("#c3c8ca", 1.0, 0.42, 1, 0.0),
    "copper":   ("#c9764a", 1.0, 0.27, 1, 0.0),
    "brass":    ("#e2b866", 1.0, 0.28, 1, 0.0),
    "orange":   ("#ff5a1f", 0.0, 0.40, 2, 0.0),
    "rubber":   ("#1b1d1f", 0.0, 0.80, 2, 0.0),
    "granite":  ("#4a4e52", 0.0, 0.22, 2, 0.0),
    "ceramic":  ("#f4f1ea", 0.0, 0.30, 0, 0.0),
    "felt":     ("#5b5a58", 0.0, 0.92, 2, 0.0),
    "sand":     ("#d8b98a", 0.0, 0.95, 2, 0.0),
    "silicon":  ("#626a76", 1.0, 0.16, 0, 0.0),
    "wafer":    ("#a9b4c4", 1.0, 0.10, 4, 0.0),
    "crystal":  ("#7b8594", 1.0, 0.20, 6, 0.0),
    "meltpool": ("#ff5a0c", 0.0, 0.25, 7, 1.0),
    "glowbar":  ("#ff5012", 0.0, 0.60, 8, 0.5),
    "cable":    ("#aeb6bd", 1.0, 0.30, 9, 0.0),
    "violet":   ("#6e4fd0", 0.55, 0.22, 0, 0.0),
    "pad":      ("#e6dcc6", 0.0, 0.85, 2, 0.0),
    "pcb":      ("#1f7a58", 0.0, 0.45, 0, 0.0),
    "epoxy":    ("#17181a", 0.0, 0.50, 2, 0.0),
    "blue":     ("#2f7fd6", 0.0, 0.45, 2, 0.0),
    "green":    ("#3f9d63", 0.0, 0.45, 2, 0.0),
    "yellow":   ("#f0b429", 0.0, 0.45, 2, 0.0),
    "red":      ("#cf3f3a", 0.0, 0.45, 2, 0.0),
    "floor":    ("#e3e5e4", 0.0, 0.34, 5, 0.0),
    "floor2":   ("#c4c9cb", 0.0, 0.50, 2, 0.0),
    "ink":      ("#2a3034", 0.0, 0.50, 0, 0.0),
    "screen":   ("#0f2a33", 0.0, 0.18, 3, 0.55),
    "melt":     ("#ff5a0c", 0.0, 0.25, 0, 1.0),
    "hot":      ("#ff4408", 0.0, 0.50, 0, 0.75),
    "beam":     ("#8d7bff", 0.0, 0.50, 0, 1.0),
    "plasma":   ("#c07bff", 0.0, 0.50, 0, 0.9),
    # transparent
    "glass":    ("#cfe3e6", 0.0, 0.06, 0, 0.0),
    "quartz":   ("#f3e9df", 0.0, 0.08, 0, 0.0),
    "amber":    ("#ffb52e", 0.0, 0.08, 0, 0.0),
}
TRANSPARENT = {"glass": 0.22, "quartz": 0.30, "amber": 0.34}


class Station:
    def __init__(self, sid, title):
        self.id, self.title = sid, title
        self.parts, self.movers, self.points = [], {}, {}

    def add(self, name, shape, mat, mover=None, ghost=False, tess=1.0):
        """ghost: the part does not cast baked shadows (covers that open, beams, light)."""
        assert mat in MATERIALS, mat
        assert name not in [p["name"] for p in self.parts], name
        if isinstance(shape, (list, tuple)):
            shape = group(*shape)
        solid = shape.val() if isinstance(shape, cq.Workplane) and shape.size() == 1 else shape
        if isinstance(solid, cq.Workplane):
            solid = cq.Compound.makeCompound(solid.vals())
        self.parts.append(dict(name=name, shape=solid, mat=mat, mover=mover, ghost=ghost, tess=tess))

    def move(self, name, slide=None, turn=None, pivot=(0, 0, 0), t=(0.0, 1.0), spin=None):
        """slide: vector in mm. turn: (axis, degrees) around pivot. t: window inside opening 0..1.
        spin: (axis, turns) while the station is open."""
        self.movers[name] = dict(slide=slide, turn=turn, pivot=pivot, t=t, spin=spin)

    def point(self, name, xyz):
        self.points[name] = xyz


def group(*shapes):
    vals = []
    for s in shapes:
        vals += s.vals() if isinstance(s, cq.Workplane) else [s]
    return cq.Compound.makeCompound(vals)


def bx(w, d, h, x=0, y=0, z=0, c=5):
    """Chamfered box: centre x, y, bottom z."""
    b = cq.Workplane().box(w, d, h, centered=(True, True, False))
    c = min(c, w / 3, d / 3, h / 3)
    if c > 0.4:
        b = b.edges().chamfer(c)
    return b.translate((x, y, z))


def cy(r, h, x=0, y=0, z=0, axis="z", c=0):
    """Cylinder along an axis, starting at the point."""
    w = cq.Workplane().circle(r).extrude(h)
    if c:
        w = w.edges().chamfer(min(c, h / 3, r / 3))
    return orient(w, axis).translate((x, y, z))


def orient(w, axis):
    if axis == "x":
        return w.rotate((0, 0, 0), (0, 1, 0), 90)
    if axis == "y":
        return w.rotate((0, 0, 0), (1, 0, 0), -90)
    return w


def ring(ro, ri, h, x=0, y=0, z=0, axis="z", c=0):
    w = cq.Workplane().circle(ro).circle(ri).extrude(h)
    if c and ro > 200:  # chamfers on small rings cost triangles nobody sees
        w = w.edges().chamfer(min(c, h / 3, (ro - ri) / 3))
    return orient(w, axis).translate((x, y, z))


def rev(pts, x=0, y=0, z=0, deg=360, axis="z", start=0):
    """Turned part: profile points (radius, height)."""
    w = cq.Workplane("XZ").polyline(pts).close().revolve(deg, (0, 0, 0), (0, 1, 0))
    if start:
        w = w.rotate((0, 0, 0), (0, 0, 1), start)
    return orient(w, axis).translate((x, y, z))


def pipe(pts, r, bend=None, ri=0):
    """Round tube through points with real bends."""
    bend = bend or r * 2.2
    V = [cq.Vector(*p) for p in pts]
    V = V[:1] + [V[i] for i in range(1, len(V) - 1)
                 if (V[i] - V[i - 1]).normalized().cross((V[i + 1] - V[i]).normalized()).Length > 1e-6] + V[-1:]
    edges, cur = [], V[0]
    for i in range(1, len(V) - 1):
        a, b = (V[i - 1] - V[i]).normalized(), (V[i + 1] - V[i]).normalized()
        half = a.getAngle(b) / 2
        t = min(bend / math.tan(half), (V[i] - V[i - 1]).Length * 0.49, (V[i + 1] - V[i]).Length * 0.49)
        rad = t * math.tan(half)
        p1, p2 = V[i] + a * t, V[i] + b * t
        mid = V[i] + (a + b).normalized() * (rad / math.sin(half) - rad)
        if (p1 - cur).Length > 1e-3:
            edges.append(cq.Edge.makeLine(cur, p1))
        edges.append(cq.Edge.makeThreePointArc(p1, mid, p2))
        cur = p2
    edges.append(cq.Edge.makeLine(cur, V[-1]))
    wire = cq.Wire.assembleEdges(edges)
    d = (V[1] - V[0]).normalized()
    plane = cq.Plane(V[0], normal=d)
    w = cq.Workplane(plane).circle(r)
    if ri:
        w = w.circle(ri)
    return w.sweep(cq.Workplane(obj=wire))


def polar(n, r, fn, x=0, y=0, start=0):
    """fn(cx, cy, angle) for n places on a circle."""
    return group(*[fn(x + r * math.cos(a), y + r * math.sin(a), math.degrees(a))
                   for a in (math.radians(start) + 2 * math.pi * i / n for i in range(n))])


def bolts(n, r, z, x=0, y=0, s=9, h=9):
    return polar(n, r, lambda cx, cy_, a: cq.Workplane().polygon(6, 2 * s).extrude(h).translate((cx, cy_, z)), x, y, 7)


def flange(ro, ri, h, x=0, y=0, z=0, n=12):
    return ring(ro, ri, h, x, y, z, c=4)


def cabinet(w, d, h, x=0, y=0, z=0, cols=1, rows=(), plinth=70, vents=0, handles=True, c=7):
    """Machine cabinet with recessed plinth, door seams, grips and optional louvres on the aisle side."""
    b = bx(w, d, h - plinth, 0, 0, plinth, c)
    f = -d / 2
    for i in range(1, cols):
        b = b.cut(cq.Workplane().box(5, 14, h - plinth - 60, centered=(True, True, False)).translate((-w / 2 + w * i / cols, f, plinth + 30)))
    for rz in rows:
        b = b.cut(cq.Workplane().box(w - 40, 14, 5).translate((0, f, plinth + rz)))
    if vents:
        for i in range(vents):
            b = b.cut(cq.Workplane().box(w / cols * 0.55, 16, 9).translate((-w / 2 + w / cols / 2, f, plinth + 70 + i * 24)))
    b = b.union(bx(w - 70, d - 70, plinth + 2, 0, 0, 0, 0))
    if handles:
        for i in range(cols):
            hx = -w / 2 + w * (i + 1) / cols - 45
            b = b.cut(cq.Workplane().box(14, 24, min(160, h * 0.3)).translate((hx, f, plinth + (h - plinth) * 0.6)))
    return b.translate((x, y, z))


def dress(shape, x, y, z, w, h, face="y", slots=0, frame=True, seams=()):
    """Cuts a panel frame, service slots and seams into a flat side. x, y, z: middle of that side; w, h: size of the frame.
    face: "y" for a side that looks along y, "x" for one that looks along x, "z" for a top."""
    def box(a, b, u, v):
        dims = {"y": (a, 9, b), "x": (9, a, b), "z": (a, b, 9)}[face]
        off = {"y": (u, 0, v), "x": (0, u, v), "z": (u, v, 0)}[face]
        return cq.Workplane().box(*dims).translate((x + off[0], y + off[1], z + off[2]))
    cuts = []
    if frame:
        cuts += [box(w, 5, 0, q * h / 2) for q in (-1, 1)] + [box(5, h, q * w / 2, 0) for q in (-1, 1)]
    cuts += [box(w * 0.62, 9, 0, -h / 2 + 40 + i * 24) for i in range(slots)]
    cuts += [box(w, 5, 0, v) for v in seams]
    w0 = cq.Workplane(obj=shape) if not isinstance(shape, cq.Workplane) else shape
    for c in cuts:
        w0 = w0.cut(c)
    return w0


def screen(w, h, x, y, z, tilt=12, yaw=0):
    """Returns (housing, glass) of an operator screen facing the aisle."""
    a = bx(w, 26, h, 0, 0, 0, 6)
    g = cq.Workplane().box(w - 24, 3, h - 24).translate((0, -14, h / 2))
    out = []
    for s in (a, g):
        out.append(s.rotate((0, 0, 0), (1, 0, 0), -tilt).rotate((0, 0, 0), (0, 0, 1), yaw).translate((x, y, z)))
    return out


def tower(x, y, z, h=260):
    """Signal light."""
    return [cy(9, h - 130, x, y, z), cy(20, 38, x, y, z + h - 130, c=3)], [cy(20, 38, x, y, z + h - 88, c=3)]


def wafer(r=75, x=0, y=0, z=0, t=1.6, axis="z"):
    w = cq.Workplane().circle(r).extrude(t).cut(cq.Workplane().box(2 * r, 10, 9).translate((0, -r + 1, 0)))
    return orient(w, axis).translate((x, y, z))


def cassette(x, y, z, yaw=0, n=9):
    """Open 25-slot carrier, drawn with fewer teeth."""
    b = bx(190, 170, 170, 0, 0, 0, 8).cut(cq.Workplane().box(156, 200, 150, centered=(True, True, False)).translate((0, -20, 14)))
    return b.rotate((0, 0, 0), (0, 0, 1), yaw).translate((x, y, z)), \
        group(*[wafer(75, x, y - 4, z + 24 + i * 15, 1.6) for i in range(n)])
