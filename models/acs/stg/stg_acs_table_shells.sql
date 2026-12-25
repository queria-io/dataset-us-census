{# 変数名の無い行は、下の項目に共通する見出し #}

select
    "Table ID" as table_id,
    "Line"::double as line_number,
    "Indent"::integer as depth,
    nullif("Unique ID", '') as variable_id,
    -- 末尾の「:」と「--」は下に内訳が続く印
    regexp_replace("Label", '\s*(:|--)$', '') as label,
    "Title" as table_title,
    "Universe" as universe
from {{ ref('raw_acs_table_shells') }}
