"""Cached fetcher for repoe-fork/poe2 static JSON exports."""

from __future__ import annotations

from pathlib import Path
import httpx

DEFAULT_BRANCH = "master"
BASE_RAW_URL = f"https://raw.githubusercontent.com/repoe-fork/poe2/{DEFAULT_BRANCH}"

REQUIRED_FILES: dict[str, str] = {
    "version.txt": "version.txt",
    "base_items.json": "data/base_items.json",
    "mods.json": "data/mods.json",
    "mods_by_base.json": "data/mods_by_base.json",
    "tags.json": "data/tags.json",
}


def fetch_repoe_snapshot(cache_dir: Path, force: bool = False) -> Path:
    """Download required RePoE PoE2 files into cache_dir if missing or forced."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    with httpx.Client(timeout=60.0, follow_redirects=True) as client:
        for local_name, remote_path in REQUIRED_FILES.items():
            dest = cache_dir / local_name
            if dest.exists() and not force:
                continue
            url = f"{BASE_RAW_URL}/{remote_path}"
            resp = client.get(url)
            resp.raise_for_status()
            dest.write_bytes(resp.content)
    return cache_dir
