"""Stage only the four fixed Census releases. Do not follow rolling URLs."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

here = Path(__file__).resolve().parent


def stage(folder, cache):
    dest = folder / "data" / "reference"
    dest.mkdir(parents=True, exist_ok=True)
    for key, m in json.loads((here / "references.json").read_text()).items():
        path = cache / (key + ".zip")
        if hashlib.sha256(path.read_bytes()).hexdigest() != m["sha256"]:
            raise ValueError("Review changed Census input: " + key)
        with zipfile.ZipFile(path) as z:
            if z.namelist() != [m["member"]]:
                raise ValueError("Unexpected source layout")
            text = z.read(m["member"]).decode(m["encoding"])
        if len(text.splitlines()) != 1 + m["rows"]:
            raise ValueError("Source count changed")
        (dest / (key + ".txt")).write_text(text)
        (dest / (key + ".json")).write_text(json.dumps([m]))


if __name__ == "__main__":
    stage(Path.cwd(), Path(sys.argv[1]))


def fetch_all(folder):
    """Use verified cached archives when present, or fetch the pinned ZIPs."""
    import os
    import time
    from shared.fetch import download

    if "CENSUS_REFERENCE_CACHE" in os.environ:
        stage(folder, Path(os.environ["CENSUS_REFERENCE_CACHE"]))
        return
    cache = folder / "data" / "reference_archives"
    cache.mkdir(parents=True, exist_ok=True)
    for key, receipt in json.loads((here / "references.json").read_text()).items():
        path = cache / (key + ".zip")
        if not path.exists():
            time.sleep(1.2)
            download(receipt["url"], path, user_agent="dataset-us-census", retries=0)
        if hashlib.sha256(path.read_bytes()).hexdigest() != receipt["sha256"]:
            raise ValueError("Review changed Census input: " + key)
    stage(folder, cache)
