select 1 from {{ ref('gazetteer_places') }}
having count(*) <> 32350 or count(distinct geoid) <> count(*)
    or count(source_sha256) <> count(*)
