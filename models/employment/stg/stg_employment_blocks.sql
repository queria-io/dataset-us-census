{# 1 行が 1 block。9 だけのコードは「その地域に入らない」印なので NULL にする #}

select
    tabblk2020 as block_code,
    st as state_code,
    stname as state_name,
    cty as county_code,
    ctyname as county_name,
    nullif(trct, '99999999999') as tract_code,
    trctname as tract_name,
    nullif(bgrp, '999999999999') as block_group_code,
    bgrpname as block_group_name,
    nullif(stplc, '9999999') as place_code,
    stplcname as place_name,
    nullif(cbsa, '99999') as metropolitan_area_code,
    cbsaname as metropolitan_area_name,
    nullif(zcta, '99999') as zip_code_area_code,
    zctaname as zip_code_area_name
from {{ ref('raw_employment_blocks') }}
