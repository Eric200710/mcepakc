import math
from generate_conn2_and_large_gear import build_conn2_plate, build_large_cogwheel_diagonal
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
    # Calibration from wool blocks:
    # MC (x, y, z) -> STL (z*10, x*10, y*10)
    # 1. (1, 0, 1) gold_block -> STL (10, 10)
    # 2. (1, 0, 3) diamond_block -> STL (30, 10)
    # 3. (1, 0, 2) encased_cogwheel -> STL (20, 10)
    # 4. (2, 0, 1) encased_large_cogwheel -> STL (10, 20)

    casing_plate = build_open_casing_half()
    gold_plate = build_conn2_plate()
    conn_bot = build_conn_bottom()
    conn_top = build_conn_top()

    # 1. Bottom assembly (flat on Z=0)
    bottom_assembly = (
        translate_xy(casing_plate, 20.0, 10.0)
        + translate_xy(casing_plate, 10.0, 20.0)
        + translate_xy(gold_plate, 10.0, 10.0)
        + translate_xy(conn_bot, 30.0, 10.0)
    )
    write_stl("test_bottom_assembly.stl", bottom_assembly, "Bottom assembly (v4)")

    # 2. Top assembly (in assembled orientation Z=7.5..10 / 2.2..10)
    top_assembly = (
        translate_xy(translate_z(flip_z(casing_plate, 2.5), 7.5), 20.0, 10.0)
        + translate_xy(translate_z(flip_z(casing_plate, 2.5), 7.5), 10.0, 20.0)
        + translate_xy(translate_z(flip_z(gold_plate, 2.5), 7.5), 10.0, 10.0)
        + translate_xy(translate_z(flip_z(conn_top, 2.0), 8.0), 30.0, 10.0)
    )
    write_stl("test_top_assembly.stl", top_assembly, "Top assembly (v4)")

    # 3. Separated gears (flat on Z=0 for printing)
    small_gear = build_deep_gear_with_square_hole()  # Z=2.9..7.1
    large_gear = translate_z(build_large_cogwheel_diagonal(), 2.90)  # Z=2.9..7.1
    write_stl("test_small_gear.stl", translate_z(small_gear, -2.90), "Small cogwheel (flat on Z=0)")
    write_stl("test_large_gear.stl", build_large_cogwheel_diagonal(), "Large cogwheel 1:2 (flat on Z=0)")

    # 4. Square shaft (lying flat on Z=0)
    write_stl("test_shaft.stl", build_square_shaft_horizontal(10.0, 2.0), "Square shaft 2x2x10mm (flat on Z=0)")

    # 5. Full assembled preview -> test.stl
    small_asm = translate_xy(small_gear, 20.0, 10.0)
    large_asm = translate_xy(rotate_z(large_gear, math.pi / 16.0), 10.0, 20.0)
    s1_asm = translate_xy(build_square_shaft_vertical(10.0, 2.0), 20.0, 10.0)
    s2_asm = translate_xy(build_square_shaft_vertical(10.0, 2.0), 10.0, 20.0)

    assembled = bottom_assembly + top_assembly + small_asm + large_asm + s1_asm + s2_asm
    write_stl("test.stl", assembled, "Full assembled preview (v4, wool excluded)")
