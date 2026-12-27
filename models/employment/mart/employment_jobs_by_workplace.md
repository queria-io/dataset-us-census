# 使うときの注意

## 人の数ではなく仕事の数

- 数えているのは、4 月 1 日に続いていた仕事です。2 つの仕事を持つ人は 2 と数えます
- 失業保険の対象になる民間・州・地方政府の仕事と、連邦政府の文民の仕事が入ります。自営業者と軍人は入りません。郵便公社や FBI など、[一部の連邦機関の仕事も入りません](https://lehd.ces.census.gov/doc/help/onthemap/FederalEmploymentInOnTheMap.pdf)
- 連邦政府の職員が多いワシントン D.C. などでは、実際より少なくなります
- 在宅で働く人の仕事は、勤め先の所在地で数えます
- 行政の記録をもとにした推計なので、標本調査のような誤差の幅はありません。個人や会社が分からないように処理した値なので、block group などの小さい地域は目安として使ってください

## 年と地域

- アラスカ州は 2016 年、ミシガン州は 2021 年の値です。配布元が、職場の側の値をその年までしか公表していないためです
- 年がそろわないので、全国の行はありません。年の違う州にまたがる 3 つの都市圏（サウスベンド、マリネット、アイアンマウンテン）と、一部の郵便番号区域も行がありません
- プエルトリコの値はありません
- 地域の区割りは 2025 年のものです。2024 年の区割りを使う `geography.areas` に無い地域がわずかにあります

## 働く人が集まる郡を探す

職場がある仕事の数を、住む人が持つ仕事の数で割ると、昼に人が集まる地域が分かります。1 を超える郡には、ほかの郡から働きに来る人が多くいます。

```sql
SELECT w.area_name, w.total_jobs AS jobs_here, r.total_jobs AS jobs_of_residents,
    w.total_jobs / r.total_jobs AS ratio
FROM us_census.employment.jobs_by_workplace w
JOIN us_census.employment.jobs_by_residence r USING (geo_id)
WHERE w.area_level = 'county' AND r.total_jobs > 50000
ORDER BY ratio DESC
LIMIT 10;
```
