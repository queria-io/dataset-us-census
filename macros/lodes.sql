{# LODES の変数名と、公開する表の列名 #}
{% macro lodes_columns() %}
    {{ return([
        ('C000', 'total_jobs'),
        ('CA01', 'jobs_age_29_or_younger'),
        ('CA02', 'jobs_age_30_to_54'),
        ('CA03', 'jobs_age_55_or_older'),
        ('CE01', 'jobs_earnings_1250_or_less'),
        ('CE02', 'jobs_earnings_1251_to_3333'),
        ('CE03', 'jobs_earnings_over_3333'),
        ('CNS01', 'jobs_agriculture'),
        ('CNS02', 'jobs_mining'),
        ('CNS03', 'jobs_utilities'),
        ('CNS04', 'jobs_construction'),
        ('CNS05', 'jobs_manufacturing'),
        ('CNS06', 'jobs_wholesale_trade'),
        ('CNS07', 'jobs_retail_trade'),
        ('CNS08', 'jobs_transportation'),
        ('CNS09', 'jobs_information'),
        ('CNS10', 'jobs_finance'),
        ('CNS11', 'jobs_real_estate'),
        ('CNS12', 'jobs_professional_services'),
        ('CNS13', 'jobs_management'),
        ('CNS14', 'jobs_administrative_services'),
        ('CNS15', 'jobs_education'),
        ('CNS16', 'jobs_health_care'),
        ('CNS17', 'jobs_arts_entertainment'),
        ('CNS18', 'jobs_accommodation_food'),
        ('CNS19', 'jobs_other_services'),
        ('CNS20', 'jobs_public_administration'),
        ('CD01', 'jobs_less_than_high_school'),
        ('CD02', 'jobs_high_school'),
        ('CD03', 'jobs_some_college'),
        ('CD04', 'jobs_bachelors_or_higher'),
        ('CS01', 'male_jobs'),
        ('CS02', 'female_jobs')
    ]) }}
{% endmacro %}

{# block ごとの仕事の数に型を付ける。block_column は職場なら w_geocode、住まいなら h_geocode #}
{% macro lodes_stg_blocks(raw_model, block_column) %}
select
    {{ block_column }} as block_code,
    {%- for variable, name in lodes_columns() %}
    {{ variable }}::integer as {{ name }}{% if not loop.last %},{% endif %}
    {%- endfor %}
from {{ ref(raw_model) }}
{% endmacro %}

{# block ごとの仕事の数を、7 種類の地域ごとに合計する。仕事が無い block は配布元のファイルに無いので 0 とする。
   州によって年が違うので、年の違う州にまたがる都市圏と郵便番号区域は出さない #}
{% macro lodes_jobs_by_area(stg_model, kind) %}
{%- set levels = [
    ('state', 'state_code'), ('county', 'county_code'), ('tract', 'tract_code'), ('block_group', 'block_group_code'),
    ('place', 'place_code'), ('metropolitan_area', 'metropolitan_area_code'), ('zip_code_area', 'zip_code_area_code'),
] -%}
with block_jobs as (
    select *
    from {{ ref('stg_employment_blocks') }}
    join {{ ref('stg_employment_states') }} using (state_code)
    left join {{ ref(stg_model) }} using (block_code)
),

by_area as (
    {%- for level, code in levels %}
    select
        '{{ level }}' as area_level,
        {{ code }} as area_code,
        {{ 'any_value(state_code)' if level not in ['metropolitan_area', 'zip_code_area'] else 'null' }} as state_code,
        {{ 'any_value(county_code)' if level in ['county', 'tract', 'block_group'] else 'null' }} as county_code,
        {{ 'any_value(' ~ level ~ '_name)' }} as source_area_name,
        any_value(year) as year,
        case when min(state_abbreviation) = max(state_abbreviation) then min(state_abbreviation) end as state_abbreviation,
        {%- for variable, name in lodes_columns() %}
        coalesce(sum({{ name }}), 0)::bigint as {{ name }}{% if not loop.last %},{% endif %}
        {%- endfor %}
    from block_jobs
    where {{ code }} is not null
    group by {{ code }}
    having min(year) = max(year)
    {% if not loop.last %}union all{% endif %}
    {%- endfor %}
),

-- GEO_ID の US より前。地域の種類ごとに決まっている
prefixes as (
    select area_level, any_value(split_part(geo_id, 'US', 1)) as prefix
    from {{ ref('stg_geography_areas') }}
    group by area_level
)

select
    prefix || 'US' || area_code as geo_id,
    area_level,
    area_code,
    coalesce(areas.area_name, source_area_name) as area_name,
    by_area.state_code,
    by_area.county_code,
    year,
    {%- for variable, name in lodes_columns() %}
    {{ name }},
    {%- endfor %}
    'https://lehd.ces.census.gov/data/lodes/LODES8/' || coalesce(
        state_abbreviation || '/{{ kind }}/' || state_abbreviation || '_{{ kind }}_S000_JT00_' || year || '.csv.gz', ''
    ) as source_url
from by_area
join prefixes using (area_level)
left join {{ ref('stg_geography_areas') }} as areas using (area_level, area_code)
order by area_level, area_code
{% endmacro %}
