select 1 from {{ ref('gazetteer_zctas') }}
having count(*) <> 33791 or count(distinct geoid) <> count(*)
    or count(source_sha256) <> count(*)
