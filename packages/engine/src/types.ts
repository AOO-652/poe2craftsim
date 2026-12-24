export type Rarity = "normal" | "magic" | "rare" | "unique";
export type AffixType = "prefix" | "suffix";
export type ModSource = "natural" | "crafted" | "desecrated" | "corrupted";
export type WeightConfidence = "verified" | "estimated" | "missing";

export interface ModTier {
  id: string;
  familyId: string;
  affixType: AffixType;
  /** PoE2 display tier where 1 is the best tier. */
  displayTier: number;
  /** Required item level to roll this tier (used by tiered orbs and Omen of Whittling). */
  modLevel: number;
  name: string;
  statText: string;
  tags: string[];
  weight: number;
  weightConfidence: WeightConfidence;
}

export interface ItemMod {
  tier: ModTier;
  source: ModSource;
  fractured: boolean;
  /** User-flagged as unwanted to trigger recovery guidance. */
  unwanted?: boolean;
  rolledValues: number[];
}

export interface CraftingItem {
  baseId: string;
  baseName: string;
  itemClass: string;
  itemLevel: number;
  rarity: Rarity;
  tags: string[];
  quality: number;
  catalystTag?: string;
  corrupted: boolean;
  sanctified: boolean;
  mods: ItemMod[];
}

export interface MVP_ITEM_SLOT_INFO {
  id: string;
  label: string;
  repoeClass: string;
}

export const MVP_ITEM_SLOTS: readonly MVP_ITEM_SLOT_INFO[] = [
  { id: "boots", label: "Boots", repoeClass: "Boots" },
  { id: "rings", label: "Rings", repoeClass: "Ring" },
  { id: "amulets", label: "Amulets", repoeClass: "Amulet" },
  { id: "body_armour", label: "Body Armour", repoeClass: "Body Armour" },
  { id: "bows", label: "Bows", repoeClass: "Bow" },
] as const;

export function getWhittlingTargets(item: CraftingItem): ItemMod[] {
  const removable = item.mods.filter((m) => !m.fractured);
  if (removable.length === 0) return [];
  const minLevel = Math.min(...removable.map((m) => m.tier.modLevel));
  return removable.filter((m) => m.tier.modLevel === minLevel);
}
