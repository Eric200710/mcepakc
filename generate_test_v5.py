import math
from generate_conn2_and_large_gear import build_conn2_plate, build_large_cogwheel_diagonal
from generate_conn_test import add_hollow_square_prism, build_conn_bottom, build_conn_top
from generate_encased_cogwheel import add_box, build_open_casing_half, flip_z, translate_z, write_stl
from generate_test_v2 import (
    build_deep_gear_with_square_hole,
    build_square_shaft_horizontal,
    build_square_shaft_vertical,
    rotate_z,
    translate_xy,
)
from generate_encased_cogwheel import add_extruded_ring_square


def build_bearing_lower(height: float = 7.5) -> list:
    """Lower 3/4 of mechanical_bearing: 10x10x7.5mm with circular shaft hole (r=1.65mm)."""
    tris = []
    add_extruded_ring_square(tris, 5.0, 1.65, 0.0, height)
    return tris


def build_bearing_upper(height: float = 2.5) -> list:
    """Upper 1/4 of mechanical_bearing: 10x10x2.5mm with 2.5x2.5mm square hole (fixed to shaft)."""
    tris = []
    add_hollow_square_prism(tris, 5.0, 1.25, 0.0, height)
    return tris


def build_chassis_block() -> list:
    """10x10x10mm linear_chassis block."""
    tris = []
    add_box(tris, -5.0, -5.0, 0.0, 5.0, 5.0, 10.0)
    return tris


if __name__ == "__main__":
    # Using MC (x, y, z) -> STL (z*10, x*10, y*10):
    # (1, 0, 2) diamond_block -> (20, 10, 0)
    # (2, 0, 1) gold_block    -> (10, 20, 0)
    # (2, 0, 2) small_cog     -> (20, 20, 0)
    # (3, 0, 1) large_cog     -> (10, 30, 0)
    # (2, 1, 2) bearing       -> (20, 20, 10)
    # (x, 2, z) chassis (+)   -> (20,20,20), (20,10,20), (20,30,20), (10,20,20), (30,20,20)

    casing_plate = build_open_casing_half()
    gold_plate = build_conn2_plate()
    conn_bot = build_conn_bottom()
    conn_top = build_conn_top()

    # 1. Bottom assembly
    bottom_assembly = (
        translate_xy(conn_bot, 20.0, 10.0)
        + translate_xy(gold_plate, 10.0, 20.0)
        + translate_xy(casing_plate, 20.0, 20.0)
        + translate_xy(casing_plate, 10.0, 30.0)
    )
    write_stl("test_bottom_assembly.stl", bottom_assembly, "Bottom assembly (v5)")

    # 2. Top assembly (y=0 top plates + connector pin + bearing lower 3/4)
    bearing_lower = translate_xy(translate_z(build_bearing_lower(7.5), 10.0), 20.0, 20.0)
    top_assembly = (
        translate_xy(translate_z(flip_z(conn_top, 2.0), 8.0), 20.0, 10.0)
        + translate_xy(translate_z(flip_z(gold_plate, 2.5), 7.5), 10.0, 20.0)
        + translate_xy(translate_z(flip_z(casing_plate, 2.5), 7.5), 20.0, 20.0)
        + translate_xy(translate_z(flip_z(casing_plate, 2.5), 7.5), 10.0, 30.0)
        + bearing_lower
    )
    write_stl("test_top_assembly.stl", top_assembly, "Top assembly + bearing lower 3/4 (v5)")

    # 3. Bearing upper 1/4 + 5 linear_chassis blocks (merged, flat on Z=0 for printing)
    chassis_block = build_chassis_block()
    chassis_positions = [(20.0, 20.0), (20.0, 10.0), (20.0, 30.0), (10.0, 20.0), (30.0, 20.0)]
    bearing_upper_and_chassis_asm = translate_xy(translate_z(build_bearing_upper(2.5), 17.5), 20.0, 20.0)
    for cx, cy in chassis_positions:
        bearing_upper_and_chassis_asm += translate_xy(translate_z(chassis_block, 20.0), cx, cy)

    write_stl(
        "test_bearing_top_and_chassis.stl",
        translate_z(bearing_upper_and_chassis_asm, -17.5),
        "Bearing upper 1/4 + 5 linear chassis (flat on Z=0)",
    )

    # 4. Gears & shafts
    small_gear = build_deep_gear_with_square_hole()
    large_gear = translate_z(build_large_cogwheel_diagonal(), 2.90)
    write_stl("test_small_gear.stl", translate_z(small_gear, -2.90), "Small cogwheel (flat on Z=0)")
    write_stl("test_large_gear.stl", build_large_cogwheel_diagonal(), "Large cogwheel 1:2 (flat on Z=0)")
    write_stl("test_shaft_len1.stl", build_square_shaft_horizontal(10.0, 2.0), "Shaft len 1 (10mm, for large gear)")
    write_stl("test_shaft_len2.stl", build_square_shaft_horizontal(20.0, 2.0), "Shaft len 2 (20mm, for small gear + bearing)")

    # 5. Full assembled preview -> test.stl
    small_asm = translate_xy(small_gear, 20.0, 20.0)
    large_asm = translate_xy(rotate_z(large_gear, math.pi / 16.0), 10.0, 30.0)
    s_small = translate_xy(build_square_shaft_vertical(20.0, 2.0), 20.0, 20.0)
    s_large = translate_xy(build_square_shaft_vertical(10.0, 2.0), 10.0, 30.0)

    assembled = (
        bottom_assembly
        + top_assembly
        + bearing_upper_and_chassis_asm
        + small_asm
        + large_asm
        + s_small
        + s_large
    )
    write_stl("test.stl", assembled, "Full assembled preview (v5: bearing + chassis + gears)")
