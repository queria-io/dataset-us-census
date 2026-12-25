{# 境界（cbsa）のシェープファイル。取得したままの形 #}

select * from st_read('/vsizip/data/boundaries/cbsa.zip')
