import math
from generate_conn_test import build_conn_bottom, build_conn_top
from generate_encased_cogwheel import build_open_casing_half, flip_z, translate_z, write_stl
from generate_test_v2 import (
    build_deep_gear_with_square_hole,
    build_square_shaft_horizontal,
    build_square_shaft_vertical,
    rotate_z,
    translate_xy,
)

if __name__ == "__main__":
    plate = build_open_casing_half()
    conn_bot = build_conn_bottom()
    conn_top = build_conn_top()

    # STL XY positions (1 block = 10 mm):
    # - (1, 0, 2) -> XY = (10, 20)
    # - (2, 0, 2) -> XY = (20, 20)
    # - (2, 0, 1) -> XY = (20, 10)  [diamond_block]
    # - (2, 1, 2) -> XY = (20, 20), Z += 10

    # 1. Bottom assembly (flat on Z=0)
    bottom_assembly = (
        translate_xy(plate, 10.0, 20.0)
        + translate_xy(plate, 20.0, 20.0)
        + translate_xy(conn_bot, 20.0, 10.0)
    )
    write_stl("test_bottom_assembly.stl", bottom_assembly, "Bottom assembly: 2 casing plates + connector socket")

    # 2. Top assembly (in assembled orientation Z=7.5..10 / 2.2..10)
    top_assembly = (
        translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 10.0, 20.0)
        + translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 20.0, 20.0)
        + translate_xy(translate_z(flip_z(conn_top, 2.0), 8.0), 20.0, 10.0)
    )
    write_stl("test_top_assembly.stl", top_assembly, "Top assembly (assembled orientation)")

    # 3. Gears (flat on Z=0 for printing)
    g1 = build_deep_gear_with_square_hole()
    g2 = rotate_z(build_deep_gear_with_square_hole(), math.pi / 8.0)
    write_stl("test_gear_1.stl", translate_z(g1, -2.90), "Gear 1 at (1,0,2) flat on Z=0")
    write_stl("test_gear_2.stl", translate_z(g2, -2.90), "Gear 2 at (2,0,2) flat on Z=0")
    write_stl("test_gear_3.stl", translate_z(g2, -2.90), "Gear 3 at (2,1,2) flat on Z=0")

    # 4. Shafts (lying flat horizontally on Z=0)
    write_stl("test_shaft_len1.stl", build_square_shaft_horizontal(10.0, 2.0), "Length-1 square shaft (2x2x10mm)")
    write_stl("test_shaft_len2.stl", build_square_shaft_horizontal(20.0, 2.0), "Length-2 square shaft (2x2x20mm)")

    # 5. Full assembled preview -> test.stl
    g1_asm = translate_xy(g1, 10.0, 20.0)
    g2_asm = translate_xy(g2, 20.0, 20.0)
    g3_asm = translate_xy(translate_z(g2, 10.0), 20.0, 20.0)
    s1_asm = translate_xy(build_square_shaft_vertical(10.0, 2.0), 10.0, 20.0)
    s2_asm = translate_xy(build_square_shaft_vertical(20.0, 2.0), 20.0, 20.0)

    assembled = bottom_assembly + top_assembly + g1_asm + g2_asm + g3_asm + s1_asm + s2_asm
    write_stl("test.stl", assembled, "Full 5x5x2 assembled preview")
