# poe2craftsim

Web-based **Path of Exile 2 (1.0+)** crafting simulator, exact probability calculator, step-by-step crafting guide, and unwanted-mod recovery advisor.

## Architecture

- **`apps/web`** — Static SPA built with Vite, React 19, TypeScript, Tailwind CSS v4, and Zustand. Lazy-loads compact per-item-class JSON shards.
- **`packages/engine`** — Pure TypeScript crafting rules engine, conditional mod pool calculator, exact single-step odds (incl. Well of Souls 3-draw unveil), PoE2 clipboard parser (`Ctrl+C` / `Ctrl+Alt+C`), Monte Carlo runner, and unwanted-mod recovery advisor.
- **`pipeline`** — Python 3.12 + `uv` ETL pipeline that merges `repoe-fork/poe2` game exports (`base_items`, `mods`, `mods_by_base`, `augments`, `tags`, `stat_translations`), community mod-weight overlays (PoE2DB / Prohibited Library), and patch-gated crafting rules into compact JSON shards under `apps/web/public/data/`.

## Initial MVP Item Slots

1. Boots
2. Rings
3. Amulets
4. Body Armour
5. Bows

## Quickstart

```bash
# Install Node + Python dependencies
pnpm install
uv sync --directory pipeline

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
