-- 地域ごとの表と郡の組の表に、同じキーの行が重なっていない
select 'workplace' as table_name, geo_id as key from {{ ref('employment_jobs_by_workplace') }} group by geo_id having count(*) > 1
union all
select 'residence', geo_id from {{ ref('employment_jobs_by_residence') }} group by geo_id having count(*) > 1
union all
select 'flows', home_county_code || work_county_code
from {{ ref('employment_commuting_flows_by_county') }} group by all having count(*) > 1
