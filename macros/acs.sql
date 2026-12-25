{# 表の項目の番号（'001', '002', …）。項目の数はモデルが渡す #}
{% macro acs_numbers(count) %}
    {%- set numbers = [] -%}
    {%- for i in range(1, count + 1) -%}{%- do numbers.append('%03d' % i) -%}{%- endfor -%}
    {{ return(numbers) }}
{% endmacro %}

{# 取得したままの ACS の表 #}
{% macro acs_raw(table_id) %}
select * from read_csv('data/acs/{{ table_id | lower }}.dat', delim = '|', header = true, all_varchar = true, quote = '')
{% endmacro %}

{# 型を付け、列名を B19013_001E（推計値）・B19013_001M（誤差の幅）の形にする。
   -222222222・-666666666 などの 9 桁のゾロ目の負の数は「値が無い」印なので NULL にする #}
{% macro acs_stg(table_id, count, type) %}
select
    GEO_ID as geo_id
    {%- for n in acs_numbers(count) %}
    {%- for kind in ['E', 'M'] %},
    case when {{ table_id }}_{{ kind }}{{ n }}::double > -111111111 then {{ table_id }}_{{ kind }}{{ n }}::{{ type }} end as "{{ table_id }}_{{ n }}{{ kind }}"
    {%- endfor %}
    {%- endfor %}
from {{ ref('raw_acs_' ~ table_id | lower) }}
{% endmacro %}

{# 地域の列を付ける。areas に無い地域（選挙区・学区など）は入れない #}
{% macro acs_mart(table_id, count) %}
select
    geo_id,
    area_level,
    area_code,
    area_name,
    state_code,
    county_code,
    date '2020-01-01' as period_start,
    date '2024-12-31' as period_end
    {%- for n in acs_numbers(count) %},
    "{{ table_id }}_{{ n }}E",
    "{{ table_id }}_{{ n }}M"
    {%- endfor %},
    'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-{{ table_id | lower }}.dat' as source_url
from {{ ref('stg_acs_' ~ table_id | lower) }}
join {{ ref('stg_geography_areas') }} using (geo_id)
order by area_level, area_code
{% endmacro %}
