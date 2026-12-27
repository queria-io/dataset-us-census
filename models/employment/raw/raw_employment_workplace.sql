{# 職場がある block ごとの仕事の数（LODES の WAC）。取得したままの形 #}

select * from read_csv('data/lodes/wac/*.csv.gz', header = true, all_varchar = true, filename = true)
