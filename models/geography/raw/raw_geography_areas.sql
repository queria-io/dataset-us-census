{# ACS の地域の一覧。1 行が 1 地域。取得したままの形 #}

select * from read_csv('data/acs/areas.txt', delim = '|', header = true, all_varchar = true, quote = '')
