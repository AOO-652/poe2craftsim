# Contributing to poe2craftsim

Thanks for helping improve **poe2craftsim**! This repository is public and actively maintained.

## Development Setup

```bash
pnpm install
uv sync --directory pipeline
```

## Common Commands

```bash
pnpm dev             # Start Vite dev server
pnpm typecheck       # Typecheck engine & web packages
pnpm test            # Run Vitest unit tests
pnpm build           # Build engine & web production bundle
pnpm pipeline:build  # Rebuild all 38 item-class JSON shards from RePoE
pnpm pipeline:test   # Run Python ETL & full shard integrity tests
```

## Pull Request Guidelines

- Run `pnpm typecheck && pnpm test && pnpm build && pnpm pipeline:test` locally before opening a PR.
- **Data/mechanic changes:** Include the PoE2 patch number and a verifiable source (e.g., `repoe-fork/poe2`, PoE2DB, PoE2 Wiki, Maxroll, or in-game tooltip screenshot).
- **Crafting rules:** Put mechanics updates in `pipeline/rules/crafting_rules.yaml` with `enabled_in_patch` rather than scattering constants across UI components.
- **Mod weights:** Put verified community weights in `pipeline/weights/` following `pipeline/weights/README.md`.
- **Automated data refreshes:** Handled daily by `.github/workflows/refresh-data.yml` — no manual shard edits needed unless fixing an ETL bug.
