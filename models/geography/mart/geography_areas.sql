{# 地域の一覧に、面積と境界を付ける。境界のファイルに無い地域（水面だけの区画など）は境界が NULL #}

with boundaries as (
    {% for level in ['nation', 'state', 'county', 'tract', 'bg', 'place', 'cbsa', 'zcta'] %}
    select * from {{ ref('stg_geography_boundaries_' ~ level) }}
    {% if not loop.last %}union all{% endif %}
    {% endfor %}
)

select
    geo_id,
    area_level,
    area_code,
    area_name,
    state_code,
    county_code,
    tract_code,
    land_area_m2,
    water_area_m2,
    geometry,
    source_url
from {{ ref('stg_geography_areas') }}
left join boundaries using (geo_id)
order by area_level, area_code
