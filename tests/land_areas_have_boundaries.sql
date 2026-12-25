-- 境界が無いのは tract と block group の一部だけ
select geo_id
from {{ ref('geography_areas') }}
where geometry is null and area_level not in ('tract', 'block_group')
