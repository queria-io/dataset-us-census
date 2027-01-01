# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python prepare_roads.py  # 全国の道路データを取得
uv run python -c "import main; main.fetch()"
uv run dbt build --profiles-dir ci   # 公開しないビルド
scripts/build.sh                     # ビルドして Queria に公開する
```

取得するファイルは合わせて約 6 GB です。このうち約 1.1 GB は LODES の州ごとのファイルです。

## 表を足す

1. `pipelines/census.py` の `TABLES` に表 ID を足す
2. `tools/labels_ja.py` に題名・対象・項目名の日本語を足す
3. 取得してから `uv run python tools/generate_acs.py` を実行し、できたモデルと説明をコミットする

`models/acs/` の表ごとのファイルと `macros/acs_tables.sql` は生成したものなので、手で直しません。項目名の訳が足りないと生成が止まります。

## 次の年の推計に替える

5 年推計は年に 1 回公表されます。`pipelines/census.py` の `YEAR` のほか、モデルとマクロに書いた期間と URL、`tools/labels_ja.py` のドルの基準年と上限・下限の値、説明の年を直し、生成し直します。サフォーク郡の欠けが直っていれば、`tests/total_population_adds_up.sql` の除外と説明の注意書きも消します。

## 次の年の LODES に替える

LODES は年に 1 回、おもに秋から冬に公表されます。`pipelines/lodes.py` の `YEAR` と、新しい年がまだ無い州を書く `LAST_YEARS` を直します。`tests/commuting_flows_match_jobs.sql` の除外する州と、README・`datapackage.json`・`models/employment/mart/` の説明に書いた年も直します。

## Reference releases

Run `python -c "from pathlib import Path; from pipelines.references import fetch_all; fetch_all(Path.cwd())"`
to stage the Gazetteer and ZIP Code Business Patterns inputs separately.
Set `CENSUS_REFERENCE_CACHE` to an offline directory of ZIPs named after the
keys in `pipelines/references.json`. Source checksums, archive members and
counts must agree. Review the snapshot dates, terms, metadata and tests
when updating the release. Then run
`dbt build --profiles-dir ci --select 'gazetteer_*' 'zbp_*'`.
LODES は年に 1 回、おもに秋から冬に公表されます。`pipelines/lodes.py` の `YEAR` と、新しい年がまだ無い州を書く `LAST_YEARS` を直します。`tests/commuting_flows_match_jobs.sql` の除外する州と、README・`datapackage.json`・`models/employment/mart/` の説明に書いた年も直します。

## TIGER address features

Run `uv run python prepare_roads.py` once in a fresh checkout before
`main.py`. The shared sync workflow runs it before requesting the catalog
token. The 3,226 ZIPs total 2.79 GB. Serial requests are spaced by at least
one second, so allow over an hour. HTTP 403 and 429 stop the run.
For an offline build, point `CENSUS_TIGER_CACHE` at a complete directory of
`NNNNN.zip` files. Both paths verify the same Census ZIP digests before
DuckDB opens them. The CI build checks a sample and uses synthetic roads
for numeric side tests.

Review `tiger2026.csv` with every update. It pins county codes, record
counts, SHA-256 digests and original retrieval timestamps. Review coverage,
source terms, the URL template and totals together. Never silently skip a
newly missing county. Run a fresh build after a change. Before dbt runs,
`main.py` verifies the inventory and all staged Parquet hashes against
`data/tiger.json`. Output Parquet encoding may vary across DuckDB releases.
