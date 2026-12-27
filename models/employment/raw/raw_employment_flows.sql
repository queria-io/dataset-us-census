{# 住む block と職場の block の組ごとの仕事の数（LODES の OD）。取得したままの形 #}

select * from read_csv('data/lodes/od/*.csv.gz', header = true, all_varchar = true, filename = true)
