---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: employment.commuting_flows_by_county
title:
  ja: 住む郡と職場の郡の組ごとの仕事の数
  en: Jobs by county of residence and county of work
description:
  ja: |-
    働く人が住む郡と、職場がある郡の組ごとに、仕事の数を数えた表です。1 行が 1 つの組です。

    - 実際に通勤した人の数ではなく、仕事の数です。在宅の仕事も、勤め先の所在地で数えます
    - 同じ郡に住んで働く人の行も入っています。仕事が 1 つも無い組は行がありません
    - 年は職場の州で決まります。アラスカ州は 2016 年、ミシガン州は 2021 年、ほかの州は 2024 年です
  en: |-
    Number of jobs for each pair of the county where the worker lives and the county where the job is. One row is one pair.

    - Values are jobs, not people who actually traveled to work. Jobs done from home are counted at the employer's location
    - Pairs with the same county of residence and work are included. Pairs without any jobs have no row
    - The year depends on the state of the job: 2016 for Alaska, 2021 for Michigan and 2024 for all other states
primary_key: [home_county_code, work_county_code]
sources: [lodes]
columns:
  - name: home_county_code
    title:
      ja: "住む郡のコード"
      en: "County of residence code"
    description:
      ja: "5 桁の FIPS コード。geography.areas の郡の area_code と同じ値"
      en: "5-digit FIPS code, the same as area_code of counties in geography.areas"
  - name: home_county
    title:
      ja: "住む郡の名前"
      en: "County of residence"
  - name: work_county_code
    title:
      ja: "職場の郡のコード"
      en: "County of work code"
    description:
      ja: "5 桁の FIPS コード。geography.areas の郡の area_code と同じ値"
      en: "5-digit FIPS code, the same as area_code of counties in geography.areas"
  - name: work_county
    title:
      ja: "職場の郡の名前"
      en: "County of work"
  - name: year
    title:
      ja: "年"
      en: "Year"
    description:
      ja: "ほとんどの州は 2024 年。アラスカ州は 2016 年、ミシガン州は 2021 年"
      en: "2024 for most states, 2016 for Alaska and 2021 for Michigan"
  - name: total_jobs
    title:
      ja: "仕事の数"
      en: "Jobs"
    description:
      ja: "4 月 1 日に続いていた仕事の数。2 つの仕事を持つ人は 2 と数える"
      en: "Jobs held on April 1. A person with two jobs is counted twice"
  - name: jobs_age_29_or_younger
    title:
      ja: "29 歳以下の仕事"
      en: "Jobs, age 29 or younger"
  - name: jobs_age_30_to_54
    title:
      ja: "30〜54 歳の仕事"
      en: "Jobs, age 30 to 54"
  - name: jobs_age_55_or_older
    title:
      ja: "55 歳以上の仕事"
      en: "Jobs, age 55 or older"
  - name: jobs_earnings_1250_or_less
    title:
      ja: "月収 1,250 ドル以下の仕事"
      en: "Jobs, $1,250 a month or less"
    description:
      ja: "働く人が 1 つの仕事から得る月あたりの収入で分ける"
      en: "Classified by monthly earnings from the job"
  - name: jobs_earnings_1251_to_3333
    title:
      ja: "月収 1,251〜3,333 ドルの仕事"
      en: "Jobs, $1,251 to $3,333 a month"
    description:
      ja: "働く人が 1 つの仕事から得る月あたりの収入で分ける"
      en: "Classified by monthly earnings from the job"
  - name: jobs_earnings_over_3333
    title:
      ja: "月収 3,333 ドル超の仕事"
      en: "Jobs, more than $3,333 a month"
    description:
      ja: "働く人が 1 つの仕事から得る月あたりの収入で分ける"
      en: "Classified by monthly earnings from the job"
  - name: jobs_goods_producing
    title:
      ja: "製造・建設・農林水産・鉱業"
      en: "Goods-producing jobs"
    description:
      ja: "NAICS の 11・21・23・31-33 の仕事の数"
      en: "Jobs in NAICS 11, 21, 23 and 31-33"
  - name: jobs_trade_transportation_utilities
    title:
      ja: "商業・運輸・電気ガス水道"
      en: "Trade, transportation and utilities jobs"
    description:
      ja: "NAICS の 22・42・44-45・48-49 の仕事の数"
      en: "Jobs in NAICS 22, 42, 44-45 and 48-49"
  - name: jobs_all_other_services
    title:
      ja: "その他のサービス業"
      en: "Jobs in all other services"
    description:
      ja: "ほかの 12 の産業の仕事の数。公務を含む"
      en: "Jobs in the other 12 sectors, including public administration"
  - name: source_url
    title:
      ja: "出典 URL"
      en: "Source URL"
    description:
      ja: "職場の州の配布元のファイル"
      en: "The source file for the state of the job"
---
# 使うときの注意

- 職場の郡ごとに合計すると `employment.jobs_by_workplace` の郡の値に一致します
- 住む郡ごとに合計するときは、職場がアラスカ州・ミシガン州の行だけ年が違うことに気をつけてください
- 住む場所と職場が遠く離れた組もあります。在宅で働く人や、勤め先の本社の所在地で数えた仕事が入るためです。通勤圏を調べるときは、仕事の数や距離で絞ってください

マンハッタン（ニューヨーク郡）で働く人が多く住む郡を出す例です。

```sql
SELECT home_county, total_jobs
FROM us_census.employment.commuting_flows_by_county
WHERE work_county_code = '36061'
ORDER BY total_jobs DESC
LIMIT 10;
```
