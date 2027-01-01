select 1 from {{ ref('tiger_addrfeat') }} where geometry is null or source_url is null or retrieved_at is null or source_sha256 is null or county_code is null or source_record is null
union all
select 1 where not exists (select 1 from {{ ref('tiger_addrfeat') }})
union all
select 1 from {{ ref('tiger_addrfeat') }}  group by county_code,source_record having count(*) > 1
