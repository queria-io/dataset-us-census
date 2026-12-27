"""米国国勢調査局の LODES 8（職場と住まいの場所ごとの仕事の数）を州ごとのファイルで取得する。

- xwalk: census block から郡・tract・市や町などへの対応
- wac: 職場がある block ごとの仕事の数。rac: 働く人が住む block ごとの仕事の数
- od: 住む block と職場の block の組ごとの仕事の数。職場の州ごとに、main は同じ州に住む人、aux はほかの州に住む人
"""

import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shared.fetch import download

USER_AGENT = "dataset-us-census"
LODES = "https://lehd.ces.census.gov/data/lodes/LODES8"
YEAR = 2024

# 職場の側のファイルが YEAR まで公表されていない州と、その州で最も新しい年
LAST_YEARS = {"ak": 2016, "mi": 2021}

STATES = (
    "al ak az ar ca co ct de dc fl ga hi id il in ia ks ky la me md ma mi mn ms mo mt ne nv nh nj nm ny nc nd "
    "oh ok or pa ri sc sd tn tx ut vt va wa wv wi wy"
).split()


def files(state: str) -> list[tuple[str, str]]:
    """(種類, 州のディレクトリの下のパス) を返す。"""
    year = LAST_YEARS.get(state, YEAR)
    return [
        ("xwalk", f"{state}_xwalk.csv.gz"),
        ("wac", f"wac/{state}_wac_S000_JT00_{year}.csv.gz"),
        ("rac", f"rac/{state}_rac_S000_JT00_{year}.csv.gz"),
        ("od", f"od/{state}_od_main_JT00_{year}.csv.gz"),
        ("od", f"od/{state}_od_aux_JT00_{year}.csv.gz"),
    ]


def sources(out: Path) -> list[tuple[str, Path]]:
    return [
        (f"{LODES}/{state}/{path}", out / "lodes" / kind / Path(path).name)
        for state in STATES
        for kind, path in files(state)
    ]


def fetch_one(source: tuple[str, Path]) -> None:
    url, path = source
    path.parent.mkdir(parents=True, exist_ok=True)
    logging.info("%s %d bytes", url, download(url, path, user_agent=USER_AGENT))


def fetch_all(out: Path) -> None:
    targets = sources(out)
    # モデルはディレクトリの中のファイルをすべて読む。前の年のファイルが残っていると仕事を二重に数える
    for old in set((out / "lodes").glob("*/*.csv.gz")) - {path for _, path in targets}:
        old.unlink()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch_one, targets))
