-- 州と郡の総人口の合計が一致し、プエルトリコを除くと全国に一致する
select
    sum("B01003_001E") filter (where area_level = 'nation') as nation,
    sum("B01003_001E") filter (where area_level = 'state' and state_code != '72') as states,
    sum("B01003_001E") filter (where area_level = 'county' and state_code != '72') as counties
from {{ ref('acs_b01003') }}
having nation != states or nation != counties
