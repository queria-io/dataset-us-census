---
$schema: https://fdl.queria.io/schemas/table/v1.json
table: employment.jobs_by_residence
title:
  ja: 働く人が住む場所ごとの仕事の数
  en: Jobs by where workers live
description:
  ja: |-
    働く人が住む地域ごとに、その人たちの仕事の数を年齢・収入・産業・学歴・性別に分けて数えた表です。1 行が 1 地域です。

    - area_level で地域の種類を 1 つに絞ってから集計してください
    - 自営業者と軍人は入っていません
    - アラスカ州は 2016 年、ミシガン州は 2021 年、ほかの州は 2024 年の値です
  en: |-
    Jobs held by the people who live in each area, by age, earnings, industry, education and sex. One row is one area.

    - Filter area_level to one kind of area before aggregating
    - Self-employed workers and the military are not included
    - Values are for 2016 in Alaska, 2021 in Michigan and 2024 in all other states
primary_key: [geo_id]
sources: [lodes]
columns:
  - name: geo_id
    title:
      ja: "地域 ID"
      en: "Geographic identifier"
    description:
      ja: "geography.areas や acs の各表の geo_id と同じ値。例は 0500000US06037（ロサンゼルス郡）"
      en: "The same as geo_id in geography.areas and the acs tables. An example is 0500000US06037 (Los Angeles County)"
  - name: area_level
    title:
      ja: "地域の種類"
      en: "Kind of area"
    description:
      ja: "州、郡、市や町（place）、都市圏、郵便番号区域、tract、tract を分けた block_group の 7 種類"
      en: "One of state, county, place (cities and towns), metropolitan_area, zip_code_area (ZIP Code Tabulation Areas), tract (about 4,000 people) and block_group (parts of a tract)"
    dimension: categorical
  - name: area_code
    title:
      ja: "地域コード"
      en: "Area code"
    description:
      ja: "geography.areas の area_code と同じ値"
      en: "The same as area_code in geography.areas"
  - name: area_name
    title:
      ja: "地域名"
      en: "Area name"
  - name: state_code
    title:
      ja: "州コード"
      en: "State code"
    description:
      ja: "2 桁の FIPS コード。都市圏と郵便番号区域は NULL"
      en: "2-digit FIPS code. NULL for metropolitan areas and ZIP Code Tabulation Areas"
  - name: county_code
    title:
      ja: "郡コード"
      en: "County code"
    description:
      ja: "5 桁の FIPS コード。郡・tract・block group だけにある"
      en: "5-digit FIPS code. Only for counties, tracts and block groups"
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
  - name: jobs_agriculture
    title:
      ja: "農林水産業・狩猟"
      en: "Jobs in agriculture, forestry, fishing and hunting"
    description:
      ja: "NAICS の 11（農林水産業・狩猟）。働く場所の産業で分ける"
      en: "NAICS 11: agriculture, forestry, fishing and hunting. Classified by the industry of the workplace"
  - name: jobs_mining
    title:
      ja: "鉱業・石油ガス採掘業"
      en: "Jobs in mining, quarrying, and oil and gas extraction"
    description:
      ja: "NAICS の 21（鉱業・石油ガス採掘業）。働く場所の産業で分ける"
      en: "NAICS 21: mining, quarrying, and oil and gas extraction. Classified by the industry of the workplace"
  - name: jobs_utilities
    title:
      ja: "電気・ガス・水道業"
      en: "Jobs in utilities"
    description:
      ja: "NAICS の 22（電気・ガス・水道業）。働く場所の産業で分ける"
      en: "NAICS 22: utilities. Classified by the industry of the workplace"
  - name: jobs_construction
    title:
      ja: "建設業"
      en: "Jobs in construction"
    description:
      ja: "NAICS の 23（建設業）。働く場所の産業で分ける"
      en: "NAICS 23: construction. Classified by the industry of the workplace"
  - name: jobs_manufacturing
    title:
      ja: "製造業"
      en: "Jobs in manufacturing"
    description:
      ja: "NAICS の 31-33（製造業）。働く場所の産業で分ける"
      en: "NAICS 31-33: manufacturing. Classified by the industry of the workplace"
  - name: jobs_wholesale_trade
    title:
      ja: "卸売業"
      en: "Jobs in wholesale trade"
    description:
      ja: "NAICS の 42（卸売業）。働く場所の産業で分ける"
      en: "NAICS 42: wholesale trade. Classified by the industry of the workplace"
  - name: jobs_retail_trade
    title:
      ja: "小売業"
      en: "Jobs in retail trade"
    description:
      ja: "NAICS の 44-45（小売業）。働く場所の産業で分ける"
      en: "NAICS 44-45: retail trade. Classified by the industry of the workplace"
  - name: jobs_transportation
    title:
      ja: "運輸・倉庫業"
      en: "Jobs in transportation and warehousing"
    description:
      ja: "NAICS の 48-49（運輸・倉庫業）。働く場所の産業で分ける"
      en: "NAICS 48-49: transportation and warehousing. Classified by the industry of the workplace"
  - name: jobs_information
    title:
      ja: "情報業"
      en: "Jobs in information"
    description:
      ja: "NAICS の 51（情報業）。働く場所の産業で分ける"
      en: "NAICS 51: information. Classified by the industry of the workplace"
  - name: jobs_finance
    title:
      ja: "金融・保険業"
      en: "Jobs in finance and insurance"
    description:
      ja: "NAICS の 52（金融・保険業）。働く場所の産業で分ける"
      en: "NAICS 52: finance and insurance. Classified by the industry of the workplace"
  - name: jobs_real_estate
    title:
      ja: "不動産・賃貸業"
      en: "Jobs in real estate and rental and leasing"
    description:
      ja: "NAICS の 53（不動産・賃貸業）。働く場所の産業で分ける"
      en: "NAICS 53: real estate and rental and leasing. Classified by the industry of the workplace"
  - name: jobs_professional_services
    title:
      ja: "専門・科学・技術サービス業"
      en: "Jobs in professional, scientific and technical services"
    description:
      ja: "NAICS の 54（専門・科学・技術サービス業）。働く場所の産業で分ける"
      en: "NAICS 54: professional, scientific and technical services. Classified by the industry of the workplace"
  - name: jobs_management
    title:
      ja: "企業経営・持株会社"
      en: "Jobs in management of companies and enterprises"
    description:
      ja: "NAICS の 55（企業経営・持株会社）。働く場所の産業で分ける"
      en: "NAICS 55: management of companies and enterprises. Classified by the industry of the workplace"
  - name: jobs_administrative_services
    title:
      ja: "事務支援・廃棄物処理業"
      en: "Jobs in administrative and support and waste management services"
    description:
      ja: "NAICS の 56（事務支援・廃棄物処理業）。働く場所の産業で分ける"
      en: "NAICS 56: administrative and support and waste management services. Classified by the industry of the workplace"
  - name: jobs_education
    title:
      ja: "教育サービス業"
      en: "Jobs in educational services"
    description:
      ja: "NAICS の 61（教育サービス業）。働く場所の産業で分ける"
      en: "NAICS 61: educational services. Classified by the industry of the workplace"
  - name: jobs_health_care
    title:
      ja: "医療・福祉"
      en: "Jobs in health care and social assistance"
    description:
      ja: "NAICS の 62（医療・福祉）。働く場所の産業で分ける"
      en: "NAICS 62: health care and social assistance. Classified by the industry of the workplace"
  - name: jobs_arts_entertainment
    title:
      ja: "芸術・娯楽業"
      en: "Jobs in arts, entertainment and recreation"
    description:
      ja: "NAICS の 71（芸術・娯楽業）。働く場所の産業で分ける"
      en: "NAICS 71: arts, entertainment and recreation. Classified by the industry of the workplace"
  - name: jobs_accommodation_food
    title:
      ja: "宿泊・飲食業"
      en: "Jobs in accommodation and food services"
    description:
      ja: "NAICS の 72（宿泊・飲食業）。働く場所の産業で分ける"
      en: "NAICS 72: accommodation and food services. Classified by the industry of the workplace"
  - name: jobs_other_services
    title:
      ja: "その他のサービス業"
      en: "Jobs in other services (except public administration)"
    description:
      ja: "NAICS の 81（その他のサービス業）。働く場所の産業で分ける"
      en: "NAICS 81: other services (except public administration). Classified by the industry of the workplace"
  - name: jobs_public_administration
    title:
      ja: "公務"
      en: "Jobs in public administration"
    description:
      ja: "NAICS の 92（公務）。働く場所の産業で分ける"
      en: "NAICS 92: public administration. Classified by the industry of the workplace"
  - name: jobs_less_than_high_school
    title:
      ja: "高校を出ていない人の仕事"
      en: "Jobs, less than high school"
    description:
      ja: "30 歳以上の人の仕事だけを数える"
      en: "Counts only jobs of workers age 30 or older"
  - name: jobs_high_school
    title:
      ja: "高校卒の人の仕事"
      en: "Jobs, high school or equivalent"
    description:
      ja: "30 歳以上の人の仕事だけを数える"
      en: "Counts only jobs of workers age 30 or older"
  - name: jobs_some_college
    title:
      ja: "短大卒・大学中退の人の仕事"
      en: "Jobs, some college or associate degree"
    description:
      ja: "30 歳以上の人の仕事だけを数える"
      en: "Counts only jobs of workers age 30 or older"
  - name: jobs_bachelors_or_higher
    title:
      ja: "大学卒以上の人の仕事"
      en: "Jobs, bachelor's degree or higher"
    description:
      ja: "30 歳以上の人の仕事だけを数える"
      en: "Counts only jobs of workers age 30 or older"
  - name: male_jobs
    title:
      ja: "男性の仕事"
      en: "Jobs held by men"
  - name: female_jobs
    title:
      ja: "女性の仕事"
      en: "Jobs held by women"
  - name: source_url
    title:
      ja: "出典 URL"
      en: "Source URL"
    description:
      ja: "州ごとの配布元のファイル。複数の州にまたがる地域は、州ごとのファイルを置いた場所"
      en: "The source file for the state. For areas in more than one state, the directory that holds the state files"
---
# 使うときの注意

- 列と数え方は `employment.jobs_by_workplace` と同じです。自営業者・軍人・一部の連邦機関の仕事が入らないことも同じです
- 産業の列は、その地域に住む人が働く先の産業です。その地域にある会社の産業は `employment.jobs_by_workplace` で見てください
- アラスカ州は 2016 年、ミシガン州は 2021 年の値です。ほかの州の 2024 年の値には、この 2 つの州へ働きに行く人の仕事が入っていません。ミシガン州との境にある郡では少なめになります
- ACS の `acs.b23025` は働く人の数を調査で数えたもので、自営業者も入ります。この表の仕事の数とは一致しません
