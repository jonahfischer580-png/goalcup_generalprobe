"""Crystal puller in detail. Same outer sizes as the simple hall model in stations_1_5.s02().

The two front quarters of the machine (wall, dome, insulation, heater, heat shield) are hinged like
a cabinet, so the hot zone can be shown. A real puller stays shut while it is hot.
Heights in mm above the floor.
"""
import math
import cadquery as cq
from lib import *

LEVEL = 1270            # melt surface; stays put because the crucible rises while the melt shrinks
CRUCIBLE_R, CRUCIBLE_H = 178, 250
FILL = 140              # melt depth at the start; 28 kg
RISE = 85               # crucible lift during growth, from the crystal volume
BODY_R = 75
NECK, SHOULDER, BODY, TAIL = 60, 70, 420, 60
GROWN = NECK + SHOULDER + BODY + TAIL
_arc = lambda r0, h0, n: [(r0 * math.cos(a), 44 + h0 * math.sin(a)) for a in (math.radians(68) * i / n for i in range(n + 1))]
DOME = [(455, 0), (455, 40), (402, 44)] + _arc(400, 330, 9)[1:] + [(138, 350)] + _arc(386, 318, 9)[::-1][1:] + [(386, 0)]
Q = {"l": 180, "r": 270}  # start angle of the front quarters


def sector(ro, ri, h, z, deg, start):
    return rev([(ri, 0), (ro, 0), (ro, h), (ri, h)], 0, 0, z, deg, start=start)


def heater(deg, start, n):
    z0, h, ro, ri = 1040, 360, 232, 212
    s = sector(ro, ri, h, z0, deg, start)
    for i in range(n):
        a = start + deg * (i + 0.5) / n
        up = i % 2
        s = s.cut(cq.Workplane().box(60, 7, h - 44, centered=(True, True, False)).translate((ro - 10, 0, z0 + (44 if up else 0) - (0 if up else 1) + (1 if up else 0)))
                  .rotate((0, 0, 0), (0, 0, 1), a))
    return s


