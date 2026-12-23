"""Rough hall models of stations 6 to 10. Sizes follow RESEARCH.md; original designs."""
import math
import cadquery as cq
from lib import *


def s06():
    s = Station("s06", "Exposure")  # 1.44 x 2.29 x 2.1 m
    s.add("plinth", bx(1440, 2290, 120, 0, 0, 0, 10), "graphite")
    s.add("isolators", group(*[group(cy(95, 190, x, y, 120, c=8), cy(70, 30, x, y, 310, c=4)) for x in (-430, 430) for y in (-820, 260)]), "darksteel")
    s.add("granite_base", bx(1180, 1500, 230, 0, -280, 340, 12), "granite")
    s.add("stage_rails", group(*[bx(80, 1300, 50, x, -300, 570, 5) for x in (-420, 420)]), "steel")
    s.add("stage_y", group(bx(980, 300, 70, 0, -520, 625, 8)), "alu", "stage")
    s.add("stage_x", group(bx(380, 380, 80, 0, -520, 695, 10), bx(20, 360, 60, 178, -520, 775, 2), bx(360, 20, 60, 0, -340, 775, 2)), "panel2", "stage")
    s.add("wafer_chuck", cy(92, 22, 0, -520, 775, c=3), "ceramic", "stage")
    s.add("bridge", group(bx(1160, 760, 120, 0, -520, 1080, 14).cut(cq.Workplane().circle(172).extrude(400).translate((0, -520, 1000))),
                          *[bx(110, 110, 512, x, y, 570, 8) for x in (-520, 520) for y in (-840, -200)]), "graphite")
    s.add("lens_lower", rev([(0, 0), (70, 0), (112, 40), (112, 120), (160, 140), (160, 300), (0, 300)], 0, -520, 860), "steel")
    s.add("lens_upper", group(rev([(0, 0), (205, 0), (205, 40), (168, 46), (168, 210), (182, 216), (182, 262), (150, 270), (150, 380), (0, 380)], 0, -520, 1200)), "carbon")
    s.add("lens_rings", group(*[ring(186, 166, 14, 0, -520, z, c=3) for z in (1290, 1340, 1390)], ring(166, 148, 14, 0, -520, 1510, c=3)), "orange", tess=1.2)
    s.add("reticle_stage", group(bx(520, 420, 40, 0, -520, 1600, 8).cut(cq.Workplane().box(150, 150, 200).translate((0, -520, 1600))), *[bx(560, 40, 60, 0, -520 + d, 1560, 5) for d in (-200, 200)]), "alu")
    s.add("mask", bx(152, 152, 6, 0, -520, 1622, 0), "violet")
    s.add("illuminator", group(cy(95, 190, 0, -520, 1700, c=8), bx(230, 230, 200, 0, -520, 1880, 24), cy(85, 640, 0, -410, 1985, "y", c=6)), "panel")
    s.add("lamp_house", group(bx(560, 520, 620, 0, 470, 1640, 16), *[bx(460, 8, 12, 0, 208, 1720 + i * 40, 0) for i in range(8)]), "panel2")
    s.add("light", group(cq.Workplane().circle(26).workplane(offset=-68).circle(9).loft().translate((0, -520, 868))), "beam", "light", ghost=True)
    s.add("rear_cabinet", cabinet(1440, 760, 1500, 0, 765, 120, cols=2, vents=8, plinth=20), "panel")
    s.add("side_panels", group(*[bx(40, 1530, 1880, x, -380, 120, 10) for x in (-700, 700)]), "panel", ghost=True)
    s.add("front_door", group(bx(1356, 36, 1860, 0, -1120, 130, 10)), "panel", "door", ghost=True)
    s.add("door_window", bx(700, 10, 420, 0, -1143, 1250, 2), "amber", "door", ghost=True)
    ca, wf = cassette(-520, -900, 700, 0)
    s.add("wafer_loader", group(bx(210, 230, 130, -560, -960, 570, 8), ca.val().moved(cq.Location(cq.Vector(-40, -60, 0)))), "panel2")
    h, g = screen(300, 220, 560, -1165, 1330, 6)
    s.add("panel_arm", h, "graphite", "door")
    s.add("panel_screen", g, "screen", "door")
    s.move("door", slide=(0, 0, 0), turn=((0, 0, 1), 108), pivot=(690, -1105, 0))
    s.move("stage", slide=(46, 34, 0), t=(0.55, 1.0))
    s.move("light", slide=(0, 0, 0))
    s.point("work", (0, -520, 797))
    s.point("dock", (0, -1420, 960))
    return s


