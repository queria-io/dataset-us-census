-- tract と block group の総人口を郡ごとに合計すると、郡の総人口に一致する。
-- ニューヨーク州サフォーク郡（36103）だけは、配布元のファイルに一部の tract と block group が無い
with parts as (
    select area_level, county_code, sum("B01003_001E") as population
    from {{ ref('acs_b01003') }}
    where area_level in ('tract', 'block_group')
    group by all
)

select parts.*, counties."B01003_001E" as county_population
from {{ ref('acs_b01003') }} as counties
join parts using (county_code)
where counties.area_level = 'county'
    and parts.population != counties."B01003_001E"
    and county_code != '36103'
