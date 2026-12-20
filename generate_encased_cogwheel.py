import math
import struct


def compute_normal(v1, v2, v3) -> tuple[float, float, float]:
    ux, uy, uz = v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2]
    vx, vy, vz = v3[0] - v1[0], v3[1] - v1[1], v3[2] - v1[2]
    nx = uy * vz - uz * vy
    ny = uz * vx - ux * vz
    nz = ux * vy - uy * vx
    length = math.sqrt(nx * nx + ny * ny + nz * nz)
    if length == 0:
        return (0.0, 0.0, 0.0)
    return (nx / length, ny / length, nz / length)


def write_stl(path: str, triangles: list, header_text: str):
    with open(path, "wb") as f:
        header = header_text.encode("ascii", errors="replace")[:80].ljust(80, b"\0")
        f.write(header)
        f.write(struct.pack("<I", len(triangles)))
        for normal, v1, v2, v3 in triangles:
            f.write(struct.pack("<3f3f3f3fH", *normal, *v1, *v2, *v3, 0))
    print(f"Wrote {len(triangles)} triangles to {path}")


def add_quad(tris: list, p0, p1, p2, p3):
    tris.append((compute_normal(p0, p1, p2), p0, p1, p2))
    tris.append((compute_normal(p0, p2, p3), p0, p2, p3))


def add_box(tris: list, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float):
    """Add an axis-aligned watertight box."""
    add_quad(tris, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))  # +Z
    add_quad(tris, (x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))  # -Z
    add_quad(tris, (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1))  # +X
    add_quad(tris, (x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1))  # -X
    add_quad(tris, (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1))  # +Y
    add_quad(tris, (x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1))  # -Y


def add_extruded_ring_square(tris: list, half_w: float, r_in: float, z0: float, z1: float, segs: int = 48):
    """Watertight square plate [-half_w, half_w]^2 with a centered circular hole of radius r_in."""
    def square_pt(theta: float) -> tuple[float, float]:
        c, s = math.cos(theta), math.sin(theta)
        m = max(abs(c), abs(s))
        return (half_w * c / m, half_w * s / m)

    angles = sorted(
        list({2.0 * math.pi * i / segs for i in range(segs)} | {math.pi * (0.25 + 0.5 * k) for k in range(4)})
    )
    n = len(angles)
    for i in range(n):
        a1 = angles[i]
        a2 = angles[(i + 1) % n]
        ox1, oy1 = square_pt(a1)
        ox2, oy2 = square_pt(a2)
        ix1, iy1 = r_in * math.cos(a1), r_in * math.sin(a1)
        ix2, iy2 = r_in * math.cos(a2), r_in * math.sin(a2)

        add_quad(tris, (ix1, iy1, z1), (ox1, oy1, z1), (ox2, oy2, z1), (ix2, iy2, z1))
        add_quad(tris, (ix1, iy1, z0), (ix2, iy2, z0), (ox2, oy2, z0), (ox1, oy1, z0))
        add_quad(tris, (ox1, oy1, z0), (ox2, oy2, z0), (ox2, oy2, z1), (ox1, oy1, z1))
        add_quad(tris, (ix1, iy1, z0), (ix1, iy1, z1), (ix2, iy2, z1), (ix2, iy2, z0))


def build_open_casing_half() -> list:
    """
    Half of the 10x10x10 mm casing without corner pillars (Z=0..2.5 mm), ready to print flat on Z=0:
    - Base plate: 10x10 mm, Z=0..2.5 mm, with central shaft hole (r=1.65 mm).
    """
    tris = []
    half_w = 5.0
    r_shaft_hole = 1.65
    z_plate = 2.50

    # Base plate with shaft hole (no corner pillars)
    add_extruded_ring_square(tris, half_w, r_shaft_hole, 0.0, z_plate)
    return tris


def build_diamond_block_connector() -> list:
    """
    10x10x10 mm diamond block (at MC pos (1,0,3)) with a C-shaped bracket on the -Y side
    that connects and spaces the bottom casing (Z=0..2.5) and top casing (Z=7.5..10)
    of the adjacent encased cogwheel at (1,0,2), replacing the 4 corner pillars.
    Includes 0.15 mm SLA clearance in the Z slots.
    """
    tris = []
    # Main 10x10x10 mm diamond block body: X in [-5, 5], Y in [0, 10], Z in [0, 10]
    add_box(tris, -5.0, 0.0, 0.0, 5.0, 10.0, 10.0)
    # Middle spacer tongue protruding 1.5 mm toward -Y (Y in [-1.5, 0], Z in [2.65, 7.35])
    # Leaves Z=0..2.65 and Z=7.35..10.0 open for the bottom and top casing plates (0.15 mm clearance)
    add_box(tris, -4.0, -1.5, 2.65, 4.0, 0.0, 7.35)
    return tris


