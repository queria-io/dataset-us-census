select
    AFFGEOID20 as geo_id,
    ALAND20::bigint as land_area_m2,
    AWATER20::bigint as water_area_m2,
    geom as geometry,
    'https://www2.census.gov/geo/tiger/GENZ2020/shp/cb_2020_us_zcta520_500k.zip' as source_url
from {{ ref('raw_geography_boundaries_zcta') }}
