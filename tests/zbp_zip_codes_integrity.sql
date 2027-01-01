select 1 from {{ ref('zbp_zip_codes') }}
having count(*) <> 34954 or count(distinct postal_code) <> count(*)
    or count(source_sha256) <> count(*)
