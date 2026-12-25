-- どの表も 1 行が 1 地域
{% for table_id in acs_tables() %}
select '{{ table_id }}' as table_id, geo_id
from {{ ref('acs_' ~ table_id | lower) }}
group by all
having count(*) > 1
{% if not loop.last %}union all{% endif %}
{% endfor %}
