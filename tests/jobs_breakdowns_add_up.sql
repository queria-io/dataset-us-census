-- 年齢・収入・産業・性別の内訳の合計が、仕事の数に一致する
{% for table in ['employment_jobs_by_workplace', 'employment_jobs_by_residence'] %}
select '{{ table }}' as table_name, geo_id
from {{ ref(table) }}
where total_jobs != jobs_age_29_or_younger + jobs_age_30_to_54 + jobs_age_55_or_older
    or total_jobs != jobs_earnings_1250_or_less + jobs_earnings_1251_to_3333 + jobs_earnings_over_3333
    or total_jobs != male_jobs + female_jobs
    or total_jobs != {% for variable, name in lodes_columns() if variable.startswith('CNS') %}{{ name }}{% if not loop.last %} + {% endif %}{% endfor %}

{% if not loop.last %}union all{% endif %}
{% endfor %}
