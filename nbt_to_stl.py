import gzip
import math
import struct
import sys


def read_nbt(data: bytes, offset: int = 0) -> dict:
    def read_fmt(fmt: str):
        nonlocal offset
        size = struct.calcsize(fmt)
        val = struct.unpack_from(fmt, data, offset)
        offset += size
        return val[0] if len(val) == 1 else val

    def read_str() -> str:
        length = read_fmt(">H")
        nonlocal offset
        s = data[offset : offset + length].decode("utf-8", errors="replace")
        offset += length
        return s

    def read_payload(tag_type: int):
        if tag_type == 1:
            return read_fmt(">b")
        if tag_type == 2:
            return read_fmt(">h")
        if tag_type == 3:
            return read_fmt(">i")
        if tag_type == 4:
            return read_fmt(">q")
        if tag_type == 5:
            return read_fmt(">f")
        if tag_type == 6:
            return read_fmt(">d")
        if tag_type == 7:
            n = read_fmt(">i")
            return [read_fmt(">b") for _ in range(n)]
        if tag_type == 8:
            return read_str()
        if tag_type == 9:
            elem_type = read_fmt(">B")
            n = read_fmt(">i")
            return [read_payload(elem_type) for _ in range(n)]
        if tag_type == 10:
            res = {}
            while True:
                t = read_fmt(">B")
                if t == 0:
                    break
                name = read_str()
                res[name] = read_payload(t)
            return res
        if tag_type == 11:
            n = read_fmt(">i")
            return [read_fmt(">i") for _ in range(n)]
        if tag_type == 12:
            n = read_fmt(">i")
            return [read_fmt(">q") for _ in range(n)]
        raise ValueError(f"Unknown tag {tag_type}")

    root_type = read_fmt(">B")
    root_name = read_str()
    return {root_name: read_payload(root_type)}


def mc_to_stl(x: float, y: float, z: float, scale: float = 10.0) -> tuple[float, float, float]:
    """Convert Minecraft (x, y_up, z) to STL (x, z, y_up) in mm (1 block = 10mm = 1cm)."""
    return (x * scale, z * scale, y * scale)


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


# Minecraft facing -> (dx, dy, dz) in MC coordinates
MC_FACING = {
    "east": (1, 0, 0),
    "west": (-1, 0, 0),
    "up": (0, 1, 0),
    "down": (0, -1, 0),
    "south": (0, 0, 1),
    "north": (0, 0, -1),
}


def add_triangular_pyramid(triangles: list, bx: int, by: int, bz: int, facing: str, scale: float = 10.0):
    """Add a triangular pyramid (三角錐) on the facing face of a block, pointing outward."""
    dx, dy, dz = MC_FACING[facing]
    # Face center in MC coordinates
    cx, cy, cz = bx + 0.5 + 0.5 * dx, by + 0.5 + 0.5 * dy, bz + 0.5 + 0.5 * dz

    # Orthonormal basis (u, v) on the face plane in MC coordinates, such that u x v points along (dx, dy, dz) in STL
    stl_n = mc_to_stl(dx, dy, dz, 1.0)
    # Pick an arbitrary vector not parallel to stl_n
    ref = (0.0, 0.0, 1.0) if abs(stl_n[2]) < 0.9 else (1.0, 0.0, 0.0)
    # u = normalize(ref x stl_n)
    ux = ref[1] * stl_n[2] - ref[2] * stl_n[1]
    uy = ref[2] * stl_n[0] - ref[0] * stl_n[2]
    uz = ref[0] * stl_n[1] - ref[1] * stl_n[0]
    ulen = math.sqrt(ux * ux + uy * uy + uz * uz)
    u = (ux / ulen, uy / ulen, uz / ulen)
    # v = stl_n x u
    v = (
        stl_n[1] * u[2] - stl_n[2] * u[1],
        stl_n[2] * u[0] - stl_n[0] * u[2],
        stl_n[0] * u[1] - stl_n[1] * u[0],
    )

    center_stl = mc_to_stl(cx, cy, cz, scale)
    radius = 0.35 * scale
    height = 0.40 * scale

    apex = (
        center_stl[0] + stl_n[0] * height,
        center_stl[1] + stl_n[1] * height,
        center_stl[2] + stl_n[2] * height,
    )

    base_pts = []
    for i in range(3):
        angle = 2.0 * math.pi * i / 3.0
        ca, sa = math.cos(angle), math.sin(angle)
        pt = (
            center_stl[0] + radius * (ca * u[0] + sa * v[0]),
            center_stl[1] + radius * (ca * u[1] + sa * v[1]),
            center_stl[2] + radius * (ca * u[2] + sa * v[2]),
        )
        base_pts.append(pt)

    # Base triangle (facing inward toward block)
    triangles.append((compute_normal(base_pts[0], base_pts[2], base_pts[1]), base_pts[0], base_pts[2], base_pts[1]))
    # 3 side triangles (facing outward)
    for i in range(3):
        p1 = base_pts[i]
        p2 = base_pts[(i + 1) % 3]
        triangles.append((compute_normal(p1, p2, apex), p1, p2, apex))


