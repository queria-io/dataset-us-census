"""ACS の表ごとのモデル（raw・stg・mart）と列の説明（*.fdl.yml）を作る。

    uv run python -c "import main; main.fetch()"
    uv run python tools/generate_acs.py

項目の名前は配布元の Table Shells から取り、日本語は tools/labels_ja.py の訳を付ける。
"""

import csv
import json
import sys
from itertools import groupby
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipelines.census import TABLES  # noqa: E402
from tools.labels_ja import LABELS, NOTES, TABLE_TITLES, UNIVERSES  # noqa: E402

TYPES = {"int": "bigint", "float": "double"}
HEADER = "{# tools/generate_acs.py が作ったファイル。手で直さない #}\n\n"

COMMON_JA = """- 列名は変数名のままです。末尾が E の列は推計値、M の列は 90% の信頼水準の誤差の幅です。推計値 ± 誤差の幅が信頼区間になります
- 2020〜2024 年の 5 年間に集めた標本による平均で、ある 1 年の値ではありません
- area_level で地域の種類を 1 つに絞ってから集計してください。全国から block group まで 8 種類の地域が同じ表に入っています
- 全国の値は 50 州とワシントン D.C. の合計で、プエルトリコを含みません。州と郡の行にはプエルトリコもあります
- ニューヨーク州サフォーク郡の tract 14 件と block group 39 件は、配布元のファイルに入っていません。この郡の値は郡の行を使ってください
- 推計値が NULL の地域は、標本が足りないなどで値が公表されていません。誤差の幅だけが NULL の地域は、誤差を計算できないか、人口推計に合わせて調整した値です
- 小さい地域ほど誤差が大きくなります。tract や block group を比べるときは誤差の幅も見てください"""
COMMON_EN = """- Column names are the Census Bureau's variable names. Columns ending in E are estimates, and columns ending in M are margins of error at the 90 percent confidence level. The estimate plus or minus the margin of error gives the confidence interval
- Values are averages over the five years of samples collected from 2020 through 2024, not values for a single year
- Filter area_level to one kind of area before aggregating. The table holds eight kinds of areas, from the nation to block groups
- The nation is the total of the 50 states and the District of Columbia, without Puerto Rico. State and county rows include Puerto Rico
- The source files leave out 14 tracts and 39 block groups in Suffolk County, New York. Use the county row for that county
- A NULL estimate means that the value was not published, for example because the sample was too small. A NULL margin of error next to an estimate means that it could not be computed or that the estimate is controlled to the official population estimates
- Smaller areas have larger margins of error, so check them when you compare tracts or block groups"""


def clean(label: str) -> str:
    return label.rstrip(" -:").strip()


def shells() -> dict[str, list[dict]]:
    with open(ROOT / "data/acs/table_shells.txt", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f, delimiter="|", quoting=csv.QUOTE_NONE) if r["Table ID"] in TABLES]
    return {k: list(v) for k, v in groupby(rows, key=lambda r: r["Table ID"])}


def paths(rows: list[dict]) -> list[tuple[str, list[str]]]:
    """(変数名, 上の見出しからの項目名) の一覧。内訳の行では先頭の Total を省く。"""
    stack: list[str] = []
    result = []
    for row in rows:
        stack = [*stack[: int(row["Indent"])], clean(row["Label"])]
        if row["Unique ID"]:
            labels = stack[1:] if len(stack) > 1 and stack[0] == "Total" else stack
            result.append((row["Unique ID"], labels))
    return result


def text(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def block(value: str, indent: int = 4) -> str:
    return "|-\n" + "\n".join(" " * indent + line for line in value.splitlines())


def bilingual(key: str, ja: str, en: str, indent: int = 4) -> str:
    pad = " " * indent
    return f"{pad}{key}:\n{pad}  ja: {text(ja)}\n{pad}  en: {text(en)}\n"


AREA_COLUMNS = (ROOT / "tools/area_columns.yml").read_text(encoding="utf-8")
SOURCE_COLUMN = "  - name: source_url\n" + bilingual("title", "出典 URL", "Source URL") + bilingual(
    "description", "配布元のファイル。1 つの表に 1 ファイルあり、| で区切られている", "The source file, one per table, separated by |"
)


def description(table_id: str, rows: list[dict]) -> str:
    title_en, universe_en = rows[-1]["Title"], rows[-1]["Universe"]
    title_ja, universe_ja = TABLE_TITLES[table_id], UNIVERSES[universe_en]
    note_ja, note_en = NOTES.get(table_id, ("", ""))
    ja = f"米国の{title_ja}です。1 行が 1 地域です。対象は{universe_ja}で、配布元の表 ID は {table_id} です。\n\n"
    en = f"{title_en}. One row is one area. The universe is {universe_en[0].lower() + universe_en[1:]}, and the source table ID is {table_id}.\n\n"
    ja += (f"- {note_ja}\n" if note_ja else "") + COMMON_JA
    en += (f"- {note_en}\n" if note_en else "") + COMMON_EN
    out = f"$schema: https://fdl.queria.io/schemas/table/v1.json\ntable: acs.{table_id.lower()}\n"
    out += bilingual("title", f"{title_ja}（{table_id}）", f"{title_en} ({table_id})", 0)
    out += f"description:\n  ja: {block(ja)}\n  en: {block(en)}\n"
    out += "primary_key: [geo_id]\nsources: [acs]\ncolumns:\n" + AREA_COLUMNS
    for variable, labels in paths(rows):
        label_ja = " / ".join(LABELS[label] for label in labels)
        label_en = " / ".join(labels)
        out += f"  - name: {variable}E\n" + bilingual("title", label_ja, label_en)
        out += f"  - name: {variable}M\n" + bilingual("title", f"{label_ja}（誤差の幅）", f"{label_en} (margin of error)")
    return out + SOURCE_COLUMN


def write(path: str, body: str) -> None:
    (ROOT / path).write_text(body, encoding="utf-8")


def main() -> None:
    tables = shells()
    if missing := set(TABLES) - set(tables):
        raise SystemExit(f"Table Shells に無い表: {missing}")
    for table_id, rows in tables.items():
        name = table_id.lower()
        count, kind = len(paths(rows)), TYPES[rows[-1]["Type"]]
        write(f"models/acs/raw/raw_acs_{name}.sql", f"{HEADER}{{{{ acs_raw('{table_id}') }}}}\n")
        write(f"models/acs/stg/stg_acs_{name}.sql", f"{HEADER}{{{{ acs_stg('{table_id}', {count}, '{kind}') }}}}\n")
        write(f"models/acs/mart/acs_{name}.sql", f"{HEADER}{{{{ acs_mart('{table_id}', {count}) }}}}\n")
        write(f"models/acs/mart/acs_{name}.fdl.yml", description(table_id, rows))
    names = ", ".join(f"'{t}'" for t in tables)
    write("macros/acs_tables.sql", f"{HEADER}{{% macro acs_tables() %}}{{{{ return([{names}]) }}}}{{% endmacro %}}\n")


if __name__ == "__main__":
    main()
