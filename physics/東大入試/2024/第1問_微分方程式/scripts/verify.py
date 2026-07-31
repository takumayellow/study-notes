"""東大 令和6(2024)年度 前期 理科 物理 第1問（ベルトコンベア上の物体）の検算。

x 軸は斜面上向き。前半は入試の想定解法（等加速度公式・エネルギー保存・重心と相対運動への分離）
での検算、後半は設問Ⅲを「誘導なし」で解けるかの検証。

後半で確かめるのは、出題側が要求する3段の物理的洞察
  (a) 外力の和が 0 だから重心は等速と見抜く
  (b) 相対運動は単振動と見抜く
  (c) 問題文が与える「ばね定数 2k 相当」のヒントで omega = sqrt(2k/m) を当てる
を一切使わずに
  ルート1: 連立微分方程式を dsolve でそのまま解く
  ルート2: ラプラス変換で p の 1 次連立方程式に変換して解く
としても同じ答が出ること。どちらも重心座標・相対座標を人間が導入していない。

実行: python scripts/verify.py
"""
import io
import sys

import sympy as sp

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

m, g, k, V, v0, t = sp.symbols("m g k V v_0 t", positive=True)
th1, th2, th3 = sp.symbols("theta_1 theta_2 theta_3", positive=True)
mu, mup = sp.symbols("mu mu_prime", positive=True)

# ================================================================ 想定解法での検算
# ---------------------------------------------------------------- 設問 I（ベルト静止）
# 上昇中：重力も摩擦も斜面下向き
a_up = g * (sp.sin(th1) + mup * sp.cos(th1))
x_max = sp.simplify(v0**2 / (2 * a_up))
assert sp.simplify(x_max - v0**2 / (2 * g * (sp.sin(th1) + mup * sp.cos(th1)))) == 0

# 下降中：重力は下向き、摩擦は上向き
a_down = g * (sp.sin(th1) - mup * sp.cos(th1))
v_back = sp.simplify(sp.sqrt(2 * a_down * x_max))
expected_back = v0 * sp.sqrt(
    (sp.sin(th1) - mup * sp.cos(th1)) / (sp.sin(th1) + mup * sp.cos(th1))
)
assert sp.simplify(v_back - expected_back) == 0, v_back
# エネルギー収支でも同じ（摩擦の散逸 = 2 * mu' m g cos(th) * x_max）
E_check = sp.simplify(
    sp.Rational(1, 2) * m * v0**2 - 2 * mup * m * g * sp.cos(th1) * x_max
    - sp.Rational(1, 2) * m * expected_back**2
)
assert E_check == 0, E_check

# ---------------------------------------------------------------- 設問 II（ベルトが V で上昇）
# 物体はベルトより遅いので摩擦は斜面上向き。加速度は一定。
a_II = g * (mup * sp.cos(th2) - sp.sin(th2))
t_reach = sp.simplify(V / a_II)          # ベルトと同速になるまでの時間
v_of_t = a_II * t                        # 0 < t < t_reach
assert sp.simplify(v_of_t.subs(t, t_reach) - V) == 0

# II(2): 初速 -v0 で下降 → 戻ってくるまで摩擦の向きは変わらない（常にベルトの方が速い）
#        ので全区間で加速度は a_II 一定。等加速度なので同じ位置に戻ったときの速さは v0。
x_of_t = -v0 * t + a_II * t**2 / 2
t_ret = [s for s in sp.solve(sp.Eq(x_of_t, 0), t) if s != 0][0]
v_ret = sp.simplify((-v0 + a_II * t).subs(t, t_ret))
assert sp.simplify(v_ret - v0) == 0, v_ret     # 斜面上向きに v0

# ---------------------------------------------------------------- 設問 III（ばね連結）
# 配置: 斜面上向きを +x。B が下側（摩擦なし）、A が上側（ベルトに接し動摩擦 mu'）。
#       ばねは伸びており、A を斜面下向きに、B を斜面上向きに引く。
# III(1): B（摩擦なし）のつり合い: k*d0 = m g sin(th3)
d0 = m * g * sp.sin(th3) / k
assert sp.simplify(k * d0 - m * g * sp.sin(th3)) == 0

