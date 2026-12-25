"""ACS の表の題名・対象・項目名の日本語訳。"""

import re

TABLE_TITLES = {
    "B01001": "性別・年齢別の人口",
    "B01002": "性別の年齢の中央値",
    "B01003": "総人口",
    "B03002": "ヒスパニックかどうか別・人種別の人口",
    "B05002": "出生地別・市民権の有無別の人口",
    "B07003": "過去 1 年間の転居の有無別・性別の人口",
    "B08301": "通勤手段別の就業者数",
    "B08303": "通勤時間別の就業者数",
    "B11001": "世帯の種類別の世帯数",
    "B15003": "最終学歴別の人口（25 歳以上）",
    "B17001": "貧困の状態別・性別・年齢別の人口",
    "B19001": "所得階級別の世帯数",
    "B19013": "世帯所得の中央値",
    "B19083": "所得のジニ係数",
    "B19301": "1 人当たり所得",
    "B23025": "就業状態別の人口（16 歳以上）",
    "B25001": "住宅の戸数",
    "B25002": "居住中・空き家別の住宅の戸数",
    "B25003": "持ち家・借家別の世帯数",
    "B25010": "持ち家・借家別の平均世帯人員",
    "B25044": "持ち家・借家別・自動車の保有台数別の世帯数",
    "B25064": "家賃の中央値",
    "B25070": "所得に占める家賃の割合別の借家世帯数",
    "B25077": "持ち家の価格の中央値",
    "B27010": "年齢別・健康保険の種類別の人口",
    "B28002": "インターネット契約の種類別の世帯数",
}

UNIVERSES = {
    "Total population": "総人口",
    "Population 1 year and over in the United States": "米国に住む 1 歳以上の人口",
    "Workers 16 years and over": "16 歳以上の就業者",
    "Workers 16 years and over who did not work from home": "在宅勤務でない 16 歳以上の就業者",
    "Households": "世帯",
    "Population 25 years and over": "25 歳以上の人口",
    "Population for whom poverty status is determined": "貧困の状態を判定できる人口（施設に入っている人などを除く）",
    "Population 16 years and over": "16 歳以上の人口",
    "Housing units": "住宅",
    "Occupied housing units": "居住中の住宅（世帯）",
    "Renter-occupied housing units": "借家に住む世帯",
    "Renter-occupied housing units paying cash rent": "家賃を払っている借家の世帯",
    "Owner-occupied housing units": "持ち家",
    "Civilian noninstitutionalized population": "軍人と施設に入っている人を除く人口",
}

# 表に固有の注意（日本語, 英語）
NOTES = {
    "B07003": ("対象は米国に住む人なので、プエルトリコの地域はありません", "The universe is people who live in the United States, so areas in Puerto Rico are not included"),
    "B03002": (
        "ヒスパニックは人種とは別に聞いているので、人種の内訳はヒスパニックの人と、そうでない人のそれぞれにあります",
        "Hispanic origin is asked separately from race, so races are broken down both for people who are Hispanic and for people who are not",
    ),
    "B19013": (
        "金額は 2024 年の物価に直したドルです。上限と下限があり、250001 は 25 万ドル以上、2499 は 2,500 ドル未満を表します",
        "Amounts are in 2024 inflation-adjusted dollars. Values are capped: 250001 means $250,000 or more, and 2499 means less than $2,500",
    ),
    "B19083": ("0 は全員の所得が同じ、1 は 1 世帯がすべての所得を得ている状態です", "0 means that every household has the same income, and 1 means that one household has all the income"),
    "B19001": ("金額は 2024 年の物価に直したドルです", "Amounts are in 2024 inflation-adjusted dollars"),
    "B19301": (
        "金額は 2024 年の物価に直したドルです。値が公表されていない地域は、NULL ではなく行がありません",
        "Amounts are in 2024 inflation-adjusted dollars. Areas without a published value have no row, instead of NULL",
    ),
    "B25064": (
        "家賃は光熱費を含む月額で、2024 年の物価に直したドルです。上限と下限があり、3501 は 3,500 ドル以上、99 は 100 ドル未満を表します",
        "Gross rent is a monthly amount that includes utilities, in 2024 inflation-adjusted dollars. Values are capped: 3501 means $3,500 or more, and 99 means less than $100",
    ),
    "B25077": (
        "所有者が答えた価格で、2024 年の物価に直したドルです。上限と下限があり、2000001 は 200 万ドル以上、9999 は 1 万ドル未満を表します",
        "Values are reported by owners, in 2024 inflation-adjusted dollars. They are capped: 2000001 means $2,000,000 or more, and 9999 means less than $10,000",
    ),
}

