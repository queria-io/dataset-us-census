"""米国国勢調査局の ACS 5 年推計（2020〜2024 年）と、同じ区割りの境界を取得する。

- ACS: 表ごとに 1 ファイル（`|` 区切り）。地域の一覧（Geos）と項目の一覧（Table Shells）も同じ場所にある
- 境界: Cartographic Boundary Files の 2024 年版。郵便番号区域（ZCTA）は 2020 年版にだけある
"""

import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shared.fetch import download

USER_AGENT = "dataset-us-census"
YEAR = 2024
ACS = f"https://www2.census.gov/programs-surveys/acs/summary_file/{YEAR}/table-based-SF"
GEO = "https://www2.census.gov/geo/tiger"

# 主要な表。足すときはここに ID を書き、tools/generate_acs.py を実行する
TABLES = (
    "B01001 B01002 B01003 B03002 B05002 B07003 B08301 B08303 B11001 B15003 B17001 B19001 B19013 "
    "B19083 B19301 B23025 B25001 B25002 B25003 B25010 B25044 B25064 B25070 B25077 B27010 B28002"
).split()

BOUNDARIES = {
    "nation": f"{GEO}/GENZ{YEAR}/shp/cb_{YEAR}_us_nation_5m.zip",
    **{
        level: f"{GEO}/GENZ{YEAR}/shp/cb_{YEAR}_us_{level}_500k.zip"
        for level in ("state", "county", "tract", "bg", "place", "cbsa")
    },
    "zcta": f"{GEO}/GENZ2020/shp/cb_2020_us_zcta520_500k.zip",
}


def sources(out: Path) -> list[tuple[str, Path]]:
    return [
        (f"{ACS}/documentation/Geos{YEAR}5YR.txt", out / "acs" / "areas.txt"),
        (f"{ACS}/documentation/ACS{YEAR}5YR_Table_Shells.txt", out / "acs" / "table_shells.txt"),
        *((f"{ACS}/data/5YRData/acsdt5y{YEAR}-{t.lower()}.dat", out / "acs" / f"{t.lower()}.dat") for t in TABLES),
        *((url, out / "boundaries" / f"{level}.zip") for level, url in BOUNDARIES.items()),
    ]


def fetch_one(source: tuple[str, Path]) -> None:
    url, path = source
    path.parent.mkdir(parents=True, exist_ok=True)
    size = download(url, path, user_agent=USER_AGENT)
    logging.info("%s %d bytes", url, size)


def fetch_all(out: Path) -> None:
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch_one, sources(out)))
