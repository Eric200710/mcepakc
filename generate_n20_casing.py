import math
from generate_encased_cogwheel import add_box, add_quad, compute_normal, write_stl


def build_n20_cradle_1x2x4() -> list:
    """
    1 x 2 x 4 cm (20 x 40 x 10 mm) N20 motor cradle/casing:
    - Outer dimensions: X in [-10, 10] (20mm), Y in [0, 40] (40mm), Z in [0, 10] (10mm)
    - Centered N20 motor cavity: X in [-6.2, 6.2] (12.4mm), Y in [3.0, 35.0] (32mm), Z in [1.0, 10.0] (open top for drop-in)
    - Front wall (Y = 0..3.0) with centered shaft exit slot (X in [-1.8, 1.8], Z in [3.2, 10.0])
    - Rear wall (Y = 35.0..40.0) with wire exit slot (X in [-3.0, 3.0], Z in [3.0, 10.0])
    """
    tris = []
    # Bottom floor (Z = 0..1.0)
    add_box(tris, -10.0, 0.0, 0.0, 10.0, 40.0, 1.0)
    # Left & right side walls (Z = 1.0..10.0)
    add_box(tris, -10.0, 0.0, 1.0, -6.2, 40.0, 10.0)
    add_box(tris,   6.2, 0.0, 1.0, 10.0, 40.0, 10.0)
    # Front wall (Y = 0..3.0) with shaft slot
    add_box(tris, -6.2, 0.0, 1.0, -1.8, 3.0, 10.0)
    add_box(tris,  1.8, 0.0, 1.0,  6.2, 3.0, 10.0)
    add_box(tris, -1.8, 0.0, 1.0,  1.8, 3.0,  3.2)
    # Rear wall (Y = 35.0..40.0) with wire slot
    add_box(tris, -6.2, 35.0, 1.0, -3.0, 40.0, 10.0)
    add_box(tris,  3.0, 35.0, 1.0,  6.2, 40.0, 10.0)
    add_box(tris, -3.0, 35.0, 1.0,  3.0, 40.0,  3.0)
    return tris


def build_n20_d_to_square_coupler() -> list:
    """
    Coupler (OD = 6.0 mm, L = 10.0 mm, Z = 0..10):
    - Bottom half (Z = 0..5.0): D-cut hole (r = 1.65 mm, flat at x = +1.10 mm) for 3mm N20 D-shaft
    - Top half (Z = 5.0..10.0): 2.3 x 2.3 mm square hole for square shaft
    """
    tris = []
    r_out = 3.0
    segs = 32

    # Bottom half: D-hole
    r_d = 1.65
    x_flat = 1.10
    for i in range(segs):
        a1 = 2.0 * math.pi * i / segs
        a2 = 2.0 * math.pi * (i + 1) / segs
        ox1, oy1 = r_out * math.cos(a1), r_out * math.sin(a1)
        ox2, oy2 = r_out * math.cos(a2), r_out * math.sin(a2)
        ix1, iy1 = min(r_d * math.cos(a1), x_flat), r_d * math.sin(a1)
        ix2, iy2 = min(r_d * math.cos(a2), x_flat), r_d * math.sin(a2)

        add_quad(tris, (ix1, iy1, 5.0), (ox1, oy1, 5.0), (ox2, oy2, 5.0), (ix2, iy2, 5.0))
        add_quad(tris, (ix1, iy1, 0.0), (ix2, iy2, 0.0), (ox2, oy2, 0.0), (ox1, oy1, 0.0))
        add_quad(tris, (ox1, oy1, 0.0), (ox2, oy2, 0.0), (ox2, oy2, 5.0), (ox1, oy1, 5.0))
        add_quad(tris, (ix1, iy1, 0.0), (ix1, iy1, 5.0), (ix2, iy2, 5.0), (ix2, iy2, 0.0))

    # Top half: 2.3 x 2.3 mm square hole
    half_sq = 1.15
    for i in range(segs):
        a1 = 2.0 * math.pi * i / segs
        a2 = 2.0 * math.pi * (i + 1) / segs
        ox1, oy1 = r_out * math.cos(a1), r_out * math.sin(a1)
        ox2, oy2 = r_out * math.cos(a2), r_out * math.sin(a2)
        m1 = max(abs(ox1), abs(oy1))
        m2 = max(abs(ox2), abs(oy2))
        ix1, iy1 = half_sq * ox1 / m1, half_sq * oy1 / m1
        ix2, iy2 = half_sq * ox2 / m2, half_sq * oy2 / m2

        add_quad(tris, (ix1, iy1, 10.0), (ox1, oy1, 10.0), (ox2, oy2, 10.0), (ix2, iy2, 10.0))
        add_quad(tris, (ix1, iy1, 5.0), (ix2, iy2, 5.0), (ox2, oy2, 5.0), (ox1, oy1, 5.0))
        add_quad(tris, (ox1, oy1, 5.0), (ox2, oy2, 5.0), (ox2, oy2, 10.0), (ox1, oy1, 10.0))
        add_quad(tris, (ix1, iy1, 5.0), (ix1, iy1, 10.0), (ix2, iy2, 10.0), (ix2, iy2, 5.0))

    return tris


if __name__ == "__main__":
    write_stl("n20_casing_1x2x4.stl", build_n20_cradle_1x2x4(), "N20 motor 1x2x4cm casing (20x40x10mm)")
    write_stl("n20_d_to_square_coupler.stl", build_n20_d_to_square_coupler(), "N20 3mm D-shaft to 2mm square shaft coupler")
