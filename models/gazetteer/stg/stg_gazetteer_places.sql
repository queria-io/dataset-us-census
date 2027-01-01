{{ config(materialized='ephemeral') }}
select
    2025::integer as vintage,
    GEOID as geoid,
    GEOIDFQ as geoid_fq,
    USPS as state_code,
    ANSICODE as ansi_code,
    NAME as name,
    FUNCSTAT as functional_status,
    LSAD as legal_statistical_area,
    ALAND::bigint as land_m2,
    AWATER::bigint as water_m2,
    INTPTLAT::double as latitude,
    INTPTLONG::double as longitude,
    source_url,
    source_sha256,
    source_date::timestamptz as retrieved_at
from {{ ref('raw_gazetteer_places') }}
