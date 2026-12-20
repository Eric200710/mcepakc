import math
from generate_conn_test import build_conn_bottom, build_conn_top
from generate_encased_cogwheel import build_open_casing_half, compute_normal, flip_z, translate_z, write_stl
from generate_test_v2 import (
    build_deep_gear_with_square_hole,
    build_square_shaft_horizontal,
    rotate_z,
    translate_xy,
)


def map_z_to_x(tris: list) -> list:
    """Map local Z (0..10) to X (0..10), keeping Y centered at 0 and Z centered at 5."""
    # (x, y, z) -> (z, y, 5.0 - x)
    def tf(p):
        return (p[2], p[1], 5.0 - p[0])

    out = []
    for _, v1, v2, v3 in tris:
        p1, p2, p3 = tf(v1), tf(v2), tf(v3)
        # Determinant of (z, y, -x) is +1, so winding order is preserved
        out.append((compute_normal(p1, p2, p3), p1, p2, p3))
    return out


if __name__ == "__main__":
    # MC (x, y, z) -> STL (z*10, x*10, y*10):
    # - (1, 0, 1) encased_cogwheel (axis=z -> STL X): XY = (10, 10)
    # - (2, 0, 1) encased_cogwheel (axis=z -> STL X): XY = (10, 20)
    # - (3, 0, 1) diamond_block: XY = (10, 30)

    plate = build_open_casing_half()
    conn_bot = build_conn_bottom()
    conn_top = build_conn_top()

    # Front/back assemblies along X_stl (x=5..7.5 and x=12.5..15, shifted +5 in X so centered at X=10)
    front_local = map_z_to_x(plate)  # X in [0, 2.5]
    back_local = map_z_to_x(translate_z(flip_z(plate, 2.5), 7.5))  # X in [7.5, 10]
    conn_front_local = map_z_to_x(conn_bot)  # X in [0, 8.0]
    conn_back_local = map_z_to_x(translate_z(flip_z(conn_top, 2.0), 8.0))  # X in [2.2, 10]

    front_asm = (
        translate_xy(front_local, 5.0, 10.0)
        + translate_xy(front_local, 5.0, 20.0)
        + translate_xy(conn_front_local, 5.0, 30.0)
    )
    back_asm = (
        translate_xy(back_local, 5.0, 10.0)
        + translate_xy(back_local, 5.0, 20.0)
        + translate_xy(conn_back_local, 5.0, 30.0)
    )
    write_stl("test_front_assembly.stl", front_asm, "Front assembly (axis=z -> STL X=5..7.5)")
    write_stl("test_back_assembly.stl", back_asm, "Back assembly (axis=z -> STL X=12.5..15)")

    # Gears (flat on Z=0 for printing)
    g1 = build_deep_gear_with_square_hole()
    g2 = rotate_z(build_deep_gear_with_square_hole(), math.pi / 8.0)
    write_stl("test_gear_1.stl", translate_z(g1, -2.90), "Gear 1 (flat on Z=0)")
    write_stl("test_gear_2.stl", translate_z(g2, -2.90), "Gear 2 (flat on Z=0)")

    # Shaft (2x2x10mm lying flat on Z=0)
    write_stl("test_shaft.stl", build_square_shaft_horizontal(10.0, 2.0), "Square shaft 2x2x10mm (flat on Z=0)")

    # Full assembled preview -> test.stl
    g1_asm = translate_xy(map_z_to_x(g1), 5.0, 10.0)
    g2_asm = translate_xy(map_z_to_x(g2), 5.0, 20.0)
    # Vertical-in-Z shaft mapped to X (X=5..15, Z=4..6)
    s1_asm = translate_xy(translate_z(build_square_shaft_horizontal(10.0, 2.0), 4.0), 5.0, 10.0)
    s2_asm = translate_xy(translate_z(build_square_shaft_horizontal(10.0, 2.0), 4.0), 5.0, 20.0)

    assembled = front_asm + back_asm + g1_asm + g2_asm + s1_asm + s2_asm
    write_stl("test.stl", assembled, "Full assembled preview (axis=z)")
