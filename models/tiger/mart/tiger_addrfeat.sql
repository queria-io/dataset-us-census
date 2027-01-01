{% if target.name != 'local' %}
{{ config(materialized='regional', regional_glob='data/tiger/*.parquet', write_group=16, partitioned_by='county_code') }}
{% endif %}
select * from {{ ref('stg_tiger_addrfeat') }}
