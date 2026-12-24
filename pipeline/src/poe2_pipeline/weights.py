"""Weight overlay loader for PoE2 modifier spawn weights.

Grinding Gear Games removed modifier spawn weights from PoE2 client files,
so RePoE exports weight=1 as a boolean eligibility marker. Community-compiled
weights (e.g. PoE2DB / Prohibited Library) plug into pipeline/weights/*.json
and override the uniform fallback cleanly with explicit provenance tracking.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

WeightConfidence = Literal["verified", "estimated", "missing"]


@dataclass(frozen=True)
class ResolvedWeight:
    weight: int
    confidence: WeightConfidence
    source: str


DEFAULT_UNIFORM_WEIGHT = 1000


class WeightOverlay:
    """Lookup table for mod spawn weights by (item_class_slug, mod_id) or global mod_id."""

    def __init__(self, weights_dir: Path | None = None) -> None:
        self._by_class_mod: dict[tuple[str, str], ResolvedWeight] = {}
        self._by_mod: dict[str, ResolvedWeight] = {}
        self.loaded_files: list[str] = []

        if weights_dir and weights_dir.exists():
            for path in sorted(weights_dir.glob("*.json")):
                self._load_file(path)

    def _load_file(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        source = str(data.get("source", path.stem))
        default_conf: WeightConfidence = data.get("confidence", "verified")
        class_slug = data.get("item_class")

        entries = data.get("weights", {})
        if not isinstance(entries, dict):
            return

        for mod_id, val in entries.items():
            if isinstance(val, dict):
                weight = int(val["weight"])
                conf: WeightConfidence = val.get("confidence", default_conf)
            else:
                weight = int(val)
                conf = default_conf
            resolved = ResolvedWeight(weight=weight, confidence=conf, source=source)
            if class_slug:
                self._by_class_mod[(str(class_slug), str(mod_id))] = resolved
            else:
                self._by_mod[str(mod_id)] = resolved

        self.loaded_files.append(path.name)

    def resolve(self, class_slug: str, mod_id: str) -> ResolvedWeight:
        if (class_slug, mod_id) in self._by_class_mod:
            return self._by_class_mod[(class_slug, mod_id)]
        if mod_id in self._by_mod:
            return self._by_mod[mod_id]
        return ResolvedWeight(
            weight=DEFAULT_UNIFORM_WEIGHT,
            confidence="missing",
            source="uniform_fallback",
        )
