from pathlib import Path
import json

from poe2_pipeline.check_update import check_for_update


def test_check_for_update_detects_patch_change(tmp_path: Path) -> None:
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"patch": "1.0.1.2.2"}), encoding="utf-8")

    same = check_for_update(manifest, remote_version="1.0.1.2.2")
    assert same == {
        "current": "1.0.1.2.2",
        "latest": "1.0.1.2.2",
        "update_available": False,
    }

    newer = check_for_update(manifest, remote_version="1.0.2.0.0")
    assert newer == {
        "current": "1.0.1.2.2",
        "latest": "1.0.2.0.0",
        "update_available": True,
    }


def test_check_for_update_handles_missing_manifest(tmp_path: Path) -> None:
    missing = tmp_path / "missing.json"
    res = check_for_update(missing, remote_version="1.0.1.2.2")
    assert res["current"] is None
    assert res["update_available"] is True
