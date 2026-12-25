{# 境界（zcta）のシェープファイル。取得したままの形 #}

select * from st_read('/vsizip/data/boundaries/zcta.zip')
