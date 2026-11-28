"""Download IDWR weekly CSVs from JIHS and merge them into data.json.

  python3 scripts/update_data.py                 # add newly published weeks
  python3 scripts/update_data.py --rebuild 2026 32   # re-download every week from 2026 week 32 to the newest

Exit code 0 = data.json changed, 3 = no new week yet, 1 = error.
"""
import csv, io, json, re, sys, time, urllib.error, urllib.request

BASE = "https://id-info.jihs.go.jp/surveillance/idwr/provisional"
PREFS = ("北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 "
         "富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 "
         "鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 "
         "鹿児島県 沖縄県").split()
# key: (CSV kind, column header in the CSV)
SENTINEL = {
    "flu": "インフルエンザ",
    "rsv": "ＲＳウイルス感染症",
    "gas": "Ａ群溶血性レンサ球菌咽頭炎",
    "hfmd": "手足口病",
    "herp": "ヘルパンギーナ",
    "myco": "マイコプラズマ肺炎",
    "covid": "COVID-19",
}
NOTIFIABLE = {"pert": "百日咳"}  # all-case reporting; shown per 100,000 population
KEEP_WEEKS = 104  # keep about two years; older weeks stay available on the JIHS site
POP = json.load(open("population.json", encoding="utf-8"))["population"]


def num(x):
    try:
        return float(x)
    except ValueError:
        return 0.0  # "-" means zero reports


def download(year, week, kind):
    """Return the decoded CSV text, or None if that week is not published yet."""
    for w in (f"{week:02d}", str(week)):
        url = f"{BASE}/{year}/{w}/{year}-{w}-{kind}.csv"
        req = urllib.request.Request(url, headers={"User-Agent": "kansen-map-updater"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return r.read().decode("cp932", errors="replace")
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                time.sleep(5 * (attempt + 1))
            except urllib.error.URLError:
                time.sleep(5 * (attempt + 1))
        else:
            raise RuntimeError(f"could not download {url}")
    return None


def table(text, label):
    rows = list(csv.reader(io.StringIO(text, newline="")))
    data = [r for r in rows[4:] if r and r[0].strip()]
    if len(data) != 48 or not data[0][0].startswith("総数"):
        raise ValueError(f"{label}: expected 総数 + 47 prefectures, got {len(data)} rows")
    for name, r in zip(PREFS, data[1:]):
        if not r[0].strip().startswith(name):
            raise ValueError(f"{label}: expected {name}, got {r[0]!r}")
    return rows, data


def column(rows, header, label):
    head = [c.strip() for c in rows[2]]
    if header not in head:
        raise ValueError(f"{label}: column {header} not found")
    return head.index(header)


def build(year, week, teiten, zensu):
    rows, data = table(teiten, f"{year}-{week} teiten")
    nums = re.findall(r"\d+", rows[1][0])
    rec = {"year": year, "week": week,
           "period": f"{int(nums[2])}/{int(nums[3])}〜{int(nums[4])}/{int(nums[5])}",
           "national": {}, "prefs": {p: {} for p in PREFS}}
    for key, header in SENTINEL.items():
        c = column(rows, header, f"{year}-{week} teiten")  # c = 報告, c+1 = 定当
        rec["national"][key] = num(data[0][c + 1])
        for p, r in zip(PREFS, data[1:]):
            rec["prefs"][p][key] = num(r[c + 1])
            rec["prefs"][p][key + "_n"] = int(num(r[c]))
    zrows, zdata = table(zensu, f"{year}-{week} zensu")
    for key, header in NOTIFIABLE.items():
        c = column(zrows, header, f"{year}-{week} zensu")  # c = 報告, c+1 = 累積
        n = int(num(zdata[0][c]))
        rec["national"][key] = round(n / POP["全国"] * 1e5, 3)
        for p, r in zip(PREFS, zdata[1:]):
            n = int(num(r[c]))
            rec["prefs"][p][key] = round(n / POP[p] * 1e5, 3)
            rec["prefs"][p][key + "_n"] = n
    if rec["national"]["flu"] == 0 and rec["national"]["rsv"] == 0:
        raise ValueError(f"{year}-{week}: national values are all zero")
    return rec


def fetch(year, week):
    teiten = download(year, week, "teiten")
    if teiten is None:
        return None
    zensu = download(year, week, "zensu")
    if zensu is None:
        return None  # published together; try again on the next run
    return build(year, week, teiten, zensu)


def next_weeks(year, week):
    return [(year, week + 1)] + ([(year + 1, 1)] if week >= 52 else [])


def main(argv):
    db = json.load(open("data.json", encoding="utf-8"))
    weeks = {(w["year"], w["week"]): w for w in db["weeks"]}
    added = []
    if argv[:1] == ["--rebuild"]:
        year, week = int(argv[1]), int(argv[2])
        weeks = {k: v for k, v in weeks.items() if k < (year, week)}
        rec = fetch(year, week)
        if not rec:
            raise RuntimeError(f"{year}-{week} is not available")
        weeks[(year, week)] = rec; added.append(rec)
        limit = 120
    else:
        year, week = max(weeks)
        limit = 6
    for _ in range(limit):
        for y, w in next_weeks(year, week):
            rec = fetch(y, w)
            if rec:
                weeks[(y, w)] = rec; added.append(rec); year, week = y, w
                break
        else:
            break
    for rec in added:
        n = rec["national"]
        print(f"{rec['year']}年第{rec['week']}週 {rec['period']} " + " ".join(f"{k}={v}" for k, v in n.items()))
    if not added:
        print(f"no new week after {year}年第{week}週")
        return 3
    db["weeks"] = [weeks[k] for k in sorted(weeks)][-KEEP_WEEKS:]
    db["updated"] = time.strftime("%Y-%m-%d")
    db["source"] = "国立健康危機管理研究機構(JIHS) IDWR速報データ（定点把握・全数把握、都道府県別）"
    json.dump(db, open("data.json", "w", encoding="utf-8"), ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
