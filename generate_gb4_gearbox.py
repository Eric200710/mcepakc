import math
from generate_conn_test import add_hollow_square_prism
from generate_encased_cogwheel import add_quad, write_stl


def build_gb4_frame() -> list:
    """
    2.2 mm tall (> 2 mm) square frame with 0.9 mm (< 2 mm) wall thickness:
    Outer 10.0 x 10.0 x 2.2 mm, inner 8.2 x 8.2 mm cutout. Print 2x.
    """
    tris = []
    add_hollow_square_prism(tris, 5.0, 4.1, 0.0, 2.2)
    return tris


def build_gb4_trapezoid_side() -> list:
    """
    Trapezoidal side panel with centered circular shaft hole (r=1.65mm), printed flat on Z=0:
    - Outer face (Z=0.0): 10.0 mm wide (X in [-5.0, 5.0]) x 5.6 mm tall (Y in [-2.8, 2.8])
    - Inner face (Z=0.9):  8.2 mm wide (X in [-4.1, 4.1]) x 5.6 mm tall (Y in [-2.8, 2.8])
    - 45-degree chamfered vertical edges (X = +-5.0 at Z=0 -> +-4.1 at Z=0.9)
    """
    tris = []
    r_hole = 1.65
    segs = 64
    z0, z1 = 0.0, 0.9

    def rect_pt(theta: float, half_x: float, half_y: float) -> tuple[float, float]:
        c, s = math.cos(theta), math.sin(theta)
        tx = half_x / abs(c) if abs(c) > 1e-6 else 1e9
        ty = half_y / abs(s) if abs(s) > 1e-6 else 1e9
        t = min(tx, ty)
        return (c * t, s * t)

    # Sample angles uniformly, plus exact corner angles of outer & inner rectangles
    angles = sorted(
        list(
            {2.0 * math.pi * i / segs for i in range(segs)}
            | {
                math.atan2(2.8, 5.0),
                math.pi - math.atan2(2.8, 5.0),
                -math.atan2(2.8, 5.0),
                -math.pi + math.atan2(2.8, 5.0),
                math.atan2(2.8, 4.1),
                math.pi - math.atan2(2.8, 4.1),
                -math.atan2(2.8, 4.1),
                -math.pi + math.atan2(2.8, 4.1),
            }
        )
    )

    n = len(angles)
    for i in range(n):
        a1 = angles[i]
        a2 = angles[(i + 1) % n]

        ox1, oy1 = rect_pt(a1, 5.0, 2.8)
        ox2, oy2 = rect_pt(a2, 5.0, 2.8)

        bx1, by1 = rect_pt(a1, 4.1, 2.8)
        bx2, by2 = rect_pt(a2, 4.1, 2.8)

        ix1, iy1 = r_hole * math.cos(a1), r_hole * math.sin(a1)
        ix2, iy2 = r_hole * math.cos(a2), r_hole * math.sin(a2)

        # Top face (Z = z1, inner 8.2 x 5.6 mm)
        add_quad(tris, (ix1, iy1, z1), (bx1, by1, z1), (bx2, by2, z1), (ix2, iy2, z1))
        # Bottom face (Z = z0, outer 10.0 x 5.6 mm)
        add_quad(tris, (ix1, iy1, z0), (ix2, iy2, z0), (ox2, oy2, z0), (ox1, oy1, z0))
        # Outer / chamfered side wall (Z = z0..z1)
        add_quad(tris, (ox1, oy1, z0), (ox2, oy2, z0), (bx2, by2, z1), (bx1, by1, z1))
        # Inner circular hole wall (Z = z0..z1)
        add_quad(tris, (ix1, iy1, z0), (ix1, iy1, z1), (ix2, iy2, z1), (ix2, iy2, z0))

    return tris


if __name__ == "__main__":
    write_stl("gearbox_gb4_frame.stl", build_gb4_frame(), "GB4 2.2mm tall square frame, 0.9mm wall (print 2x)")
    write_stl("gearbox_gb4_trapezoid_side.stl", build_gb4_trapezoid_side(), "GB4 trapezoid side panel 5.6mm tall, 0.9mm thick (print 4x)")
