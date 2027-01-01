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
    m.url as source_url,
    m.sha256 as source_sha256,
    m.date::timestamptz as retrieved_at
from read_csv('data/reference/gaz.txt', header=true, delim='|', all_varchar=true)
cross join read_json_auto('data/reference/gaz.json', format='array') m
