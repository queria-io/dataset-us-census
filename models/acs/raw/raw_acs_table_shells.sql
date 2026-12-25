{# ACS の表の項目の一覧。1 行が 1 項目。取得したままの形 #}

select * from read_csv('data/acs/table_shells.txt', delim = '|', header = true, all_varchar = true, quote = '')
