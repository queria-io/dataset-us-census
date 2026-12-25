{# 境界（tract）のシェープファイル。取得したままの形 #}

select * from st_read('/vsizip/data/boundaries/tract.zip')
