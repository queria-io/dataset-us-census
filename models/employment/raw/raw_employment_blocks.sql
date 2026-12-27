{# 2020 年の census block と、いまの地域コードの対応（LODES の xwalk）。取得したままの形 #}

select * from read_csv('data/lodes/xwalk/*.csv.gz', header = true, all_varchar = true, filename = true)
