{# 境界（county）のシェープファイル。取得したままの形 #}

select * from st_read('/vsizip/data/boundaries/county.zip')
