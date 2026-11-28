# 感染症流行マップ

インフルエンザ、RSウイルス感染症、A群溶血性レンサ球菌咽頭炎、手足口病、ヘルパンギーナ、マイコプラズマ肺炎、新型コロナ（COVID-19）の都道府県別「定点当たり報告数」と、百日咳の人口10万人あたり報告数を日本地図で色分けして表示します。

- データ：国立健康危機管理研究機構（JIHS）[IDWR速報データ](https://id-info.jihs.go.jp/surveillance/idwr/provisional/sokuhou.html) 定点把握疾患（週報告）都道府県別
- 自動更新：GitHub Actions（`.github/workflows/update.yml`）が火〜金に1日2回 JIHS を確認し、新しい週が公開されていれば `data.json` に追加してコミットします。GitHub Pages がそれを公開します。
- 手動更新：リポジトリの「Actions」→「週次データ更新」→「Run workflow」。
- 地図データ：[jpn-atlas](https://github.com/dhenri/jpn-atlas)（BSD-3-Clause）を簡略化した `pref_paths.json`

| ファイル | 内容 |
|---|---|
| `index.html` | 地図ページ |
| `data.json` | 週ごとの都道府県別データ |
| `pref_paths.json` | 都道府県の形（SVG） |
| `population.json` | 都道府県人口（総務省統計局 人口推計 2024年10月1日現在）。百日咳の人口あたり計算に使用 |
| `scripts/update_data.py` | JIHS から新しい週を取得して `data.json` に追加 |

## スマホのホーム画面に追加する（アプリとして使う）
- iPhone（Safari）：共有ボタン →「ホーム画面に追加」
- Android（Chrome）：メニュー（︙）→「アプリをインストール」または「ホーム画面に追加」

`manifest.webmanifest` と `sw.js`（オフライン時は前回のデータを表示）でPWAとして動きます。

## データを最初から作り直す
Actions →「週次データ更新」→「Run workflow」で、`rebuild_from` に開始週（例 `2025-36`）を入れて実行します。
