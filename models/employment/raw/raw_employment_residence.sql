{# 働く人が住む block ごとの仕事の数（LODES の RAC）。取得したままの形 #}

select * from read_csv('data/lodes/rac/*.csv.gz', header = true, all_varchar = true, filename = true)
