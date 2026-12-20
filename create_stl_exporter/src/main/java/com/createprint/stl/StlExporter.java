package com.createprint.stl;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;

import java.io.BufferedOutputStream;
import java.io.DataOutputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * Pure Java Binary STL & NBT Structure Exporter (1 block = 10.0 mm).
 * Supports involute cogwheels, encased cogwheels, square shafts, and connector blocks.
 */
public class StlExporter {

    public record Tri(float[] n, float[] v1, float[] v2, float[] v3) {}

    public static int exportRegion(ServerLevel level, BlockPos center, int radius, Path outDir, String baseName) throws IOException {
        Files.createDirectories(outDir);

        BlockPos min = center.offset(-radius, 0, -radius);
        Vec3i size = new Vec3i(radius * 2 + 1, radius * 2 + 1, radius * 2 + 1);

        StructureTemplate template = new StructureTemplate();
        template.fillFromWorld(level, min, size, false, Blocks.AIR);
        CompoundTag nbt = template.save(new CompoundTag());
        nbt.putString("createprint_skill", "mc-nbt-to-stl");
        NbtIo.writeCompressed(nbt, outDir.resolve(baseName + ".nbt"));

        List<Tri> tris = new ArrayList<>();
        int count = 0;
        for (int dx = 0; dx < size.getX(); dx++) {
            for (int dy = 0; dy < size.getY(); dy++) {
                for (int dz = 0; dz < size.getZ(); dz++) {
                    BlockPos p = min.offset(dx, dy, dz);
                    if (p.equals(center)) continue;
                    BlockState state = level.getBlockState(p);
                    if (state.isAir()) continue;
                    String id = BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString();
                    if (id.endsWith("_wool")) continue;

                    String axis = "y";
                    if (state.hasProperty(net.minecraft.world.level.block.state.properties.BlockStateProperties.AXIS)) {
                        axis = state.getValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.AXIS).getName();
                    }
                    addBlockGeometry(tris, id, axis, dz * 10.0f, dx * 10.0f, dy * 10.0f);
                    count++;
                }
            }
        }

