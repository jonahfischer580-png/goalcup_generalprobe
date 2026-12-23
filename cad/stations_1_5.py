"""Rough hall models of stations 1 to 5. Sizes follow RESEARCH.md; original designs."""
import math
import cadquery as cq
from lib import *


def s01():
    s = Station("s01", "Sand to pure silicon")  # 3.4 x 2.1 m
    s.add("skid", group(bx(3300, 1900, 90, 0, 0, 0, 10), *[bx(3300, 60, 60, 0, y, 90, 4) for y in (-900, 900)],
                        polar(4, 330, lambda x, y, a: cy(48, 175, x, y, 90, c=5), -1000, -330, 45)), "graphite")
    # raw material
    s.add("hopper", rev([(60, 0), (75, 0), (330, 420), (330, 760), (318, 760), (318, 424), (60, 8)], -1380, 420, 1500), "steel")
    s.add("hopper_legs", group(*[bx(50, 50, 1900, -1380 + dx, 420 + dy, 90, 4) for dx in (-290, 290) for dy in (-290, 290)],
                               ring(350, 320, 40, -1380, 420, 1950)), "graphite")
    s.add("sand", rev([(0, 0), (312, 0), (312, 210), (200, 262), (90, 318), (0, 340)], -1380, 420, 1940), "sand")
    s.add("feed_chute", pipe([(-1380, 420, 1510), (-1380, 420, 1330), (-1190, 60, 1130)], 55), "steel")
    # arc furnace: quartz and carbon become raw silicon
    fx, fy = -1000, -330
    shell = rev([(0, 0), (380, 0), (450, 70), (450, 640), (490, 640), (490, 700), (380, 700), (380, 160), (0, 160)], fx, fy, 260)
    shell = shell.cut(cq.Workplane().box(150, 200, 90).translate((fx, fy - 430, 480)))
    s.add("furnace_shell", group(shell, polar(12, 452, lambda x, y, a: bx(34, 18, 560, 0, 0, 0, 3).rotate((0, 0, 0), (0, 0, 1), a + 90).translate((x, y, 330)), fx, fy)), "darksteel")
    s.add("raw_melt", cy(376, 24, fx, fy, 850), "melt")
    el = [(fx + 170 * math.cos(a), fy + 170 * math.sin(a)) for a in (math.radians(90 + 120 * i) for i in range(3))]
    s.add("electrodes", group(*[cy(62, 900, x, y, 800, c=8) for x, y in el]), "carbon", ghost=True)
    s.add("electrode_arms", group(*[ring(96, 63, 90, x, y, 1440, c=6) for x, y in el],
                                  *[bx(70, 700, 70, x, y + 430, 1450, 6) for x, y in el],
                                  bx(520, 120, 1500, fx, fy + 780, 90, 10)), "copper", ghost=True)
    s.add("tap_spout", bx(120, 300, 50, fx, fy - 560, 425, 8), "ceramic")
    s.add("ladle", rev([(0, 0), (130, 0), (170, 220), (150, 220), (118, 25), (0, 25)], fx, fy - 610, 100), "darksteel")
    s.add("ladle_melt", cy(140, 10, fx, fy - 610, 268), "melt")
    # gas purification: raw silicon becomes trichlorosilane, distilled clean
    s.add("reactor", rev([(0, 0), (90, 0), (170, 220), (170, 1300), (250, 1460), (250, 1800), (150, 1930), (0, 1960)], -330, 480, 330), "steel")
    s.add("reactor_frame", group(*[bx(45, 45, 1500, -330 + dx, 480 + dy, 90, 4) for dx in (-290, 290) for dy in (-290, 290)],
                                 *[ring(262, 172, 30, -330, 480, z) for z in (700, 1300)]), "graphite")
    s.add("columns", group(rev([(0, 0), (140, 0), (140, 2850), (90, 2960), (0, 2990)], 170, 560, 300),
                           rev([(0, 0), (110, 0), (110, 2350), (70, 2440), (0, 2460)], 520, 640, 300)), "steel")
    s.add("column_rings", group(*[ring(156, 139, 36, 170, 560, 560 + 480 * i, c=4) for i in range(5)],
                                *[ring(124, 109, 32, 520, 640, 560 + 480 * i, c=4) for i in range(4)],
                                cy(170, 210, 170, 560, 90, c=8), cy(140, 210, 520, 640, 90, c=8)), "panel2", tess=1.3)
    s.add("condenser", group(cy(95, 620, 40, 760, 2700, "x", c=10)), "panel")
    s.add("process_pipes", group(
        pipe([(-330, 480, 2280), (-330, 480, 2460), (170, 330, 2460), (170, 330, 1600), (170, 430, 1600)], 26),
        pipe([(170, 560, 3280), (170, 760, 3280), (170, 760, 2790)], 24),
        pipe([(520, 640, 2750), (520, 640, 2900), (980, 640, 2900), (980, 640, 420), (980, 300, 420)], 24),
        pipe([(300, 560, 700), (430, 560, 700), (430, 640, 900)], 20)), "alu")
    # deposition: pure silicon grows on glowing rods
    bxx, by = 1130, -200
    s.add("cvd_base", group(cy(500, 120, bxx, by, 300, c=10), polar(6, 380, lambda x, y, a: cy(40, 215, x, y, 90), bxx, by), bolts(20, 465, 420, bxx, by, 14, 14)), "steel")
    s.add("bell_jar", rev([(430, 0), (480, 0), (480, 50), (440, 60), (440, 900), (400, 1080), (280, 1220), (120, 1290), (0, 1300),
                           (0, 1275), (115, 1265), (268, 1198), (380, 1068), (418, 890), (418, 0)], bxx, by, 430), "steel", "jar", ghost=True)
    rods = []
    for i in range(3):
        a = math.radians(90 + 120 * i)
        cxr, cyr = bxx + 200 * math.cos(a), by + 200 * math.sin(a)
        tx, ty = -math.sin(a) * 95, math.cos(a) * 95
        rods.append(pipe([(cxr - tx, cyr - ty, 470), (cxr - tx, cyr - ty, 1330), (cxr + tx, cyr + ty, 1330), (cxr + tx, cyr + ty, 470)], 42, 60))
    s.add("silicon_rods", group(*rods), "hot", ghost=True)
    s.add("rod_holders", group(*[cy(56, 56, bxx + 200 * math.cos(a) + q * math.sin(a) * 95, by + 200 * math.sin(a) - q * math.cos(a) * 95, 420, c=6)
                                 for a in (math.radians(90 + 120 * i) for i in range(3)) for q in (-1, 1)]), "copper")
    s.add("control_cabinet", cabinet(900, 420, 1850, 1150, 740, 90, cols=2, vents=5), "panel")
    h, g = screen(300, 220, 1560, -560, 1130, 20)
    s.add("console", group(h, bx(60, 60, 1050, 1560, -540, 90, 5), bx(260, 260, 20, 1560, -540, 90, 4)), "graphite")
    s.add("console_screen", g, "screen")
    s.move("jar", slide=(0, 0, 1000))
    s.point("work", (bxx, by, 900))
    s.point("dock", (bxx, -1160, 960))
    return s


