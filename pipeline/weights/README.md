# Modifier Spawn-Weight Overlays

GGG removed modifier spawn weights from Path of Exile 2 client files (`.datc64`), so `repoe-fork/poe2` exports `weight: 1` strictly as a boolean eligibility marker.

Drop community-verified weight files (e.g., exported from PoE2DB `weightings` or Prohibited Library spreadsheets) as `*.json` in this directory using this schema:

```json
{
  "source": "poe2db_weightings_1.0",
  "confidence": "verified",
  "item_class": "boots",
  "weights": {
    "IncreasedLife1": 1000,
    "MovementVelocity1": { "weight": 500, "confidence": "estimated" }
  }
}
```

- `item_class` (optional): restrict weights to a single class slug (matches `classes.py`). Omit to apply globally by `mod_id`.
- `confidence`: `"verified"` | `"estimated"`.
- Any mod without an overlay entry falls back to uniform weight `1000` with `weightConfidence: "missing"` so the UI transparently flags it.
