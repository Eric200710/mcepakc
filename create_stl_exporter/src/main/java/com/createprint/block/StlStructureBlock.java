package com.createprint.block;

import com.createprint.stl.StlExporter;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

import java.nio.file.Path;

/**
 * 3D 列印結構儲存方塊：右鍵點擊時掃描周圍 5x5x5 範圍內的方塊，
 * 同步輸出標準 .nbt 與可 3D 列印的 .stl（含組裝預覽與分件列印）。
 */
public class StlStructureBlock extends Block {
    public StlStructureBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide && level instanceof ServerLevel serverLevel) {
            try {
                Path outDir = serverLevel.getServer().getServerDirectory().resolve("generated/createprint/structures");
                int count = StlExporter.exportRegion(serverLevel, pos, 2, outDir, "export");
                player.displayClientMessage(
                        Component.literal("[CreatePrint] Exported " + count + " blocks to " + outDir.toAbsolutePath()),
                        false
                );
            } catch (Exception e) {
                player.displayClientMessage(
                        Component.literal("[CreatePrint] Export failed: " + e.getMessage()),
                        false
                );
            }
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
}
