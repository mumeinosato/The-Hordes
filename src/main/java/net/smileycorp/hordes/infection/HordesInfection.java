package net.smileycorp.hordes.infection;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.RangedAttribute;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import net.smileycorp.hordes.common.Constants;

import java.util.List;
import java.util.stream.Collectors;

public class HordesInfection {

	public static final DeferredRegister<MobEffect> EFFECTS = DeferredRegister.create(ForgeRegistries.MOB_EFFECTS, Constants.MODID);
	public static final DeferredRegister<Attribute> ATTRIBUTES = DeferredRegister.create(ForgeRegistries.ATTRIBUTES, Constants.MODID);

	public static final TagKey<Item> INFECTION_CURES_TAG = TagKey.create(Registries.ITEM, Constants.loc("infection_cures"));

	public static final RegistryObject<MobEffect> INFECTED = EFFECTS.register("infected", InfectedEffect::new);
	public static final RegistryObject<MobEffect> IMMUNITY = EFFECTS.register("immunity", ImmuneEffect::new);

	public static final RegistryObject<Attribute> INFECTIVITY = ATTRIBUTES.register("infectivity",
			() -> new RangedAttribute("attribute.hordes.infectivity", 0, 0, 1).setSyncable(true));
	public static final RegistryObject<Attribute> INFECTION_RESISTANCE = ATTRIBUTES.register("infection_resistance",
			() -> new RangedAttribute("attribute.hordes.infection_resistance", 0, 0, 1).setSyncable(true));

	public static final ResourceKey<DamageType> INFECTION_DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE, Constants.loc("infection"));

	//upper bound for the killing blow, an unbounded value gets passed on to things like armour
	//durability by other mods, where a damage amount of a few billion can lock up the server
	private static final float MAX_KILL_DAMAGE = 1.0E6F;

	public static DamageSource getInfectionDamage(LivingEntity entity) {
		return entity.damageSources().source(INFECTION_DAMAGE);
	}

	//kill an entity that ran out of time to cure its infection, this has to go through hurt so the
	//death events that spawn zombie players and drop their items still fire
	public static void killFromInfection(LivingEntity entity) {
		entity.hurt(getInfectionDamage(entity), getKillDamage(entity));
	}

	//the infection damage type bypasses armour, effects and the hurt cooldown, so this only needs
	//enough headroom for other mods that shave a percentage off incoming damage
	public static float getKillDamage(LivingEntity entity) {
		return Mth.clamp((entity.getHealth() + entity.getAbsorptionAmount()) * 2 + 64, 1, MAX_KILL_DAMAGE);
	}

    public static List<ItemStack> getCureList() {
        return ForgeRegistries.ITEMS.tags().getTag(INFECTION_CURES_TAG)
                .stream().map(ItemStack::new).collect(Collectors.toList());
    }

	public static boolean isCure(ItemStack stack) {
		return stack.is(INFECTION_CURES_TAG);
	}

}
