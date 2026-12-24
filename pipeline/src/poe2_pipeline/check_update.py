"""Check whether repoe-fork/poe2 has published a newer patch than manifest.json."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import httpx

from poe2_pipeline.fetch import BASE_RAW_URL


def fetch_remote_version(timeout: float = 15.0) -> str:
    url = f"{BASE_RAW_URL}/version.txt"
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        resp = client.get(url)
        resp.raise_for_status()
        return resp.text.strip()


def read_local_version(manifest_path: Path) -> str | None:
    if not manifest_path.exists():
        return None
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    patch = data.get("patch")
    return str(patch).strip() if patch else None


def check_for_update(
    manifest_path: Path,
    remote_version: str | None = None,
) -> dict[str, str | bool | None]:
    current = read_local_version(manifest_path)
    latest = remote_version if remote_version is not None else fetch_remote_version()
    return {
        "current": current,
        "latest": latest,
        "update_available": current != latest,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Check for upstream repoe-fork/poe2 updates")
    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path("../apps/web/public/data/manifest.json"),
    )
    parser.add_argument(
        "--github-output",
        type=Path,
        default=None,
        help="Optional path to $GITHUB_OUTPUT file to write key=value outputs",
    )
    args = parser.parse_args()

    result = check_for_update(args.manifest)
    print(json.dumps(result))

    if args.github_output is not None:
        lines = [
            f"current={result['current'] or ''}",
            f"latest={result['latest'] or ''}",
            f"update_available={'true' if result['update_available'] else 'false'}",
        ]
        with args.github_output.open("a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
