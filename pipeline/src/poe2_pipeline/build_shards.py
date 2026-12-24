"""Compile repoe-fork/poe2 exports + rules + weight overlays into compact JSON shards."""

from __future__ import annotations

import argparse
import gzip
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from poe2_pipeline.classes import CATEGORY_ORDER, CRAFTABLE_ITEM_CLASSES, ItemClassSpec
from poe2_pipeline.fetch import fetch_repoe_snapshot
from poe2_pipeline.weights import WeightOverlay

MARKUP_RE = re.compile(r"\[(?:[^|\]]+\|)?([^\]]+)\]")


def clean_markup(text: str | None) -> str:
    """Convert PoE2 inline link markup like '[Rarity|Rare]' into 'Rare'."""
    if not text:
        return ""
    cleaned = MARKUP_RE.sub(r"\1", text)
    return re.sub(r"[ \t]+\n", "\n", cleaned).strip()


def compute_display_tiers(mod_entries: list[tuple[str, int]]) -> dict[str, int]:
    """Assign PoE2 display tiers where 1 is the best (highest required_level)."""
    # Sort descending by required_level, then ascending by mod_id for stability.
    ordered = sorted(mod_entries, key=lambda pair: (-pair[1], pair[0]))
    return {mod_id: idx + 1 for idx, (mod_id, _) in enumerate(ordered)}


def compact_properties(props: dict[str, Any] | None) -> dict[str, int | float]:
    """Strip null/empty base item properties to keep JSON shards small."""
    if not props:
        return {}
    keep_keys = (
        "armour",
        "evasion",
        "energy_shield",
        "ward",
        "block",
        "movement_speed",
        "physical_damage_min",
        "physical_damage_max",
        "attack_time",
        "critical_strike_chance",
        "range",
        "charges_max",
        "charges_per_use",
        "duration",
        "life_per_use",
        "mana_per_use",
    )
    out: dict[str, int | float] = {}
    for key in keep_keys:
        val = props.get(key)
        if val is not None:
            out[key] = val
    return out


def compact_requirements(reqs: dict[str, Any] | None) -> dict[str, int]:
    if not reqs:
        return {}
    out: dict[str, int] = {}
    for key in ("level", "strength", "dexterity", "intelligence"):
        val = reqs.get(key)
        if val:
            out[key] = int(val)
    return out


def match_desecrated_mods(
    base_tags: set[str],
    desecrated_mods: list[tuple[str, dict[str, Any]]],
) -> list[str]:
    """Return desecrated mod IDs eligible for the given base item tags."""
    matched: list[str] = []
    for mod_id, mod in desecrated_mods:
        for sw in mod.get("spawn_weights") or []:
            tag = sw.get("tag")
            weight = sw.get("weight", 0)
            if tag in base_tags:
                if weight > 0:
                    matched.append(mod_id)
                break
    return sorted(matched)


def serialize_mod(
    mod_id: str,
    mod: dict[str, Any],
    family_id: str,
    affix_type: str,
    display_tier: int,
    source: str,
    class_slug: str,
    weights: WeightOverlay,
) -> dict[str, Any]:
    resolved_w = weights.resolve(class_slug, mod_id)
    tags = sorted(set(mod.get("implicit_tags") or []))
    return {
        "id": mod_id,
        "familyId": family_id,
        "affixType": affix_type,
        "displayTier": display_tier,
        "modLevel": int(mod.get("required_level") or 1),
        "name": mod.get("name") or "",
        "statText": clean_markup(mod.get("text")),
        "tags": tags,
        "weight": resolved_w.weight,
        "weightConfidence": resolved_w.confidence,
        "source": source,
    }