def s02():
    """Simple puller for the hall. Same outer sizes as the detailed one (see s02_detail.py)."""
    s = Station("s02", "Crystal pulling")  # 1.7 x 1.9 m, 4.3 m high
    s.add("base_frame", group(bx(1500, 1500, 120, 0, 0, 0, 10), *[bx(110, 110, 420, x, y, 120, 8) for x in (-520, 520) for y in (-520, 520)],
                              bx(1240, 1240, 70, 0, 0, 540, 10)), "graphite")
    s.add("crucible_drive", group(cy(90, 300, 0, 0, 230, c=8), bx(260, 200, 160, 0, 40, 130, 10)), "darksteel")
    s.add("lower_chamber", group(ring(400, 385, 860, 0, 0, 640), ring(455, 398, 40, 0, 0, 620, c=5), ring(455, 398, 40, 0, 0, 1460, c=5),
                                 *[ring(412, 399, 22, 0, 0, z, c=4) for z in (790, 940, 1090, 1240, 1390)]), "steel", tess=1.25)
    s.add("dome", rev([(455, 0), (455, 40), (402, 44), (388, 124), (346, 204), (278, 280), (200, 335), (150, 350), (150, 470), (190, 470), (190, 500), (95, 500), (95, 0)], 0, 0, 1500), "steel")
    s.add("melt_window", group(cy(74, 60, 0, -388, 1640, "y", c=6).rotate((0, -388, 1640), (1, -388, 1640), -38)), "graphite")
    s.add("melt_glow", group(cy(52, 6, 0, -396, 1640, "y").rotate((0, -388, 1640), (1, -388, 1640), -38)), "melt")
    s.add("gate_valve", group(bx(520, 300, 130, 60, 0, 2000, 10), cy(60, 200, 320, 0, 2065, "x", c=6)), "darksteel")
    s.add("pull_chamber", group(ring(135, 120, 1330, 0, 0, 2130), ring(175, 119, 36, 0, 0, 2130, c=4), ring(175, 119, 36, 0, 0, 3424, c=4),
                                ring(150, 134, 22, 0, 0, 2780, c=3)), "steel")
    s.add("chamber_door", group(bx(150, 30, 860, 0, -138, 2330, 8)), "panel")
    s.add("pull_head", group(cy(200, 90, 0, 0, 3460, c=8), cy(180, 330, 0, 0, 3550, c=20), cy(60, 190, 0, 0, 3880, c=10)), "panel")
    s.add("head_motor", group(cy(70, 260, 170, 0, 3690, "x", c=8)), "orange")
    s.add("lift_column", group(bx(200, 160, 3000, -560, 480, 610, 12), bx(420, 90, 160, -330, 330, 2220, 8), bx(420, 90, 160, -330, 330, 3300, 8)), "panel")
    s.add("vacuum_line", pipe([(300, 300, 900), (560, 560, 900), (560, 760, 900), (560, 760, 300)], 62), "alu", tess=1.2)
    s.add("vacuum_pump", group(bx(420, 360, 330, 560, 700, 120, 14), cy(110, 330, 560, 560, 330, "y", c=8)), "blue")
    s.add("power_cabinet", cabinet(560, 380, 1750, -540, 740, 0, vents=6), "panel")
    s.add("bus_bars", group(*[bx(40, 420, 14, x, 470, 700, 2) for x in (-90, 90)]), "copper")
    h, g = screen(360, 250, 790, 90, 1250, 14, 14)
    s.add("console", group(h, bx(70, 60, 1240, 790, 125, 0, 6)), "graphite")
    s.add("console_screen", g, "screen")
    s.point("work", (0, 0, 1500))
    s.point("exit", (0, -230, 2760))
    s.point("dock", (0, -1160, 960))
    return s