# III(2): A のつり合い: 動摩擦（上向き） = 重力成分 + ばねが A を引く力（下向き）
mup_val = sp.solve(sp.Eq(mup * m * g * sp.cos(th3), m * g * sp.sin(th3) + k * d0), mup)[0]
assert sp.simplify(mup_val - 2 * sp.tan(th3)) == 0, mup_val

# III(3)(4): 0 < t < t1。A に働く外力 = 摩擦 2mg sin - 重力 mg sin = +mg sin(th3)、
#            B に働く外力 = -mg sin(th3)。合計 0 なので重心は等速。
F_A = mup_val * m * g * sp.cos(th3) - m * g * sp.sin(th3)
F_B = -m * g * sp.sin(th3)
assert sp.simplify(F_A + F_B) == 0
v_G = V / 2
assert sp.simplify(v_G - (0 + V) / 2) == 0

# 相対運動：換算質量 m/2 の単振動
omega = sp.sqrt(2 * k / m)
assert sp.simplify(omega - sp.sqrt(k / (m / 2))) == 0
rel = -V * sp.cos(omega * t)                     # v_A - v_B
v_A = sp.simplify(v_G + rel / 2)
v_B = sp.simplify(v_G - rel / 2)
assert sp.simplify(v_A.subs(t, 0)) == 0
assert sp.simplify(v_B.subs(t, 0) - V) == 0
assert sp.simplify(v_B - V * (1 + sp.cos(omega * t)) / 2) == 0, v_B
t1 = sp.pi / omega
assert sp.simplify(t1 - sp.pi * sp.sqrt(m / (2 * k))) == 0
assert sp.simplify(v_A.subs(t, t1) - V) == 0     # A がはじめてベルトと同速
assert sp.simplify(v_B.subs(t, t1)) == 0         # このとき B は静止
# t1 でのばねの伸びは d0 に戻っている（相対座標は半周期で平衡点に戻る）
assert sp.simplify(sp.integrate(rel, (t, 0, t1))) == 0

# III(5): t > t1。A はベルトと一体（速度 V 一定）。B は角振動数 sqrt(k/m) の単振動。
omega2 = sp.sqrt(k / m)
s = sp.Symbol("s", positive=True)                # s = t - t1
v_B2 = V * (1 - sp.cos(omega2 * s))
assert sp.simplify(v_B2.subs(s, 0)) == 0         # t1 で連続（B は静止）
# B の運動方程式 m v_B' = k*(伸び - d0) を満たすか
stretch = d0 + (V / omega2) * sp.sin(omega2 * s)
assert sp.simplify(m * sp.diff(v_B2, s) - (k * stretch - m * g * sp.sin(th3))) == 0

# III(6): A が静止し続ける条件。ばねの最大の伸びは d0 + V*sqrt(m/k)。
stretch_max = d0 + V * sp.sqrt(m / k)
mu_min = sp.simplify((m * g * sp.sin(th3) + k * stretch_max) / (m * g * sp.cos(th3)))
expected_mu = 2 * sp.tan(th3) + V * sp.sqrt(k * m) / (m * g * sp.cos(th3))
assert sp.simplify(mu_min - expected_mu) == 0, mu_min

# ================================================================ 誘導なしで解けるかの検証
vA_ans = V * (1 - sp.cos(omega * t)) / 2
vB_ans = V * (1 + sp.cos(omega * t)) / 2

# ---------------------------------------------------------------- ルート1: dsolve
# 未知関数は A・B のつり合い位置からのずれ u_A, u_B。重心も相対座標も導入しない。
uA = sp.Function("u_A")
uB = sp.Function("u_B")
stretch_dyn = d0 + (uA(t) - uB(t))

eqA = sp.Eq(  # A: 動摩擦（斜面上向き） - 重力成分 - ばねが引く力（下向き）
    m * uA(t).diff(t, 2),
    mup_val * m * g * sp.cos(th3) - m * g * sp.sin(th3) - k * stretch_dyn,
)
eqB = sp.Eq(  # B: - 重力成分 + ばねが引く力（上向き）
    m * uB(t).diff(t, 2),
    -m * g * sp.sin(th3) + k * stretch_dyn,
)