def add_involute_gear(
    triangles: list,
    bx: int,
    by: int,
    bz: int,
    axis: str,
    scale: float = 10.0,
    num_teeth: int = 8,
    gear_thickness_ratio: float = 0.4,
    shaft_radius_ratio: float = 0.15,
):
    """Add a 3D-printable involute spur gear (pitch diameter = scale) + central shaft along `axis`."""
    # Pitch diameter = scale (10mm) so adjacent cogwheels at 10mm spacing mesh cleanly.
    m = scale / num_teeth  # module = 1.25mm for 8 teeth at 10mm pitch diameter
    r_pitch = scale * 0.5
    r_outer = r_pitch + 0.9 * m   # slight tip relief for 3D printing clearance
    r_root = r_pitch - 1.25 * m
    pressure_angle = math.radians(20.0)
    r_base = r_pitch * math.cos(pressure_angle)

    # Half tooth angular thickness at pitch circle (with slight backlash for FDM/SLA printing)
    half_tooth_pitch_angle = (math.pi / (2.0 * num_teeth)) * 0.94

    def involute_point(r: float) -> tuple[float, float]:
        if r <= r_base:
            return (r, 0.0)
        alpha = math.acos(r_base / r)
        inv_alpha = math.tan(alpha) - alpha
        return (r * math.cos(inv_alpha), r * math.sin(inv_alpha))

    # Angle of involute at pitch circle
    inv_pitch = math.tan(pressure_angle) - pressure_angle
    # Build 2D profile (x, y) in gear-local plane
    steps = 5
    profile_2d = []
    for k in range(num_teeth):
        center_angle = 2.0 * math.pi * k / num_teeth
        # Root arc start
        a_root_start = center_angle - math.pi / num_teeth
        profile_2d.append((r_root * math.cos(a_root_start), r_root * math.sin(a_root_start)))

        # Rising involute flank
        for i in range(steps + 1):
            r = r_root + (r_outer - r_root) * (i / steps)
            if r <= r_base:
                ang = center_angle - half_tooth_pitch_angle - inv_pitch
            else:
                alpha = math.acos(r_base / r)
                inv_a = math.tan(alpha) - alpha
                ang = center_angle - half_tooth_pitch_angle - inv_pitch + inv_a
            profile_2d.append((r * math.cos(ang), r * math.sin(ang)))

        # Falling involute flank
        for i in range(steps, -1, -1):
            r = r_root + (r_outer - r_root) * (i / steps)
            if r <= r_base:
                ang = center_angle + half_tooth_pitch_angle + inv_pitch
            else:
                alpha = math.acos(r_base / r)
                inv_a = math.tan(alpha) - alpha
                ang = center_angle + half_tooth_pitch_angle + inv_pitch - inv_a
            profile_2d.append((r * math.cos(ang), r * math.sin(ang)))

    # Map local (u, v, w) to STL (X, Y, Z), where w is along `axis`
    cx, cy, cz = mc_to_stl(bx + 0.5, by + 0.5, bz + 0.5, scale)

    def to_stl(u: float, v: float, w: float) -> tuple[float, float, float]:
        if axis == "y":  # MC Y -> STL Z
            return (cx + u, cy + v, cz + w)
        elif axis == "z":  # MC Z -> STL Y
            return (cx + u, cy + w, cz + v)
        else:  # MC X -> STL X
            return (cx + w, cy + u, cz + v)

    half_h = 0.5 * gear_thickness_ratio * scale
    n_pts = len(profile_2d)

    # Extrude gear body
    top_center = to_stl(0.0, 0.0, half_h)
    bot_center = to_stl(0.0, 0.0, -half_h)
    for i in range(n_pts):
        x1, y1 = profile_2d[i]
        x2, y2 = profile_2d[(i + 1) % n_pts]
        t1, t2 = to_stl(x1, y1, half_h), to_stl(x2, y2, half_h)
        b1, b2 = to_stl(x1, y1, -half_h), to_stl(x2, y2, -half_h)
        # Top & bottom caps
        triangles.append((compute_normal(top_center, t1, t2), top_center, t1, t2))
        triangles.append((compute_normal(bot_center, b2, b1), bot_center, b2, b1))
        # Side wall
        triangles.append((compute_normal(b1, b2, t2), b1, b2, t2))
        triangles.append((compute_normal(b1, t2, t1), b1, t2, t1))

    # Central shaft spanning full block (-0.5*scale to +0.5*scale)
    r_shaft = shaft_radius_ratio * scale
    half_s = 0.5 * scale
    shaft_segs = 16
    s_top_c = to_stl(0.0, 0.0, half_s)
    s_bot_c = to_stl(0.0, 0.0, -half_s)
    for i in range(shaft_segs):
        a1 = 2.0 * math.pi * i / shaft_segs
        a2 = 2.0 * math.pi * (i + 1) / shaft_segs
        x1, y1 = r_shaft * math.cos(a1), r_shaft * math.sin(a1)
        x2, y2 = r_shaft * math.cos(a2), r_shaft * math.sin(a2)
        t1, t2 = to_stl(x1, y1, half_s), to_stl(x2, y2, half_s)
        b1, b2 = to_stl(x1, y1, -half_s), to_stl(x2, y2, -half_s)
        triangles.append((compute_normal(s_top_c, t1, t2), s_top_c, t1, t2))
        triangles.append((compute_normal(s_bot_c, b2, b1), s_bot_c, b2, b1))
        triangles.append((compute_normal(b1, b2, t2), b1, b2, t2))
        triangles.append((compute_normal(b1, t2, t1), b1, t2, t1))


