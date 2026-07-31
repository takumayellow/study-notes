# 東京大学 令和8(2026)年度 前期日程 理科 物理 第1問 ―― 解析力学による解答

一輪車（動力内蔵の車輪が先端に付いた一様剛体棒）の力学。入試の想定解法はニュートン力学だが、
ここではラグランジュ形式で解き直している。

| ファイル | 内容 |
|---|---|
| `todai2026_q1.tex` | 問題文 + 解答解説の LaTeX ソース（`ltjsarticle` + LuaLaTeX、図はすべて TikZ） |
| `todai2026_q1.pdf` | コンパイル済み（9 ページ） |
| `scripts/verify.py` | sympy による全計算の検算（`python scripts/verify.py` で `ALL ASSERTIONS PASSED`） |

## 出典

問題文は東京大学が公表している PDF に基づく（図は本稿で描き直し）。

- 令和8(2026)年度第2次学力試験問題: <https://www.u-tokyo.ac.jp/ja/admissions/undergraduate/r8_exam.html>
- 理科の冊子 PDF: <https://www.u-tokyo.ac.jp/content/400239120.pdf>（物理 第1問は p.3–8）

## ビルド

```bash
latexmk -pdflua -outdir=. -interaction=nonstopmode todai2026_q1.tex
```

## 解答の要点

| 設問 | 答 |
|---|---|
| Ⅰ | $a_{\max}=\mu g$ |
| Ⅱ(1) | $\tan\theta = gR/v_0^2$ |
| Ⅱ(2) | $v_1=\sqrt{\mu g R}$ |
| Ⅱ(3) | $f=m\sqrt{a^2+v_0^4/R^2}$ |
| Ⅱ(4) | $a_{\max}=\sqrt{\mu^2g^2-v_0^4/R^2}$ |
| Ⅲ(1) | $\tan\theta = gR/v_0^2$（$\phi$ に依存しない） |
| Ⅲ(2) | $v_2=\sqrt{gR(\mu+\tan\phi)/(1-\mu\tan\phi)}=\sqrt{gR\tan(\phi+\arctan\mu)}$ |

解析力学で解いた利点:

- 傾き角 $\theta$ を一般化座標に取ると、未知の拘束力 $N,f$ は $\theta$ の Euler–Lagrange 方程式から
  自動的に落ちる（力のつり合いの図を描かずに Ⅱ(1)・Ⅲ(1) が 1 本の式で出る）。
- バンク角 $\phi$ はラグランジアンに定数 $mgz_\mathrm{P}$ としてしか入らないので $\theta$ の運動方程式を
  変えない。Ⅲ(1) が $\phi$ を含まない理由が計算前に見える。
- 拘束力を問う設問だけ未定乗数を復活させれば、重心の運動方程式＋摩擦円錐 $|f|\le\mu N$ に帰着する。
