# 感染症流行マップ

インフルエンザとRSウイルス感染症の都道府県別「定点当たり報告数」を日本地図で色分けして表示します。

- データ：国立健康危機管理研究機構（JIHS）[IDWR速報データ](https://id-info.jihs.go.jp/surveillance/idwr/provisional/sokuhou.html) 定点把握疾患（週報告）都道府県別
- 自動更新：GitHub Actions（`.github/workflows/update.yml`）が火〜金に1日2回 JIHS を確認し、新しい週が公開されていれば `data.json` に追加してコミットします。GitHub Pages がそれを公開します。
- 手動更新：リポジトリの「Actions」→「週次データ更新」→「Run workflow」。
- 地図データ：[jpn-atlas](https://github.com/dhenri/jpn-atlas)（BSD-3-Clause）を簡略化した `pref_paths.json`

| ファイル | 内容 |
|---|---|
| `index.html` | 地図ページ |
| `data.json` | 週ごとの都道府県別データ |
| `pref_paths.json` | 都道府県の形（SVG） |
| `scripts/update_data.py` | JIHS から新しい週を取得して `data.json` に追加 |

## スマホのホーム画面に追加する（アプリとして使う）
- iPhone（Safari）：共有ボタン →「ホーム画面に追加」
- Android（Chrome）：メニュー（︙）→「アプリをインストール」または「ホーム画面に追加」

`manifest.webmanifest` と `sw.js`（オフライン時は前回のデータを表示）でPWAとして動きます。
