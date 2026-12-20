from generate_encased_cogwheel import add_box, add_extruded_ring_square, write_stl


def build_side_panel_puzzle() -> list:
    """
    Side panel with centered circular shaft hole (r=1.65mm), printed flat on Z=0 (0.8mm thick).
    Outer body: 8.4 x 8.4 x 0.8 mm (fits inside 10x10x10mm cube with 0.8mm wall thickness),
    plus 4 puzzle tabs (2.0 x 0.8 x 0.8 mm) on top/bottom edges to lock into top/bottom plates.
    """
    tris = []
    # Main 8.4 x 8.4 x 0.8 mm plate with centered r=1.65mm circular hole
    add_extruded_ring_square(tris, 4.2, 1.65, 0.0, 0.8)
    # Top & bottom interlocking tabs (width 2.0 mm, protruding 0.8 mm)
    add_box(tris, -1.0,  4.2, 0.0, 1.0,  5.0, 0.8)
    add_box(tris, -1.0, -5.0, 0.0, 1.0, -4.2, 0.8)
    return tris


def build_top_bottom_panel_puzzle() -> list:
    """
    Top/bottom 10 x 10 x 0.8 mm plate with 4 edge notches (2.3 x 0.9 mm, 0.15 mm clearance)
    so the 4 side panels' tabs snap/glue into place.
    """
    tris = []
    # Build 10x10x0.8mm plate around the 4 edge notches:
    # Center 8.2 x 8.2 mm solid square ([-4.1, 4.1]^2)
    add_box(tris, -4.1, -4.1, 0.0, 4.1, 4.1, 0.8)
    # 4 corner L-strips leaving 2.3 mm wide notches centered on each edge:
    # Notch is [-1.15, 1.15], outer rim is [4.1, 5.0] (0.9 mm deep)
    # +Y edge
    add_box(tris, -5.0,  4.1, 0.0, -1.15,  5.0, 0.8)
    add_box(tris,  1.15, 4.1, 0.0,  5.0,   5.0, 0.8)
    # -Y edge
    add_box(tris, -5.0, -5.0, 0.0, -1.15, -4.1, 0.8)
    add_box(tris,  1.15,-5.0, 0.0,  5.0,  -4.1, 0.8)
    # +X edge
    add_box(tris,  4.1, -4.1, 0.0,  5.0,  -1.15, 0.8)
    add_box(tris,  4.1,  1.15,0.0,  5.0,   4.1,  0.8)
    # -X edge
    add_box(tris, -5.0, -4.1, 0.0, -4.1,  -1.15, 0.8)
    add_box(tris, -5.0,  1.15,0.0, -4.1,   4.1,  0.8)
    return tris


if __name__ == "__main__":
    write_stl("gearbox_1cm_panel_side.stl", build_side_panel_puzzle(), "1cm3 gearbox side panel with circular hole (print 4x)")
    write_stl("gearbox_1cm_panel_top_bottom.stl", build_top_bottom_panel_puzzle(), "1cm3 gearbox top/bottom puzzle plate (print 2x)")
