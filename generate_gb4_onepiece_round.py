import math
from generate_encased_cogwheel import add_box, add_quad, compute_normal, write_stl


def transform_tris(tris: list, fn) -> list:
    out = []
    for _, v1, v2, v3 in tris:
        p1, p2, p3 = fn(v1), fn(v2), fn(v3)
        out.append((compute_normal(p1, p2, p3), p1, p2, p3))
    return out


def add_teardrop_panel(tris: list, half_w: float, r_hole: float, z0: float, z1: float, segs: int = 48):
    """
    Square plate [-half_w, half_w]^2 from z0 to z1 with a centered 45-degree teardrop hole
    pointing toward +Y (which maps to +Z when stood upright on the printer bed).
    """
    def square_pt(theta: float) -> tuple[float, float]:
        c, s = math.cos(theta), math.sin(theta)
        m = max(abs(c), abs(s))
        return (half_w * c / m, half_w * s / m)

    def teardrop_pt(theta: float) -> tuple[float, float]:
        # Symmetric double-teardrop (top & bottom sharper tips at +- 1.75 * r_hole)
        s = math.sin(theta)
        c = math.cos(theta)
        k_tip = 1.75
        if abs(s) > math.sin(math.pi / 4.0):
            # Line from (0, +-r*k_tip) through (+-r*cos(pi/4), +-r*sin(pi/4))
            # Slope = (k_tip - 0.7071) / 0.7071
            slope = (k_tip - math.sin(math.pi / 4.0)) / math.cos(math.pi / 4.0)
            t = (r_hole * k_tip) / (slope * abs(c) + abs(s))
            return (t * c, t * s)
        return (r_hole * c, r_hole * s)

    angles = sorted(
        list(
            {2.0 * math.pi * i / segs for i in range(segs)}
            | {math.pi * (0.25 + 0.5 * k) for k in range(4)}
            | {math.pi / 2.0}
        )
    )
    n = len(angles)
    for i in range(n):
        a1 = angles[i]
        a2 = angles[(i + 1) % n]
        ox1, oy1 = square_pt(a1)
        ox2, oy2 = square_pt(a2)
        ix1, iy1 = teardrop_pt(a1)
        ix2, iy2 = teardrop_pt(a2)

        add_quad(tris, (ix1, iy1, z1), (ox1, oy1, z1), (ox2, oy2, z1), (ix2, iy2, z1))
        add_quad(tris, (ix1, iy1, z0), (ix2, iy2, z0), (ox2, oy2, z0), (ox1, oy1, z0))
        add_quad(tris, (ox1, oy1, z0), (ox2, oy2, z0), (ox2, oy2, z1), (ox1, oy1, z1))
        add_quad(tris, (ix1, iy1, z0), (ix1, iy1, z1), (ix2, iy2, z1), (ix2, iy2, z0))


def build_gb4_onepiece_teardrop() -> list:
    """
    10 x 10 x 8 mm open-top/open-bottom one-piece gearbox casing with 0.9 mm walls
    and 4 centered double-teardrop shaft holes (r = 0.75 mm).
    """
    tris = []
    w = 0.9
    # 4 corner pillars (0.9 x 0.9 x 8 mm, Z = 0..8)
    add_box(tris, 0.0, 0.0, 0.0, w, w, 8.0)
    add_box(tris, 10.0 - w, 0.0, 0.0, 10.0, w, 8.0)
    add_box(tris, 0.0, 10.0 - w, 0.0, w, 10.0, 8.0)
    add_box(tris, 10.0 - w, 10.0 - w, 0.0, 10.0, 10.0, 8.0)

    # Base 8.2 x 8 x 0.9 mm panel with centered r = 0.75 mm double-teardrop hole
    panel = []
    add_teardrop_panel(panel, 5.0 - w, 0.75, 0.0, w, segs=48)

    # Map +Y of panel -> +Z in STL
    tris += transform_tris(panel, lambda p: (p[0] + 5.0, p[2], p[1] + 4.0))
    tris += transform_tris(panel, lambda p: (p[0] + 5.0, (10.0 - w) + p[2], p[1] + 4.0))
    tris += transform_tris(panel, lambda p: (p[2], p[0] + 5.0, p[1] + 4.0))
    tris += transform_tris(panel, lambda p: ((10.0 - w) + p[2], p[0] + 5.0, p[1] + 4.0))

    return tris


if __name__ == "__main__":
    write_stl("gearbox_gb4_onepiece.stl", build_gb4_onepiece_teardrop(), "GB4 1cm3 one-piece (1mm wall, 4 teardrop holes r=0.65mm)")
