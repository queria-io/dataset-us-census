-- 1 行が 1 地域。境界の結合で増えない
select geo_id, count(*) as n
from {{ ref('geography_areas') }}
group by all
having count(*) > 1 or bool_or(area_level is null or area_code is null)
