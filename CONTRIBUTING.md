# ビルドと更新

データセットの概要は [README.md](README.md) にあります。ここにはこのリポジトリでデータセットをビルド・更新する手順を書きます。

```bash
git clone https://github.com/queria-io/dataset-shared.git shared  # 更新は git -C shared pull
uv sync
uv run python -c "import main; main.fetch()"
uv run dbt build --profiles-dir ci   # 公開しないビルド
scripts/build.sh                     # ビルドして Queria に公開する
```

取得するファイルは合わせて約 1.9 GB です。

## 表を足す

1. `pipelines/census.py` の `TABLES` に表 ID を足す
2. `tools/labels_ja.py` に題名・対象・項目名の日本語を足す
3. 取得してから `uv run python tools/generate_acs.py` を実行し、できたモデルと説明をコミットする

`models/acs/` の表ごとのファイルと `macros/acs_tables.sql` は生成したものなので、手で直しません。項目名の訳が足りないと生成が止まります。

## 次の年の推計に替える

5 年推計は年に 1 回公表されます。`pipelines/census.py` の `YEAR` のほか、モデルとマクロに書いた期間と URL、`tools/labels_ja.py` のドルの基準年と上限・下限の値、説明の年を直し、生成し直します。サフォーク郡の欠けが直っていれば、`tests/total_population_adds_up.sql` の除外と説明の注意書きも消します。
