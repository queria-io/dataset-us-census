select county_code, source_record, side
from {{ ref('tiger_address_ranges') }}
group by all
having count(*) <> 1 or county_code is null or source_record is null
    or side is null or side not in ('L','R') or count(source_sha256) <> 1
    or count(source_url) <> 1 or count(retrieved_at) <> 1
    or count(edge_id) <> 1 or count(geometry) <> 1
{% if target.name == 'local' %}
union all
select '00000', 0, 'X'
where exists (select 1 from {{ ref('tiger_addrfeat') }} where county_code = '00000')
  and (
      select count(*) <> 3
          or count(*) filter (where side = 'L' and start_number = '0042'
                                and end_number = '0002' and source_record in (1,2)) <> 2
          or count(*) filter (where side = 'R' and source_record = 1) <> 1
      from {{ ref('tiger_address_ranges') }} where county_code = '00000'
  )
{% endif %}