def s07():
    s = Station("s07", "Develop and etch")  # 1.9 x 1.2 m
    D = -560
    s.add("developer_base", cabinet(780, 1150, 880, D, 0, 0, cols=2, vents=3), "panel")
    s.add("developer_deck", bx(760, 1130, 24, D, 0, 880, 5), "steel")
    s.add("developer_bowl", rev([(60, 0), (222, 0), (238, 18), (238, 140), (192, 166), (184, 158), (216, 130), (216, 24), (60, 24)], D, -130, 904), "steel")
    s.add("developer_chuck", group(cy(52, 14, D, -130, 1030, c=3), cy(20, 126, D, -130, 904)), "darksteel")
    s.add("puddle_arm", group(cy(28, 280, D - 290, 120, 904, c=4), bx(330, 36, 34, D - 150, 120, 1160, 7), bx(30, 180, 24, D, 60, 1136, 5)), "blue", "puddle")
    s.add("developer_lid", group(bx(620, 620, 14, D, -130, 1240, 4), *[bx(620, 12, 150, D, -130 + q * 304, 1100, 2) for q in (-1, 1)]), "glass", "lid", ghost=True)
    s.add("chemical_shelf", dress(dress(bx(740, 170, 620, D, 470, 904, 10), D, 385, 1214, 660, 540, seams=(-90, 90)), D, 555, 1214, 660, 540, slots=10), "panel2")
    E = 420
    s.add("etcher_base", cabinet(1000, 1150, 760, E, 0, 0, cols=2, vents=5), "panel")
    s.add("etch_chamber", group(rev([(140, 0), (270, 0), (270, 210), (300, 214), (300, 250), (226, 250), (226, 40), (140, 40)], E + 60, 40, 790)
                                .cut(cq.Workplane().box(200, 400, 60).translate((E + 60, -260, 960)))), "alu")
    s.add("lower_electrode", group(cy(125, 90, E + 60, 40, 850, c=6), cy(60, 80, E + 60, 40, 770)), "steel")
    s.add("plasma", rev([(0, 0), (205, 0), (215, 30), (195, 74), (0, 84)], E + 60, 40, 948), "plasma", "plasma", ghost=True)
    s.add("chamber_lid", group(ring(300, 90, 40, E + 60, 40, 1046, c=6), cy(215, 34, E + 60, 40, 1086, c=5)), "alu", "chlid", ghost=True)
    s.add("coil", group(*[ring(60 + 38 * i, 44 + 38 * i, 16, E + 60, 40, 1132, c=4) for i in range(4)], bx(30, 90, 90, E + 60, 60, 1126, 4)), "copper", "chlid", ghost=True, tess=1.3)
    s.add("match_box", dress(dress(bx(300, 230, 170, E + 60, 130, 1218, 12), E + 60, 15, 1303, 250, 120, slots=2), E + 60, 130, 1388, 230, 160, "z", seams=(-30, 0, 30)), "panel2", "chlid", ghost=True)
    s.add("lid_hoist", group(bx(110, 110, 900, E + 60, 440, 760, 10), cy(28, 420, E + 60, 440, 1640, c=4)), "graphite")
    s.add("hoist_arm", group(bx(90, 250, 70, E + 60, 320, 1290, 8)), "orange", "chlid", ghost=True)
    s.add("load_lock", group(bx(360, 330, 150, E + 60, -400, 880, 12), bx(250, 40, 80, E + 60, -215, 915, 5)), "panel")
    s.add("transfer_arm", group(bx(80, 260, 14, E + 60, -390, 1034, 4)), "darksteel")
    s.add("turbo_pump", group(cy(110, 260, E + 60, 40, 480, c=8), polar(16, 112, lambda x, y, a: bx(6, 14, 200, x, y, 500, 0), E + 60, 40)), "darksteel")
    s.add("rf_rack", cabinet(400, 330, 1500, E + 290, 400, 0, vents=6), "panel2")
    s.add("gas_box", group(dress(dress(bx(270, 230, 500, E - 330, 420, 760, 10), E - 330, 305, 1010, 220, 440, seams=(60,)), E - 330, 535, 1010, 220, 440, slots=7), *[cy(12, 330, E - 420 + i * 60, 420, 1255) for i in range(4)]), "alu")
    h, g = screen(300, 220, E - 330, -450, 1130, 12)
    s.add("panel_arm", group(h, bx(44, 44, 380, E - 330, -430, 760, 4)), "graphite")
    s.add("panel_screen", g, "screen")
    t1, t2 = tower(E + 440, 500, 1500)
    s.add("signal_mast", group(*t1), "green")
    s.move("chlid", slide=(0, 0, 330))
    s.move("lid", slide=(0, 0, 420), t=(0, 0.7))
    s.move("puddle", turn=((0, 0, 1), -52), pivot=(D - 290, 120, 0), t=(0.4, 1.0))
    s.move("plasma", slide=(0, 0, 0))
    s.point("work", (E + 60, 40, 944))
    s.point("develop", (D, -130, 1046))
    s.point("dock", (E + 60, -920, 960))
    return s


