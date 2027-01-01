"""Project pinned Census ZIPs into one Parquet file per county before dbt."""

import csv
import hashlib
import json
import os
import re
import tempfile
import time
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError

import duckdb

INVENTORY = Path(__file__).with_name("tiger2026.csv")
BASE = "https://www2.census.gov/geo/tiger/TIGER2026/ADDRFEAT/"


def inventory():
    with INVENTORY.open() as stream:
        rows = list(csv.DictReader(stream))
    parts = {row["county"]: row for row in rows}
    if len(parts) != len(rows) or len(parts) != 3226 or "30005" in parts:
        raise ValueError("Review TIGER county coverage")
    if sum(int(row["rows"]) for row in rows) != 23313011:
        raise ValueError("Review TIGER record count")
    for code, row in parts.items():
        if not re.fullmatch("[0-9]{5}", code) or not re.fullmatch(
            "[0-9a-f]{64}", row["sha256"]
        ):
            raise ValueError("Invalid TIGER receipt")
    return parts


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def project(db, source, dest, row):
    code = row["county"]
    if digest(source) != row["sha256"]:
        raise ValueError(f"Review changed Census ZIP for {code}")
    # Shapefile feature IDs start at zero. Keep the original one-based ordinal.
    db.execute(
        """
        copy (
            select ?::varchar as county_code, OGC_FID + 1 as source_record,
                   TLID::varchar as edge_id, LINEARID as linear_id,
                   FULLNAME as street_name, ROAD_MTFCC as road_class,
                   LFROMHN as left_start, LTOHN as left_end,
                   RFROMHN as right_start, RTOHN as right_end,
                   ZIPL as left_zip, ZIPR as right_zip,
                   PARITYL as left_parity, PARITYR as right_parity,
                   st_aswkb(geom)::blob as geometry, ? as source_sha256,
                   ? as source_url, ?::timestamptz as retrieved_at
            from st_read(?)
        ) to ? (format parquet, compression zstd)
    """,
        [
            code,
            row["sha256"],
            BASE + f"tl_2026_{code}_addrfeat.zip",
            row["retrieved_at"],
            "/vsizip/" + str(source.resolve()),
            str(dest),
        ],
    )
    count = db.execute("select count(*) from read_parquet(?)", [str(dest)]).fetchone()[
        0
    ]
    if count != int(row["rows"]):
        raise ValueError(f"Unexpected record count for {code}")


def validate():
    manifest = json.loads(Path("data/tiger.json").read_text())
    if manifest["inventory"] != digest(INVENTORY):
        raise ValueError("Rebuild TIGER for the current inventory")
    receipts = manifest["parts"]
    paths = {p.stem: p for p in Path("data/tiger").glob("*.parquet")}
    if paths.keys() != inventory().keys() or paths.keys() != receipts.keys():
        raise ValueError("Incomplete or stale TIGER inputs")
    for code, path in paths.items():
        if receipts[code] != digest(path):
            raise ValueError(f"Changed TIGER projection for {code}")


def fetch_zip(code, source):
    from shared.fetch import download

    for delay in (1.05, 5, 20):
        time.sleep(delay)
        try:
            download(
                BASE + f"tl_2026_{code}_addrfeat.zip",
                source,
                user_agent="dataset-us-census",
                timeout=120,
                retries=0,
            )
            return
        except (OSError, HTTPException) as error:
            if delay == 20 or (isinstance(error, HTTPError) and error.code < 500):
                raise


def prepare():
    target = Path("data/tiger")
    manifest = Path("data/tiger.json")
    if target.exists() or manifest.exists():
        raise ValueError("Use a clean TIGER staging directory")
    target.parent.mkdir(exist_ok=True)
    cache = os.getenv("CENSUS_TIGER_CACHE")
    receipts = {}
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp, duckdb.connect() as db:
        if not db.execute(
            "select installed from duckdb_extensions() where extension_name='spatial'"
        ).fetchone()[0]:
            db.execute("install spatial")
        db.execute("load spatial; set threads=1")
        folder = Path(tmp) / "tiger"
        folder.mkdir()
        for i, (code, row) in enumerate(inventory().items(), 1):
            if cache:
                source = Path(cache) / f"{code}.zip"
            else:
                source = Path(tmp) / f"{code}.zip"
                fetch_zip(code, source)
            dest = folder / f"{code}.parquet"
            project(db, source, dest, row)
            receipts[code] = digest(dest)
            if not cache:
                source.unlink()
            if i % 100 == 0:
                print(f"Prepared {i} counties", flush=True)
        folder.rename(target)
        manifest.write_text(
            json.dumps(
                {"inventory": digest(INVENTORY), "parts": receipts}, sort_keys=True
            )
        )


if __name__ == "__main__":
    prepare()