def s03():
    s = Station("s03", "Wafer sawing and polishing")  # 2.8 x 1.9 m
    X = -620
    s.add("saw_base", cabinet(1450, 1700, 880, X, 0, 0, cols=3, vents=4), "panel")
    s.add("saw_tower", group(bx(1450, 640, 1270, X, 530, 880, 12), dress(bx(120, 1060, 1270, X - 665, -320, 880, 10), X - 725, -320, 1515, 940, 1120, "x", slots=8), dress(bx(120, 1060, 1270, X + 665, -320, 880, 10), X + 725, -320, 1515, 940, 1120, "x", slots=8)), "panel")
    s.add("saw_hood", group(bx(1210, 1060, 60, X, -320, 2080, 8), bx(1210, 50, 560, X, -825, 1530, 10).cut(cq.Workplane().box(980, 200, 380, centered=(True, True, False)).translate((X, -825, 1620)))), "panel2", "hood", ghost=True)
    s.add("saw_window", bx(980, 12, 380, X, -852, 1620, 2), "glass", "hood", ghost=True)
    rl = [(X, y, z) for y, z in ((-560, 1080), (-130, 1080))]
    s.add("wire_rollers", group(*[cy(115, 760, X - 380, y, z, "x", c=6) for _, y, z in rl]), "darksteel")
    s.add("roller_bearings", group(*[bx(90, 300, 300, X + sx * 440, y, z - 150, 14) for _, y, z in rl for sx in (-1, 1)]), "graphite")
    s.add("wire_web", group(*[bx(3, 430, 3, X - 280 + i * 17.5, -345, 1194, 0) for i in range(33)],
                            *[bx(3, 430, 3, X - 280 + i * 17.5, -345, 963, 0) for i in range(33)]), "brass")
    s.add("ingot", cy(75, 420, X - 210, -345, 1335, "x", c=3), "silicon", "feed")
    s.add("ingot_holder", group(bx(440, 90, 60, X, -345, 1408, 6), bx(300, 150, 420, X, -345, 1466, 10)), "alu", "feed")
    s.add("wire_spools", group(*[group(cy(130, 24, x, 170, 1720, "y", c=4), cy(70, 130, x, 60, 1720, "y"), cy(130, 24, x, 40, 1720, "y", c=4)) for x in (X - 380, X + 380)]), "brass")
    s.add("tension_arms", group(*[bx(40, 30, 330, x, 120, 1330, 6) for x in (X - 250, X + 250)], *[cy(48, 40, x, 90, 1350, "y", c=4) for x in (X - 250, X + 250)]), "orange")
    s.add("coolant_nozzles", group(*[pipe([(X - 300, y, 1290), (X + 300, y, 1290)], 14) for y in (-640, -60)], *[cy(6, 40, X - 250 + i * 71, y, 1250) for i in range(8) for y in (-640, -60)]), "steel")
    s.add("drip_tray", bx(1180, 960, 40, X, -330, 885, 10), "steel")
    # polisher, anchor: 1.1 x 1.15 x 1.88 m
    P = 760
    s.add("polisher_base", cabinet(1100, 1150, 860, P, 150, 0, cols=2, vents=3), "panel")
    s.add("platen", cy(300, 60, P - 90, 60, 870, c=6), "steel")
    s.add("pad", cy(290, 6, P - 90, 60, 930), "pad")
    s.add("polish_head", group(cy(118, 80, P - 190, 60, 962, c=10), cy(40, 330, P - 190, 60, 1040, c=4), ring(122, 100, 18, P - 190, 60, 944, c=3)), "alu", "head", ghost=True)
    s.add("polish_arm", group(bx(700, 170, 150, P + 40, 60, 1300, 20), cy(90, 440, P + 330, 60, 870, c=10)), "panel2", "head", ghost=True)
    s.add("slurry_arm", pipe([(P + 330, -260, 870), (P + 330, -260, 1060), (P + 20, -90, 1060), (P + 20, -90, 985)], 14), "blue")
    s.add("splash_guard", group(bx(1060, 12, 420, P, 700, 860, 2), bx(12, 1080, 420, P - 530, 160, 860, 2), bx(12, 1080, 420, P + 530, 160, 860, 2)), "glass", ghost=True)
    ca, wf = cassette(P + 330, -250, 0)
    h, g = screen(300, 210, P + 330, -400, 1180, 15)
    s.add("panel_arm", group(h, bx(40, 40, 330, P + 330, -385, 860, 4)), "graphite")
    s.add("panel_screen", g, "screen")
    t1, t2 = tower(P + 480, 620, 1280)
    s.add("signal_mast", group(*t1), "green")
    s.move("hood", slide=(0, 0, 620))
    s.move("feed", slide=(0, 0, -118), t=(0.35, 1.0))
    s.move("head", turn=((0, 0, 1), -38), pivot=(P + 330, 60, 0), t=(0.1, 0.7))
    s.point("work", (X, -345, 1335))
    s.point("polish", (P + 10, -120, 940))
    s.point("dock", (X, -1160, 960))
    return s


