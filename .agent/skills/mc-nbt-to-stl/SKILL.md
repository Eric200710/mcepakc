---
name: mc-nbt-to-stl
description: Convert Minecraft structure NBT files (.nbt) into 3D-printable STL parts (1 block = 10 mm), including involute gears, square shafts, puzzle/teardrop gearbox casings, and adjacent casing plate merging.
---

# Minecraft Structure NBT to 3D-Printable STL

Use this skill when converting Minecraft `.nbt` structure files (e.g., Create mod cogwheels, encased cogwheels, gearboxes, mechanical bearings, and structural connector blocks) into watertight, 3D-printable binary STL files.

## 1. Coordinate System & Scale
- **Scale**: `1 Minecraft block = 10.0 mm` (`1 cm`).
- **Axis Mapping**: Minecraft `(x, y_up, z)` maps to STL `(z * 10, x * 10, y_up * 10)` so `Z` is the vertical print-bed axis.
- **Calibration Wool**: `black_wool` (origin), `red_wool` (`+Y`), `blue_wool` (`+X`), `green_wool` (`+Z`) are used for orientation calibration only and excluded from STL output.

## 2. Adjacent Casing Merging Algorithm (相鄰機殼合併演算法)
When `create:andesite_encased_cogwheel` or `create:andesite_encased_large_cogwheel` is placed next to structural connector blocks (`minecraft:diamond_block`, `minecraft:gold_block`), their casing plates are **merged into two unified flat-printable assemblies** along the gear's rotation axis:

1. **Identify Axis & Planes**:
   - Determine the gear's `axis` (`x`, `y`, or `z` in MC).
   - Define two parallel planes perpendicular to the rotation axis:
     - **Front / Bottom Assembly** (at `0.0..2.5 mm` along the axis)
     - **Back / Top Assembly** (at `7.5..10.0 mm` along the axis)
2. **Map Each Block to Its Half-Part**:
   - `create:andesite_encased_*`: `10 × 10 × 2.5 mm` plate with centered `r = 1.65 mm` circular shaft hole.
   - `minecraft:gold_block` / `createprint:connector_plate`: `10 × 10 × 2.5 mm` solid connecting plate.
   - `minecraft:diamond_block` / `createprint:connector_pin`:
     - Front/Bottom: `10 × 10 × 2.0 mm` base + `7.0 × 7.0 × 6.0 mm` hollow square socket (`3.4 × 3.4 mm` inner hole).
     - Back/Top: `10 × 10 × 2.0 mm` plate + `3.1 × 3.1 × 5.8 mm` center pin (`0.15 mm` clearance).
   - `createprint:stl_structure_block`: In-game exporter block; exports `.nbt` (with `createprint_skill: "mc-nbt-to-stl"` tag) and `.stl` simultaneously.
3. **Merge & Lay Flat**:
   - Translate all Front/Bottom parts to their grid `(X, Y)` coordinates and combine into `test_front_assembly.stl` (lying flat on `Z = 0`).
   - Translate all Back/Top parts to their grid `(X, Y)` coordinates and combine into `test_back_assembly.stl` (lying flat on `Z = 0`).

## 3. 3D Printing Tolerances & Hardware Rules
- **Square Shafts**: `2.0 × 2.0 mm` cross-section (lying flat on `Z = 0` for maximum layer strength); gears use `2.5 × 2.5 mm` square holes (`0.25 mm/side` clearance for FDM PLA + paint).
- **Collinear Shaft Merging Algorithm (連續同軸連桿合併演算法)**:
  - Scan all shaft-bearing blocks (`*cogwheel*`, `*shaft*`, `create:mechanical_bearing`) and group adjacent blocks sharing the same `axis` (`x`, `y`, `z`).
  - Merge each contiguous run of length `L` blocks into a single `2.0 × 2.0 × (L * 10.0) mm` square shaft laid flat on `Z = 0` in `*_shafts.stl`.
- **Three-Part Flat-Printable Output Split (三件式平放拆件輸出)**:
  - `*_casings.stl`: Merged casings, connector pins/plates, structural blocks, and `createprint:n20_motor` cradle (no gears/shafts).
  - `*_gears.stl`: All extracted gears (8T, 16T, and N20 10T) laid flat on `Z = 0` in a grid.
  - `*_shafts.stl`: All merged square shafts laid flat on `Z = 0`.
- **Involute Gears**:
  - Small cogwheel: 8 teeth, `r_pitch = 5.00 mm`, `r_outer = 6.05 mm`, `r_root = 3.75 mm`, thickness `4.20 mm`.
  - Large cogwheel (1:2 diagonal mesh): 16 teeth, `r_pitch = 9.43 mm`, `r_outer = 10.45 mm`, `r_root = 8.15 mm`, thickness `4.20 mm`.
  - N20 1:150 Motor Gear (11.18 mm center distance to `(0,0)`): 10 teeth, `r_pitch = 6.18 mm`, `r_outer = 7.23 mm`, `r_root = 4.93 mm`, `3.3 mm` D-cut hole.
- **N20 Motor (`createprint:n20_motor`)**: `20 × 40 × 10 mm` (`1×2×4 cm`) cradle aligned 90° CW top-down, with in-game `neoforge:obj` double-sided triplanar-UV model.
- **One-Piece Gearbox (`create:gearbox`)**: `10 × 10 × 8 mm` open-top/bottom frame with `0.9 mm` walls and `r = 0.75 mm` double-teardrop side holes to prevent overhang sagging.
