# 米国国勢調査局の地域統計（ACS・LODES）と境界

米国国勢調査局（U.S. Census Bureau）のアメリカン・コミュニティ・サーベイ（ACS）5 年推計（2020〜2024 年）の主要な 26 表、職場と住まいの場所ごとの仕事の数（LODES）、地域の境界です。ACS は全国・州・郡・市や町・都市圏・郵便番号区域・tract・block group の 8 種類の地域ごとに、LODES は全国を除く 7 種類の地域ごとに値を持ちます。

| テーブル | 内容 |
| --- | --- |
| `geography.areas` | 地域の一覧、コード、面積、境界 |
| `acs.variables` | 項目の一覧。どの列が何を表すかを英語名で探す |
| `acs.b01001`・`b01002`・`b01003` | 性別・年齢別の人口、年齢の中央値、総人口 |
| `acs.b03002`・`b05002`・`b07003` | 人種、出生地と市民権、転居 |
| `acs.b08301`・`b08303` | 通勤の手段と時間 |
| `acs.b11001`・`b15003` | 世帯の種類、最終学歴 |
| `acs.b17001`・`b19001`・`b19013`・`b19083`・`b19301` | 貧困、所得階級、世帯所得の中央値、ジニ係数、1 人当たり所得 |
| `acs.b23025`・`b27010`・`b28002` | 就業状態、健康保険、インターネット契約 |
| `acs.b25001`・`b25002`・`b25003`・`b25010`・`b25044` | 住宅の戸数、空き家、持ち家と借家、平均世帯人員、自動車の保有台数 |
| `acs.b25064`・`b25070`・`b25077` | 家賃の中央値、所得に占める家賃の割合、持ち家の価格の中央値 |
| `employment.jobs_by_workplace` | 職場がある地域ごとの仕事の数。年齢・収入・産業・学歴・性別の内訳つき |
| `employment.jobs_by_residence` | 働く人が住む地域ごとの仕事の数。内訳は同じ |
| `employment.commuting_flows_by_county` | 住む郡と職場の郡の組ごとの仕事の数 |

## 読み方

ACS（`acs`）:

- 表と列の名前は配布元の表 ID と変数名です。`B19013_001E` が推計値、`B19013_001M` が 90% の信頼水準の誤差の幅です
- `area_level` で地域の種類を 1 つに絞ってから集計してください
- 5 年間に集めた標本の平均で、ある 1 年の値ではありません
- 全国の値はプエルトリコを含みません
- ニューヨーク州サフォーク郡の tract 14 件と block group 39 件は、配布元のファイルに入っていません

LODES（`employment`）:

- 数えているのは 4 月 1 日に続いていた仕事です。人の数ではありません。自営業者と軍人は入っていません
- 2024 年の値です。アラスカ州は 2016 年、ミシガン州は 2021 年が、職場の側の値の公表されている最後の年です
- 年がそろわないので、全国の行はありません

## 使い方

世帯所得の中央値が高い郡を、誤差の幅と一緒に出す:

```sql
SELECT area_name, "B19013_001E" AS median_household_income, "B19013_001M" AS margin_of_error
FROM us_census.acs.b19013
WHERE area_level = 'county'
ORDER BY median_household_income DESC NULLS LAST
LIMIT 10;
```

ロサンゼルス郡の tract ごとの人口密度を、境界と一緒に出す:

```sql
SELECT a.area_code, p."B01003_001E" / (a.land_area_m2 / 1e6) AS people_per_km2, a.geometry
FROM us_census.geography.areas a
JOIN us_census.acs.b01003 p USING (geo_id)
WHERE a.area_level = 'tract' AND a.county_code = '06037' AND a.land_area_m2 > 0;
```

ロサンゼルス郡へ働きに行く人が多く住む郡を出す:

```sql
SELECT home_county, total_jobs
FROM us_census.employment.commuting_flows_by_county
WHERE work_county_code = '06037'
ORDER BY total_jobs DESC
LIMIT 10;
```

## 出典と利用条件

- 出典: U.S. Census Bureau, [American Community Survey 5-Year Estimates, 2020–2024](https://www.census.gov/programs-surveys/acs/data/summary-file.html)、[Cartographic Boundary Files](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html)（2024 年。郵便番号区域は 2020 年）、[LEHD Origin-Destination Employment Statistics (LODES) 8](https://lehd.ces.census.gov/data/)
- 米国政府の著作物なので著作権はなく、自由に使えます。国勢調査局は、出典として同局を示すよう求めています（[TIGER/Line® Shapefiles 2024 Technical Documentation](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2024/TGRSHP2024_TechDoc.pdf) 1.2）
- 推計値と誤差の幅は公表された数値のままです。値が無いことを表す負の数を NULL に直し、地域の種類とコードの列を加えています。仕事の数は、census block ごとに公表された値を地域ごとに合計しています
- TIGER/Line® は米国国勢調査局の登録商標です。このデータセットは同局が作成・承認したものではありません

## ライセンス

このリポジトリのコードのライセンスは [MIT](LICENSE.md) です。データには適用されません。データの利用条件は、出典の説明を確認してください。

## Gazetteer and ZIP Code Business Patterns

The 2025 Gazetteer tables contain places, county subdivisions and ZIP Code
Tabulation Areas (ZCTAs). Their internal points represent statistical areas.
The 2023 ZIP Code Business Patterns table contains published city labels for
postal codes. A matching five-digit code does not imply identical coverage,
delivery service or a legal municipality.

| Table | Source rows | Key within each vintage |
| --- | ---: | --- |
| `gazetteer.places` | 32,350 | GEOID |
| `gazetteer.county_subdivisions` | 36,427 | GEOID |
| `gazetteer.zctas` | 33,791 | GEOID |
| `zbp.zip_codes` | 34,954 | postal_code |

Source: U.S. Census Bureau. See `pipelines/references.json` for the archive
URLs, checksums and snapshot dates. The tables retain the release provenance.
Keep codes as strings to preserve leading zeros.

## Geographic coverage of tiger.addrfeat

The 2026 address feature distribution covers 3,226 of 3,227 listed county files. Blaine County, Montana (GEOID 30005) is missing. The same exception applies to the derived road sides. Coordinates are NAD83 longitude and latitude. Preserve duplicate edge IDs when using different names or ranges.

## Numeric ranges by road side

`tiger.address_ranges` keeps the numeric sides of named single-part lines.
Join to `tiger.addrfeat` by `county_code` and `source_record` within the
same release. Add `side` to identify each range. An edge can have multiple
names or ranges. Text endpoints preserve leading zeros and descending
order. A range does not prove that a building exists at every number.
