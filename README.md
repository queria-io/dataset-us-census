# 米国国勢調査局の地域統計（ACS）と境界

米国国勢調査局（U.S. Census Bureau）のアメリカン・コミュニティ・サーベイ（ACS）5 年推計（2020〜2024 年）の主要な 26 表と、地域の境界です。全国・州・郡・市や町・都市圏・郵便番号区域・tract・block group の 8 種類の地域ごとに値を持ちます。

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

## 読み方

- 表と列の名前は配布元の表 ID と変数名です。`B19013_001E` が推計値、`B19013_001M` が 90% の信頼水準の誤差の幅です
- `area_level` で地域の種類を 1 つに絞ってから集計してください
- 5 年間に集めた標本の平均で、ある 1 年の値ではありません
- 全国の値はプエルトリコを含みません
- ニューヨーク州サフォーク郡の tract 14 件と block group 39 件は、配布元のファイルに入っていません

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

## 出典と利用条件

- 出典: U.S. Census Bureau, [American Community Survey 5-Year Estimates, 2020–2024](https://www.census.gov/programs-surveys/acs/data/summary-file.html)、[Cartographic Boundary Files](https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html)（2024 年。郵便番号区域は 2020 年）
- 米国政府の著作物なので著作権はなく、自由に使えます。国勢調査局は、出典として同局を示すよう求めています（[TIGER/Line® Shapefiles 2024 Technical Documentation](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2024/TGRSHP2024_TechDoc.pdf) 1.2）
- 推計値と誤差の幅は公表された数値のままです。値が無いことを表す負の数を NULL に直し、地域の種類とコードの列を加えています
- TIGER/Line® は米国国勢調査局の登録商標です。このデータセットは同局が作成・承認したものではありません
