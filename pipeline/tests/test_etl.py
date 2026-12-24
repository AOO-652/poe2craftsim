from pathlib import Path
import json

from poe2_pipeline.build_shards import clean_markup, compute_display_tiers
from poe2_pipeline.classes import CRAFTABLE_ITEM_CLASSES

DATA_DIR = Path(__file__).resolve().parents[2] / "apps" / "web" / "public" / "data"


def test_clean_markup() -> None:
    raw = "Area contains (14-18) additional [ContainsAbyss|Abysses] and [Rarity|Rare] Monsters"
    assert clean_markup(raw) == "Area contains (14-18) additional Abysses and Rare Monsters"
    assert clean_markup("Grants [Life] recovery") == "Grants Life recovery"
    assert clean_markup(None) == ""


def test_compute_display_tiers_inverted_poe2_order() -> None:
    tiers = compute_display_tiers([("mv1", 1), ("mv6", 82), ("mv4", 46)])
    assert tiers == {"mv6": 1, "mv4": 2, "mv1": 3}


def test_generated_manifest_and_all_shards_valid() -> None:
    manifest_path = DATA_DIR / "manifest.json"
    rules_path = DATA_DIR / "rules.json"
    assert manifest_path.exists(), "Run `pnpm pipeline:build` to generate shards"
    assert rules_path.exists()

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rules = json.loads(rules_path.read_text(encoding="utf-8"))

    assert manifest["totals"]["classCount"] == len(CRAFTABLE_ITEM_CLASSES)
    assert manifest["totals"]["baseCount"] > 1000
    assert manifest["totals"]["omenCount"] >= 40
    assert manifest["totals"]["essenceCount"] >= 50

    # Verify all 16 core crafting omens matched live RePoE entries
    matched_omens = [o for o in rules["omens"] if o.get("appliesTo")]
    assert len(matched_omens) == 16

    # Guardrail: removed/PoE1 mechanics remain blocked
    blocked_names = {entry["name"] for entry in rules["disabledOrRemoved"]}
    assert "Homogenising Omens" in blocked_names
    assert "Scouring Orb" in blocked_names
    assert "Crafting Bench" in blocked_names

    # Verify referential integrity across EVERY compiled class shard
    for summary in manifest["classes"]:
        shard_path = DATA_DIR / summary["file"]
        assert shard_path.exists(), f"Missing shard {shard_path}"
        shard = json.loads(shard_path.read_text(encoding="utf-8"))
        assert len(shard["bases"]) == summary["baseCount"]
        assert summary["baseCount"] > 0
        for base in shard["bases"]:
            assert base["poolKey"] in shard["pools"]
            for imp_id in base["implicits"]:
                assert imp_id in shard["implicits"]
        for pool in shard["pools"].values():
            for fam_key, mod_ids in list(pool["prefix"].items()) + list(pool["suffix"].items()):
                assert fam_key in shard["families"]
                for mid in mod_ids:
                    assert mid in shard["mods"]
            for mid in pool["corrupted"] + pool["desecrated"]:
                assert mid in shard["mods"]

    # Sanity-check Boots MovementVelocity natural tiers
    boots = json.loads((DATA_DIR / "classes" / "boots.json").read_text(encoding="utf-8"))
    ms_natural = sorted(
        [
            m
            for m in boots["mods"].values()
            if m["familyId"] == "MovementVelocity" and m["source"] == "natural"
        ],
        key=lambda m: m["displayTier"],
    )
    assert [m["displayTier"] for m in ms_natural] == [1, 2, 3, 4, 5, 6]
    assert ms_natural[0]["modLevel"] == 82
    assert ms_natural[-1]["modLevel"] == 1
