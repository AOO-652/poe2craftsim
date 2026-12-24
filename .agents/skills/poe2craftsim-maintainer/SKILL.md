---
name: poe2craftsim-maintainer
description: Ongoing maintenance workflow for AOO-652/poe2craftsim — reviewing public PRs/issues, running automated RePoE data refreshes, verifying tests/builds, and keeping HANDOFF.md up to date across sessions.
---

# poe2craftsim Maintainer Workflow

This repository is **public** and agent-maintained. Follow this checklist at the start and end of every session.

## 1. Start of Session
1. Read `HANDOFF.md` in the repository root to pick up exact state, open PR stack, and prioritized TODOs.
2. Check open GitHub PRs and issues (including automated `data-refresh` PRs and community bug reports):
   ```bash
   gh pr list --state open
   gh issue list --state open
   ```
3. Check whether `repoe-fork/poe2` has a newer patch than `apps/web/public/data/manifest.json`:
   ```bash
   uv run --directory pipeline poe2-check-update
   ```

## 2. Automated Data Refresh (No Human Process)
- GitHub Actions (`.github/workflows/refresh-data.yml`) checks daily at `06:00 UTC` and opens a PR automatically when `version.txt` changes.
- To refresh directly in a session when `update_available` is `true`:
  ```bash
  uv run --directory pipeline poe2-build-shards --force-fetch
  ```
- Inspect any diff in `apps/web/public/data/manifest.json` and `rules.json`, update `pipeline/rules/crafting_rules.yaml` if patch notes changed/removed Omens or currencies, run full verification, and open/update the PR.

## 3. Reviewing Public PRs & Issues
- Verify CI status (`gh pr checks <num>`) and inspect diffs carefully for PoE2 accuracy (remember: Tier 1 = best, `Omen of Whittling` targets lowest `modLevel`, no PoE1 mechanics like Scouring/Bench).
- For bug reports lacking sources, check RePoE exports, PoE2DB, or PoE2 Wiki before changing rules.
- Never commit secrets or bypass CI failures.

## 4. Verification Before Every Commit / PR
```bash
pnpm typecheck && pnpm test && pnpm build && pnpm pipeline:test
```

## 5. End of Session (Required)
- Update **`HANDOFF.md`** with:
  - Current open PRs / merged state
  - Exact patch version & verification results
  - Clear, ordered next-session TODOs (so work resumes seamlessly after any token reset)
