"""米国国勢調査局（U.S. Census Bureau）のデータパイプライン。

1. census: ACS 5 年推計の表・地域の一覧・項目の一覧と、境界のシェープファイルを取得して data/ に書く
2. lodes: 職場と住まいの場所ごとの仕事の数を州ごとのファイルで取得して data/ に書く
3. dbt: dbt ビルド
"""

import logging
from pathlib import Path

from dbt.cli.main import dbtRunner

from pipelines import census, lodes, references

logging.basicConfig(level=logging.INFO, format="%(message)s")


def dbt_build():
    dbt = dbtRunner()
    for command in (["deps"], ["build"], ["docs", "generate"]):
        if not dbt.invoke(command).success:
            raise SystemExit(f"dbt {' '.join(command)} failed")


def fetch():
    references.fetch_all(Path.cwd())
    census.fetch_all(Path("data"))
    lodes.fetch_all(Path("data"))


def main():
    from validate_inputs import validate
    validate()
    fetch()
    dbt_build()


if __name__ == "__main__":
    main()
