"""Validate every partition against the frozen release before dbt runs."""

import hashlib
import json
from pathlib import Path


def validate():
    kind = Path("input-kind").read_text().strip()
    manifest = json.loads(Path("release.json").read_text())
    if manifest["kind"] != kind or not manifest["parts"]:
        raise ValueError("Wrong or empty release")
    if kind != "usa_structures" and set(manifest["parts"]) != set(
        json.loads(Path("regions.json").read_text())
    ):
        raise ValueError("Release region list does not match catalog scope")
    canonical = json.dumps(manifest, sort_keys=True, separators=(",", ":"))
    if hashlib.sha256(canonical.encode()).hexdigest() != Path("release.sha256").read_text().strip():
        raise ValueError("Unreviewed road release")
    paths = {p.stem: p for p in (Path("data") / kind).glob("*.parquet")}
    if set(paths) != set(manifest["parts"]):
        raise ValueError("Incomplete or stale release")
    for code, path in paths.items():
        item = manifest["parts"][code]
        with path.open("rb") as f:
            if (
                path.stat().st_size != item["bytes"]
                or hashlib.file_digest(f, "sha256").hexdigest() != item["sha256"]
            ):
                raise ValueError("Partition mismatch")
