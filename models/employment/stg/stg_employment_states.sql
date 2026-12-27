{# 州ごとの、取得した職場の側のファイルの年 #}

select
    st as state_code,
    lower(stusps) as state_abbreviation,
    regexp_extract(files.filename, '_(\d{4})\.csv', 1)::integer as year
from (select distinct st, stusps from {{ ref('raw_employment_blocks') }})
join (select distinct filename from {{ ref('raw_employment_workplace') }}) as files
    on regexp_extract(files.filename, '([a-z]{2})_wac_', 1) = lower(stusps)