FIXED = {
    "Total": "総数",
    "Male": "男",
    "Female": "女",
    "Median age": "年齢の中央値",
    "Average household size": "平均世帯人員",
    "Gini Index": "ジニ係数",
    "Median gross rent": "家賃の中央値",
    "Median value (dollars)": "価格の中央値（ドル）",
    "Median household income in the past 12 months (in 2024 inflation-adjusted dollars)": "過去 12 か月の世帯所得の中央値（2024 年の物価のドル）",
    "Per capita income in the past 12 months (in 2024 inflation-adjusted dollars)": "過去 12 か月の 1 人当たり所得（2024 年の物価のドル）",
    # 年齢・時間・金額・割合
    "Under 5 years": "5 歳未満",
    "Under 19 years": "19 歳未満",
    "Less than 5 minutes": "5 分未満",
    "90 or more minutes": "90 分以上",
    "Less than $10,000": "1 万ドル未満",
    "$200,000 or more": "20 万ドル以上",
    "Less than 10.0 percent": "10.0% 未満",
    "50.0 percent or more": "50.0% 以上",
    "Not computed": "計算できない",
    # 人種・出生地・市民権
    "Not Hispanic or Latino": "ヒスパニックでない",
    "Hispanic or Latino": "ヒスパニック",
    "White alone": "白人のみ",
    "Black or African American alone": "黒人またはアフリカ系米国人のみ",
    "American Indian and Alaska Native alone": "先住民（アメリカン・インディアン、アラスカ先住民）のみ",
    "Asian alone": "アジア系のみ",
    "Native Hawaiian and Other Pacific Islander alone": "ハワイ先住民・太平洋諸島系のみ",
    "Some other race alone": "その他の人種のみ",
    "Two or more races": "2 つ以上の人種",
    "Two races including Some other race": "その他の人種を含む 2 つの人種",
    "Two races excluding Some other race, and three or more races": "その他の人種を含まない 2 つの人種、または 3 つ以上の人種",
    "Native": "出生時から米国市民",
    "Born in state of residence": "住んでいる州で生まれた",
    "Born in other state in the United States": "米国のほかの州で生まれた",
    "Northeast": "北東部",
    "Midwest": "中西部",
    "South": "南部",
    "West": "西部",
    "Born outside the United States": "米国の外で生まれた",
    "Puerto Rico": "プエルトリコ",
    "U.S. Island Areas": "米国の島嶼地域",
    "Born abroad of American parent(s)": "米国人の親から国外で生まれた",
    "Foreign-born": "外国生まれ",
    "Naturalized U.S. citizen": "帰化した米国市民",
    "Not a U.S. citizen": "米国市民でない",
    "Europe": "ヨーロッパ",
    "Asia": "アジア",
    "Africa": "アフリカ",
    "Oceania": "オセアニア",
    "Latin America": "中南米",
    "Northern America": "北米",
    # 転居
    "Same house 1 year ago": "1 年前も同じ家",
    "Moved within same county": "同じ郡の中で転居",
    "Moved from different county within same state": "同じ州のほかの郡から転居",
    "Moved from different state": "ほかの州から転居",
    "Moved from abroad": "国外から転居",
    # 通勤
    "Car, truck, or van": "自動車",
    "Drove alone": "1 人で運転",
    "Carpooled": "相乗り",
    "In 2-person carpool": "2 人で相乗り",
    "In 3-person carpool": "3 人で相乗り",
    "In 4-person carpool": "4 人で相乗り",
    "In 5- or 6-person carpool": "5〜6 人で相乗り",
    "In 7-or-more-person carpool": "7 人以上で相乗り",
    "Public transportation": "公共交通",
    "Bus": "バス",
    "Subway or elevated rail": "地下鉄・高架鉄道",
    "Long-distance train or commuter rail": "長距離列車・通勤鉄道",
    "Light rail, streetcar or trolley (carro público in Puerto Rico)": "ライトレール・路面電車（プエルトリコでは乗り合いタクシー）",
    "Ferryboat": "フェリー",
    "Taxi or ride-hailing services": "タクシー・配車サービス",
    "Motorcycle": "オートバイ",
    "Bicycle": "自転車",
    "Walked": "徒歩",
    "Other means": "その他の手段",
    "Worked from home": "在宅勤務",
    # 世帯・住宅
    "Family households": "家族世帯",
    "Married-couple family": "夫婦のいる世帯",
    "Other family": "その他の家族世帯",
    "Male householder, no spouse present": "世帯主が男で配偶者がいない",
    "Female householder, no spouse present": "世帯主が女で配偶者がいない",
    "Nonfamily households": "家族でない世帯",
    "Householder living alone": "1 人暮らし",
    "Householder not living alone": "家族でない人と同居",
    "Occupied": "居住中",
    "Vacant": "空き家",
    "Owner occupied": "持ち家",
    "Renter occupied": "借家",
    "No vehicle available": "自動車なし",
    "1 vehicle available": "1 台",
    "5 or more vehicles available": "5 台以上",
    # 学歴
    "No schooling completed": "修了した学校がない",
    "Nursery school": "保育園・幼稚園",
    "Kindergarten": "幼稚園年長（Kindergarten）",
    "12th grade, no diploma": "12 年生（高校卒業資格なし）",
    "Regular high school diploma": "高校卒業",
    "GED or alternative credential": "高校卒業と同等の資格（GED など）",
    "Some college, less than 1 year": "大学中退・在学（1 年未満）",
    "Some college, 1 or more years, no degree": "大学中退・在学（1 年以上、学位なし）",
    "Associate's degree": "準学士",
    "Bachelor's degree": "学士",
    "Master's degree": "修士",
    "Professional school degree": "専門職学位",
    "Doctorate degree": "博士",
    # 貧困・就業
    "Income in the past 12 months below poverty level": "過去 12 か月の所得が貧困線未満",
    "Income in the past 12 months at or above poverty level": "過去 12 か月の所得が貧困線以上",
    "In labor force": "労働力人口",
    "Civilian labor force": "軍人を除く労働力人口",
    "Employed": "就業者",
    "Unemployed": "失業者",
    "Armed Forces": "軍人",
    "Not in labor force": "非労働力人口",
    # 健康保険
    "With one type of health insurance coverage": "健康保険が 1 種類",
    "With two or more types of health insurance coverage": "健康保険が 2 種類以上",
    "No health insurance coverage": "健康保険なし",
    "With employer-based health insurance only": "勤め先の保険のみ",
    "With direct-purchase health insurance only": "個人で買った保険のみ",
    "With Medicare coverage only": "メディケア（高齢者向けの公的保険）のみ",
    "With Medicaid/means-tested public coverage only": "メディケイドなど低所得者向けの公的保険のみ",
    "With TRICARE/military health coverage only": "軍人向けの保険（TRICARE など）のみ",
    "With VA Health Care only": "退役軍人向けの医療のみ",
    "With employer-based and direct-purchase coverage": "勤め先の保険と個人で買った保険",
    "With employer-based and Medicare coverage": "勤め先の保険とメディケア",
    "With direct-purchase and Medicare coverage": "個人で買った保険とメディケア",
    "With Medicare and Medicaid/means-tested public coverage": "メディケアと低所得者向けの公的保険",
    "Other private only combinations": "民間の保険だけのその他の組み合わせ",
    "Other public only combinations": "公的保険だけのその他の組み合わせ",
    "Other coverage combinations": "その他の組み合わせ",
    # インターネット
    "With an Internet subscription": "インターネットの契約あり",
    "Dial-up with no other type of Internet subscription": "ダイヤルアップのみ",
    "Broadband of any type": "ブロードバンド（種類を問わない）",
    "Cellular data plan": "携帯電話のデータ通信",
    "Cellular data plan with no other type of Internet subscription": "携帯電話のデータ通信のみ",
    "Broadband such as cable, fiber optic or DSL": "ケーブル・光回線・DSL などのブロードバンド",
    "Broadband such as cable, fiber optic or DSL with no other type of Internet subscription": "ケーブル・光回線・DSL などのブロードバンドのみ",
    "Satellite Internet service": "衛星インターネット",
    "Satellite Internet service with no other type of Internet subscription": "衛星インターネットのみ",
    "Other service with no other type of Internet subscription": "その他のサービスのみ",
    "Internet access without a subscription": "契約なしでインターネットを利用",
    "No Internet access": "インターネットの利用なし",
}


