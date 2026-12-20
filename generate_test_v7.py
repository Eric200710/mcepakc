import math
from generate_conn2_and_large_gear import build_large_cogwheel_diagonal
from generate_encased_cogwheel import add_box, build_open_casing_half, compute_normal, flip_z, translate_z, write_stl
from generate_test_v2 import build_square_shaft_horizontal, build_square_shaft_vertical, rotate_z, translate_xy


def map_z_to_y(tris: list) -> list:
    """Map local Z (0..10) to Y (0..10), keeping X centered at 0 and Z centered at 5."""
    def tf(p):
        return (p[0], p[2], 5.0 - p[1])

    out = []
    for _, v1, v2, v3 in tris:
        p1, p2, p3 = tf(v1), tf(v2), tf(v3)
        out.append((compute_normal(p1, p3, p2), p1, p3, p2))
    return out


if __name__ == "__main__":
    # MC (x, y, z) -> STL (z*10, x*10, y*10)
    # (2,0,0) diamond -> (0, 20, 0)
    # (2,0,1) gold    -> (10, 20, 0)
    # (3,0,0) oak     -> (0, 30, 0)
    # (3,0,1) oak     -> (10, 30, 0)
    # (3,1,0) diamond -> (0, 30, 10)
    # (3,1,1) gold    -> (10, 30, 10)
    # (2,0,2) large_cog (axis=x -> STL Y) -> (20, 20, 0)
    # (3,1,2) large_cog (axis=y -> STL Z) -> (20, 30, 10)

    tris = []
    # Solid structural blocks
    for sx, sy, sz in [(0, 20, 0), (10, 20, 0), (0, 30, 0), (10, 30, 0), (0, 30, 10), (10, 30, 10)]:
        add_box(tris, sx - 5.0, sy - 5.0, sz, sx + 5.0, sy + 5.0, sz + 10.0)

    plate = build_open_casing_half()
    large_gear = translate_z(build_large_cogwheel_diagonal(), 2.90)

    # (2,0,2) large_cog (axis=x -> STL Y) at (20, 20, 0)
    c_y = translate_z(translate_xy(map_z_to_y(plate), 20.0, 15.0), 0.0)
    c_y2 = translate_z(translate_xy(map_z_to_y(translate_z(flip_z(plate, 2.5), 7.5)), 20.0, 15.0), 0.0)
    g_y = translate_xy(map_z_to_y(large_gear), 20.0, 15.0)
    s_y = []
    add_box(s_y, 19.0, 15.0, 4.0, 21.0, 25.0, 6.0)
    tris += c_y + c_y2 + g_y + s_y

    # (3,1,2) large_cog (axis=y -> STL Z) at (20, 30, 10)
    c_z = translate_z(translate_xy(plate, 20.0, 30.0), 10.0)
    c_z2 = translate_z(translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 20.0, 30.0), 10.0)
    g_z = translate_z(translate_xy(rotate_z(large_gear, math.pi / 16.0), 20.0, 30.0), 10.0)
    s_z = translate_z(translate_xy(build_square_shaft_vertical(10.0, 2.0), 20.0, 30.0), 10.0)
    tris += c_z + c_z2 + g_z + s_z

    write_stl("test.stl", tris, "test.nbt 5x5x5 assembled STL")

    # Printable plate: all parts laid flat on Z=0 with spacing
    print_plate = []
    # Row 1 (Y = 0): 4 casing plates (10x10x2.5mm)
    for i in range(4):
        print_plate += translate_xy(plate, i * 13.0, 0.0)
    # Row 2 (Y = 20): 2 large cogwheels (r_outer=10.45mm, flat on Z=0)
    lg_flat = build_large_cogwheel_diagonal()
    print_plate += translate_xy(lg_flat, 6.0, 20.0)
    print_plate += translate_xy(lg_flat, 30.0, 20.0)
    # Row 3 (Y = 36): 2 square shafts (2x2x10mm, flat on Z=0)
    sh_flat = build_square_shaft_horizontal(10.0, 2.0)
    print_plate += translate_xy(sh_flat, 0.0, 36.0)
    print_plate += translate_xy(sh_flat, 14.0, 36.0)
    # Row 4 (Y = 48): 6 structural blocks (10x10x10mm)
    for i in range(6):
        bx = i * 13.0
        add_box(print_plate, bx - 5.0, 43.0, 0.0, bx + 5.0, 53.0, 10.0)

    write_stl("test_print_plate.stl", print_plate, "All printable parts laid flat on Z=0")