def build_class_shard(
    spec: ItemClassSpec,
    mbb_class: dict[str, Any],
    base_items: dict[str, Any],
    mods_db: dict[str, Any],
    desecrated_mods: list[tuple[str, dict[str, Any]]],
    weights: WeightOverlay,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Build a single compact item-class JSON shard and its manifest summary."""
    bases: list[dict[str, Any]] = []
    pools_by_sig: dict[str, str] = {}
    pools: dict[str, dict[str, Any]] = {}
    compiled_mods: dict[str, dict[str, Any]] = {}
    families_meta: dict[str, dict[str, Any]] = {}
    implicits_meta: dict[str, dict[str, Any]] = {}

    # Track all tiers per family across this class so displayTier is consistent
    family_tier_candidates: dict[str, dict[str, int]] = defaultdict(dict)
    raw_pools: list[tuple[list[str], dict[str, Any]]] = []

    for tag_key in sorted(mbb_class.keys()):
        if "not_for_sale" in tag_key or "runeforged" in tag_key:
            continue
        payload = mbb_class[tag_key]
        raw_base_ids: list[str] = [
            bid
            for bid in (payload.get("bases") or [])
            if bid in base_items and base_items[bid].get("release_state") == "released"
        ]
        if not raw_base_ids:
            continue
        raw_pools.append((raw_base_ids, payload.get("mods") or {}))
        for gen_type in ("prefix", "suffix"):
            gen_map = (payload.get("mods") or {}).get(gen_type) or {}
            for fam_id, tier_map in gen_map.items():
                if not isinstance(tier_map, dict):
                    continue
                for mod_id, req_lvl in tier_map.items():
                    if mod_id in mods_db:
                        family_tier_candidates[f"{gen_type}:{fam_id}"][mod_id] = int(
                            req_lvl if req_lvl is not None else (mods_db[mod_id].get("required_level") or 1)
                        )

    display_tiers_by_family: dict[str, dict[str, int]] = {
        fam_key: compute_display_tiers(list(tmap.items()))
        for fam_key, tmap in family_tier_candidates.items()
    }

    all_prefix_fams: set[str] = set()
    all_suffix_fams: set[str] = set()
    all_desecrated_ids: set[str] = set()
    all_corrupted_ids: set[str] = set()

    for raw_base_ids, mods_section in raw_pools:
        prefix_fams: dict[str, list[str]] = {}
        suffix_fams: dict[str, list[str]] = {}
        corrupted_ids: list[str] = []

        for gen_type, target_map, fam_set in (
            ("prefix", prefix_fams, all_prefix_fams),
            ("suffix", suffix_fams, all_suffix_fams),
        ):
            gen_map = mods_section.get(gen_type) or {}
            for fam_id in sorted(gen_map.keys()):
                tier_map = gen_map[fam_id]
                if not isinstance(tier_map, dict):
                    continue
                fam_key = f"{gen_type}:{fam_id}"
                tiers_lookup = display_tiers_by_family.get(fam_key, {})
                valid_mod_ids = sorted(
                    [mid for mid in tier_map.keys() if mid in mods_db],
                    key=lambda mid: tiers_lookup.get(mid, 999),
                )
                if not valid_mod_ids:
                    continue
                fam_set.add(fam_key)
                target_map[fam_key] = valid_mod_ids
                for mid in valid_mod_ids:
                    if mid not in compiled_mods:
                        compiled_mods[mid] = serialize_mod(
                            mid,
                            mods_db[mid],
                            fam_id,
                            gen_type,
                            tiers_lookup.get(mid, 1),
                            "natural",
                            spec.slug,
                            weights,
                        )
                if fam_key not in families_meta:
                    sample_mod = compiled_mods[valid_mod_ids[0]]
                    families_meta[fam_key] = {
                        "id": fam_id,
                        "key": fam_key,
                        "affixType": gen_type,
                        "tags": sample_mod["tags"],
                        "topStatText": sample_mod["statText"],
                    }

        corrupted_section = mods_section.get("corrupted") or {}
        if isinstance(corrupted_section, dict):
            for fam_id, tier_map in sorted(corrupted_section.items()):
                if not isinstance(tier_map, dict):
                    continue
                for mid in sorted(tier_map.keys()):
                    if mid in mods_db and clean_markup(mods_db[mid].get("text")):
                        corrupted_ids.append(mid)
                        all_corrupted_ids.add(mid)
                        if mid not in compiled_mods:
                            compiled_mods[mid] = serialize_mod(
                                mid,
                                mods_db[mid],
                                fam_id,
                                "prefix" if mods_db[mid].get("generation_type") == "prefix" else "suffix",
                                1,
                                "corrupted",
                                spec.slug,
                                weights,
                            )

        # Group bases in this tag group by their exact tag set (for desecrated matching)
        for bid in sorted(set(raw_base_ids)):
            b = base_items[bid]
            b_tags = sorted(set(b.get("tags") or []))
            desec_ids = (
                match_desecrated_mods(set(b_tags), desecrated_mods)
                if spec.supports_desecrated
                else []
            )
            for mid in desec_ids:
                all_desecrated_ids.add(mid)
                if mid not in compiled_mods:
                    m = mods_db[mid]
                    fam_id = (m.get("groups") or [mid])[0]
                    gen = m.get("generation_type")
                    affix_type = "suffix" if gen == "suffix" else "prefix"
                    compiled_mods[mid] = serialize_mod(
                        mid, m, fam_id, affix_type, 1, "desecrated", spec.slug, weights
                    )

            sig = json.dumps(
                {
                    "p": prefix_fams,
                    "s": suffix_fams,
                    "c": sorted(set(corrupted_ids)),
                    "d": desec_ids,
                },
                sort_keys=True,
                separators=(",", ":"),
            )
            if sig not in pools_by_sig:
                pool_key = f"p{len(pools_by_sig)}"
                pools_by_sig[sig] = pool_key
                pools[pool_key] = {
                    "prefix": prefix_fams,
                    "suffix": suffix_fams,
                    "corrupted": sorted(set(corrupted_ids)),
                    "desecrated": desec_ids,
                }
            else:
                pool_key = pools_by_sig[sig]

            implicit_ids: list[str] = []
            for imp_id in b.get("implicits") or []:
                if imp_id in mods_db:
                    implicit_ids.append(imp_id)
                    if imp_id not in implicits_meta:
                        implicits_meta[imp_id] = {
                            "id": imp_id,
                            "statText": clean_markup(mods_db[imp_id].get("text")),
                        }

            bases.append(
                {
                    "id": bid,
                    "name": b.get("name") or bid,
                    "dropLevel": int(b.get("drop_level") or 1),
                    "tags": b_tags,
                    "implicits": implicit_ids,
                    "requirements": compact_requirements(b.get("requirements")),
                    "properties": compact_properties(b.get("properties")),
                    "poolKey": pool_key,
                }
            )

    bases.sort(key=lambda x: (x["dropLevel"], x["name"], x["id"]))

    verified_count = sum(1 for m in compiled_mods.values() if m["weightConfidence"] == "verified")
    estimated_count = sum(1 for m in compiled_mods.values() if m["weightConfidence"] == "estimated")
    missing_count = sum(1 for m in compiled_mods.values() if m["weightConfidence"] == "missing")

    shard: dict[str, Any] = {
        "slug": spec.slug,
        "label": spec.label,
        "category": spec.category,
        "maxPrefixes": spec.max_prefixes,
        "maxSuffixes": spec.max_suffixes,
        "supportsDesecrated": spec.supports_desecrated,
        "supportsCatalyst": spec.supports_catalyst,
        "bases": bases,
        "implicits": implicits_meta,
        "families": families_meta,
        "pools": pools,
        "mods": compiled_mods,
    }

    summary: dict[str, Any] = {
        "slug": spec.slug,
        "label": spec.label,
        "category": spec.category,
        "file": f"classes/{spec.slug}.json",
        "baseCount": len(bases),
        "poolCount": len(pools),
        "prefixFamilyCount": len(all_prefix_fams),
        "suffixFamilyCount": len(all_suffix_fams),
        "corruptedModCount": len(all_corrupted_ids),
        "desecratedModCount": len(all_desecrated_ids),
        "modCount": len(compiled_mods),
        "weightCoverage": {
            "verified": verified_count,
            "estimated": estimated_count,
            "missing": missing_count,
        },
        "maxPrefixes": spec.max_prefixes,
        "maxSuffixes": spec.max_suffixes,
        "supportsDesecrated": spec.supports_desecrated,
        "supportsCatalyst": spec.supports_catalyst,
    }
    return shard, summary


def build_rules_bundle(
    rules_cfg: dict[str, Any],
    base_items: dict[str, Any],
    patch_version: str,
) -> dict[str, Any]:
    """Combine curated patch-gated rules with live Omen and Essence metadata from RePoE."""
    omen_rules: dict[str, Any] = rules_cfg.get("omen_rules") or {}

    omens: list[dict[str, Any]] = []
    for bid, item in sorted(base_items.items()):
        if item.get("item_class") != "Omen" or item.get("release_state") != "released":
            continue
        name = item.get("name") or ""
        meta = omen_rules.get(name, {})
        omens.append(
            {
                "id": bid,
                "name": name,
                "description": clean_markup((item.get("properties") or {}).get("description")),
                "directions": clean_markup((item.get("properties") or {}).get("directions")),
                "appliesTo": meta.get("applies_to"),
                "effect": meta.get("effect"),
                "enabledInPatch": meta.get("enabled_in_patch", True),
            }
        )

    essences: list[dict[str, Any]] = []
    for bid, item in sorted(base_items.items()):
        if item.get("release_state") != "released":
            continue
        name = item.get("name") or ""
        if "Essence of " not in name:
            continue
        desc = clean_markup((item.get("properties") or {}).get("description"))
        if not desc:
            continue
        tier = "normal"
        if name.startswith("Lesser "):
            tier = "lesser"
        elif name.startswith("Greater "):
            tier = "greater"
        elif name.startswith("Perfect "):
            tier = "perfect"
        essences.append(
            {
                "id": bid,
                "name": name,
                "tier": tier,
                "description": desc,
            }
        )

    omens.sort(key=lambda x: x["name"])
    essences.sort(key=lambda x: (x["tier"], x["name"]))

    return {
        "patch": patch_version,
        "rulesPatch": rules_cfg.get("patch"),
        "limits": rules_cfg.get("limits") or {},
        "currencies": rules_cfg.get("currencies") or [],
        "omens": omens,
        "essences": essences,
        "disabledOrRemoved": rules_cfg.get("disabled_or_removed") or [],
    }


def compile_all(
    cache_dir: Path,
    rules_path: Path,
    weights_dir: Path | None,
    output_dir: Path,
    force_fetch: bool = False,
) -> dict[str, Any]:
    fetch_repoe_snapshot(cache_dir, force=force_fetch)

    patch_version = (cache_dir / "version.txt").read_text(encoding="utf-8").strip()
    base_items: dict[str, Any] = json.loads((cache_dir / "base_items.json").read_text(encoding="utf-8"))
    mods_db: dict[str, Any] = json.loads((cache_dir / "mods.json").read_text(encoding="utf-8"))
    mbb: dict[str, Any] = json.loads((cache_dir / "mods_by_base.json").read_text(encoding="utf-8"))
    rules_cfg: dict[str, Any] = yaml.safe_load(rules_path.read_text(encoding="utf-8"))
    weights = WeightOverlay(weights_dir)

    desecrated_mods: list[tuple[str, dict[str, Any]]] = [
        (mid, mod)
        for mid, mod in mods_db.items()
        if mod.get("domain") == "desecrated"
        and mod.get("generation_type") in ("prefix", "suffix")
        and clean_markup(mod.get("text"))
    ]

    classes_out = output_dir / "classes"
    classes_out.mkdir(parents=True, exist_ok=True)

    summaries: list[dict[str, Any]] = []
    total_bases = 0
    total_mods = 0
    total_gzip_bytes = 0

    for spec in CRAFTABLE_ITEM_CLASSES:
        mbb_class = mbb.get(spec.repoe_key)
        if not mbb_class:
            continue
        shard, summary = build_class_shard(
            spec, mbb_class, base_items, mods_db, desecrated_mods, weights
        )
        encoded = json.dumps(shard, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        gz_bytes = len(gzip.compress(encoded, compresslevel=6))
        summary["bytes"] = len(encoded)
        summary["gzipBytes"] = gz_bytes

        (classes_out / f"{spec.slug}.json").write_bytes(encoded)
        summaries.append(summary)
        total_bases += summary["baseCount"]
        total_mods += summary["modCount"]
        total_gzip_bytes += gz_bytes

    rules_bundle = build_rules_bundle(rules_cfg, base_items, patch_version)
    rules_bytes = json.dumps(rules_bundle, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    (output_dir / "rules.json").write_bytes(rules_bytes)

    manifest: dict[str, Any] = {
        "schemaVersion": 1,
        "patch": patch_version,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "gameData": {
                "name": "repoe-fork/poe2",
                "url": "https://github.com/repoe-fork/poe2",
                "patch": patch_version,
            },
            "weights": {
                "loadedOverlays": weights.loaded_files,
                "note": (
                    "GGG removed mod spawn weights from PoE2 game files; "
                    "mods without an overlay entry use a uniform fallback "
                    "marked weightConfidence='missing'."
                ),
            },
        },
        "totals": {
            "classCount": len(summaries),
            "baseCount": total_bases,
            "classModEntries": total_mods,
            "totalShardsGzipBytes": total_gzip_bytes,
            "omenCount": len(rules_bundle["omens"]),
            "essenceCount": len(rules_bundle["essences"]),
            "currencyCount": len(rules_bundle["currencies"]),
        },
        "categories": list(CATEGORY_ORDER),
        "classes": summaries,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Build poe2craftsim static data shards")
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/repoe"))
    parser.add_argument("--rules", type=Path, default=Path("rules/crafting_rules.yaml"))
    parser.add_argument("--weights-dir", type=Path, default=Path("weights"))
    parser.add_argument("--output-dir", type=Path, default=Path("../apps/web/public/data"))
    parser.add_argument("--force-fetch", action="store_true")
    args = parser.parse_args()

    manifest = compile_all(
        cache_dir=args.cache_dir,
        rules_path=args.rules,
        weights_dir=args.weights_dir,
        output_dir=args.output_dir,
        force_fetch=args.force_fetch,
    )
    t = manifest["totals"]
    print(
        f"Compiled patch {manifest['patch']}: {t['classCount']} classes, "
        f"{t['baseCount']} bases, {t['omenCount']} omens, {t['essenceCount']} essences, "
        f"{t['totalShardsGzipBytes'] / 1024:.1f} KiB gzipped across all shards."
    )


if __name__ == "__main__":
    main()
