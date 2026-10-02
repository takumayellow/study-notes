# 鳴門教育大学 令和6(2024)年度 前期日程 数学 第4問 ―― 円に内接する四角形の面積

円に内接する四角形 ABCD（対角線の交点 P）の面積 $S$ を扱う問題。(2)(ii) は「$S$ に最大値が
存在するかどうかを調べよ」で、$\alpha=\angle\mathrm{BAD}$, $\beta=\angle\mathrm{APD}$ は**固定された定数**
として与えられる。したがって答えは $(\alpha,\beta)$ による場合分けになり、最大値が存在しない側では
四角形が三角形に退化する方向にしか $S$ を大きくできない。本稿はその破綻の仕方を具体的な角度と図で示す。

| ファイル | 内容 |
|---|---|
| `naruto2024_q4.html` | 同じ内容の HTML ノート（サイト掲載用。図はインライン SVG） |
| `scripts/gen_figs.py` | HTML の図を生成して `<!-- fig:NAME -->` の間に書き込む（`python scripts/gen_figs.py`） |
| `naruto2024_q4.tex` | 問題文 + 解答解説の LaTeX ソース（`ltjsarticle` + LuaLaTeX、図はすべて TikZ） |
| `naruto2024_q4.pdf` | コンパイル済み（5 ページ） |

## 出典

問題文は鳴門教育大学が公表している PDF に基づく（図は本稿で描き直し）。大学は解答例を公表していない。

- 令和6年度 前期日程「数学」（5問中4問選択）: <https://www.naruto-u.ac.jp/wp-content/uploads/2026/02/R6zenkisuugaku.pdf>

## ビルド

```bash
latexmk -pdflua -outdir=. -interaction=nonstopmode naruto2024_q4.tex
```

## 解答の要点

| 設問 | 答 |
|---|---|
| (1) | $S=\dfrac12\,\mathrm{AC}\cdot\mathrm{BD}\,\sin\angle\mathrm{APD}$ |
| (2)(i) | $S=\mathrm{AC}\,\sin\alpha\sin\beta$ |
| (2)(ii) | $\lvert\alpha-\beta\rvert<90^\circ$ かつ $90^\circ<\alpha+\beta<270^\circ$ のとき最大値 $2\sin\alpha\sin\beta$（AC が直径）。それ以外のとき最大値は存在しない |