def convert_nbt_to_stl(nbt_path: str, stl_path: str, scale: float = 10.0):
    with gzip.open(nbt_path, "rb") as f:
        nbt = read_nbt(f.read())[""]

    palette = nbt["palette"]
    solid_blocks = []
    for b in nbt["blocks"]:
        entry = palette[b["state"]]
        if entry["Name"] != "minecraft:air":
            solid_blocks.append((tuple(b["pos"]), entry))

    solid_set = {pos for pos, entry in solid_blocks if entry["Name"] != "create:cogwheel"}

    # Unit cube faces in MC coordinates (x, y, z)
    mc_faces = [
        ((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
        ((-1, 0, 0), [(0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)]),
        ((0, 1, 0), [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)]),
        ((0, -1, 0), [(0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)]),
        ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
        ((0, 0, -1), [(1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)]),
    ]

    triangles = []
    dispenser_count = 0
    cogwheel_count = 0

    for (bx, by, bz), entry in solid_blocks:
        name = entry["Name"]
        if name == "create:cogwheel":
            axis = entry.get("Properties", {}).get("axis", "y")
            add_involute_gear(triangles, bx, by, bz, axis, scale)
            cogwheel_count += 1
            continue

        for (dx, dy, dz), verts in mc_faces:
            if (bx + dx, by + dy, bz + dz) in solid_set:
                continue
            p = [mc_to_stl(bx + vx, by + vy, bz + vz, scale) for (vx, vy, vz) in verts]
            triangles.append((compute_normal(p[0], p[1], p[2]), p[0], p[1], p[2]))
            triangles.append((compute_normal(p[0], p[2], p[3]), p[0], p[2], p[3]))

        if name == "minecraft:dispenser":
            facing = entry.get("Properties", {}).get("facing", "north")
            add_triangular_pyramid(triangles, bx, by, bz, facing, scale)
            dispenser_count += 1

    with open(stl_path, "wb") as f:
        header = b"Minecraft structure STL (X,Z,Y; 1 block = 10mm = 1cm)".ljust(80, b"\0")
        f.write(header)
        f.write(struct.pack("<I", len(triangles)))
        for normal, v1, v2, v3 in triangles:
            f.write(struct.pack("<3f3f3f3fH", *normal, *v1, *v2, *v3, 0))

    print(f"Wrote {len(triangles)} triangles ({len(solid_blocks)} blocks, {dispenser_count} dispensers, {cogwheel_count} cogwheels) to {stl_path}")


if __name__ == "__main__":
    nbt_in = sys.argv[1] if len(sys.argv) > 1 else r"D:\custom mc i\1211bbca\saves\新的世界 (2)\generated\minecraft\structures\test.nbt"
    stl_out = sys.argv[2] if len(sys.argv) > 2 else "test.stl"
    convert_nbt_to_stl(nbt_in, stl_out)
