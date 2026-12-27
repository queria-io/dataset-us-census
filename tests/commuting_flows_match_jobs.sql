-- 郡の組の合計が、職場の郡と住む郡のそれぞれの仕事の数に一致する。
-- アラスカ州とミシガン州は住まいの側と職場の側の年が違うので、住む郡の比較から除く
with flows as (
    select 'work' as side, work_county_code as county_code, sum(total_jobs) as jobs, sum(jobs_age_29_or_younger) as young
    from {{ ref('employment_commuting_flows_by_county') }} group by all
    union all
    select 'home', home_county_code, sum(total_jobs), sum(jobs_age_29_or_younger)
    from {{ ref('employment_commuting_flows_by_county') }}
    where left(home_county_code, 2) not in ('02', '26') and left(work_county_code, 2) not in ('02', '26')
    group by all
),

areas as (
    select 'work' as side, area_code as county_code, total_jobs as jobs, jobs_age_29_or_younger as young
    from {{ ref('employment_jobs_by_workplace') }} where area_level = 'county'
    union all
    select 'home', area_code, total_jobs, jobs_age_29_or_younger
    from {{ ref('employment_jobs_by_residence') }} where area_level = 'county' and state_code not in ('02', '26')
)

select * from areas
left join flows using (side, county_code)
where areas.jobs != coalesce(flows.jobs, 0) or areas.young != coalesce(flows.young, 0)
