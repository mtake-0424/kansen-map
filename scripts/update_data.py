"""Download newly published IDWR weekly sentinel CSVs from JIHS and merge them into data.json.

Run from the repository root:  python3 scripts/update_data.py
Exit code 0 = data.json changed, 3 = no new week yet, 1 = error.
"""
import csv, io, json, re, sys, time, urllib.error, urllib.request

BASE = "https://id-info.jihs.go.jp/surveillance/idwr/provisional"
PREFS = ("北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 "
         "富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 "
         "鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 "
         "鹿児島県 沖縄県").split()


def num(x):
    try:
        return float(x)
    except ValueError:
        return 0.0  # "-" means zero reports


def download(year, week):
    """Return the decoded CSV text, or None if that week is not published yet."""
    for w in (f"{week:02d}", str(week)):
        url = f"{BASE}/{year}/{w}/{year}-{w}-teiten.csv"
        req = urllib.request.Request(url, headers={"User-Agent": "kansen-map-updater"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return r.read().decode("cp932", errors="replace"), url
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                time.sleep(5 * (attempt + 1))
            except urllib.error.URLError:
                time.sleep(5 * (attempt + 1))
        else:
            raise RuntimeError(f"could not download {url}")
    return None, None


def parse(year, week, text):
    rows = list(csv.reader(io.StringIO(text)))
    # row 0: title, row 1: "2026年46週(11月09日～11月15日)", rows 2-3: headers, then 全国 + 47 prefectures
    nums = re.findall(r"\d+", rows[1][0])
    data = [r for r in rows[4:] if any(c.strip() for c in r)]
    if len(data) != 48:
        raise ValueError(f"{year}-{week}: expected 48 data rows, got {len(data)}")
    head = rows[2]
    if "インフルエンザ" not in head[1] or "ＲＳ" not in head[3]:
        raise ValueError(f"{year}-{week}: unexpected column headers {head[1]!r} {head[3]!r}")
    if not data[0][0].startswith("総数"):
        raise ValueError(f"{year}-{week}: first row is not 総数")
    rec = {"year": year, "week": week,
           "period": f"{int(nums[2])}/{int(nums[3])}〜{int(nums[4])}/{int(nums[5])}",
           "national": {"flu": num(data[0][2]), "rsv": num(data[0][4])}, "prefs": {}}
    for name, r in zip(PREFS, data[1:]):
        if not r[0].startswith(name):
            raise ValueError(f"{year}-{week}: expected {name}, got {r[0]!r}")
        rec["prefs"][name] = {"flu": num(r[2]), "rsv": num(r[4]),
                              "flu_n": int(num(r[1])), "rsv_n": int(num(r[3]))}
    return rec


def main():
    db = json.load(open("data.json", encoding="utf-8"))
    weeks = {(w["year"], w["week"]): w for w in db["weeks"]}
    year, week = max(weeks)
    added = []
    for _ in range(6):  # catch up at most 6 weeks per run
        candidates = [(year, week + 1)] + ([(year + 1, 1)] if week >= 52 else [])
        for y, w in candidates:
            text, url = download(y, w)
            if text:
                rec = parse(y, w, text)
                weeks[(y, w)] = rec
                added.append(rec)
                print(f"added {y}年第{w}週 {rec['period']} 全国 flu={rec['national']['flu']} rsv={rec['national']['rsv']}  ({url})")
                year, week = y, w
                break
        else:
            break
    if not added:
        print(f"no new week after {year}年第{week}週")
        return 3
    db["weeks"] = [weeks[k] for k in sorted(weeks)]
    db["updated"] = time.strftime("%Y-%m-%d")
    json.dump(db, open("data.json", "w", encoding="utf-8"), ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