def s08():
    s = Station("s08", "Doping")  # 2.6 x 2.0 m
    z = 1050
    s.add("base_frame", group(bx(2560, 160, 110, 0, -240, 0, 8), bx(2560, 160, 110, 0, 860, 0, 8), *[bx(150, 1200, 110, x, 310, 0, 8) for x in (-1200, -400, 400, 1200)]), "graphite")
    # ion source, high voltage deck
    s.add("source_deck", group(bx(760, 620, 60, -880, -120, 560, 8), *[bx(760, 30, 40, -880, -120 + q * 290, 620, 4) for q in (-1, 1)]), "darksteel")
    s.add("insulators", group(*[group(cy(40, 450, x, y, 110), *[cy(66, 22, x, y, 160 + i * 84) for i in range(5)]) for x in (-1180, -580) for y in (-340, 100)]), "ceramic", tess=1.6)
    s.add("ion_source", group(cy(150, 330, -880, -390, z, "y", c=12), cy(185, 40, -880, -100, z, "y", c=5), cy(60, 90, -880, -470, z, "y", c=5)), "steel")
    s.add("source_box", bx(520, 340, 330, -880, -200, 620, 14), "panel2")
    s.add("extraction", group(*[ring(150 - i * 8, 60, 16, -880, -40 + i * 38, z, "y", c=3) for i in range(5)]), "copper", tess=1.3)
    # 90 degree analysing magnet, bend radius 420 about (-460, 170)
    def arc(ri, ro, z0, h, a0=90, a1=180):
        w = cq.Workplane("XZ").moveTo((ri + ro) / 2, z0 + h / 2).rect(ro - ri, h).revolve(a1 - a0, (0, 0, 0), (0, 1, 0))
        return w.rotate((0, 0, 0), (0, 0, 1), a0).translate((-460, 170, 0))
    yoke = arc(230, 610, z - 230, 460).cut(arc(330, 511, z - 60, 120))
    s.add("magnet_yoke", yoke, "blue")
    s.add("magnet_coils", group(arc(300, 540, z + 62, 62, 88, 182), arc(300, 540, z - 124, 62, 88, 182)), "copper")
    s.add("magnet_stand", group(bx(520, 480, 710, -760, 500, 110, 14)), "graphite")
    s.add("slit_box", group(bx(150, 320, 320, -370, 590, z - 160, 12)), "steel")
    s.add("accel_column", group(*[ring(150, 74, 22, -265 + i * 66, 590, z, "x") for i in range(7)]), "ceramic", tess=1.4)
    s.add("column_rods", group(*[cy(12, 480, -280, 590 + 118 * math.cos(a), z + 118 * math.sin(a), "x") for a in (0.8, 2.35, 3.9, 5.5)]), "orange")
    s.add("focus_scan", group(bx(200, 340, 340, 310, 590, z - 170, 26), bx(200, 300, 300, 540, 590, z - 150, 26)), "panel")
    s.add("beam_pipe", group(cy(64, 60, -330, 590, z, "x"), cy(64, 440, 205, 590, z, "x")), "steel", ghost=True)
    s.add("ion_beam", group(arc(408, 432, z - 7, 14), cy(12, 230, -880, -60, z, "y"), cy(12, 1420, -460, 590, z, "x")), "beam", ghost=True)
    s.add("cryo_pumps", group(*[group(cy(105, 330, x, 590, z - 510, c=8), cy(130, 24, x, 590, z - 185, c=4)) for x in (425,)], cy(130, 420, 960, 800, 260, c=10)), "darksteel")
    # end station
    ex, ey = 960, 480
    body = bx(620, 900, 760, ex, ey, 680, 16).cut(cq.Workplane().box(520, 800, 900, centered=(True, True, False)).translate((ex, ey, 740)))
    body = body.cut(cq.Workplane().circle(80).extrude(200).rotate((0, 0, 0), (0, 1, 0), 90).translate((ex - 400, 590, z)))
    body = body.cut(cq.Workplane().box(460, 200, 500, centered=(True, True, False)).translate((ex, ey - 450, 880)))
    notch = cq.Workplane().box(120, 700, 500, centered=(True, True, False)).translate((ex - 290, ey, 960))  # this side opens together with the lid
    body = body.cut(notch)
    s.add("end_station", group(body, bx(560, 820, 570, ex, ey, 110, 10)), "alu")
    s.add("end_lid", group(dress(bx(620, 900, 50, ex, ey, 1440, 10), ex, ey, 1490, 520, 800, "z"), bx(46, 692, 478, ex - 286, ey, 963, 6).cut(cq.Workplane().box(200, 170, 200).translate((ex - 290, 590, z - 15))), *[bx(40, 120, 40, ex + q * 200, ey, 1490, 8) for q in (-1, 1)]), "panel", "lid", ghost=True)
    s.add("end_window", cy(110, 60, ex, ey, 1450, c=5), "amber", "lid", ghost=True)
    s.add("tilt_chuck", group(cy(118, 26, ex + 105, 590, z, "x", c=4), cy(40, 130, ex + 125, 590, z, "x"), bx(120, 190, 330, ex + 200, 590, 740, 12)), "graphite")
    s.add("load_lock", group(bx(360, 300, 150, ex, -120, 700, 14), dress(bx(330, 280, 590, ex, -120, 110, 10), ex, -260, 405, 270, 500, slots=6)), "panel")
    # rapid anneal on the aisle side
    s.add("anneal_table", cabinet(880, 620, 880, 0, -660, 0, cols=2, vents=3), "panel")
    s.add("anneal_oven", group(dress(bx(560, 460, 270, 0, -640, 890, 12), 0, -640, 1160, 470, 370, "z", seams=(-93, -31, 31, 93)).cut(cq.Workplane().box(400, 460, 90).translate((0, -760, 1025))).cut(cq.Workplane().box(430, 380, 200, centered=(True, True, False)).translate((0, -640, 880)))), "panel2", "oven", ghost=True)
    s.add("anneal_lamps", group(*[cy(7, 390, -195, -820 + i * 44, q, "x") for i in range(8) for q in (980,)]), "hot")
    s.add("gas_cabinet", group(cabinet(640, 480, 960, -960, -700, 0, cols=1, vents=6)), "yellow")
    s.move("lid", slide=(0, 0, 0), turn=((0, 1, 0), 105), pivot=(1270, 0, 1450))
    s.move("oven", turn=((1, 0, 0), -82), pivot=(0, -405, 1150), t=(0.15, 0.9))
    s.point("work", (ex + 101, 590, z))
    s.point("anneal", (0, -640, 1010))
    s.point("magnet", (-760, 470, 1050))
    s.point("dock", (ex, -1200, 960))
    return s


