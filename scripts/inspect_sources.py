import csv, io, urllib.request, sys
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kansen-map-updater"}), timeout=60).read()
for kind in ["zensu"]:
    t = get(f"https://id-info.jihs.go.jp/surveillance/idwr/provisional/2026/46/2026-46-{kind}.csv").decode("cp932", "replace")
    rows = list(csv.reader(io.StringIO(t, newline="")))
    print(f"== {kind}: {len(rows)} rows")
    for i, r in enumerate(rows[:6]): print(i, [ (j,c) for j,c in enumerate(r) if "百日" in c or j<3 ])
    for i, r in enumerate(rows[6:12]): print(i+6, r[:12])
    print("last", rows[-3:])
import openpyxl
open("/tmp/pop.xlsx", "wb").write(get("https://www.stat.go.jp/data/jinsui/2024np/zuhyou/05k2024-2.xlsx"))
wb = openpyxl.load_workbook("/tmp/pop.xlsx", data_only=True)
for ws in wb.worksheets:
    print("== sheet", ws.title, ws.max_row, ws.max_column)
    for row in ws.iter_rows(min_row=1, max_row=70, values_only=True):
        if any(v is not None for v in row): print(row[:8])
