# 使うときの注意

- 職場の郡ごとに合計すると `employment.jobs_by_workplace` の郡の値に一致します
- 住む郡ごとに合計するときは、職場がアラスカ州・ミシガン州の行だけ年が違うことに気をつけてください
- 住む場所と職場が遠く離れた組もあります。在宅で働く人や、勤め先の本社の所在地で数えた仕事が入るためです。通勤圏を調べるときは、仕事の数や距離で絞ってください

マンハッタン（ニューヨーク郡）で働く人が多く住む郡を出す例です。

```sql
SELECT home_county, total_jobs
FROM us_census.employment.commuting_flows_by_county
WHERE work_county_code = '36061'
ORDER BY total_jobs DESC
LIMIT 10;
```