def s04():
    s = Station("s04", "Thin-film deposition")  # 2.2 x 1.3 m
    s.add("furnace_base", cabinet(1480, 1150, 760, -340, 0, 0, cols=3, vents=5), "panel")
    s.add("furnace_frame", group(bx(1480, 420, 1240, -340, 370, 760, 12), bx(70, 760, 1240, -1045, -190, 760, 8), bx(70, 760, 1240, 365, -190, 760, 8),
                                 dress(bx(1480, 1150, 70, -340, 0, 2000, 12), -340, 0, 2070, 1360, 1030, "z", seams=(-172, 172))), "panel")
    s.add("front_cover", dress(dress(bx(1330, 40, 1220, -340, -560, 770, 10), -340, -580, 1610, 1210, 640, seams=(-107, 107)), -340, -580, 1020, 1210, 400, slots=9), "panel2", "cover", ghost=True)
    tubes = [(980), (1560)]
    ins, coils, quartz, caps, hot = [], [], [], [], []
    for z in tubes:
        half = ring(240, 152, 1240, -950, -190, z + 60, "x").cut(cq.Workplane().box(1400, 400, 400, centered=(True, False, False)).translate((-340, -590, z + 60)))
        ins.append(half)
        coils += [ring(150, 134, 26, -925 + i * 101, -190, z + 60, "x") for i in range(12)]
        quartz.append(ring(112, 104, 1370, -1000, -190, z + 60, "x"))
        caps.append(group(cy(128, 30, 400, -190, z + 60, "x", c=5)))
    s.add("insulation", group(*ins), "ceramic")
    s.add("heater_coils", group(*coils), "hot", tess=1.6)
    s.add("quartz_tubes", group(*quartz), "quartz", ghost=True)
    s.add("tube_doors", group(*caps), "steel", "door")
    s.add("wafer_boat", group(*[bx(640, 10, 10, -620, -190 + dy, tubes[1] + 60 - 84, 2) for dy in (-34, 34)], *[bx(8, 90, 26, -620 + dx, -190, tubes[1] - 40, 2) for dx in (-310, 0, 310)]), "ceramic")
    s.add("boat_wafers", group(*[wafer(75, -900 + i * 40, -190, tubes[1] + 60, 2.2, "x") for i in range(15)]), "silicon")
    # load station with clean air
    s.add("load_base", cabinet(620, 1150, 760, 760, 0, 0, vents=3), "panel")
    s.add("load_posts", group(*[bx(50, 50, 1010, 760 + dx, dy, 760, 4) for dx in (-280, 280) for dy in (-540, 540)], bx(560, 40, 1010, 760, 540, 760, 6)), "panel2")
    s.add("air_filter", dress(dress(bx(620, 1150, 230, 760, 0, 1770, 10), 760, -575, 1885, 540, 150, seams=(-37, 0, 37)), 760, 0, 2000, 520, 1050, "z", seams=(-263, 0, 263)), "panel")
    s.add("paddle_rail", group(bx(90, 90, 900, 940, 180, 780, 6), bx(560, 60, 40, 740, 100, 900, 5)), "darksteel")
    s.add("paddle", group(cy(14, 520, 440, -190, tubes[0] + 20, "x"), bx(120, 330, 60, 930, -40, tubes[0] - 6, 8)), "ceramic")
    s.add("gas_panel", group(bx(460, 60, 760, -340, 610, 1100, 8), *[cy(24, 200, -520 + i * 90, 640, 1300, c=4) for i in range(5)]), "alu")
    s.add("gas_lines", group(*[pipe([(-520 + i * 90, 640, 1500), (-520 + i * 90, 640, 2120), (-520 + i * 90, 700, 2120)], 9) for i in range(5)]), "steel")
    s.add("exhaust_box", group(bx(260, 300, 260, 150, 380, 2070, 10), cy(75, 200, 150, 380, 2320)), "alu")
    h, g = screen(300, 220, 760, -580, 1180, 8)
    s.add("panel_arm", h, "graphite")
    s.add("panel_screen", g, "screen")
    s.move("cover", slide=(0, 0, -745))
    s.move("door", turn=((0, 0, 1), 105), pivot=(400, -40, 0), t=(0.4, 1.0))
    s.point("work", (430, -190, tubes[0] + 48))
    s.point("dock", (760, -900, 960))
    return s


