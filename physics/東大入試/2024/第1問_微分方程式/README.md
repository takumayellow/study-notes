# 東京大学 令和6(2024)年度 前期日程 理科 物理 第1問 ―― 微分方程式とラプラス変換による解答

傾いたベルトコンベア上の物体の運動。設問Ⅲ は「ばねで結ばれた2物体」で自由度が2になり、
$v_\mathrm{A}(t)$・$v_\mathrm{B}(t)$ という時間発展を問う。ここは保存則が原理的に届かない箇所で、
問題文は「重心から見れば単振動」「距離が $d$ 減ると力は $2kd$ 変化」という誘導で埋めている。
本稿はその誘導を使わず、連立微分方程式とラプラス変換で解く。

| ファイル | 内容 |
|---|---|
| `todai2024_q1.tex` | 問題文 + 解答解説の LaTeX ソース（`ltjsarticle` + LuaLaTeX、図はすべて TikZ） |
| `todai2024_q1.pdf` | コンパイル済み（9 ページ） |
| `scripts/verify.py` | sympy による全計算の検算（`python scripts/verify.py` で `ALL ASSERTIONS PASSED`） |

## 出典

問題文は東京大学が公表している PDF に基づく（図は本稿で描き直し）。

- 令和6(2024)年度第2次学力試験問題（理科の冊子 PDF）: <https://www.u-tokyo.ac.jp/content/400263417.pdf>

## ビルド

```bash
latexmk -pdflua -outdir=. -interaction=nonstopmode todai2024_q1.tex
```

## 解答の要点

| 設問 | 答 |
|---|---|
| Ⅰ(1) | $x_{\max}=\dfrac{v_0^2}{2g(\sin\theta_1+\mu'\cos\theta_1)}$ |
| Ⅰ(2) | $v=-v_0\sqrt{\dfrac{\sin\theta_1-\mu'\cos\theta_1}{\sin\theta_1+\mu'\cos\theta_1}}$ |
| Ⅱ(1) | $v=g(\mu'\cos\theta_2-\sin\theta_2)\,t$（$v=V$ に達した後は $V$ 一定） |
| Ⅱ(2) | $v=+v_0$（斜面上向き） |
| Ⅲ(1) | $d_0=\dfrac{mg\sin\theta_3}{k}$ |
| Ⅲ(2) | $\mu'=2\tan\theta_3$ |
| Ⅲ(3) | $v_\mathrm{G}=\dfrac{V}{2}$（一定） |
| Ⅲ(4) | $v_\mathrm{B}=\dfrac{V}{2}(1+\cos\omega t)$, $\ \omega=\sqrt{\dfrac{2k}{m}}$, $\ t_1=\pi\sqrt{\dfrac{m}{2k}}$ |
| Ⅲ(5) | $v_\mathrm{B}=V\bigl(1-\cos\omega_2(t-t_1)\bigr)$, $\ \omega_2=\sqrt{\dfrac{k}{m}}$ |
| Ⅲ(6) | $\mu\ge 2\tan\theta_3+\dfrac{V\sqrt{km}}{mg\cos\theta_3}$ |

## 微分方程式で解いた利点

- **設問(3)(4) の物理的洞察が要らない。** つり合い位置からのずれ $u_\mathrm{A},u_\mathrm{B}$ で運動方程式を
  書くと重力成分と初期張力が相殺して
  $m\ddot u_\mathrm{A}=-k(u_\mathrm{A}-u_\mathrm{B})$, $m\ddot u_\mathrm{B}=+k(u_\mathrm{A}-u_\mathrm{B})$
  になり、そのまま解けば $v_\mathrm{G}=V/2$ も $\omega=\sqrt{2k/m}$ も**結果として出る**。
  「重心は等速」「相対運動は単振動」「換算ばね定数は $2k$」を先に見抜く必要がない。
- **ラプラス変換なら洞察が代数に置き換わる。** 両式を変換すると $p$ についての連立1次方程式になり、
  和が $W_\mathrm{A}+W_\mathrm{B}=V/p$（＝重心の等速）、差が $W_\mathrm{A}-W_\mathrm{B}=-Vp/(p^2+\omega^2)$
  と自動的に分離する。重心座標・相対座標を「導入する」手続きが消える。
- **保存則では届かない理由が明示できる。** この系で書ける保存則は運動量 $mv_\mathrm{A}+mv_\mathrm{B}=mV$ と
  力学的エネルギー $\frac{1}{2}mv_\mathrm{A}^2+\frac{1}{2}mv_\mathrm{B}^2+\frac{1}{2}kr^2=\frac{1}{2}mV^2$ の2本だけで、
  どちらも $t$ を含まない。自由度2の時間発展を決めるには積分定数4個が必要なので、
  保存則2本では原理的に不足する。だから誘導が要る。

設問Ⅰ・Ⅱ では力がすべて定数（重力成分と動摩擦力）なので加速度は一定で、等加速度運動の公式で足りる。
微分方程式の出番は設問Ⅲ だけである。

## 検算

```bash
python scripts/verify.py
```

sympy で想定解法の全設問を再導出したうえで、誘導を使わない `dsolve` 経路とラプラス変換経路が
同じ $v_\mathrm{A}(t),v_\mathrm{B}(t)$ を返すことを `assert` している。
