"""Generate synthetic road sides for the local Census pull-request check."""

import os
from pathlib import Path

import duckdb

if os.getenv("FDL_WORKING") or Path("data/tiger.json").exists():
    raise SystemExit("Refusing to mix a test feature with catalog inputs")
folder = Path("data/tiger")
folder.mkdir(parents=True, exist_ok=False)
# WKB for a two-vertex line. This is not an address or an actual road.
with duckdb.connect(config={"memory_limit": "256MB"}) as db:
    db.execute("""
        copy (select '00000' county_code, i::bigint source_record,
            '1' edge_id, '1' linear_id, if(i=3, NULL, 'Test') street_name, 'S1400' road_class,
            '0042' left_start, '0002' left_end,
            if(i=1, '3', '3A') right_start, '9' right_end,
            null::varchar left_zip, null::varchar right_zip,
            null::varchar left_parity, null::varchar right_parity,
            from_hex('01020000000200000000000000000000000000000000000000000000000000F03F000000000000F03F') geometry,
            repeat('0',64) source_sha256,'https://example.org/' source_url,
            timestamptz '2000-01-01 00:00:00+00' retrieved_at from range(1,4) as t(i))
            to 'data/tiger/00000.parquet' (format parquet)
    """)
