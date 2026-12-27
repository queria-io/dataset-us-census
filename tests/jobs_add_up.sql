-- 仕事の数の合計が、地域の種類・表・配布元のファイルのどれで数えても同じになる
with totals as (
    select 'source' as counted_by, sum(C000::bigint) as jobs from {{ ref('raw_employment_workplace') }}
    union all
    select area_level, sum(total_jobs)
    from {{ ref('employment_jobs_by_workplace') }}
    where area_level in ('state', 'county', 'tract', 'block_group')
    group by area_level
    union all
    select 'flows', sum(total_jobs) from {{ ref('employment_commuting_flows_by_county') }}
)

select * from totals where jobs != (select jobs from totals where counted_by = 'source')
