from generate_encased_cogwheel import add_box, add_quad, compute_normal, flip_z, translate_z, write_stl


def add_hollow_square_prism(tris: list, half_out: float, half_in: float, z0: float, z1: float):
    """Watertight hollow square prism from z0 to z1."""
    # Top & bottom annular faces (4 quads each)
    # +Y strip
    add_quad(tris, (-half_out, half_in, z1), (half_out, half_in, z1), (half_out, half_out, z1), (-half_out, half_out, z1))
    add_quad(tris, (-half_out, half_out, z0), (half_out, half_out, z0), (half_out, half_in, z0), (-half_out, half_in, z0))
    # -Y strip
    add_quad(tris, (-half_out, -half_out, z1), (half_out, -half_out, z1), (half_out, -half_in, z1), (-half_out, -half_in, z1))
    add_quad(tris, (-half_out, -half_in, z0), (half_out, -half_in, z0), (half_out, -half_out, z0), (-half_out, -half_out, z0))
    # +X strip
    add_quad(tris, (half_in, -half_in, z1), (half_out, -half_in, z1), (half_out, half_in, z1), (half_in, half_in, z1))
    add_quad(tris, (half_in, half_in, z0), (half_out, half_in, z0), (half_out, -half_in, z0), (half_in, -half_in, z0))
    # -X strip
    add_quad(tris, (-half_out, -half_in, z1), (-half_in, -half_in, z1), (-half_in, half_in, z1), (-half_out, half_in, z1))
    add_quad(tris, (-half_out, half_in, z0), (-half_in, half_in, z0), (-half_in, -half_in, z0), (-half_out, -half_in, z0))

    # Outer walls
    add_quad(tris, (half_out, -half_out, z0), (half_out, half_out, z0), (half_out, half_out, z1), (half_out, -half_out, z1))
    add_quad(tris, (-half_out, half_out, z0), (-half_out, -half_out, z0), (-half_out, -half_out, z1), (-half_out, half_out, z1))
    add_quad(tris, (-half_out, half_out, z0), (half_out, half_out, z0), (half_out, half_out, z1), (-half_out, half_out, z1))
    add_quad(tris, (half_out, -half_out, z0), (-half_out, -half_out, z0), (-half_out, -half_out, z1), (half_out, -half_out, z1))

    # Inner walls (normals pointing inward toward center)
    add_quad(tris, (half_in, half_in, z0), (half_in, -half_in, z0), (half_in, -half_in, z1), (half_in, half_in, z1))
    add_quad(tris, (-half_in, -half_in, z0), (-half_in, half_in, z0), (-half_in, half_in, z1), (-half_in, -half_in, z1))
    add_quad(tris, (half_in, half_in, z0), (-half_in, half_in, z0), (-half_in, half_in, z1), (half_in, half_in, z1))
    add_quad(tris, (-half_in, -half_in, z0), (half_in, -half_in, z0), (half_in, -half_in, z1), (-half_in, -half_in, z1))


def build_conn_bottom() -> list:
    """10x10x2mm base + 7x7mm hollow sleeve (Z=2..8mm) with 3.4x3.4mm square socket."""
    tris = []
    add_box(tris, -5.0, -5.0, 0.0, 5.0, 5.0, 2.0)
    add_hollow_square_prism(tris, 3.5, 1.7, 2.0, 8.0)
    return tris


def build_conn_top() -> list:
    """10x10x2mm top plate + 3.1x3.1mm center pin (Z=2..7.8mm) for 0.15mm SLA clearance."""
    tris = []
    add_box(tris, -5.0, -5.0, 0.0, 5.0, 5.0, 2.0)
    add_box(tris, -1.55, -1.55, 2.0, 1.55, 1.55, 7.8)
    return tris


if __name__ == "__main__":
    bot = build_conn_bottom()
    top = build_conn_top()

    write_stl("conn_test_bottom.stl", bot, "1cm3 connector bottom socket (10x10x8mm, SLA)")
    write_stl("conn_test_top.stl", top, "1cm3 connector top pin (10x10x7.8mm, SLA)")

    assembled = bot + translate_z(flip_z(top, 2.0), 8.0)
    write_stl("conn_test_assembled.stl", assembled, "1cm3 connector assembled (10x10x10mm)")
