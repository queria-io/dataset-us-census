select
    h_geocode as home_block_code,
    w_geocode as work_block_code,
    S000::integer as total_jobs,
    SA01::integer as jobs_age_29_or_younger,
    SA02::integer as jobs_age_30_to_54,
    SA03::integer as jobs_age_55_or_older,
    SE01::integer as jobs_earnings_1250_or_less,
    SE02::integer as jobs_earnings_1251_to_3333,
    SE03::integer as jobs_earnings_over_3333,
    SI01::integer as jobs_goods_producing,
    SI02::integer as jobs_trade_transportation_utilities,
    SI03::integer as jobs_all_other_services,
    'https://lehd.ces.census.gov/data/lodes/LODES8/' || regexp_extract(filename, '([a-z]{2})_od_', 1) || '/od/'
        || regexp_extract(filename, '[^/]+$') as source_url
from {{ ref('raw_employment_flows') }}
