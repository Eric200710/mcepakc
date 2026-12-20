package com.createprint;

import com.createprint.block.ConnectorPinBlock;
import com.createprint.block.ConnectorPlateBlock;
import com.createprint.block.StlStructureBlock;
import com.createprint.command.CreatePrintCommands;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(CreatePrintMod.MODID)
public class CreatePrintMod {
    public static final String MODID = "createprint";

    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MODID);
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MODID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    public static final DeferredBlock<Block> CONNECTOR_PIN = BLOCKS.register("connector_pin",
            () -> new ConnectorPinBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.DIAMOND)
                    .strength(3.0f)
                    .sound(SoundType.METAL)
                    .noOcclusion()));

    public static final DeferredBlock<Block> CONNECTOR_PLATE = BLOCKS.register("connector_plate",
            () -> new ConnectorPlateBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.GOLD)
                    .strength(3.0f)
                    .sound(SoundType.METAL)
                    .noOcclusion()));

    public static final DeferredBlock<Block> STL_STRUCTURE_BLOCK = BLOCKS.register("stl_structure_block",
            () -> new StlStructureBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.COLOR_PURPLE)
                    .strength(-1.0f, 3600000.0f)
                    .sound(SoundType.METAL)));

    public static final DeferredBlock<Block> N20_MOTOR = BLOCKS.register("n20_motor",
            () -> new ConnectorPlateBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.METAL)
                    .strength(3.0f)
                    .sound(SoundType.METAL)
                    .noOcclusion()));

    public static final DeferredItem<BlockItem> CONNECTOR_PIN_ITEM = ITEMS.registerSimpleBlockItem("connector_pin", CONNECTOR_PIN);
    public static final DeferredItem<BlockItem> CONNECTOR_PLATE_ITEM = ITEMS.registerSimpleBlockItem("connector_plate", CONNECTOR_PLATE);
    public static final DeferredItem<BlockItem> STL_STRUCTURE_BLOCK_ITEM = ITEMS.registerSimpleBlockItem("stl_structure_block", STL_STRUCTURE_BLOCK);
    public static final DeferredItem<BlockItem> N20_MOTOR_ITEM = ITEMS.registerSimpleBlockItem("n20_motor", N20_MOTOR);

    public static final DeferredHolder<CreativeModeTab, CreativeModeTab> CREATIVE_TAB = TABS.register("createprint_tab",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.createprint"))
                    .icon(() -> CONNECTOR_PIN_ITEM.get().getDefaultInstance())
                    .displayItems((params, output) -> {
                        output.accept(CONNECTOR_PIN_ITEM.get());
                        output.accept(CONNECTOR_PLATE_ITEM.get());
                        output.accept(STL_STRUCTURE_BLOCK_ITEM.get());
                        output.accept(N20_MOTOR_ITEM.get());
                    })
                    .build());

    public CreatePrintMod(IEventBus modEventBus) {
        BLOCKS.register(modEventBus);
        ITEMS.register(modEventBus);
        TABS.register(modEventBus);
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent event) -> CreatePrintCommands.register(event.getDispatcher()));
    }
}
