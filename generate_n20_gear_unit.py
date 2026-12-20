import math
from generate_encased_cogwheel import add_quad, write_stl
from generate_n20_casing import build_n20_cradle_1x2x4


def build_n20_d_hole_gear_10t() -> list:
    """
    10-tooth involute gear (r_pitch=6.18mm, r_outer=7.23mm, r_root=4.93mm, thick=4.20mm)
    with a centered 3mm D-cut hole (r=1.65mm, flat at x=+1.10mm).
    Sized for center distance sqrt(0.5^2 + 1^2)*10 = 11.18mm to mesh with an 8-tooth small cogwheel (r_pitch=5.00mm).
    """
    tris = []
    num_teeth = 10
    r_pitch = 6.18
    r_outer = 7.23
    r_root = 4.93
    pa = math.radians(20.0)
    r_base = r_pitch * math.cos(pa)
    inv_pitch = math.tan(pa) - pa
    half_tooth = (math.pi / (2.0 * num_teeth)) * 0.90

    steps = 6
    profile = []
    for k in range(num_teeth):
        ca = 2.0 * math.pi * k / num_teeth
        a_root = ca - math.pi / num_teeth
        profile.append((r_root * math.cos(a_root), r_root * math.sin(a_root)))
        for i in range(steps + 1):
            r = r_root + (r_outer - r_root) * (i / steps)
            if r <= r_base:
                ang = ca - half_tooth - inv_pitch
            else:
                alpha = math.acos(r_base / r)
                ang = ca - half_tooth - inv_pitch + (math.tan(alpha) - alpha)
            profile.append((r * math.cos(ang), r * math.sin(ang)))
        for i in range(steps, -1, -1):
            r = r_root + (r_outer - r_root) * (i / steps)
            if r <= r_base:
                ang = ca + half_tooth + inv_pitch
            else:
                alpha = math.acos(r_base / r)
                ang = ca + half_tooth + inv_pitch - (math.tan(alpha) - alpha)
            profile.append((r * math.cos(ang), r * math.sin(ang)))

    r_d = 1.65
    x_flat = 1.10
    z0, z1 = 0.0, 4.20
    n = len(profile)

    for i in range(n):
        x1, y1 = profile[i]
        x2, y2 = profile[(i + 1) % n]
        a1 = math.atan2(y1, x1)
        a2 = math.atan2(y2, x2)
        ix1, iy1 = min(r_d * math.cos(a1), x_flat), r_d * math.sin(a1)
        ix2, iy2 = min(r_d * math.cos(a2), x_flat), r_d * math.sin(a2)

        add_quad(tris, (ix1, iy1, z1), (x1, y1, z1), (x2, y2, z1), (ix2, iy2, z1))
        add_quad(tris, (ix1, iy1, z0), (ix2, iy2, z0), (x2, y2, z0), (x1, y1, z0))
        add_quad(tris, (x1, y1, z0), (x2, y2, z0), (x2, y2, z1), (x1, y1, z1))
        add_quad(tris, (ix1, iy1, z0), (ix1, iy1, z1), (ix2, iy2, z1), (ix2, iy2, z0))

    return tris


if __name__ == "__main__":
    gear = build_n20_d_hole_gear_10t()
    write_stl("n20_motor_gear_10t.stl", gear, "N20 D-shaft 10-tooth meshing gear (11.18mm center dist)")

    # Assembled preview: 1x2x4 casing + gear mounted in front at Y=-6.0, Z=5.0
    casing = build_n20_cradle_1x2x4()
    gear_front = [
        (n, (v1[0], v1[2] - 6.0, v1[1] + 5.0), (v2[0], v2[2] - 6.0, v2[1] + 5.0), (v3[0], v3[2] - 6.0, v3[1] + 5.0))
        for n, v1, v2, v3 in gear
    ]
    write_stl("n20_1x2x4_with_gear_preview.stl", casing + gear_front, "N20 1x2x4cm casing + 10T D-shaft gear preview")
