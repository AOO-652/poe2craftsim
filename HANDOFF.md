# Session Handoff & Maintainer Log (`HANDOFF.md`)

> **Rule:** Update this file at the end of every phase, PR, or session so the next agent session can resume immediately after any token/context reset.

**Last updated:** `2026-12-24`  
**Repository:** `AOO-652/poe2craftsim` (**PUBLIC**)  
**Current PoE2 Data Patch:** `1.0.1.2.2` (from `repoe-fork/poe2`, branch `master`)

---

## 1. Current State & Open PR Stack

Merge in order:
1. **PR #1** — `chore/env-setup-scaffold` → `main`  
   Phase 0 monorepo scaffold (`apps/web`, `packages/engine`, `pipeline`), lockfiles, and `.agents/environment.json`.
2. **PR #2** — `feat/phase1-etl-all-items` → `chore/env-setup-scaffold`  
   Phase 1 ETL pipeline compiling **all 38 craftable PoE2 item classes** (`1,119` released bases, `50` Omens, `83` Essences) into `331.6 KiB` gzipped static JSON shards under `apps/web/public/data/`.
3. **PR #3** — `chore/maintenance-automation` → `feat/phase1-etl-all-items` *(this branch)*  
   CI workflow, automated daily RePoE data refresh PR workflow, `poe2-check-update`, contributor/issue templates, maintainer skill, and this `HANDOFF.md`.

**Open community PRs / issues:** None yet (checked `2026-12-24`).

**Verified status on latest branch:**
- `pnpm pipeline:build` — ✅ (`38` classes, `1,119` bases, `50` omens, `83` essences, `331.6 KiB` gz)
- `pnpm pipeline:test` — ✅ (6/6 pytest tests passing including full 38-shard integrity & `check_update`)
- `pnpm typecheck` — ✅
- `pnpm test` — ✅ (2/2 engine Vitest tests passing)
- `pnpm build` — ✅ (Vite production bundle)

---

## 2. Next Session Checklist (In Order)

### A. Routine Maintainer Check (Start of every session)
1. Check open PRs and issues on GitHub:
   ```bash
   gh pr list --state open
   gh issue list --state open
   ```
   Review any community bug fixes, feature requests, or automated data-refresh PRs first.
2. Check if upstream `repoe-fork/poe2` bumped `version.txt`:
   ```bash
   uv run --directory pipeline poe2-check-update
   ```
   If `update_available: true`, run `uv run --directory pipeline poe2-build-shards --force-fetch`, verify `pipeline/rules/crafting_rules.yaml` for patch changes, run all tests/builds, and open/merge the refresh PR.

### B. Next Engineering Tasks (Phase 2 — Core Engine & Workbench UI)
1. **Seed real mod spawn-weight overlay** in `pipeline/weights/` (see `pipeline/weights/README.md`) from community reverse-engineered weights (PoE2DB `weightings` / Prohibited Library) so odds switch from `missing` (uniform fallback) to `verified` / `estimated`.
2. **Build `@poe2craftsim/engine` core modules** (`packages/engine/src/`):
   - `pool.ts` — conditional eligible mod pool filtering (open P/S slots, `modLevel <= itemLevel`, tiered currency `min_mod_level` floor, family mutual exclusion, tag blocking, Catalyst quality scaling, Crafted/Desecrated caps).
   - `actions.ts` — apply Transmute/Aug/Regal/Exalt/Chaos (N/G/P), Essences (Lesser/Normal/Greater/Perfect), Annulment, Fracturing Orb, Desecration bones, Catalysts, Vaal Orb, and active Omens (16 mapped in `rules.json`).
   - `odds.ts` — exact closed-form single-step odds (family-grouped & tier-expanded), double Exalt (`Omen of Greater Exaltation`) sequential conditional odds, and 3-draw without-replacement Well of Souls unveil math (plus `Omen of Abyssal Echoes` reroll).
   - `recovery.ts` — **Unwanted Mod Recovery Advisor** ranking Annul, Sinistral/Dextral Annulment, `Omen of Light`, `Omen of Whittling` (with lowest-`modLevel` trap warnings!), Sinistral/Dextral Erasure, Perfect Essence + Crystallisation, Fracture & Recover, and Sunk-Cost Restart.
   - `parser.ts` — PoE2 clipboard (`Ctrl+C` / `Ctrl+Alt+C`) item text parser matched against loaded class shard.
   - Unit + statistical tests under `packages/engine/tests/`.
3. **Build the 4-column crafting workbench UI** in `apps/web/src/`:
   - Look up `modern-web-guidance` and `web-app-development` skills first!
   - Left: All 38-class selector + base picker + iLvl slider + Ctrl+C paste import + Target Mod wishlist.
   - Center-Top: Authentic PoE2 item tooltip with `Fractured`/`Crafted`/`Desecrated` badges, `T1`-best tier labels, `modLevel` Whittling target highlight, Undo/Redo/Branch history (Zustand).
   - Center-Bottom: Currency/Omen controls (warning on traps like Greater + Catalysing Exaltation), Apply Roll, and Exact Odds Breakdown table.
   - Right: Step-by-Step Guide + **Unwanted Mod Recovery Advisor**.

### C. Later Phases
- **Phase 3:** Live economy price adapter (`poe2scout` / `poe.ninja`, cached fallback normalized to Exalted Orb) + Web Worker Monte Carlo planner (p50/p80/p95).
- **Phase 4:** Curated recipe library, shareable craft snapshot URLs, mobile responsive tabs, accessibility audit.

---

## 3. Known Gotchas & Design Rules

- **Spawn weights are NOT in PoE2 client files:** `repoe-fork/poe2` outputs `weight: 1` as a boolean eligibility marker. Never assume `1` is a real relative weight; always rely on `pipeline/weights/` overlays and keep `weightConfidence` transparent.
- **Inverted tiers:** In PoE2, **Tier 1 (`displayTier: 1`) is the best** (highest `modLevel`).
- **`Omen of Whittling` uses `modLevel`, NOT `displayTier`.** Always warn about low-`modLevel` valuable mods and ties.
- **Separate natural vs. corrupted mods:** Some corrupted mods share a `familyId` with natural mods (e.g. `MovementVelocity`), so always check `source === "natural"`.
- **Single Crafted + Single Desecrated limits:** Max 1 Crafted mod (Essence) and normally max 1 Desecrated mod (`Omen of Putrefaction` exception).
- **Blocked/removed mechanics:** Keep `Homogenising Omens`, `Scouring Orb`, and `Crafting Bench` disabled in `pipeline/rules/crafting_rules.yaml` unless a future patch re-adds them.
- **Before creating PRs / merging:** Never leave `HANDOFF.md` stale!