def s02_detail():
    s = Station("s02_detail", "Crystal pulling, detailed")
    A = s.add
    # ---- base
    A("base_plate", bx(1500, 1500, 60, 0, 0, 60, 10), "graphite")
    A("levelling_feet", group(*[cy(55, 60, x, y, 0) for x in (-640, 640) for y in (-640, 640)]), "steel")
    for n, x, y in (("front_left", -520, -520), ("front_right", 520, -520), ("rear_left", -520, 520), ("rear_right", 520, 520)):
        A("leg_" + n, group(bx(110, 110, 420, x, y, 120, 8), bx(170, 170, 16, x, y, 120, 3)), "graphite")
    A("top_plate", bx(1240, 1240, 70, 0, 0, 540, 10).cut(cq.Workplane().circle(120).extrude(900)), "graphite")
    A("plate_bolts", group(*[bolts(1, 0, 610, x, y, 16, 12) for x in (-560, 560) for y in (-560, 560)]), "steel")
    # ---- lift column
    A("lift_column", bx(200, 160, 3000, -560, 480, 610, 12), "panel")
    for n, dx in (("left", -70), ("right", 70)):
        A(f"column_rail_{n}", bx(26, 22, 2700, -560 + dx, 392, 760, 3), "steel")
    A("lift_screw", cy(15, 2700, -560, 384, 760), "steel")
    A("lift_motor", group(cy(62, 210, -560, 480, 3610, c=8), bx(150, 130, 30, -560, 480, 3596, 5)), "orange")
    A("carriage_low", group(bx(230, 60, 220, -560, 360, 2190, 8), bx(420, 70, 120, -300, 300, 2230, 10)), "darksteel")
    A("carriage_high", group(bx(230, 60, 220, -560, 360, 3270, 8), bx(420, 70, 120, -300, 300, 3310, 10)), "darksteel")
    # ---- lower chamber
    A("chamber_floor", group(cy(398, 30, 0, 0, 625).cut(cq.Workplane().circle(62).extrude(900))), "steel")
    A("floor_flange", ring(455, 398, 40, 0, 0, 612, c=5), "steel")
    A("rear_wall", sector(400, 386, 810, 652, 180, 0), "steel")
    A("rear_ribs", group(*[sector(413, 399, 22, z, 178, 1) for z in (790, 940, 1090, 1240, 1390)]), "darksteel")
    A("rear_flange_top", sector(455, 399, 38, 1462, 180, 0), "steel")
    A("rear_flange_low", sector(455, 399, 30, 652, 180, 0), "steel")
    A("dome_rear", rev(DOME, 0, 0, 1500, 180, start=0), "steel")
    for k, a in Q.items():
        d, sg = "door_" + k, -1 if k == "l" else 1
        A(f"{d}_wall", sector(400, 386, 810, 652, 89.6, a + 0.2), "steel", d, ghost=True)
        A(f"{d}_ribs", group(*[sector(413, 399, 22, z, 86, a + 2) for z in (790, 940, 1090, 1240, 1390)]), "darksteel", d, ghost=True)
        A(f"{d}_flange_top", sector(455, 399, 38, 1462, 89.6, a + 0.2), "steel", d, ghost=True)
        A(f"{d}_flange_low", sector(455, 399, 30, 652, 89.6, a + 0.2), "steel", d, ghost=True)
        A(f"{d}_dome", rev(DOME, 0, 0, 1500, 89.6, start=a + 0.2), "steel", d, ghost=True)
        A(f"{d}_insulation", sector(380, 262, 700, 720, 89, a + 0.5), "felt", d, ghost=True)
        A(f"{d}_heater", heater(80, a + 5, 7), "glowbar", d, ghost=True)
        A(f"{d}_heat_shield", rev([(105, 0), (118, 0), (118, 178), (330, 196), (330, 212), (105, 190)], 0, 0, LEVEL + 28, 89.6, start=a + 0.2), "carbon", d, ghost=True)
        A(f"{d}_susceptor", sector(203, 181, 235, LEVEL - FILL - 10 - 12, 89.6, a + 0.2), "carbon", d, ghost=True)
        A(f"{d}_hinge_arm", group(*[bx(90, 40, 60, sg * 452, -26, z, 6) for z in (760, 1330)]), "darksteel", d, ghost=True)
        A(f"hinge_{k}", group(*[cy(20, 90, sg * 496, 8, z, c=3) for z in (745, 1315)], bx(40, 90, 700, sg * 520, 60, 690, 6)), "graphite")
        A(f"{d}_latch", group(bx(34, 40, 120, sg * 40, -424, 1010, 6), cy(12, 90, sg * 40, -470, 1060, "y", c=2)), "orange", d, ghost=True)
        A(f"water_hose_{k}", pipe([(sg * 330, 330, 700), (sg * 520, 420, 700), (sg * 560, 420, 1100), (sg * 480, 240, 1240), (sg * 380, 190, 1240)], 16, 60), "blue")
    A("water_manifold", group(bx(980, 60, 60, 0, 470, 640, 6), *[cy(20, 60, x, 440, 670, "y", c=3) for x in (-420, -280, 280, 420)]), "alu")
    # ---- windows and instruments on the dome
    def on_dome(sh, az, tilt=-38):
        return sh.rotate((0, 0, 0), (1, 0, 0), tilt).translate((0, -372, 1650)).rotate((0, 0, 0), (0, 0, 1), az)
    A("melt_window", on_dome(group(ring(78, 50, 66, 0, 66, 0, "y"), polar(8, 66, lambda x, y, a: cy(6, 8, x, 58, y, "y"))), -26), "steel", "door_l", ghost=True)
    A("melt_window_glass", on_dome(cy(50, 6, 0, 80, 0, "y"), -26), "amber", "door_l", ghost=True)
    A("camera", on_dome(group(bx(76, 130, 76, 0, -40, -38, 8), cy(28, 100, 0, 20, 0, "y")), 24), "graphite", "door_r", ghost=True)
    A("camera_mount", on_dome(ring(56, 29, 40, 0, 96, 0, "y"), 24), "steel", "door_r", ghost=True)
    A("pyrometer", on_dome(group(cy(24, 170, 0, -60, 0, "y", c=4), cy(34, 36, 0, 92, 0, "y", c=3)), 58), "brass", "door_r", ghost=True)
    # ---- throat and isolation valve
    A("throat", ring(152, 98, 150, 0, 0, 1850), "steel")
    A("throat_flange", ring(190, 97, 30, 0, 0, 1970), "steel")
    A("throat_bolts", bolts(10, 172, 1962, s=9, h=46), "darksteel")
    A("valve_body", bx(520, 300, 130, 60, 0, 2000, 10).cut(cq.Workplane().circle(97).extrude(4000)), "darksteel")
    A("valve_actuator", group(cy(60, 200, 320, 0, 2065, "x", c=6), cy(20, 60, 520, 0, 2065, "x")), "blue")
    A("valve_ribs", group(*[bx(300, 8, 90, 60, y, 2020, 2) for y in (-154, 154)]), "steel")
    # ---- pull chamber
    A("pull_tube", ring(135, 121, 1330, 0, 0, 2130), "steel")
    A("pull_flange_low", ring(175, 119, 36, 0, 0, 2130), "steel")
    A("pull_flange_high", ring(175, 119, 36, 0, 0, 3424), "steel")
    A("pull_bolts", group(bolts(8, 156, 2160, s=9, h=16), bolts(8, 156, 3410, s=9, h=16)), "darksteel")
    A("chamber_door", bx(150, 30, 860, 0, -138, 2330, 8).cut(cq.Workplane().box(64, 100, 560).translate((0, -138, 2760))), "panel")
    A("chamber_door_glass", bx(62, 8, 556, 0, -140, 2482, 0), "glass")
    A("chamber_door_hinges", group(*[cy(14, 90, -90, -136, z, c=3) for z in (2420, 2740, 3060)]), "darksteel")
    A("chamber_door_handle", pipe([(58, -150, 2700), (58, -196, 2700), (58, -196, 2860), (58, -150, 2860)], 8, 16), "orange")
    A("argon_ring", ring(152, 134, 34, 0, 0, 3250), "alu")
    # ---- pull head
    A("head_plate", cy(200, 40, 0, 0, 3460, c=8), "steel")
    A("rotation_bearing", ring(190, 120, 50, 0, 0, 3500), "darksteel")
    A("head_cover", cy(180, 290, 0, 0, 3555, c=20), "panel")
    A("cover_seam", ring(182, 178, 8, 0, 0, 3700), "ink")
    A("slip_ring", group(*[ring(64, 40, 12, 0, 0, 3850 + i * 18) for i in range(4)], cy(41, 80, 0, 0, 3846)), "copper")
    A("head_cap", cy(60, 150, 0, 0, 3926, c=10), "panel")
    A("pull_motor", group(cy(70, 230, 170, 0, 3690, "x", c=8), bx(40, 160, 160, 190, 0, 3610, 6)), "orange")
    A("rotation_motor", group(cy(48, 200, -150, -140, 3470, c=6)), "orange")
    A("belt_guard", bx(230, 90, 40, -80, -80, 3440, 10), "panel2")
    # ---- hot zone
    ci = CRUCIBLE_R - 8
    cz = LEVEL - FILL - 10
    A("crucible", rev([(0, 0), (110, 0), (155, 22), (CRUCIBLE_R, 70), (CRUCIBLE_R, CRUCIBLE_H), (ci, CRUCIBLE_H), (ci, 74), (149, 32), (106, 10), (0, 10)], 0, 0, cz), "quartz", "crucible", ghost=True)
    A("melt", rev([(0, 0), (104, 0), (147, 22), (ci - 1, 64), (ci - 1, FILL + 4), (0, FILL + 4)], 0, 0, cz + 10), "meltpool", "crucible", ghost=True)
    A("susceptor_rear", sector(203, 181, 235, cz - 12, 180, 0), "carbon", "crucible")
    A("susceptor_base", rev([(0, 0), (120, 0), (203, 30), (203, 40), (181, 40), (150, 30), (112, 12), (0, 12)], 0, 0, cz - 52), "carbon", "crucible")
    A("pedestal", rev([(0, 0), (46, 0), (46, 60), (90, 110), (90, 128), (0, 128)], 0, 0, cz - 180), "carbon", "crucible")
    A("lower_shaft", cy(34, 640, 0, 0, cz - 815), "steel", "drive")
    A("heater_rear", heater(180, 0, 16), "glowbar")
    for n, sx in (("left", -1), ("right", 1)):
        A(f"electrode_{n}", group(cy(22, 400, sx * 222, 40, 640), bx(50, 50, 40, sx * 222, 40, 1010, 6)), "copper")
        A(f"electrode_clamp_{n}", ring(40, 23, 60, sx * 222, 40, 655), "ceramic")
    A("insulation_rear", sector(380, 262, 700, 720, 180, 0), "felt")
    A("insulation_floor", ring(380, 70, 50, 0, 0, 668), "felt")
    A("spill_tray", rev([(70, 0), (250, 0), (250, 46), (240, 46), (240, 10), (70, 10)], 0, 0, 760), "carbon")
    A("heat_shield_rear", rev([(105, 0), (118, 0), (118, 178), (330, 196), (330, 212), (105, 190)], 0, 0, LEVEL + 28, 180, start=0), "carbon")
    # ---- crystal, drawn finished; the page hides everything below the melt surface
    top = LEVEL + 2
    prof = [(0, top), (5, top), (5, top - NECK), (22, top - NECK - 16), (58, top - NECK - 48), (BODY_R, top - NECK - SHOULDER), (BODY_R, top - NECK - SHOULDER - BODY),
            (40, top - NECK - SHOULDER - BODY - 40), (6, top - GROWN), (0, top - GROWN)]
    A("crystal", group(rev(prof), polar(4, BODY_R - 1, lambda x, y, a: cy(3.2, BODY, x, y, top - NECK - SHOULDER - BODY), 0, 0, 20)), "crystal", "crystal", ghost=True)
    A("seed", bx(10, 10, 84, 0, 0, top - 2, 0), "crystal", "crystal", ghost=True)
    A("seed_chuck", rev([(0, 0), (12, 0), (26, 18), (26, 66), (8, 84), (0, 84)], 0, 0, top + 64), "darksteel", "crystal", ghost=True)
    A("pull_cable", cy(3.5, 2080, 0, 0, top + 146), "cable", "cable", ghost=True)
    # ---- crucible drive below the table
    A("drive_bellows", group(*[ring(74, 50, 9, 0, 0, 470 + i * 14) for i in range(5)]), "steel")
    A("drive_plate", bx(330, 240, 26, 0, 30, 300, 6), "darksteel", "drive")
    A("drive_guides", group(*[cy(13, 400, x, 110, 140) for x in (-130, 130)]), "steel")
    A("drive_screw", cy(12, 400, 0, 120, 140), "brass")
    A("drive_motor", cy(52, 140, 200, 110, 126, c=6), "orange")
    A("drive_pulley", group(ring(70, 34, 30, 0, 0, 270), cy(26, 30, 118, 0, 270)), "graphite", "drive")
    # ---- vacuum
    A("vacuum_port", group(cy(75, 130, 270, 270, 900, "x").rotate((270, 270, 900), (270, 270, 901), 45)), "steel")
    A("vacuum_elbow", pipe([(350, 350, 900), (560, 560, 900), (560, 720, 900), (560, 720, 700)], 62), "alu")
    A("dust_filter", group(cy(105, 250, 560, 720, 450, c=10), ring(118, 60, 16, 560, 720, 690)), "panel2")
    A("pump_body", bx(420, 300, 250, 560, 690, 170, 14), "blue")
    A("pump_motor", group(cy(100, 260, 560, 350, 300, "y", c=8), *[bx(6, 220, 24, 560 + dx, 470, 396, 0) for dx in (-40, 0, 40)]), "blue")
    A("pump_skid", bx(460, 640, 50, 560, 590, 120, 6), "graphite")
    A("vacuum_gauge", group(cy(36, 40, 640, 560, 940, c=4), cy(12, 60, 640, 560, 890)), "ceramic")
    # ---- argon
    A("argon_line", pipe([(-430, 700, 1500), (-430, 700, 1900), (-250, 190, 1900), (-250, 190, 3266), (-110, 90, 3266)], 11, 60), "green")
    A("argon_control", group(bx(180, 120, 240, -330, 700, 1270, 8), *[cy(18, 30, -385 + i * 55, 625, 1400, "y", c=3) for i in range(3)]), "alu")
    # ---- power
    A("power_cabinet", cabinet(560, 380, 1750, -540, 740, 0, vents=6), "panel")
    A("cabinet_handles", group(bx(20, 24, 180, -320, 540, 950, 5)), "orange")
    A("cabinet_meter", bx(180, 12, 100, -560, 546, 1450, 3), "screen")
    for n, sx in (("left", -1), ("right", 1)):
        A(f"bus_bar_{n}", group(bx(40, 470, 14, sx * 222, 270, 660, 2)), "copper")
    A("cable_duct", bx(90, 60, 560, -300, 620, 640, 6), "graphite")
    # ---- operator
    h, g = screen(360, 250, 790, 90, 1250, 14, 14)
    A("console_post", bx(70, 60, 1240, 790, 125, 0, 6), "graphite")
    A("console_housing", h, "graphite")
    A("console_screen", g, "screen")
    A("console_shelf", bx(330, 170, 20, 790, 40, 1130, 5), "panel2")
    A("stop_button", group(cy(24, 18, 900, 20, 1164, c=5)), "red")
    A("stop_base", bx(70, 70, 14, 900, 20, 1150, 2), "yellow")
    t1, t2 = tower(790, 140, 1500, 300)
    A("signal_mast", group(t1[0]), "graphite")
    A("signal_green", t1[1], "green")
    A("signal_amber", t2[0], "yellow")

    s.move("door_l", turn=((0, 0, 1), -112), pivot=(-496, 8, 0))
    s.move("door_r", turn=((0, 0, 1), 112), pivot=(496, 8, 0))
    s.move("crucible", slide=(0, 0, 0))
    for n in ("crystal", "cable", "drive"):
        s.move(n, slide=(0, 0, 0))
    s.point("work", (0, 0, 1500))
    s.point("melt", (0, 0, LEVEL))
    s.growth = dict(level=LEVEL / 1000, grown=GROWN / 1000, rise=RISE / 1000)
    return s
