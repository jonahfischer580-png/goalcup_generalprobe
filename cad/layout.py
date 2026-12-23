"""Hall plan in metres (see RESEARCH.md section 3). x right, z towards the viewer."""
HALL = (15.2, 8.6)
RAIL_BACK, RAIL_FRONT, RAIL_Z = 3.3, 5.5, 0.90
LOOP_L, LOOP_R = 9.0, 14.85
BACK_FACE, FRONT_FACE = 3.0, 5.8
# id: (x centre, footprint width, depth, row)
PLACE = {
    "s01": (2.00, 3.40, 2.10, "back"), "s02": (4.75, 1.70, 1.90, "back"), "s03": (7.20, 2.80, 1.90, "back"),
    "s04": (9.95, 2.20, 1.30, "back"), "s05": (12.10, 1.80, 1.05, "back"), "s06": (13.90, 1.44, 2.29, "back"),
    "s07": (13.65, 1.90, 1.20, "front"), "s08": (11.20, 2.60, 2.00, "front"), "s09": (8.45, 2.40, 1.15, "front"),
    "s10": (5.15, 3.90, 1.10, "front"),
}


def placement(sid):
    """(x, z, rotation in degrees about the vertical axis) in metres."""
    x, w, d, row = PLACE[sid]
    return (x, BACK_FACE - d / 2, 0) if row == "back" else (x, FRONT_FACE + d / 2, 180)
