import math
from generate_encased_cogwheel import add_box, add_quad, write_stl


def build_conn2_plate() -> list:
    """10x10x2.5 mm solid plate (from conn2.nbt top/bottom gold_block layer)."""
    tris = []
    add_box(tris, -5.0, -5.0, 0.0, 5.0, 5.0, 2.5)
    return tris


def build_large_cogwheel_diagonal() -> list:
    """
    16-tooth involute large cogwheel (1:2 ratio with 8-tooth small cogwheel)
    sized for diagonal meshing at 10*sqrt(2) = 14.142 mm center-to-center:
    - r_pitch = 9.43 mm (so r_pitch_small(4.71) + r_pitch_large(9.43) = 14.14 mm)
    - r_outer = 10.45 mm
    - r_root  = 8.15 mm
    - thickness = 4.2 mm (flat on Z=0..4.2 mm)
    - centered 2.5 x 2.5 mm square hole (for 2.0 x 2.0 mm square shaft)
    """
    tris = []
    num_teeth = 16
    r_pitch = 9.43
    r_outer = 10.45
    r_root = 8.15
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

    z_g0, z_g1 = 0.0, 4.20
    n_pts = len(profile_2d)
    half_in = 1.25  # 2.5 x 2.5 mm square hole

    def square_hole_pt(x: float, y: float) -> tuple[float, float]:
        m = max(abs(x), abs(y))
        return (half_in, 0.0) if m == 0 else (half_in * x / m, half_in * y / m)

    for i in range(n_pts):
        x1, y1 = profile_2d[i]
        x2, y2 = profile_2d[(i + 1) % n_pts]
        hx1, hy1 = square_hole_pt(x1, y1)
        hx2, hy2 = square_hole_pt(x2, y2)

        add_quad(tris, (hx1, hy1, z_g1), (x1, y1, z_g1), (x2, y2, z_g1), (hx2, hy2, z_g1))
        add_quad(tris, (hx1, hy1, z_g0), (hx2, hy2, z_g0), (x2, y2, z_g0), (x1, y1, z_g0))
        add_quad(tris, (x1, y1, z_g0), (x2, y2, z_g0), (x2, y2, z_g1), (x1, y1, z_g1))
        add_quad(tris, (hx1, hy1, z_g0), (hx1, hy1, z_g1), (hx2, hy2, z_g1), (hx2, hy2, z_g0))

    return tris


if __name__ == "__main__":
    plate = build_conn2_plate()
    write_stl("conn2_bottom_plate.stl", plate, "conn2 bottom plate (10x10x2.5mm)")
    write_stl("conn2_top_plate.stl", plate, "conn2 top plate (10x10x2.5mm)")
    write_stl("large_cogwheel.stl", build_large_cogwheel_diagonal(), "16-tooth large cogwheel (1:2 diagonal mesh)")
