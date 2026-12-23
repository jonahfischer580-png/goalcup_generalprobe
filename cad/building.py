"""Floor, low walls, partitions, wafer rail, media lines and the utility corner. Hall coordinates in mm, y = -z."""
import cadquery as cq
from lib import *
from layout import *

W, D = HALL[0] * 1000, HALL[1] * 1000
FONT = __file__.rsplit("/", 1)[0] + "/archivo-bold.ttf"


def rail_path(z, r):
    b, f, l, rr = -RAIL_BACK * 1000, -RAIL_FRONT * 1000, LOOP_L * 1000, LOOP_R * 1000
    main = pipe([(700, b, z), (rr, b, z), (rr, f, z), (700, f, z)], r, 420)
    link = pipe([(l, b, z), (l, f, z)], r)
    return main, link


def building():
    s = Station("hall", "Model factory")
    s.add("floor_slab", bx(W, D, 160, W / 2, -D / 2, -160, 14), "floor")
    s.add("chase_floor", group(*[cq.Workplane().box(W - 160, 560, 3, centered=(True, True, False)).translate((W / 2, y, 0)) for y in (-370, -D + 370)]), "floor2")
    s.add("walls", group(bx(W, 80, 1150, W / 2, -40, 0, 8), bx(80, D - 80, 420, 40, -D / 2 - 40, 0, 8), bx(80, D - 80, 420, W - 40, -D / 2 - 40, 0, 8),
                         bx(W, 80, 260, W / 2, -D + 40, 0, 8)), "panel")
    # clean-zone partitions
    px = 8620
    s.add("partition_frames", group(*[bx(50, 50, 2250, px, y, 0, 4) for y in (-720, -2960)], bx(50, 2290, 50, px, -1840, 2200, 4),
                                    *[bx(50, 50, 2250, 11080, y, 0, 4) for y in (-720, -2960)], bx(50, 2290, 50, 11080, -1840, 2200, 4)), "graphite")
    s.add("partition_glass", bx(12, 2190, 2150, px, -1840, 40, 0), "glass", ghost=True)
    s.add("litho_glass", bx(12, 2190, 2150, 11080, -1840, 40, 0), "amber", ghost=True)
    # numbers on the floor
    nums = []
    for sid, (x, w, d, row) in PLACE.items():
        n = str(int(sid[1:]))
        t = cq.Workplane().text(n, 520, 2.5, fontPath=FONT, halign="center", valign="center")
        nums.append(t.translate((x * 1000 - w * 500 + 260 if row == "back" else x * 1000 - w * 500 + 260, -3800 if row == "back" else -4470, 0)))
    s.add("numbers", group(*nums), "ink", tess=9.0)
    # arrows showing the flow
    def arrow(x, y, a):
        return cq.Workplane().polyline([(0, 90), (150, 0), (0, -90), (45, 0)]).close().extrude(2.5).rotate((0, 0, 0), (0, 0, 1), a).translate((x, y, 0))
    s.add("flow_arrows", group(*[arrow(x, -4060 + 180, 0) for x in (3300, 5700)], *[arrow(x, -4470, 180) for x in (6900, 4300)],
                               arrow(14300, -4400, -90), arrow(9420, -4400, 90)), "orange")
    s.add("loop_inlay", group(cq.Workplane().rect(LOOP_R * 1000 - LOOP_L * 1000 - 700, 1500).extrude(2).edges("|Z").fillet(300)
                              .cut(cq.Workplane().rect(LOOP_R * 1000 - LOOP_L * 1000 - 760, 1440).extrude(5).edges("|Z").fillet(270))
                              .translate(((LOOP_L + LOOP_R) * 500, -4400, 0))), "orange")
    # wafer rail
    m, l = rail_path(RAIL_Z * 1000 - 30, 24)
    m2, l2 = rail_path(RAIL_Z * 1000 - 95, 34)
    s.add("rail_main", group(m), "steel")
    s.add("rail_loop_link", group(l), "steel")
    s.add("rail_beam", group(m2, l2), "graphite")
    posts = [(x, y) for x in range(1000, 14800, 1150) for y in (-RAIL_BACK * 1000, -RAIL_FRONT * 1000)] + [(LOOP_R * 1000, -4400), (LOOP_L * 1000, -4400)]
    s.add("rail_posts", group(*[group(bx(46, 46, RAIL_Z * 1000 - 110, x, y, 0, 0), bx(150, 150, 14, x, y, 0, 0)) for x, y in posts]), "graphite", tess=1.6)
    # back chase: gases, power, exhaust
    cols = ["yellow", "red", "blue", "green", "alu"]
    for i, (c, n) in enumerate(zip(cols, ["silane", "hydrogen", "nitrogen", "argon", "oxygen"])):
        z, y = 420 + i * 120, -150
        drops = [pipe([(x + i * 60, y, z), (x + i * 60, y - 250, z), (x + i * 60, y - 480, z)], 15) for x in (1500, 4400, 9500, 13400)[i % 2::2]]
        s.add("line_" + n, group(cy(24, W - 400, 200, y, z, "x"), *drops), c)
    s.add("line_brackets", group(*[bx(40, 170, 640, x, -110, 360, 4) for x in range(900, 15000, 1700)]), "graphite")
    def duct(y, xs, z, down):
        main = cy(150, xs[-1] - xs[0] + 500, xs[0] - 250, y, z, "x", c=6)
        ribs = [ring(162, 149, 26, x, y, z, "x", c=3) for x in range(int(xs[0]) + 300, int(xs[-1]), 1500)]
        return group(main, *ribs, *[pipe([(x, y + down * 130, z), (x, y + down * 330, z), (x, y + down * 330, z - (420 if down < 0 else 200))], 70) for x in xs])
    s.add("exhaust_back", duct(-300, [1200, 3500, 9950, 12100, 14000], 2620, -1), "alu", tess=1.5)
    s.add("exhaust_front", duct(-8180, [1000, 5200, 8300, 11200, 13500], 860, 1), "alu", tess=1.5)
    s.add("duct_hangers", group(*[bx(50, 50, 2480, x, -200, 0, 4) for x in range(700, 15000, 2850)], *[bx(50, 50, 720, x, -8180, 0, 4) for x in range(700, 14000, 2600)]), "graphite")
    s.add("cable_tray", group(bx(W - 500, 200, 60, W / 2, -560, 2300, 4), *[bx(W - 520, 18, 18, W / 2, -500 - i * 36, 2360, 3) for i in range(4)]), "darksteel")
    # front chase: water, drain, compressed air
    for i, (c, n) in enumerate([("blue", "pure_water"), ("alu", "cooling_water"), ("green", "drain"), ("panel2", "compressed_air")]):
        z = 300 + i * 130
        drops = [pipe([(x + i * 70, -8440, z), (x + i * 70, -8200, z), (x + i * 70, -7960, z)], 18) for x in (5000, 8000, 10800, 13600)]
        s.add("line_" + n, group(cy(32, W - 1400, 800, -8440, z, "x"), *drops), c)
    # utility corner x 0.3 to 3.0, z 5.8 to 7.9
    s.add("scrubber", group(cy(330, 1750, 760, -7350, 320, c=30), cy(210, 1500, 1330, -7350, 320, c=20), bx(1300, 1050, 300, 980, -7300, 0, 14)), "panel2")
    s.add("scrubber_pipes", group(pipe([(760, -7350, 2050), (760, -7350, 2260), (1330, -7350, 2260), (1330, -7350, 1800)], 80), cy(150, 260, 1330, -6900, 330, "y", c=10)), "alu", tess=1.3)
    s.add("water_tanks", group(*[group(cy(170, 1350, 2050 + i * 400, -7550, 80, c=40), cy(60, 120, 2050 + i * 400, -7550, 1420, c=6)) for i in range(3)]), "blue", tess=0.55)
    s.add("membrane_rack", group(*[cy(62, 1050, 1900, -7060, 420 + i * 160, "x", c=8) for i in range(5)], *[cy(62, 1050, 1900, -6900, 420 + i * 160, "x", c=8) for i in range(5)]), "ceramic")
    s.add("membrane_frame", group(*[bx(50, 330, 1200, x, -6980, 0, 4) for x in (2000, 2850)]), "graphite")
    s.add("switchboard", cabinet(1600, 500, 1900, 1160, -6090, 0, cols=3, vents=5), "panel")
    s.add("chiller", group(cabinet(820, 600, 980, 2500, -6120, 0, cols=1, vents=9), ring(240, 200, 30, 2500, -6120, 980, c=5)), "panel2")
    s.add("gas_cabinets", group(cabinet(610, 420, 1830, 3400, -7600, 0, vents=2)), "yellow")
    return s