        writeBinaryStl(outDir.resolve(baseName + ".stl"), tris, "CreatePrint NBT->STL (1 block = 10mm)");
        return count;
    }

    public static void addBlockGeometry(List<Tri> tris, String blockId, String axis, float x0, float y0, float z0) {
        if (blockId.contains("large_cogwheel")) {
            addGear(tris, x0 + 5.0f, y0 + 5.0f, z0 + 5.0f, 16, 9.43f, 10.45f, 8.15f, axis);
            addShaft(tris, x0 + 5.0f, y0 + 5.0f, z0 + 5.0f, axis);
            if (blockId.contains("encased")) {
                addCasingPlates(tris, x0, y0, z0, axis);
            }
        } else if (blockId.contains("cogwheel")) {
            addGear(tris, x0 + 5.0f, y0 + 5.0f, z0 + 5.0f, 8, 5.00f, 6.05f, 3.75f, axis);
            addShaft(tris, x0 + 5.0f, y0 + 5.0f, z0 + 5.0f, axis);
            if (blockId.contains("encased")) {
                addCasingPlates(tris, x0, y0, z0, axis);
            }
        } else if (blockId.equals("createprint:n20_motor") || blockId.equals("create:creative_motor")) {
            // 1x2x4 cm N20 motor cradle rotated 90 deg CW (top-down):
            // Casing spans X=[0..40], Y=[0..20], Z=[0..10]; 10T gear centered at (-5, 10, 5)
            addBox(tris, x0, y0, z0, x0 + 40.0f, y0 + 20.0f, z0 + 1.0f);
            addBox(tris, x0, y0, z0 + 1.0f, x0 + 40.0f, y0 + 3.8f, z0 + 10.0f);
            addBox(tris, x0, y0 + 16.2f, z0 + 1.0f, x0 + 40.0f, y0 + 20.0f, z0 + 10.0f);
            addGear(tris, x0 - 5.0f, y0 + 10.0f, z0 + 5.0f, 10, 6.18f, 7.23f, 4.93f, "z");
        } else if (blockId.equals("createprint:connector_plate") || blockId.equals("minecraft:gold_block")) {
            addCasingPlates(tris, x0, y0, z0, axis);
        } else if (blockId.equals("createprint:connector_pin") || blockId.equals("minecraft:diamond_block")) {
            addCasingPlates(tris, x0, y0, z0, axis);
            addBox(tris, x0 + 3.45f, y0 + 3.45f, z0 + 2.0f, x0 + 6.55f, y0 + 6.55f, z0 + 8.0f);
        } else {
            addBox(tris, x0, y0, z0, x0 + 10.0f, y0 + 10.0f, z0 + 10.0f);
        }
    }

    private static void addCasingPlates(List<Tri> tris, float x0, float y0, float z0, String axis) {
        if ("x".equals(axis)) { // MC X -> STL Y
            addBox(tris, x0, y0, z0, x0 + 10.0f, y0 + 2.5f, z0 + 10.0f);
            addBox(tris, x0, y0 + 7.5f, z0, x0 + 10.0f, y0 + 10.0f, z0 + 10.0f);
        } else if ("z".equals(axis)) { // MC Z -> STL X
            addBox(tris, x0, y0, z0, x0 + 2.5f, y0 + 10.0f, z0 + 10.0f);
            addBox(tris, x0 + 7.5f, y0, z0, x0 + 10.0f, y0 + 10.0f, z0 + 10.0f);
        } else { // MC Y -> STL Z
            addBox(tris, x0, y0, z0, x0 + 10.0f, y0 + 10.0f, z0 + 2.5f);
            addBox(tris, x0, y0, z0 + 7.5f, x0 + 10.0f, y0 + 10.0f, z0 + 10.0f);
        }
    }

    private static void addShaft(List<Tri> tris, float cx, float cy, float cz, String axis) {
        if ("x".equals(axis)) {
            addBox(tris, cx - 1.0f, cy - 5.0f, cz - 1.0f, cx + 1.0f, cy + 5.0f, cz + 1.0f);
        } else if ("z".equals(axis)) {
            addBox(tris, cx - 5.0f, cy - 1.0f, cz - 1.0f, cx + 5.0f, cy + 1.0f, cz + 1.0f);
        } else {
            addBox(tris, cx - 1.0f, cy - 1.0f, cz - 5.0f, cx + 1.0f, cy + 1.0f, cz + 5.0f);
        }
    }

    private static void addGear(List<Tri> tris, float cx, float cy, float cz, int numTeeth,
                                float rPitch, float rOuter, float rRoot, String axis) {
        double pa = Math.toRadians(20.0);
        double rBase = rPitch * Math.cos(pa);
        double invPitch = Math.tan(pa) - pa;
        double halfTooth = (Math.PI / (2.0 * numTeeth)) * 0.90;
        int steps = 4;

        List<double[]> prof = new ArrayList<>();
        for (int k = 0; k < numTeeth; k++) {
            double ca = 2.0 * Math.PI * k / numTeeth;
            double aRoot = ca - Math.PI / numTeeth;
            prof.add(new double[]{rRoot * Math.cos(aRoot), rRoot * Math.sin(aRoot)});
            for (int i = 0; i <= steps; i++) {
                double r = rRoot + (rOuter - rRoot) * ((double) i / steps);
                double ang = (r <= rBase)
                        ? ca - halfTooth - invPitch
                        : ca - halfTooth - invPitch + (Math.tan(Math.acos(rBase / r)) - Math.acos(rBase / r));
                prof.add(new double[]{r * Math.cos(ang), r * Math.sin(ang)});
            }
            for (int i = steps; i >= 0; i--) {
                double r = rRoot + (rOuter - rRoot) * ((double) i / steps);
                double ang = (r <= rBase)
                        ? ca + halfTooth + invPitch
                        : ca + halfTooth + invPitch - (Math.tan(Math.acos(rBase / r)) - Math.acos(rBase / r));
                prof.add(new double[]{r * Math.cos(ang), r * Math.sin(ang)});
            }
        }

        float halfH = 2.1f;
        int n = prof.size();
        float[] topC = mapAxis(cx, cy, cz, 0, 0, halfH, axis);
        float[] botC = mapAxis(cx, cy, cz, 0, 0, -halfH, axis);
        for (int i = 0; i < n; i++) {
            double[] p1 = prof.get(i);
            double[] p2 = prof.get((i + 1) % n);
            float[] t1 = mapAxis(cx, cy, cz, (float) p1[0], (float) p1[1], halfH, axis);
            float[] t2 = mapAxis(cx, cy, cz, (float) p2[0], (float) p2[1], halfH, axis);
            float[] b1 = mapAxis(cx, cy, cz, (float) p1[0], (float) p1[1], -halfH, axis);
            float[] b2 = mapAxis(cx, cy, cz, (float) p2[0], (float) p2[1], -halfH, axis);
            tris.add(new Tri(normal(topC, t1, t2), topC, t1, t2));
            tris.add(new Tri(normal(botC, b2, b1), botC, b2, b1));
            addQuad(tris, b1, b2, t2, t1);
        }
    }

    private static float[] mapAxis(float cx, float cy, float cz, float u, float v, float w, String axis) {
        if ("x".equals(axis)) return new float[]{cx + u, cy + w, cz + v};
        if ("z".equals(axis)) return new float[]{cx + w, cy + u, cz + v};
        return new float[]{cx + u, cy + v, cz + w};
    }

    public static void addBox(List<Tri> tris, float x0, float y0, float z0, float x1, float y1, float z1) {
        addQuad(tris, new float[]{x0, y0, z1}, new float[]{x1, y0, z1}, new float[]{x1, y1, z1}, new float[]{x0, y1, z1});
        addQuad(tris, new float[]{x0, y1, z0}, new float[]{x1, y1, z0}, new float[]{x1, y0, z0}, new float[]{x0, y0, z0});
        addQuad(tris, new float[]{x1, y0, z0}, new float[]{x1, y1, z0}, new float[]{x1, y1, z1}, new float[]{x1, y0, z1});
        addQuad(tris, new float[]{x0, y1, z0}, new float[]{x0, y0, z0}, new float[]{x0, y0, z1}, new float[]{x0, y1, z1});
        addQuad(tris, new float[]{x0, y1, z0}, new float[]{x1, y1, z0}, new float[]{x1, y1, z1}, new float[]{x0, y1, z1});
        addQuad(tris, new float[]{x1, y0, z0}, new float[]{x0, y0, z0}, new float[]{x0, y0, z1}, new float[]{x1, y0, z1});
    }

    public static void addQuad(List<Tri> tris, float[] p0, float[] p1, float[] p2, float[] p3) {
        tris.add(new Tri(normal(p0, p1, p2), p0, p1, p2));
        tris.add(new Tri(normal(p0, p2, p3), p0, p2, p3));
    }

    private static float[] normal(float[] v1, float[] v2, float[] v3) {
        float ux = v2[0] - v1[0], uy = v2[1] - v1[1], uz = v2[2] - v1[2];
        float vx = v3[0] - v1[0], vy = v3[1] - v1[1], vz = v3[2] - v1[2];
        float nx = uy * vz - uz * vy;
        float ny = uz * vx - ux * vz;
        float nz = ux * vy - uy * vx;
        float len = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
        return len == 0 ? new float[]{0, 0, 0} : new float[]{nx / len, ny / len, nz / len};
    }

    public static void writeBinaryStl(Path path, List<Tri> tris, String headerText) throws IOException {
        byte[] header = new byte[80];
        byte[] raw = headerText.getBytes(StandardCharsets.US_ASCII);
        System.arraycopy(raw, 0, header, 0, Math.min(raw.length, 80));

        ByteBuffer buf = ByteBuffer.allocate(84 + tris.size() * 50).order(ByteOrder.LITTLE_ENDIAN);
        buf.put(header);
        buf.putInt(tris.size());
        for (Tri t : tris) {
            buf.putFloat(t.n[0]).putFloat(t.n[1]).putFloat(t.n[2]);
            buf.putFloat(t.v1[0]).putFloat(t.v1[1]).putFloat(t.v1[2]);
            buf.putFloat(t.v2[0]).putFloat(t.v2[1]).putFloat(t.v2[2]);
            buf.putFloat(t.v3[0]).putFloat(t.v3[1]).putFloat(t.v3[2]);
            buf.putShort((short) 0);
        }
        try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(path)))) {
            out.write(buf.array());
        }
    }

    /**
     * Merge adjacent collinear shaft-bearing blocks into continuous square shafts
     * and lay them flat on Z=0 in a single STL.
     */
    public static int exportMergedShafts(List<int[]> shaftBlocks, List<String> axes, Path outPath) throws IOException {
        java.util.Set<String> visited = new java.util.HashSet<>();
        java.util.Map<String, String> map = new java.util.HashMap<>();
        for (int i = 0; i < shaftBlocks.size(); i++) {
            int[] p = shaftBlocks.get(i);
            map.put(p[0] + "," + p[1] + "," + p[2], axes.get(i));
        }

        List<Integer> lengths = new ArrayList<>();
        for (int i = 0; i < shaftBlocks.size(); i++) {
            int[] p = shaftBlocks.get(i);
            String key = p[0] + "," + p[1] + "," + p[2];
            if (visited.contains(key)) continue;
            String axis = axes.get(i);
            int dx = "x".equals(axis) ? 1 : 0;
            int dy = "y".equals(axis) ? 1 : 0;
            int dz = "z".equals(axis) ? 1 : 0;

            int minK = 0, maxK = 0;
            while (axis.equals(map.get((p[0] + (minK - 1) * dx) + "," + (p[1] + (minK - 1) * dy) + "," + (p[2] + (minK - 1) * dz)))) {
                minK--;
            }
            while (axis.equals(map.get((p[0] + (maxK + 1) * dx) + "," + (p[1] + (maxK + 1) * dy) + "," + (p[2] + (maxK + 1) * dz)))) {
                maxK++;
            }
            for (int k = minK; k <= maxK; k++) {
                visited.add((p[0] + k * dx) + "," + (p[1] + k * dy) + "," + (p[2] + k * dz));
            }
            lengths.add(maxK - minK + 1);
        }

        List<Tri> tris = new ArrayList<>();
        for (int i = 0; i < lengths.size(); i++) {
            float lenMm = lengths.get(i) * 10.0f;
            float yOff = i * 5.0f;
            addBox(tris, 0.0f, yOff, 0.0f, lenMm, yOff + 2.0f, 2.0f);
        }
        writeBinaryStl(outPath, tris, "CreatePrint merged square shafts (2x2mm flat on Z=0)");
        return lengths.size();
    }
}
