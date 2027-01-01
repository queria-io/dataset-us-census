select
    2023::integer as vintage,
    zip as postal_code,
    stabbr as state_code,
    trim(city) as city_name,
    m.url as source_url,
    m.sha256 as source_sha256,
    m.date::timestamptz as retrieved_at
from read_csv('data/reference/zbp23totals.txt', header=true, delim=',', all_varchar=true)
cross join read_json_auto('data/reference/zbp23totals.json', format='array') m
