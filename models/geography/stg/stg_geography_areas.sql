{# 使う 8 種類の地域だけにし、コードを作る。COMPONENT が 00 でない行は、都市部だけ・農村部だけなど地域の一部を指す #}

select
    GEO_ID as geo_id,
    case SUMLEVEL
        when '010' then 'nation'
        when '040' then 'state'
        when '050' then 'county'
        when '140' then 'tract'
        when '150' then 'block_group'
        when '160' then 'place'
        when '310' then 'metropolitan_area'
        when '860' then 'zip_code_area'
    end as area_level,
    -- GEO_ID の US より後ろ。全国だけは後ろが無い
    coalesce(nullif(split_part(GEO_ID, 'US', 2), ''), 'US') as area_code,
    NAME as area_name,
    STATE as state_code,
    STATE || COUNTY as county_code,
    STATE || COUNTY || TRACT as tract_code
from {{ ref('raw_geography_areas') }}
where COMPONENT = '00' and SUMLEVEL in ('010', '040', '050', '140', '150', '160', '310', '860')