def s09():
    s = Station("s09", "Metal wiring and polishing")  # 2.4 x 1.15 m
    M = -610
    s.add("sputter_frame", group(cabinet(1190, 890, 700, M, 80, 0, cols=2, vents=4), dress(dress(dress(bx(360, 860, 1190, M + 405, 80, 700, 10), M + 405, -350, 990, 290, 480, slots=8), M + 585, 80, 1295, 740, 1060, "x", seams=(0,)), M + 405, 510, 1295, 290, 1060, slots=12)), "panel")
    ch = bx(560, 560, 640, M - 170, 40, 780, 14).cut(cq.Workplane().box(480, 560, 560, centered=(True, True, False)).translate((M - 170, -20, 820)))
    s.add("sputter_chamber", ch, "steel")
    s.add("chamber_door", group(bx(560, 46, 640, M - 170, -266, 780, 12), cy(105, 30, M - 170, -318, 1140, "y", c=5)), "steel", "door", ghost=True)
    s.add("door_window", cy(72, 4, M - 170, -322, 1140, "y"), "glass", "door", ghost=True)
    tg = [(M - 170 + 135 * math.cos(a), 30 + 135 * math.sin(a)) for a in (math.radians(90 + 120 * i) for i in range(3))]
    s.add("targets", group(*[cy(56, 14, x, y, 1226, c=2) for x, y in tg]), "copper")
    s.add("magnetrons", group(*[group(cy(68, 90, x, y, 1240, c=5), cy(44, 170, x, y, 1420, c=6)) for x, y in tg]), "darksteel")
    s.add("sputter_glow", group(*[rev([(0, 0), (54, 0), (48, -46), (0, -60)], x, y, 1224) for x, y in tg]), "plasma", "glow", ghost=True)
    s.add("wafer_table", group(cy(100, 20, M - 170, 30, 960, c=4), cy(22, 150, M - 170, 30, 815)), "alu")
    s.add("argon_line", pipe([(M - 420, 420, 700), (M - 420, 420, 1560), (M - 170, 420, 1560), (M - 170, 260, 1560), (M - 170, 260, 1420)], 12), "blue")
    s.add("turbo_pump", group(cy(120, 250, M - 170, 390, 1100, "y", c=8)), "darksteel")
    h, g = screen(300, 220, M + 405, -390, 1330, 5)
    s.add("panel_arm", h, "graphite")
    s.add("panel_screen", g, "screen")
    P = 640
    s.add("polisher_base", cabinet(1100, 1150, 860, P, 0, 0, cols=2, vents=3), "panel")
    s.add("platen", cy(310, 60, P - 90, -90, 870, c=6), "steel")
    s.add("pad", cy(300, 6, P - 90, -90, 930), "pad")
    s.add("polish_head", group(cy(112, 84, P - 210, -90, 962, c=10), cy(40, 300, P - 210, -90, 1044, c=4), ring(116, 96, 18, P - 210, -90, 944, c=3)), "alu", "head", ghost=True)
    s.add("polish_bridge", group(bx(800, 180, 160, P + 40, -90, 1280, 20), cy(95, 420, P + 380, -90, 870, c=10)), "panel2", "head", ghost=True)
    s.add("slurry_arm", pipe([(P + 330, -420, 870), (P + 330, -420, 1060), (P + 40, -230, 1060), (P + 40, -230, 985)], 14), "blue")
    s.add("pad_conditioner", group(cy(40, 200, P - 420, 330, 870, c=5), bx(60, 340, 50, P - 380, 190, 1050, 10).rotate((P - 420, 330, 0), (P - 420, 330, 1), 28), cy(56, 26, P - 235, 95, 938, c=4), cy(18, 100, P - 235, 95, 960)), "orange")
    s.add("splash_guard", group(bx(1060, 12, 460, P, 560, 860, 2), bx(12, 1080, 460, P - 530, 10, 860, 2), bx(12, 1080, 460, P + 530, 10, 860, 2)), "glass", ghost=True)
    ca, wf = cassette(P + 330, 340, 862)
    s.add("cassette", ca, "panel")
    s.add("cassette_wafers", wf, "brass")
    t1, t2 = tower(P + 480, 500, 1320)
    s.add("signal_mast", group(*t1), "green")
    s.move("door", turn=((0, 0, 1), -112), pivot=(M - 450, -262, 0))
    s.move("head", turn=((0, 0, 1), -40), pivot=(P + 380, -90, 0), t=(0.1, 0.8))
    s.move("glow", slide=(0, 0, 0))
    s.point("work", (M - 170, 30, 981))
    s.point("polish", (P - 210, -90, 940))
    s.point("dock", (M - 170, -920, 960))
    return s


