package com.createprint.block;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * 連接口方塊（對應原鑽石磚）：代表上下／前後機殼之間的套筒＋插銷連接件。
 */
public class ConnectorPinBlock extends Block {
    public static final EnumProperty<Direction.Axis> AXIS = BlockStateProperties.AXIS;

    private static final VoxelShape SHAPE_Y = Shapes.or(
            Block.box(0, 0, 0, 16, 3.2, 16),
            Block.box(2.4, 3.2, 2.4, 13.6, 12.8, 13.6),
            Block.box(0, 12.8, 0, 16, 16, 16)
    );
    private static final VoxelShape SHAPE_X = Shapes.or(
            Block.box(0, 0, 0, 3.2, 16, 16),
            Block.box(3.2, 2.4, 2.4, 12.8, 13.6, 13.6),
            Block.box(12.8, 0, 0, 16, 16, 16)
    );
    private static final VoxelShape SHAPE_Z = Shapes.or(
            Block.box(0, 0, 0, 16, 16, 3.2),
            Block.box(2.4, 2.4, 3.2, 13.6, 13.6, 12.8),
            Block.box(0, 0, 12.8, 16, 16, 16)
    );

    public ConnectorPinBlock(Properties properties) {
        super(properties);
        this.registerDefaultState(this.stateDefinition.any().setValue(AXIS, Direction.Axis.Y));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(AXIS);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        return this.defaultBlockState().setValue(AXIS, context.getClickedFace().getAxis());
    }

    @Override
    public VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return switch (state.getValue(AXIS)) {
            case X -> SHAPE_X;
            case Z -> SHAPE_Z;
            default -> SHAPE_Y;
        };
    }
}