def build_meshing_gear_and_shaft() -> list:
    """
    8-tooth involute gear with pitch radius = 5.0 mm (10 mm center-to-center meshing),
    r_outer = 5.65 mm (clears 5.87 mm corner pillars & meshes with adjacent gear),
    r_root = 4.15 mm (0.20 mm tip clearance when meshing),
    thickness = 4.2 mm (Z = 2.9..7.1 mm, 0.4 mm axial clearance per side),
    shaft = r=1.45 mm, Z = 0..10 mm.
    """
    tris = []
    num_teeth = 8
    r_pitch = 5.00
    r_outer = 5.65
    r_root = 4.15
    pressure_angle = math.radians(20.0)
    r_base = r_pitch * math.cos(pressure_angle)
    inv_pitch = math.tan(pressure_angle) - pressure_angle
    half_tooth_pitch_angle = (math.pi / (2.0 * num_teeth)) * 0.92

    steps = 5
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
    top_c = (0.0, 0.0, z_g1)
    bot_c = (0.0, 0.0, z_g0)
    for i in range(n_pts):
        x1, y1 = profile_2d[i]
        x2, y2 = profile_2d[(i + 1) % n_pts]
        t1, t2 = (x1, y1, z_g1), (x2, y2, z_g1)
        b1, b2 = (x1, y1, z_g0), (x2, y2, z_g0)
        tris.append((compute_normal(top_c, t1, t2), top_c, t1, t2))
        tris.append((compute_normal(bot_c, b2, b1), bot_c, b2, b1))
        add_quad(tris, b1, b2, t2, t1)

    # Central shaft (Z = 0 to 10 mm, r = 1.45 mm)
    r_shaft = 1.45
    shaft_segs = 24
    s_top_c = (0.0, 0.0, 10.0)
    s_bot_c = (0.0, 0.0, 0.0)
    for i in range(shaft_segs):
        a1 = 2.0 * math.pi * i / shaft_segs
        a2 = 2.0 * math.pi * (i + 1) / shaft_segs
        x1, y1 = r_shaft * math.cos(a1), r_shaft * math.sin(a1)
        x2, y2 = r_shaft * math.cos(a2), r_shaft * math.sin(a2)
        t1, t2 = (x1, y1, 10.0), (x2, y2, 10.0)
        b1, b2 = (x1, y1, 0.0), (x2, y2, 0.0)
        tris.append((compute_normal(s_top_c, t1, t2), s_top_c, t1, t2))
        tris.append((compute_normal(s_bot_c, b2, b1), s_bot_c, b2, b1))
        add_quad(tris, b1, b2, t2, t1)

    return tris


def translate_z(tris: list, dz: float) -> list:
    return [(n, (v1[0], v1[1], v1[2] + dz), (v2[0], v2[1], v2[2] + dz), (v3[0], v3[1], v3[2] + dz)) for n, v1, v2, v3 in tris]


def flip_z(tris: list, z_max: float) -> list:
    out = []
    for n, v1, v2, v3 in tris:
        p1 = (v1[0], v1[1], z_max - v1[2])
        p2 = (v2[0], v2[1], z_max - v2[2])
        p3 = (v3[0], v3[1], z_max - v3[2])
        out.append((compute_normal(p1, p3, p2), p1, p3, p2))
    return out


if __name__ == "__main__":
    bottom_tris = build_open_casing_half()
    top_tris = build_open_casing_half()
    gear_tris = build_meshing_gear_and_shaft()
    diamond_tris = build_diamond_block_connector()

    write_stl("encased_cogwheel_bottom_casing.stl", bottom_tris, "Encased cogwheel bottom plate (10x10x2.5mm, no pillars)")
    write_stl("encased_cogwheel_top_casing.stl", top_tris, "Encased cogwheel top plate (10x10x2.5mm, no pillars)")
    write_stl("encased_cogwheel_gear.stl", gear_tris, "Meshing cogwheel gear + shaft (pitch=10mm)")
    write_stl("diamond_block_connector.stl", diamond_tris, "Diamond block connector (10x10x10mm + spacer)")

    assembled_tris = bottom_tris + translate_z(flip_z(top_tris, 2.5), 7.5) + gear_tris
    write_stl("encased_cogwheel_assembled.stl", assembled_tris, "Encased cogwheel assembled (no pillars)")
