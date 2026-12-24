export type Rarity = "normal" | "magic" | "rare" | "unique";
export type AffixType = "prefix" | "suffix";
export type ModSource = "natural" | "crafted" | "desecrated" | "corrupted";
export type WeightConfidence = "verified" | "estimated" | "missing";

export interface ModTier {
  id: string;
  familyId: string;
  affixType: AffixType;
  /** PoE2 display tier where 1 is the best tier (highest required modLevel). */
  displayTier: number;
  /** Required item level to roll this tier (used by tiered orbs and Omen of Whittling). */
  modLevel: number;
  name: string;
  statText: string;
  tags: string[];
  weight: number;
  weightConfidence: WeightConfidence;
  source?: ModSource;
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

export interface CompiledBase {
  id: string;
  name: string;
  dropLevel: number;
  tags: string[];
  implicits: string[];
  requirements: Partial<Record<"level" | "strength" | "dexterity" | "intelligence", number>>;
  properties: Record<string, number>;
  poolKey: string;
}

export interface CompiledFamily {
  id: string;
  key: string;
  affixType: AffixType;
  tags: string[];
  topStatText: string;
}

export interface CompiledPool {
  prefix: Record<string, string[]>;
  suffix: Record<string, string[]>;
  corrupted: string[];
  desecrated: string[];
}

export interface ItemClassShard {
  slug: string;
  label: string;
  category: string;
  maxPrefixes: number;
  maxSuffixes: number;
  supportsDesecrated: boolean;
  supportsCatalyst: boolean;
  bases: CompiledBase[];
  implicits: Record<string, { id: string; statText: string }>;
  families: Record<string, CompiledFamily>;
  pools: Record<string, CompiledPool>;
  mods: Record<string, ModTier>;
}

export interface ItemClassSummary {
  slug: string;
  label: string;
  category: string;
  file: string;
  baseCount: number;
  poolCount: number;
  prefixFamilyCount: number;
  suffixFamilyCount: number;
  corruptedModCount: number;
  desecratedModCount: number;
  modCount: number;
  weightCoverage: {
    verified: number;
    estimated: number;
    missing: number;
  };
  maxPrefixes: number;
  maxSuffixes: number;
  supportsDesecrated: boolean;
  supportsCatalyst: boolean;
  bytes: number;
  gzipBytes: number;
}

export interface DataManifest {
  schemaVersion: number;
  patch: string;
  generatedAt: string;
  sources: {
    gameData: {
      name: string;
      url: string;
      patch: string;
    };
    weights: {
      loadedOverlays: string[];
      note: string;
    };
  };
  totals: {
    classCount: number;
    baseCount: number;
    classModEntries: number;
    totalShardsGzipBytes: number;
    omenCount: number;
    essenceCount: number;
    currencyCount: number;
  };
  categories: string[];
  classes: ItemClassSummary[];
}

export const ITEM_CATEGORIES = [
  "One-Hand Weapons",
  "Two-Hand Weapons",
  "Off-Hand",
  "Armour",
  "Jewellery",
  "Jewels & Flasks",
  "Endgame",
] as const;

export function getWhittlingTargets(item: CraftingItem): ItemMod[] {
  const removable = item.mods.filter((m) => !m.fractured);
  if (removable.length === 0) return [];
  const minLevel = Math.min(...removable.map((m) => m.tier.modLevel));
  return removable.filter((m) => m.tier.modLevel === minLevel);
}
