{{ config(materialized='ephemeral') }}
select * replace (geometry::geometry as geometry) from {{ ref('raw_tiger_addrfeat') }}
