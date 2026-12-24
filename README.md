# poe2craftsim

Web-based **Path of Exile 2 (1.0+)** crafting simulator, exact probability calculator, step-by-step crafting guide, and unwanted-mod recovery advisor.

## Architecture

- **`apps/web`** — Static SPA built with Vite, React 19, TypeScript, Tailwind CSS v4, and Zustand. Lazy-loads compact per-item-class JSON shards.
- **`packages/engine`** — Pure TypeScript crafting rules engine, conditional mod pool calculator, exact single-step odds (incl. Well of Souls 3-draw unveil), PoE2 clipboard parser (`Ctrl+C` / `Ctrl+Alt+C`), Monte Carlo runner, and unwanted-mod recovery advisor.
- **`pipeline`** — Python 3.12 + `uv` ETL pipeline that merges `repoe-fork/poe2` game exports (`base_items`, `mods`, `mods_by_base`, `augments`, `tags`, `stat_translations`), community mod-weight overlays (PoE2DB / Prohibited Library), and patch-gated crafting rules into compact JSON shards under `apps/web/public/data/`.

## Coverage (PoE2 `1.0.1.2.2`)

All **38 craftable PoE2 item classes** (**1,119 released bases**, **50 Omens**, **83 Essences**) compiled into **~332 KiB gzipped** total across lazy-loaded per-class shards:

- **One-Hand Weapons:** Claws, Daggers, Flails, One Hand Axes, One Hand Maces, One Hand Swords, Sceptres, Spears, Wands
- **Two-Hand Weapons:** Bows, Crossbows, Quarterstaves, Staves, Talismans, Two Hand Axes, Two Hand Maces, Two Hand Swords
- **Off-Hand:** Bucklers, Crest Shields, Foci, Quivers, Targes, Tower Shields
- **Armour:** Body Armours, Boots, Gloves, Helmets
- **Jewellery:** Amulets, Belts, Rings
- **Jewels & Flasks:** Jewels, Life Flasks, Mana Flasks, Charms
- **Endgame:** Waystones, Precursor Tablets, Relics, Expedition Logbooks

## Quickstart

```bash
# Install Node + Python dependencies
pnpm install
uv sync --directory pipeline

# Fetch RePoE snapshot & compile all item-class JSON shards
pnpm pipeline:build

# Run tests & build
pnpm typecheck
pnpm test
pnpm build
pnpm pipeline:test

# Start local dev server
pnpm dev
```

## Environment Setup

This repository includes [`.agents/environment.json`](.agents/environment.json) so remote cloud development environments automatically install Node (`pnpm`) and Python (`uv`) dependencies on boot.
