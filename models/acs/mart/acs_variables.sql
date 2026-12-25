{# 収録した表の項目。depth の浅い見出しを上から順につないで path にする #}

with lines as (
    select * from {{ ref('stg_acs_table_shells') }}
    where table_id in ('{{ acs_tables() | join("', '") }}')
),

-- 各行の上にある見出し。深さごとに、その行までで最後に現れたもの
ancestors as (
    select
        lines.table_id,
        lines.line_number,
        above.depth,
        arg_max(above.label, above.line_number) as label
    from lines
    join lines as above
        on above.table_id = lines.table_id
        and (above.line_number = lines.line_number or (above.line_number < lines.line_number and above.depth < lines.depth))
    group by all
),

paths as (
    select
        table_id,
        line_number,
        -- 内訳の行では先頭の Total を省く
        string_agg(label, ' / ' order by depth) filter (where not (depth = 0 and label = 'Total' and max_depth > 0)) as path
    from (select *, max(depth) over (partition by table_id, line_number) as max_depth from ancestors)
    group by all
)

select
    variable_id,
    table_id,
    table_title,
    universe,
    label,
    path,
    depth,
    'https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/documentation/ACS20245YR_Table_Shells.txt' as source_url
from lines
join paths using (table_id, line_number)
where variable_id is not null
order by variable_id