sol = sp.dsolve(
    [eqA, eqB],
    [uA(t), uB(t)],
    ics={
        uA(0): 0,
        uB(0): 0,
        uA(t).diff(t).subs(t, 0): 0,
        uB(t).diff(t).subs(t, 0): V,
    },
)
sol_map = {eq.lhs: eq.rhs for eq in sol}
vA_dsolve = sp.simplify(sp.diff(sol_map[uA(t)], t))
vB_dsolve = sp.simplify(sp.diff(sol_map[uB(t)], t))
assert sp.simplify(sp.trigsimp(vA_dsolve - vA_ans)) == 0, vA_dsolve
assert sp.simplify(sp.trigsimp(vB_dsolve - vB_ans)) == 0, vB_dsolve

# ---------------------------------------------------------------- ルート2: ラプラス変換
# 速度を未知数にとり L[v_A] = W_A(p), L[v_B] = W_B(p)。ばねの伸びのつり合いからのずれ
# r(t) = u_A - u_B は r(0)=0 かつ r' = v_A - v_B なので L[r] = (W_A - W_B)/p。
# 洞察は不要で、p についての 1 次連立方程式を解くだけになる。
p = sp.Symbol("p", positive=True)
WA, WB = sp.symbols("W_A W_B")
R_lap = (WA - WB) / p
lap = sp.solve(
    [
        sp.Eq(m * (p * WA - 0), -k * R_lap),   # A: 定数項は打ち消し合って -k r だけ残る
        sp.Eq(m * (p * WB - V), k * R_lap),    # B: 同上で +k r
    ],
    [WA, WB],
    dict=True,
)[0]
vA_lap = sp.simplify(sp.trigsimp(sp.expand(
    sp.inverse_laplace_transform(sp.simplify(lap[WA]), p, t))))
vB_lap = sp.simplify(sp.trigsimp(sp.expand(
    sp.inverse_laplace_transform(sp.simplify(lap[WB]), p, t))))
assert sp.simplify(sp.trigsimp(vA_lap - vA_ans)) == 0, vA_lap
assert sp.simplify(sp.trigsimp(vB_lap - vB_ans)) == 0, vB_lap

# ---------------------------------------------------------------- 保存則では届かないことの確認
# エネルギー保存 + 重心運動量保存は 2 本。どちらも t を含まない関係式しか与えないので、
# 自由度 2 の系の時間発展 v_A(t), v_B(t) を決めることはできない。
vA_s, vB_s, r_s = sp.symbols("v_A v_B r", real=True)
P_cons = m * vA_s + m * vB_s
E_cons = m * vA_s**2 / 2 + m * vB_s**2 / 2 + k * r_s**2 / 2   # つり合い位置基準
r_ans = -(V / omega) * sp.sin(omega * t)
assert sp.simplify(P_cons.subs({vA_s: vA_ans, vB_s: vB_ans}) - m * V) == 0
assert sp.simplify(sp.trigsimp(
    E_cons.subs({vA_s: vA_ans, vB_s: vB_ans, r_s: r_ans}) - m * V**2 / 2
)) == 0
assert sp.diff(P_cons.subs({vA_s: vA_ans, vB_s: vB_ans}), t) == 0
assert sp.simplify(sp.diff(E_cons.subs({vA_s: vA_ans, vB_s: vB_ans, r_s: r_ans}), t)) == 0

print("設問I  (1) x_max =", x_max)
print("設問I  (2) v     =", expected_back, "（斜面下向き）")
print("設問II (1) v(t)  =", v_of_t, " (0<t<", sp.simplify(t_reach), "), 以後 V")
print("設問II (2) v     =", v_ret, "（斜面上向き）")
print("設問III(1) d0    =", d0)
print("設問III(2) mu'   =", mup_val)
print("設問III(3) v_G   =", v_G)
print("設問III(4) v_B   =", sp.simplify(v_B), ",  t1 =", t1)
print("設問III(5) v_B   =", v_B2, " (s = t - t1)")
print("設問III(6) mu   >=", expected_mu)
print()
print("誘導なし dsolve  v_A =", vA_dsolve)
print("誘導なし dsolve  v_B =", vB_dsolve)
print("誘導なし Laplace v_A =", vA_lap)
print("誘導なし Laplace v_B =", vB_lap)
print("保存則 2 本（運動量 mV・エネルギー mV^2/2）はいずれも t に依存せず、v(t) を決められない")
print("ALL ASSERTIONS PASSED")
