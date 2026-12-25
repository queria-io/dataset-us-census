{# 境界（nation）のシェープファイル。取得したままの形 #}

select * from st_read('/vsizip/data/boundaries/nation.zip')
