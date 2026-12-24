import { describe, expect, it } from "vitest";
import { getWhittlingTargets, ITEM_CATEGORIES, type CraftingItem } from "../src/index.js";

describe("engine scaffold", () => {
  it("defines all 7 PoE2 craftable item categories", () => {
    expect(ITEM_CATEGORIES).toEqual([
      "One-Hand Weapons",
      "Two-Hand Weapons",
      "Off-Hand",
      "Armour",
      "Jewellery",
      "Jewels & Flasks",
      "Endgame",
    ]);
  });

  it("identifies lowest mod_level (not displayTier) for Omen of Whittling and skips fractured mods", () => {
    const item: CraftingItem = {
      baseId: "boots_str_82",
      baseName: "Tasalian Greaves",
      itemClass: "Boots",
      itemLevel: 82,
      rarity: "rare",
      tags: ["boots", "armour", "str_armour"],
      quality: 20,
      corrupted: false,
      sanctified: false,
      mods: [
        {
          tier: {
            id: "low_fractured",
            familyId: "life",
            affixType: "prefix",
            displayTier: 6,
            modLevel: 10,
            name: "Hale",
            statText: "+(10-19) to Maximum Life",
            tags: ["life"],
            weight: 1000,
            weightConfidence: "verified",
          },
          source: "natural",
          fractured: true,
          rolledValues: [15],
        },
        {
          tier: {
            id: "t1_low_ilvl",
            familyId: "ms",
            affixType: "prefix",
            displayTier: 1,
            modLevel: 65,
            name: "Hellion's",
            statText: "30% increased Movement Speed",
            tags: ["speed"],
            weight: 500,
            weightConfidence: "verified",
          },
          source: "natural",
          fractured: false,
          rolledValues: [30],
        },
        {
          tier: {
            id: "t2_high_ilvl",
            familyId: "res_fire",
            affixType: "suffix",
            displayTier: 2,
            modLevel: 71,
            name: "of the Volcano",
            statText: "+(36-40)% to Fire Resistance",
            tags: ["elemental", "fire", "resistance"],
            weight: 1000,
            weightConfidence: "verified",
          },
          source: "natural",
          fractured: false,
          rolledValues: [38],
        },
      ],
    };

    const targets = getWhittlingTargets(item);
    expect(targets.map((m) => m.tier.id)).toEqual(["t1_low_ilvl"]);
  });
});
