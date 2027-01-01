{% if target.name != 'local' %}
{{ config(materialized='county_ranges', partitioned_by='county_code') }}
{% endif %}
-- An edge may have several names or number ranges. Retain the source ordinal.
with sides as (
    select county_code, source_record, edge_id, street_name, geometry,
           source_sha256, source_url, retrieved_at,
           unnest([
               struct_pack(side := 'L', postal_code := left_zip, start_number := left_start,
                           end_number := left_end, parity := left_parity),
               struct_pack(side := 'R', postal_code := right_zip, start_number := right_start,
                           end_number := right_end, parity := right_parity)
           ]) as s
    from {{ ref('tiger_addrfeat') }}
    where nullif(trim(street_name), '') is not null
      and st_geometrytype(geometry) = 'LINESTRING'
)
select county_code, source_record, edge_id, s.side as side, street_name,
       s.postal_code as postal_code, s.start_number as start_number,
       s.end_number as end_number, s.parity as parity,
       geometry, source_sha256, source_url, retrieved_at
from sides
where regexp_full_match(s.start_number, '[0-9]+')
  and regexp_full_match(s.end_number, '[0-9]+')