def _man(dollars: str) -> str:
    """'$14,999' を '1 万 4,999' の形にする。"""
    man, rest = divmod(int(re.sub(r"\D", "", dollars)), 10000)
    return f"{man} 万" + (f" {rest:,}" if rest else "")


PATTERNS = [
    (r"(\d+) to (\d+) years", lambda m: f"{m[1]}〜{m[2]} 歳"),
    (r"(\d+) and (\d+) years", lambda m: f"{m[1]}〜{m[2]} 歳"),
    (r"(\d+) years and over", lambda m: f"{m[1]} 歳以上"),
    (r"(\d+) years", lambda m: f"{m[1]} 歳"),
    (r"(\d+) to (\d+) minutes", lambda m: f"{m[1]}〜{m[2]} 分"),
    (r"([\d.]+) to ([\d.]+) percent", lambda m: f"{m[1]}〜{m[2]}%"),
    (r"(\$[\d,]+) to (\$[\d,]+)", lambda m: f"{_man(m[1])}〜{_man(m[2])} ドル"),
    (r"(\d+) vehicles available", lambda m: f"{m[1]} 台"),
    (r"(\d+)(?:st|nd|rd|th) grade", lambda m: f"{m[1]} 年生"),
]


class _Labels(dict):
    def __missing__(self, label: str) -> str:
        for pattern, build in PATTERNS:
            if m := re.fullmatch(pattern, label):
                return build(m)
        raise KeyError(f"日本語訳が無い項目: {label}")


LABELS = _Labels(FIXED)
