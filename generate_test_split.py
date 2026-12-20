import math
from generate_conn_test import build_conn_bottom, build_conn_top
from generate_encased_cogwheel import (
    build_meshing_gear_and_shaft,
    build_open_casing_half,
    compute_normal,
    flip_z,
    translate_z,
    write_stl,
)


def translate_xy(tris: list, dx: float, dy: float) -> list:
    return [
        (
            n,
            (v1[0] + dx, v1[1] + dy, v1[2]),
            (v2[0] + dx, v2[1] + dy, v2[2]),
            (v3[0] + dx, v3[1] + dy, v3[2]),
        )
        for n, v1, v2, v3 in tris
    ]


def rotate_z(tris: list, angle_rad: float) -> list:
    c, s = math.cos(angle_rad), math.sin(angle_rad)

    def rot(p):
        return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])

    out = []
    for _, v1, v2, v3 in tris:
        p1, p2, p3 = rot(v1), rot(v2), rot(v3)
        out.append((compute_normal(p1, p2, p3), p1, p2, p3))
    return out


if __name__ == "__main__":
    # Positions in STL (1 block = 10 mm, centered at block center):
    # - Cogwheel 1: MC (0, 0, 2) -> XY = (0, 0)
    # - Cogwheel 2: MC (1, 0, 2) -> XY = (10, 0)
    # - Diamond connector: MC (1, 0, 3) -> XY = (10, 10)
    plate = build_open_casing_half()
    conn_bot = build_conn_bottom()
    conn_top = build_conn_top()

    # 1. Bottom assembly (all sitting flat on Z=0)
    bottom_assembly = (
        translate_xy(plate, 0.0, 0.0)
        + translate_xy(plate, 10.0, 0.0)
        + translate_xy(conn_bot, 10.0, 10.0)
    )
    write_stl("test_bottom_assembly.stl", bottom_assembly, "Bottom assembly: 2 casing plates + connector socket")

    # 2. Top assembly:
    # In assembled coordinates:
    # - Top casing plates are at Z=7.5..10.0 (flipped from Z=0..2.5)
    # - Top connector is at Z=2.2..10.0 (flipped from Z=0..7.8)
    # For printing flat on Z=0, we keep them in their natural upside-down orientation (top face at Z=0)!
    top_assembly = (
        translate_xy(plate, 0.0, 0.0)
        + translate_xy(plate, 10.0, 0.0)
        + translate_xy(conn_top, 10.0, 10.0)
    )
    write_stl("test_top_assembly.stl", top_assembly, "Top assembly (upside-down for Z=0 printing)")

    # 3. Two meshing cogwheels (gear 2 rotated by pi/8 = 22.5 deg to mesh with gear 1)
    gear1 = translate_xy(build_meshing_gear_and_shaft(), 0.0, 0.0)
    gear2 = translate_xy(rotate_z(build_meshing_gear_and_shaft(), math.pi / 8.0), 10.0, 0.0)
    write_stl("test_gear_1.stl", gear1, "Cogwheel 1 at (0,0,2)")
    write_stl("test_gear_2.stl", gear2, "Cogwheel 2 at (1,0,2), rotated 22.5 deg to mesh")

    # 4. Assembled preview (bottom at Z=0, gears at Z=0..10, top flipped to Z=7.5..10 / 2.2..10)
    top_in_place = (
        translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 0.0, 0.0)
        + translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 10.0, 0.0)
        + translate_xy(translate_z(flip_z(conn_top, 2.0), 8.0), 10.0, 10.0)
    )
    assembled = bottom_assembly + gear1 + gear2 + top_in_place
    write_stl("test_assembled_preview.stl", assembled, "Full assembled preview (2 gears + casings + connector)")
