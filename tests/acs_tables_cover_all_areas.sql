-- どの表にも、全国から tract までのすべての地域がある。例外は、プエルトリコが対象外の B07003 と、
-- 値の無い地域を行ごと省いている B19301
{% for table_id in acs_tables() if table_id != 'B19301' %}
select '{{ table_id }}' as table_id, area_level, geo_id
from {{ ref('geography_areas') }}
where area_level != 'block_group'
    {% if table_id == 'B07003' %}and coalesce(state_code, '') != '72' and area_name not like '%, PR %' and area_code not similar to '00[679].*'{% endif %}
    and geo_id not in (select geo_id from {{ ref('acs_' ~ table_id | lower) }})
{% if not loop.last %}union all{% endif %}
{% endfor %}
