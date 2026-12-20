package com.createprint.command;

import com.createprint.stl.StlExporter;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.StringArgumentType;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.storage.LevelResource;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * /createprint export <name>
 * Reads generated/minecraft/structures/<name>.nbt saved by a vanilla Structure Block
 * and exports <name>.stl in the same directory.
 */
public class CreatePrintCommands {
    public static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
        dispatcher.register(Commands.literal("createprint")
                .then(Commands.literal("export")
                        .then(Commands.argument("name", StringArgumentType.string())
                                .executes(ctx -> {
                                    String name = StringArgumentType.getString(ctx, "name");
                                    return exportNbtToStl(ctx.getSource(), name);
                                }))));
    }

    private static int exportNbtToStl(CommandSourceStack source, String name) {
        try {
            Path worldDir = source.getServer().getWorldPath(LevelResource.ROOT);
            Path structDir = worldDir.resolve("generated/minecraft/structures");
            String fileName = name.endsWith(".nbt") ? name : name + ".nbt";
            Path nbtPath = structDir.resolve(fileName);

            if (!Files.exists(nbtPath)) {
                source.sendFailure(Component.literal("[CreatePrint] NBT not found: " + nbtPath));
                return 0;
            }

            CompoundTag root = NbtIo.readCompressed(nbtPath, NbtAccounter.unlimitedHeap());
            ListTag palette = root.getList("palette", Tag.TAG_COMPOUND);
            ListTag blocks = root.getList("blocks", Tag.TAG_COMPOUND);

            List<StlExporter.Tri> tris = new ArrayList<>();
            List<int[]> shaftPositions = new ArrayList<>();
            List<String> shaftAxes = new ArrayList<>();
            int count = 0;
            for (int i = 0; i < blocks.size(); i++) {
                CompoundTag b = blocks.getCompound(i);
                int stateIdx = b.getInt("state");
                String blockName = palette.getCompound(stateIdx).getString("Name");
                if ("minecraft:air".equals(blockName) || blockName.endsWith("_wool")) continue;

                String axis = palette.getCompound(stateIdx).getCompound("Properties").getString("axis");
                if (axis.isEmpty()) axis = "y";
                ListTag pos = b.getList("pos", Tag.TAG_INT);
                int px = pos.getInt(0), py = pos.getInt(1), pz = pos.getInt(2);
                StlExporter.addBlockGeometry(tris, blockName, axis, pz * 10.0f, px * 10.0f, py * 10.0f);
                if (blockName.contains("cogwheel") || blockName.contains("shaft") || blockName.contains("mechanical_bearing")) {
                    shaftPositions.add(new int[]{px, py, pz});
                    shaftAxes.add(axis);
                }
                count++;
            }

            String stlName = fileName.replaceAll("\\.nbt$", ".stl");
            Path stlPath = structDir.resolve(stlName);
            StlExporter.writeBinaryStl(stlPath, tris, "CreatePrint NBT->STL (" + fileName + ")");

            String shaftsName = fileName.replaceAll("\\.nbt$", "_shafts.stl");
            int shaftCount = StlExporter.exportMergedShafts(shaftPositions, shaftAxes, structDir.resolve(shaftsName));

            int finalCount = count;
            source.sendSuccess(() -> Component.literal("[CreatePrint] Exported " + finalCount + " blocks & " + shaftCount + " merged shafts -> " + stlPath), false);
            return 1;
        } catch (Exception e) {
            source.sendFailure(Component.literal("[CreatePrint] Export error: " + e.getMessage()));
            return 0;
        }
    }
}
