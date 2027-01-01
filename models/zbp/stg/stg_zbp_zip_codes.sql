{{ config(materialized='ephemeral') }}
select
    2023::integer as vintage,
    zip as postal_code,
    stabbr as state_code,
    trim(city) as city_name,
    source_url,
    source_sha256,
    source_date::timestamptz as retrieved_at
from {{ ref('raw_zbp_zip_codes') }}
