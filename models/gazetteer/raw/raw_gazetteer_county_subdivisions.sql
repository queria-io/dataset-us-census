{{ config(materialized='ephemeral') }}
select src.*, m.url as source_url, m.sha256 as source_sha256, m.date as source_date
from read_csv('data/reference/subdivisions.txt', header=true, delim='|', all_varchar=true) src
cross join read_json_auto('data/reference/subdivisions.json', format='array') m
