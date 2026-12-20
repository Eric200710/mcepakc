import math
from generate_conn_test import add_hollow_square_prism
from generate_encased_cogwheel import add_box, add_quad, compute_normal, flip_z, translate_z, write_stl


def build_bevel_gear_z(
    num_teeth: int = 8,
    r_outer: float = 4.05,
    r_inner: float = 2.15,
    height: float = 2.00,
    hole_half: float = 1.05,
) -> list:
    """
    8-tooth 45-degree bevel gear centered at (0,0), base at Z=0, cone tapering toward +Z.
    With 0.12 mm layer height, 1.8 mm height gives 15 layers.
    """
    tris = []
    # Build 2D tooth profile at base (Z=0) and scale it down at top (Z=height)
    r_tip = r_outer
    r_root = r_outer - 1.15
    scale_top = r_inner / r_outer

    pts_per_tooth = 4
    profile = []
    for k in range(num_teeth):
        a0 = 2.0 * math.pi * k / num_teeth
        da = 2.0 * math.pi / num_teeth
        a_r1 = a0 - da * 0.32
        a_t1 = a0 - da * 0.14
        a_t2 = a0 + da * 0.14
        a_r2 = a0 + da * 0.32
        profile.append((r_root * math.cos(a_r1), r_root * math.sin(a_r1)))
        profile.append((r_tip * math.cos(a_t1), r_tip * math.sin(a_t1)))
        profile.append((r_tip * math.cos(a_t2), r_tip * math.sin(a_t2)))
        profile.append((r_root * math.cos(a_r2), r_root * math.sin(a_r2)))

    n = len(profile)

    def hole_pt(x: float, y: float) -> tuple[float, float]:
        m = max(abs(x), abs(y))
        return (hole_half, 0.0) if m == 0 else (hole_half * x / m, hole_half * y / m)

    z_vert = 0.50
    for i in range(n):
        x1, y1 = profile[i]
        x2, y2 = profile[(i + 1) % n]
        tx1, ty1 = x1 * scale_top, y1 * scale_top
        tx2, ty2 = x2 * scale_top, y2 * scale_top
        hx1, hy1 = hole_pt(x1, y1)
        hx2, hy2 = hole_pt(x2, y2)

        # Top & bottom faces
        add_quad(tris, (hx1, hy1, height), (tx1, ty1, height), (tx2, ty2, height), (hx2, hy2, height))
        add_quad(tris, (hx1, hy1, 0.0), (hx2, hy2, 0.0), (x2, y2, 0.0), (x1, y1, 0.0))
        # Vertical base wall (Z = 0 to z_vert)
        add_quad(tris, (x1, y1, 0.0), (x2, y2, 0.0), (x2, y2, z_vert), (x1, y1, z_vert))
        # Outer bevel tooth wall (Z = z_vert to height)
        add_quad(tris, (x1, y1, z_vert), (x2, y2, z_vert), (tx2, ty2, height), (tx1, ty1, height))
        # Inner square hole wall
        add_quad(tris, (hx1, hy1, 0.0), (hx1, hy1, height), (hx2, hy2, height), (hx2, hy2, 0.0))

    return tris


def build_gearbox_casing_half() -> list:
    """
    Half of 10x10x10 mm gearbox casing (Z=0..5), with 4 semicircular cutouts on the 4 sides
    at Z=5.0 (r=1.65 mm) for the 4 horizontal shafts.
    """
    tris = []
    # Bottom plate Z=0..1.2 mm
    add_box(tris, -5.0, -5.0, 0.0, 5.0, 5.0, 1.2)
    # 4 corner pillars Z=1.2..5.0 mm (leaving 3.4 mm wide side openings for shafts)
    # Corner width = 3.3 mm -> [-5.0, -1.7] and [1.7, 5.0]
    add_box(tris,  1.7,  1.7, 1.2,  5.0,  5.0, 5.0)
    add_box(tris, -5.0,  1.7, 1.2, -1.7,  5.0, 5.0)
    add_box(tris, -5.0, -5.0, 1.2, -1.7, -1.7, 5.0)
    add_box(tris,  1.7, -5.0, 1.2,  5.0, -1.7, 5.0)
    return tris


if __name__ == "__main__":
    bevel = build_bevel_gear_z()
    half_casing = build_gearbox_casing_half()

    # Matching 1.8 x 1.8 x 10.0 mm square shaft lying flat on Z=0
    # Fits 2.1 x 2.1 mm bevel gear hole (0.15 mm/side) and 3.30 mm circular panel hole (diagonal 2.55 mm)
    shaft = []
    add_box(shaft, 0.0, -0.9, 0.0, 10.0, 0.9, 1.8)

    write_stl("gearbox_1cm_bevel_gear.stl", bevel, "1cm3 bevel gear (0.12mm layer test, print 4x)")
    write_stl("gearbox_1cm_casing_half.stl", half_casing, "1cm3 gearbox casing half (print 2x)")
    write_stl("gearbox_1cm_shaft.stl", shaft, "1cm3 gearbox square shaft 1.8x1.8x10mm (print 4x)")
