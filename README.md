# study-notes

数学・物理の解説ノート置き場。HTML で書いて、そのままブラウザで読める形にしてある。

公開ページ: https://takumayellow.github.io/study-notes/

## 中身

| パス | 内容 |
|------|------|
| `math/重複組合せ/` | 重複組合せ（○と仕切り／nHr）の解説。基本編＋入試編（東大 1996後期理科第1問、2023前期文科第3問・理科第2問） |
| `math/鳴門教育大入試/` | 鳴門教育大の入試数学（2024 前期第4問 円に内接する四角形の面積と最大値の存否）。HTML ノート＋LaTeX ソース＋PDF |
| `math/東大入試/` | 東大入試の数学（2026 理系 全6問の解答）。HTML ページ＋PDF＋画像 |
| `physics/東大入試/` | 東大入試の物理（2024 第1問・2025 第3問の微分方程式、2026 第1問の解析力学）。LaTeX ソース＋検算スクリプト |
| `assets/style.css` | HTML ノート共通のスタイル |
| `index.html` | 目次（GitHub Pages のトップ） |

## HTML ノートのビルド

`math/重複組合せ/build.sh` が、HTML から

- `pdf/*.pdf` — A4 で印刷・配布用
- `png/*_N.png` — 縦長を約 2600px ごとに切った画像（LINE などで送る用）

を生成する。

```bash
bash math/重複組合せ/build.sh                        # フォルダ内の *.html すべて
bash math/重複組合せ/build.sh 重複組合せ_基本.html   # 指定分だけ
```

必要なもの: Windows 版 Google Chrome（headless で PDF / スクリーンショット生成）、`python` +
`Pillow` + `numpy`。PNG は全部白の行だけを切断点に選ぶので、文字の途中で切れることはない。

内容を増やして縦が `WIN_H`（既定 20000 × デバイススケール2）を超えると画像が途中で切れるため、
その場合はビルドが「上限に達しました」と言って止まる。`build.sh` の `WIN_H` を増やす。

## 物理ノートのビルド

各問題フォルダで `latexmk` などで `.tex` をコンパイルする。`scripts/verify.py` は解答の数値を
独立に計算し直して答え合わせをするためのもの（`python scripts/verify.py`）。