def s10():
    s = Station("s10", "Test, dice, package")  # 3.9 x 1.1 m
    A = -1380
    s.add("prober_base", cabinet(1090, 1100, 700, A, 0, 0, cols=2, vents=4), "panel")
    s.add("prober_stage", group(bx(620, 620, 60, A, -60, 705, 8), bx(380, 380, 50, A, -60, 765, 8)), "granite")
    s.add("prober_chuck", cy(98, 40, A, -60, 815, c=4), "steel")
    s.add("probe_bridge", group(bx(900, 700, 50, A, -60, 960, 12).cut(cq.Workplane().circle(170).extrude(300).translate((A, -60, 900))), *[bx(70, 70, 260, A + x, -60 + y, 705, 6) for x in (-400, 400) for y in (-300, 300)]), "panel2")
    s.add("probe_card", group(ring(165, 45, 8, A, -60, 975)), "pcb")
    s.add("probe_needles", polar(24, 58, lambda x, y, a: pipe([(x, y, 974), (x - 26 * math.cos(math.radians(a)), y - 26 * math.sin(math.radians(a)), 868)], 1.6), A, -60), "brass")
    s.add("test_head", group(dress(bx(520, 460, 250, A, -60, 1030, 20), A, -60, 1280, 420, 360, "z", seams=(-90, -30, 30, 90)), bx(120, 330, 90, A, 260, 1110, 10)), "graphite", "tester", ghost=True)
    s.add("test_hinge", group(bx(420, 130, 640, A, 470, 700, 12), cy(46, 460, A - 230, 410, 1160, "x", c=5)), "orange")
    B = -250
    s.add("saw_body", group(cabinet(900, 1050, 820, B, 0, 0, cols=2, vents=4), dress(dress(bx(900, 330, 960, B, 360, 820, 12), B, 525, 1300, 780, 820, slots=12), B, 360, 1780, 800, 240, "z", seams=(0,))), "panel")
    s.add("saw_hood", group(dress(bx(900, 700, 40, B, -170, 1500, 10), B, -170, 1540, 800, 600, "z", seams=(-150, 0, 150)), *[bx(30, 700, 680, B + q * 435, -170, 825, 6).cut(cq.Workplane().box(200, 480, 380).translate((B + q * 435, -170, 1185))) for q in (-1, 1)]), "panel2", "hood", ghost=True)
    s.add("saw_window", bx(830, 14, 660, B, -515, 835, 3), "glass", "hood", ghost=True)
    s.add("chuck_table", group(bx(420, 640, 26, B - 60, -160, 822, 5), cy(110, 50, B - 60, -160, 848, c=4)), "steel")
    s.add("tape_frame", group(ring(150, 118, 3, B - 60, -160, 899)), "darksteel")
    s.add("saw_spindle", group(cy(62, 300, B + 20, -160, 1010, "x", c=8), bx(190, 420, 130, B + 200, 40, 1050, 14)), "alu")
    s.add("saw_blade", group(ring(58, 14, 2.5, B - 4, -160, 960, "x"), cy(28, 26, B - 6, -160, 960, "x", c=3), bx(70, 120, 70, B + 34, -160, 965, 10)), "orange")
    C = 700
    s.add("bench", group(bx(900, 1000, 50, C, 0, 800, 6), *[bx(60, 60, 800, C + x, y, 0, 4) for x in (-400, 400) for y in (-440, 440)], bx(840, 40, 500, C, 440, 260, 5)), "graphite")
    s.add("wire_bonder", group(bx(560, 480, 230, C, 60, 850, 24), bx(220, 330, 220, C, 130, 1080, 24)), "panel")
    s.add("bond_head", group(bx(90, 230, 90, C, -150, 1130, 14), cy(9, 130, C, -250, 1010), cy(4, 40, C, -250, 972), cy(40, 34, C - 60, -120, 1240, "x", c=3)), "brass")
    s.add("microscope", group(cy(38, 200, C, -30, 1290, c=5), bx(120, 180, 90, C, -60, 1480, 16), *[cy(17, 90, C + q * 34, -200, 1530, "y", c=3) for q in (-1, 1)]), "ink")
    s.add("chip_carrier", group(bx(230, 130, 14, C, -250, 850, 3), *[bx(26, 26, 5, C - 88 + 35 * i, -250 + q * 30, 864, 1) for i in range(6) for q in (-1, 1)]), "brass")
    D = 1500
    s.add("press_base", cabinet(680, 1050, 860, D, 0, 0, cols=1, vents=4), "panel")
    s.add("press_frame", group(*[cy(34, 860, D + x, y, 860) for x in (-240, 240) for y in (-200, 200)], bx(640, 560, 150, D, 0, 1700, 14)), "steel")
    s.add("press_top", group(bx(600, 520, 110, D, 0, 1320, 10), cy(100, 290, D, 0, 1425, c=6)), "darksteel", "press")
    s.add("press_bottom", group(bx(600, 520, 110, D, 0, 865, 10), bx(330, 260, 40, D, 0, 975, 5)), "darksteel")
    s.add("finished_chips", group(*[group(bx(46, 46, 9, D - 100 + 66 * i, -66 + 66 * j, 1016, 2), ) for i in range(4) for j in range(3)]), "epoxy")
    s.move("tester", turn=((1, 0, 0), -78), pivot=(A, 410, 1160))
    s.move("hood", slide=(0, 0, 560))
    s.move("press", slide=(0, 0, -285), t=(0.2, 0.8))
    s.point("work", (B - 60, -160, 902))
    s.point("probe", (A, -60, 856))
    s.point("bond", (C, -250, 880))
    s.point("press", (D, 0, 1016))
    s.point("dock", (A, -900, 960))
    return s
