import math
from generate_conn_test import add_hollow_square_prism, build_conn_bottom, build_conn_top
from generate_encased_cogwheel import (
    add_box,
    add_quad,
    build_open_casing_half,
    compute_normal,
    flip_z,
    translate_z,
    write_stl,
)


def translate_xy(tris: list, dx: float, dy: float) -> list:
    return [
        (n, (v1[0] + dx, v1[1] + dy, v1[2]), (v2[0] + dx, v2[1] + dy, v2[2]), (v3[0] + dx, v3[1] + dy, v3[2]))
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


def build_deep_gear_with_square_hole() -> list:
    """
    8-tooth involute gear with deeper teeth to prevent slipping:
    - r_pitch = 5.00 mm (10 mm center-to-center meshing)
    - r_outer = 6.05 mm (mesh overlap = 2.10 mm)
    - r_root  = 3.75 mm (0.20 mm radial tip clearance)
    - thickness = 4.2 mm (Z = 2.9..7.1 mm)
    - centered 2.3 x 2.3 mm square hole (for 2.0 x 2.0 mm square shaft, 0.15 mm SLA clearance)
    """
    tris = []
    num_teeth = 8
    r_pitch = 5.00
    r_outer = 6.05
    r_root = 3.75
    pressure_angle = math.radians(20.0)
    r_base = r_pitch * math.cos(pressure_angle)
    inv_pitch = math.tan(pressure_angle) - pressure_angle
    half_tooth_pitch_angle = (math.pi / (2.0 * num_teeth)) * 0.90

    steps = 6
    profile_2d = []
    for k in range(num_teeth):
        center_angle = 2.0 * math.pi * k / num_teeth
        a_root_start = center_angle - math.pi / num_teeth
        profile_2d.append((r_root * math.cos(a_root_start), r_root * math.sin(a_root_start)))

        for i in range(steps + 1):
            r = r_root + (r_outer - r_root) * (i / steps)
            if r <= r_base:
                ang = center_angle - half_tooth_pitch_angle - inv_pitch
            else:
                alpha = math.acos(r_base / r)
                inv_a = math.tan(alpha) - alpha
                ang = center_angle - half_tooth_pitch_angle - inv_pitch + inv_a
            profile_2d.append((r * math.cos(ang), r * math.sin(ang)))

        for i in range(steps, -1, -1):
            r = r_root + (r_outer - r_root) * (i / steps)
            if r <= r_base:
                ang = center_angle + half_tooth_pitch_angle + inv_pitch
            else:
                alpha = math.acos(r_base / r)
                inv_a = math.tan(alpha) - alpha
                ang = center_angle + half_tooth_pitch_angle + inv_pitch - inv_a
            profile_2d.append((r * math.cos(ang), r * math.sin(ang)))

    z_g0, z_g1 = 2.90, 7.10
    n_pts = len(profile_2d)

    # Outer gear rim + inner square hole (2.5 x 2.5 mm -> half_in = 1.25 mm, 0.25 mm/side for FDM PLA + paint)
    half_in = 1.25

    def square_hole_pt(x: float, y: float) -> tuple[float, float]:
        m = max(abs(x), abs(y))
        if m == 0:
            return (half_in, 0.0)
        return (half_in * x / m, half_in * y / m)

    for i in range(n_pts):
        x1, y1 = profile_2d[i]
        x2, y2 = profile_2d[(i + 1) % n_pts]
        hx1, hy1 = square_hole_pt(x1, y1)
        hx2, hy2 = square_hole_pt(x2, y2)

        # Top & bottom annular faces between square hole and gear profile
        add_quad(tris, (hx1, hy1, z_g1), (x1, y1, z_g1), (x2, y2, z_g1), (hx2, hy2, z_g1))
        add_quad(tris, (hx1, hy1, z_g0), (hx2, hy2, z_g0), (x2, y2, z_g0), (x1, y1, z_g0))
        # Outer tooth wall
        add_quad(tris, (x1, y1, z_g0), (x2, y2, z_g0), (x2, y2, z_g1), (x1, y1, z_g1))
        # Inner square hole wall
        add_quad(tris, (hx1, hy1, z_g0), (hx1, hy1, z_g1), (hx2, hy2, z_g1), (hx2, hy2, z_g0))

    return tris


def build_square_shaft_horizontal(length: float = 10.0, width: float = 2.0) -> list:
    """Square shaft lying flat on Z=0 along X axis (2.0 x 2.0 x 10.0 mm)."""
    tris = []
    hw = width * 0.5
    add_box(tris, 0.0, -hw, 0.0, length, hw, width)
    return tris


def build_square_shaft_vertical(length: float = 10.0, width: float = 2.0) -> list:
    """Square shaft standing vertically along Z (for assembled preview)."""
    tris = []
    hw = width * 0.5
    add_box(tris, -hw, -hw, 0.0, hw, hw, length)
    return tris


if __name__ == "__main__":
    plate = build_open_casing_half()
    conn_bot = build_conn_bottom()
    conn_top = build_conn_top()

    # 1. Bottom assembly (flat on Z=0)
    bottom_assembly = (
        translate_xy(plate, 0.0, 0.0)
        + translate_xy(plate, 10.0, 0.0)
        + translate_xy(conn_bot, 10.0, 10.0)
    )
    write_stl("test_bottom_assembly.stl", bottom_assembly, "Bottom assembly: 2 casing plates + connector socket")

    # 2. Top assembly (flipped upside-down into assembled orientation as requested)
    top_assembly = (
        translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 0.0, 0.0)
        + translate_xy(translate_z(flip_z(plate, 2.5), 7.5), 10.0, 0.0)
        + translate_xy(translate_z(flip_z(conn_top, 2.0), 8.0), 10.0, 10.0)
    )
    write_stl("test_top_assembly.stl", top_assembly, "Top assembly (flipped to assembled orientation)")

    # 3. Separated gears (flat on Z=0 for printing: translate Z by -2.90)
    gear1_vert = translate_xy(build_deep_gear_with_square_hole(), 0.0, 0.0)
    gear2_vert = translate_xy(rotate_z(build_deep_gear_with_square_hole(), math.pi / 8.0), 10.0, 0.0)
    write_stl("test_gear_1.stl", translate_z(gear1_vert, -2.90), "Deep-tooth gear 1 with 2.3mm square hole (Z=0)")
    write_stl("test_gear_2.stl", translate_z(gear2_vert, -2.90), "Deep-tooth gear 2 with 2.3mm square hole (Z=0)")

    # 4. Separated square shaft lying flat horizontally on Z=0
    shaft_horiz = build_square_shaft_horizontal(length=10.0, width=2.0)
    write_stl("test_shaft.stl", shaft_horiz, "Square shaft 2.0x2.0x10.0mm lying flat on Z=0")

    # 5. Full assembled preview -> test.stl
    shaft1_v = translate_xy(build_square_shaft_vertical(10.0, 2.0), 0.0, 0.0)
    shaft2_v = translate_xy(build_square_shaft_vertical(10.0, 2.0), 10.0, 0.0)
    assembled = bottom_assembly + top_assembly + gear1_vert + gear2_vert + shaft1_v + shaft2_v
    write_stl("test.stl", assembled, "Full assembled preview (deep-tooth gears + square shafts + casings)")
