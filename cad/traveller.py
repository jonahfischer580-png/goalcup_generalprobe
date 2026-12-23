"""What travels: shuttle, and the material in each of its forms. Origin = where the wafer centre sits on the shuttle."""
import math, random
import cadquery as cq
from lib import *


def traveller():
    s = Station("item", "Traveller")
    for n in ("shuttle", "sand", "chunks", "crystal", "wafer", "chip"):
        s.move(n, slide=(0, 0, 0))
    s.add("shuttle_carriage", group(bx(230, 150, 46, 0, 0, -112, 10), bx(150, 170, 30, 0, 0, -140, 6)), "panel", "shuttle")
    s.add("shuttle_ring", ring(98, 80, 12, 0, 0, -18), "orange", "shuttle")
    s.add("shuttle_posts", group(*[cy(7, 52, 88 * math.cos(a), 88 * math.sin(a), -68) for a in (0.8, 2.35, 3.93, 5.5)]), "steel", "shuttle")
    s.add("cup", rev([(0, 0), (60, 0), (86, 46), (80, 46), (56, 6), (0, 6)], 0, 0, -30), "steel", "sand")
    s.add("sand_heap", rev([(0, 0), (78, 0), (52, 26), (20, 46), (0, 50)], 0, 0, 14), "sand", "sand")
    random.seed(4)
    ch = []
    for i in range(17):
        a, r = i * 2.4, 14 * math.sqrt(i)
        w = 24 + random.random() * 20
        ch.append(bx(w, w * 0.8, w * 0.75, 0, 0, 0, w * 0.22).rotate((0, 0, 0), (1, 0.4, 0.2), random.random() * 90).rotate((0, 0, 0), (0, 0, 1), i * 50)
                  .translate((r * math.cos(a), r * math.sin(a), 24 - r * 0.45)))
    s.add("cup2", rev([(0, 0), (60, 0), (86, 46), (80, 46), (56, 6), (0, 6)], 0, 0, -30), "steel", "chunks")
    s.add("silicon_chunks", group(*ch), "silicon", "chunks")
    # crystal: neck, shoulder, 150 mm body, tail cone; lies along the rail
    s.add("silicon_crystal", rev([(0, -285), (30, -250), (75, -195), (75, 195), (60, 218), (8, 250), (4, 258), (4, 300), (0, 300)], 0, 0, 78, axis="x"), "silicon", "crystal")
    s.add("crystal_cradle", group(*[bx(16, 130, 40, x, 0, -10, 4) for x in (-110, 110)]), "graphite", "crystal")
    s.add("our_wafer", wafer(75, 0, 0, 0, 1.2), "wafer", "wafer")
    s.add("chip_body", bx(74, 74, 12, 0, 0, 2, 3), "epoxy", "chip")
    s.add("chip_legs", group(*[bx(4, 9, 2, -31.5 + 7 * i, q * 41, 3, 0) for i in range(10) for q in (-1, 1)], *[bx(9, 4, 2, q * 41, -31.5 + 7 * i, 3, 0) for i in range(10) for q in (-1, 1)]), "steel", "chip")
    s.add("chip_tray", bx(120, 120, 10, 0, 0, -10, 4), "panel2", "chip")
    s.add("chip_dot", cy(4, 0.8, -26, 26, 13.6), "orange", "chip")
    return s
