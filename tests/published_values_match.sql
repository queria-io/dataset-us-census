-- 表の値が、米国国勢調査局が公表した ACS 5 年推計（2020〜2024 年）の値と一致することを検証する。結果が0行ならテスト成功。
--
-- 1 行が 1 つの公表値。source_url はその値が載っているページ、expected は公表値、
-- actual は表から同じ条件で読んだ値。値が違う行と、表に行が無い (actual が NULL) 行を返す。
-- 公表値を足すときは、公表元で値を確かめてから行を足す。

WITH published (label, source_url, expected, actual) AS (
    VALUES
    (
        'ACS 2020-2024 全米の総人口（プエルトリコを除く）',
        'https://data.census.gov/table/ACSDT5Y2024.B01003',
        334922499,
        (SELECT B01003_001E FROM {{ ref('acs_b01003') }}
            WHERE area_level = 'nation' AND year(period_end) = 2024)
    ),
    (
        'ACS 2020-2024 カリフォルニア州の総人口',
        'https://data.census.gov/table/ACSDT5Y2024.B01003',
        39287377,
        (SELECT B01003_001E FROM {{ ref('acs_b01003') }}
            WHERE area_level = 'state' AND area_name = 'California' AND year(period_end) = 2024)
    ),
    (
        'ACS 2020-2024 全米の世帯年収の中央値（ドル）',
        'https://data.census.gov/table/ACSDT5Y2024.B19013',
        80734,
        (SELECT B19013_001E FROM {{ ref('acs_b19013') }}
            WHERE area_level = 'nation' AND year(period_end) = 2024)
    )
)

SELECT label, source_url, expected, actual
FROM published
WHERE actual IS DISTINCT FROM expected
