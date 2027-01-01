select 1 from {{ ref('gazetteer_county_subdivisions') }}
having count(*) <> 36427 or count(distinct geoid) <> count(*)
    or count(source_sha256) <> count(*)
