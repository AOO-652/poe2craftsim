"""Registry of all craftable PoE2 item classes exported from repoe-fork/poe2."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ItemClassSpec:
    slug: str
    repoe_key: str
    label: str
    category: str
    max_prefixes: int = 3
    max_suffixes: int = 3
    supports_desecrated: bool = False
    supports_catalyst: bool = False


CATEGORY_ORDER: tuple[str, ...] = (
    "One-Hand Weapons",
    "Two-Hand Weapons",
    "Off-Hand",
    "Armour",
    "Jewellery",
    "Jewels & Flasks",
    "Endgame",
)

# All released PoE2 craftable item classes (excluding PoE1 leftovers like Heist,
# Sentinels, Blueprints, Contracts, Memories, Hidden Items, and MTX).
CRAFTABLE_ITEM_CLASSES: tuple[ItemClassSpec, ...] = (
    # One-Hand Weapons
    ItemClassSpec("claws", "Claws", "Claws", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("daggers", "Daggers", "Daggers", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("flails", "Flails", "Flails", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("one_hand_axes", "One Hand Axes", "One Hand Axes", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("one_hand_maces", "One Hand Maces", "One Hand Maces", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("one_hand_swords", "One Hand Swords", "One Hand Swords", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("sceptres", "Sceptres", "Sceptres", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("spears", "Spears", "Spears", "One-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("wands", "Wands", "Wands", "One-Hand Weapons", supports_desecrated=True),
    # Two-Hand Weapons
    ItemClassSpec("bows", "Bows", "Bows", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("crossbows", "Crossbows", "Crossbows", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("quarterstaves", "Quarterstaves", "Quarterstaves", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("staves", "Staves", "Staves", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("talismans", "Talismans", "Talismans", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("two_hand_axes", "Two Hand Axes", "Two Hand Axes", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("two_hand_maces", "Two Hand Maces", "Two Hand Maces", "Two-Hand Weapons", supports_desecrated=True),
    ItemClassSpec("two_hand_swords", "Two Hand Swords", "Two Hand Swords", "Two-Hand Weapons", supports_desecrated=True),
    # Off-Hand
    ItemClassSpec("bucklers", "Bucklers", "Bucklers", "Off-Hand", supports_desecrated=True),
    ItemClassSpec("crest_shields", "Crest Shields", "Crest Shields", "Off-Hand", supports_desecrated=True),
    ItemClassSpec("foci", "Foci", "Foci", "Off-Hand", supports_desecrated=True),
    ItemClassSpec("quivers", "Quivers", "Quivers", "Off-Hand", supports_desecrated=True),
    ItemClassSpec("targes", "Targes", "Targes", "Off-Hand", supports_desecrated=True),
    ItemClassSpec("tower_shields", "Tower Shields", "Tower Shields", "Off-Hand", supports_desecrated=True),
    # Armour
    ItemClassSpec("body_armours", "Body Armours", "Body Armours", "Armour", supports_desecrated=True),
    ItemClassSpec("boots", "Boots", "Boots", "Armour", supports_desecrated=True),
    ItemClassSpec("gloves", "Gloves", "Gloves", "Armour", supports_desecrated=True),
    ItemClassSpec("helmets", "Helmets", "Helmets", "Armour", supports_desecrated=True),
    # Jewellery
    ItemClassSpec("amulets", "Amulets", "Amulets", "Jewellery", supports_desecrated=True, supports_catalyst=True),
    ItemClassSpec("belts", "Belts", "Belts", "Jewellery", supports_desecrated=True, supports_catalyst=True),
    ItemClassSpec("rings", "Rings", "Rings", "Jewellery", supports_desecrated=True, supports_catalyst=True),
    # Jewels & Flasks / Charms
    ItemClassSpec("jewels", "Jewels", "Jewels", "Jewels & Flasks", max_prefixes=2, max_suffixes=2, supports_desecrated=True),
    ItemClassSpec("life_flasks", "Life Flasks", "Life Flasks", "Jewels & Flasks", max_prefixes=1, max_suffixes=1),
    ItemClassSpec("mana_flasks", "Mana Flasks", "Mana Flasks", "Jewels & Flasks", max_prefixes=1, max_suffixes=1),
    ItemClassSpec("charms", "Charms", "Charms", "Jewels & Flasks", max_prefixes=1, max_suffixes=1),
    # Endgame
    ItemClassSpec("waystones", "Waystones", "Waystones", "Endgame", max_prefixes=3, max_suffixes=3, supports_desecrated=True),
    ItemClassSpec("tablets", "Tablet", "Precursor Tablets", "Endgame", max_prefixes=2, max_suffixes=2),
    ItemClassSpec("relics", "Relics", "Relics", "Endgame", max_prefixes=1, max_suffixes=1),
    ItemClassSpec("logbooks", "Expedition Logbooks", "Expedition Logbooks", "Endgame", max_prefixes=3, max_suffixes=3),
)

CLASS_BY_SLUG: dict[str, ItemClassSpec] = {c.slug: c for c in CRAFTABLE_ITEM_CLASSES}
