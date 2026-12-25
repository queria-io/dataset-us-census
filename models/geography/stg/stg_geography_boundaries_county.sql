select
    GEOIDFQ as geo_id,
    ALAND::bigint as land_area_m2,
    AWATER::bigint as water_area_m2,
    geom as geometry,
    'https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip' as source_url
from {{ ref('raw_geography_boundaries_county') }}