def s05():
    s = Station("s05", "Resist coating")  # 1.8 x 1.05 m, under 1.9 m2
    s.add("track_base", cabinet(1800, 1050, 860, 0, 0, 0, cols=4, vents=4), "panel")
    s.add("deck", bx(1780, 1030, 26, 0, 0, 860, 5), "steel")
    s.add("frame_posts", group(*[bx(46, 46, 990, x, y, 886, 4) for x in (-870, 870) for y in (-495, 495)], bx(1700, 30, 990, 0, 495, 886, 5)), "graphite")
    s.add("air_filter", group(bx(1800, 1050, 60, 0, 0, 1876, 10), *[bx(840, 940, 170, x, 0, 1936, 14) for x in (-445, 445)]), "panel")
    s.add("canopy", group(bx(1690, 10, 960, 0, -512, 900, 2)), "amber", "canopy", ghost=True)
    CX, CY = -430, -110
    s.add("coat_bowl", rev([(120, 0), (235, 0), (250, 20), (250, 150), (200, 178), (190, 170), (228, 140), (228, 26), (120, 26)], CX, CY, 886), "steel")
    s.add("spin_chuck", group(cy(52, 14, CX, CY, 1020, c=3), cy(20, 134, CX, CY, 886)), "darksteel")
    s.add("dispense_arm", group(cy(34, 330, CX - 330, CY + 210, 886, c=5), bx(400, 46, 40, CX - 150, CY + 210, 1190, 8)), "alu", "arm")
    s.add("nozzles", group(*[cy(9, 70, CX + 10 - i * 34, CY + 210, 1122, c=2) for i in range(3)], bx(120, 60, 24, CX - 24, CY + 210, 1172, 5)), "orange", "arm")
    s.add("resist_lines", group(*[pipe([(CX - 60 - i * 26, CY + 210, 1232), (CX - 60 - i * 26, CY + 330, 1330), (CX - 60 - i * 26, 440, 1200)], 7, 60) for i in range(3)]), "yellow", "arm")
    s.add("robot_base", group(cy(110, 40, 90, 90, 886, c=6), cy(78, 170, 90, 90, 926, c=8)), "panel")
    s.add("robot_arm", group(bx(330, 74, 34, 0, 90, 1100, 14), bx(300, 60, 26, -20, 40, 1136, 12), *[bx(180, 20, 7, -230, 40 + dy, 1144, 2) for dy in (-38, 38)]), "alu")
    s.add("hotplates", group(*[bx(330, 330, 86, 510, 190, 890 + i * 112, 8) for i in range(5)]), "panel2")
    s.add("hot_slots", group(*[bx(270, 6, 14, 510, 22, 930 + i * 112, 0) for i in range(4)]), "hot")
    s.add("cool_plate", group(cy(115, 34, 510, -200, 886, c=5), ring(140, 118, 14, 510, -200, 886, c=3)), "blue")
    ca1, w1 = cassette(760, -280, 886, 90)
    ca2, w2 = cassette(760, -60, 886, 90)
    s.add("cassettes", group(ca1), "panel")
    s.add("cassette_wafers", group(w1), "silicon")
    s.add("resist_bottles", group(*[group(cy(48, 170, -760 + i * 110, 360, 886, c=8), cy(20, 50, -760 + i * 110, 360, 1054, c=3)) for i in range(4)]), "amber")
    h, g = screen(300, 220, 700, -545, 1200, 6)
    s.add("panel_arm", h, "graphite")
    s.add("panel_screen", g, "screen")
    t1, t2 = tower(820, 440, 2106)
    s.add("signal_mast", group(*t1), "green")
    s.move("canopy", slide=(0, 0, 940))
    s.move("arm", turn=((0, 0, 1), -62), pivot=(CX - 330, CY + 210, 0), t=(0.45, 1.0))
    s.point("work", (CX, CY, 1036))
    s.point("dock", (CX, -780, 960))
    return s
