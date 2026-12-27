{# block の組ごとの仕事の数を、郡の組ごとに合計する。コードの先頭 5 桁は 2020 年の郡なので、
   その後に郡が変わった block だけ、いまの郡に置き換える #}

with moved as (
    select block_code, county_code from {{ ref('stg_employment_blocks') }} where county_code != left(block_code, 5)
),

flows as (
    select
        coalesce(home.county_code, left(home_block_code, 5)) as home_county_code,
        coalesce(work.county_code, left(work_block_code, 5)) as work_county_code,
        sum(total_jobs)::bigint as total_jobs,
        sum(jobs_age_29_or_younger)::bigint as jobs_age_29_or_younger,
        sum(jobs_age_30_to_54)::bigint as jobs_age_30_to_54,
        sum(jobs_age_55_or_older)::bigint as jobs_age_55_or_older,
        sum(jobs_earnings_1250_or_less)::bigint as jobs_earnings_1250_or_less,
        sum(jobs_earnings_1251_to_3333)::bigint as jobs_earnings_1251_to_3333,
        sum(jobs_earnings_over_3333)::bigint as jobs_earnings_over_3333,
        sum(jobs_goods_producing)::bigint as jobs_goods_producing,
        sum(jobs_trade_transportation_utilities)::bigint as jobs_trade_transportation_utilities,
        sum(jobs_all_other_services)::bigint as jobs_all_other_services,
        any_value(source_url) as source_url
    from {{ ref('stg_employment_flows') }}
    left join moved as home on home_block_code = home.block_code
    left join moved as work on work_block_code = work.block_code
    group by 1, 2
),

counties as (
    select area_code, area_name from {{ ref('stg_geography_areas') }} where area_level = 'county'
)

select
    home_county_code,
    home.area_name as home_county,
    work_county_code,
    work.area_name as work_county,
    year,
    total_jobs,
    jobs_age_29_or_younger,
    jobs_age_30_to_54,
    jobs_age_55_or_older,
    jobs_earnings_1250_or_less,
    jobs_earnings_1251_to_3333,
    jobs_earnings_over_3333,
    jobs_goods_producing,
    jobs_trade_transportation_utilities,
    jobs_all_other_services,
    source_url
from flows
join counties as home on home_county_code = home.area_code
join counties as work on work_county_code = work.area_code
join {{ ref('stg_employment_states') }} on state_code = left(work_county_code, 2)
order by work_county_code, home_county_code
