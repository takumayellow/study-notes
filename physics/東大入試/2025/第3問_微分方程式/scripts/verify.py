"""東大 令和7(2025)年度 物理 第3問 の検算。

設問Ⅰ：断熱容器のピストンに質量 m の台車が速さ v0 で衝突し、1 モルの単原子分子
理想気体（初期 V0, T0、ポアソンの法則 p V^(5/3) = 一定）を圧縮して押し返される。

設問Ⅰ(4) は「時刻 t と速度 v の関係のグラフを ①〜⑨ から選び理由を述べよ」。
真の姿は m dv/dt = -p(V) A という非線形微分方程式で閉形式の v(t) を持たないため、
出題側が「解かせる」のをやめて 9 択に落とした箇所である。

ここでは
  (a) エネルギー保存（＝入試の想定解）で v(x) と V1/V0, T1/T0 を出し、
  (b) 同じ問題を微分方程式として数値的に解いて v(t) を実際に求め、
両者が一致すること、および v(t) が「t1 を変曲点とする S 字」で
「t2 でちょうど -v0」「t2 - t1 = t1 - t0」になることを確認する。

設問Ⅱ：容器の中央を固定壁で仕切り、左右に 1 モルずつ封入する。圧縮（断熱）→
台車を固定して充分長く待つ（等容の熱伝導）→ 固定解除して断熱膨張、という 3 段。
こちらは温度の代数計算だけで閉じるので、想定解法を sympy で追う。
"""
import io
import sys

import numpy as np
import sympy as sp
from scipy.integrate import quad, solve_ivp

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

GAMMA = sp.Rational(5, 3)

# ================================================================ 設問Ⅰ
# ---------------------------------------------------------------- (a) 解析：エネルギー保存
m, v0, p0, V0, A, Rgas, T0 = sp.symbols("m v_0 p_0 V_0 A R T_0", positive=True)
u = sp.Symbol("u", positive=True)          # u = V / V0

K0 = m * v0**2 / 2                         # 台車の初期運動エネルギー
U0 = sp.Rational(3, 2) * p0 * V0           # 気体の初期内部エネルギー (= (3/2) R T0)

# 断熱変化での内部エネルギー増加 = (3/2)(pV - p0V0),  p = p0 u^(-5/3)
dU = sp.Rational(3, 2) * (p0 * V0 * u ** (1 - GAMMA) - p0 * V0)
v_sq = sp.simplify(v0**2 - 2 * dU / m)     # (1/2)mv^2 = K0 - dU

# v = 0 となる圧縮率 u1 = V1/V0
u1 = sp.simplify(sp.solve(sp.Eq(v_sq, 0), u)[0])
expected_u1 = (1 + K0 / U0) ** sp.Rational(-3, 2)
assert sp.simplify(u1 - expected_u1) == 0, (u1, expected_u1)

# T1/T0 = (V0/V1)^(2/3) = 1 + K0/U0
T_ratio = sp.simplify(u1 ** (1 - GAMMA))
assert sp.simplify(T_ratio - (1 + K0 / U0)) == 0, T_ratio

# 設問Ⅰ(1): K0 = m v0^2 / 2,  U0 = (3/2) R T0
assert sp.simplify(sp.Rational(3, 2) * Rgas * T0 - U0.subs(p0 * V0, Rgas * T0)) == 0

# ---------------------------------------------------------------- (b) 数値：微分方程式を直接解く
# 無次元化: m = v0 = p0 = V0 = A = 1。x はピストンの押し込み量、V = 1 - x。
u1_num = float(sp.N(expected_u1.subs({m: 1, v0: 1, p0: 1, V0: 1})))
x1_num = 1.0 - u1_num                      # 最大押し込み量

GAM = 5.0 / 3.0


def rhs(_t, y):
    """y = [x, v]。 m dv/dt = -p A,  p = p0 (V0/V)^gamma,  V = V0 - A x。"""
    x, v = y
    return [v, -((1.0 - x) ** (-GAM))]


def hits_V0(_t, y):
    """気体の体積が V0 に戻る（＝ピストンから離れる）瞬間。"""
    return y[0]


hits_V0.terminal = True
hits_V0.direction = -1

sol = solve_ivp(rhs, [0, 20], [0.0, 1.0], events=hits_V0,
                rtol=1e-12, atol=1e-14, dense_output=True, max_step=1e-3)
assert sol.status == 1, sol.message
t2 = float(sol.t_events[0][0])
v_at_t2 = float(sol.y_events[0][0][1])

# 1. t2 で速度はちょうど -v0（可逆断熱なのでエネルギーが完全に戻る）
assert abs(v_at_t2 + 1.0) < 1e-8, v_at_t2

# 2. 最大押し込み量が解析解と一致
x_max = float(sol.y[0].max())
assert abs(x_max - x1_num) < 1e-6, (x_max, x1_num)

# 3. v(x) が解析解（エネルギー保存）と一致
v_sq_num = sp.lambdify(u, v_sq.subs({m: 1, v0: 1, p0: 1, V0: 1}), "numpy")
ts = np.linspace(0, t2, 2001)
xs, vs = sol.sol(ts)
ok = xs < x1_num - 1e-6
resid = np.abs(vs[ok] ** 2 - v_sq_num(1.0 - xs[ok]))
assert resid.max() < 1e-9, resid.max()

# 4. t1（v=0 の時刻）が中点：t2 - t1 == t1 - t0
i_min = int(np.argmin(np.abs(vs)))
t1_num = float(ts[i_min])
assert abs(t1_num - t2 / 2) < 1e-3, (t1_num, t2 / 2)

# t1 は求積でも出せる（v(x) が分かっているので t = ∫ dx / v）
t1_quad, _ = quad(lambda x: 1.0 / np.sqrt(max(v_sq_num(1.0 - x), 0.0)),
                  0.0, x1_num, points=[x1_num], limit=200)
assert abs(t1_quad - t1_num) < 1e-3, (t1_quad, t1_num)

# 5. 形状：dv/dt = -p は t1 で最小（最も急）→ v(t) は t1 を変曲点とする S 字。
acc = -((1.0 - xs) ** (-GAM))
i_infl = int(np.argmin(acc))
assert abs(ts[i_infl] - t1_num) < 1e-2, (ts[i_infl], t1_num)
assert np.all(np.diff(acc[: i_infl - 1]) < 0)      # t1 まで加速度は単調に急になる
assert np.all(np.diff(acc[i_infl + 1:]) > 0)       # t1 以降は単調に緩む
assert acc.max() - acc.min() > 0.5 * abs(acc.min())  # 直線（等加速度）ではない

# 6. 選択肢の判定：行＝t2 での v、列＝t0〜t2 の曲がり方
#    行1（v(t2) = -v0）× 列3（減速が t1 で最大・両端で最小）＝ ③
row = 1 if abs(v_at_t2 + 1.0) < 1e-6 else (2 if v_at_t2 > -1.0 else 3)
col = 3 if abs(ts[i_infl] - t1_num) < 1e-2 and acc[0] > acc.min() else 0
assert (row, col) == (1, 3), (row, col)
CHOICE = {(1, 1): "①", (1, 2): "②", (1, 3): "③",
          (2, 1): "④", (2, 2): "⑤", (2, 3): "⑥",
          (3, 1): "⑦", (3, 2): "⑧", (3, 3): "⑨"}[(row, col)]
assert CHOICE == "③"

# ================================================================ 設問Ⅱ
# 左：ピストン側（体積可変）、右：容積 V0 固定。どちらも 1 モル。
T1s, T3s, T4s = sp.symbols("T_1 T_3 T_4", positive=True)
x = sp.Symbol("x", positive=True)          # x = K0 / U0

# 段1（t0→t1）：左だけ断熱圧縮。K0 が左の内部エネルギー増加になる。
T1_val = T0 * (1 + x)
assert sp.simplify(T1_val / T0 - (1 + K0 / U0).subs(K0 / U0, x)) == 0

# 段2（t1→t3）：台車を固定 → 左右とも体積一定、固定壁を通じた熱移動のみ。
#   全内部エネルギー保存： (3/2)R T1 + (3/2)R T0 = 2 * (3/2)R T3
T3_val = sp.simplify((T1_val + T0) / 2)
assert sp.simplify(T3_val - T0 * (1 + x / 2)) == 0

# 段3（t3→t4）：左が V1 → V0 へ断熱膨張。(V1/V0)^(2/3) = T0/T1。
T4_val = sp.simplify(T3_val * T0 / T1_val)
assert sp.simplify(T4_val - T0 * (1 + x / 2) / (1 + x)) == 0

# Ⅱ(1)：K4 = 左の気体が失った内部エネルギー = (3/2)R(T3 - T4)
K4 = sp.Rational(3, 2) * Rgas * (T3s - T4s)

# Ⅱ(2)：大小関係 T4 < T0 < T3 < T1
#   3 つの差を閉じた形に整理すると、x>0 でいずれも正であることが式の上で分かる。
assert sp.simplify(T0 - T4_val - T0 * (x / 2) / (1 + x)) == 0          # T0 - T4 = T0 (x/2)/(1+x) > 0
assert sp.simplify(T3_val - T0 - T0 * x / 2) == 0                      # T3 - T0 = T0 x/2      > 0
assert sp.simplify(T1_val - T3_val - T0 * x / 2) == 0                  # T1 - T3 = T0 x/2      > 0

# Ⅱ(3)：e = |v4/v0| = sqrt(K4/K0)
K4_val = sp.simplify(sp.Rational(3, 2) * Rgas * (T3_val - T4_val))
K0_val = sp.simplify(x * sp.Rational(3, 2) * Rgas * T0)              # K0 = x U0
e_val = sp.simplify(sp.sqrt(K4_val / K0_val))
e_expected = sp.sqrt((2 + x) / (2 * (1 + x)))
assert sp.simplify(e_val**2 - e_expected**2) == 0, (e_val, e_expected)
# K0, U0 のみで書いた形： e = sqrt((2U0 + K0) / (2(U0 + K0)))
K0sym, U0sym = sp.symbols("K_0 U_0", positive=True)
e_KU = sp.sqrt((2 * U0sym + K0sym) / (2 * (U0sym + K0sym)))
assert sp.simplify(e_KU.subs(K0sym, x * U0sym)**2 - e_expected**2) == 0
assert sp.N(e_expected.subs(x, 1)) < 1                                # 必ず e < 1

# ================================================================ 出力
print("設問Ⅰ(1)  K_0 =", K0, "  U_0 = (3/2) R T_0")
print("設問Ⅰ(2)  T_1/T_0 =", sp.simplify(T_ratio))
print("設問Ⅰ(3)  V_1/V_0 =", sp.simplify(expected_u1))
print("設問Ⅰ(4)  選択肢 =", CHOICE, " （行=t_2 で -v_0、列=減速が t_1 で最大）")
print(f"  無次元化 (m=v_0=p_0=V_0=A=1) の数値解:")
print(f"    最大押し込み x_1 = {x_max:.9f}  (解析解 {x1_num:.9f})")
print(f"    t_1 = {t1_num:.6f}   求積 {t1_quad:.6f}   t_2 = {t2:.6f}   t_2/2 = {t2/2:.6f}")
print(f"    v(t_2) = {v_at_t2:.12f}  (= -v_0)")
print(f"    dv/dt: 開始 {acc[0]:.4f} → 最小 {acc.min():.4f} (t={ts[i_infl]:.4f}) → 終了 {acc[-1]:.4f}")
print("設問Ⅱ(1)  K_4 =", K4)
print("設問Ⅱ(2)  T_4 < T_0 < T_3 < T_1")
print("           T_1/T_0 =", sp.simplify(T1_val / T0), "  T_3/T_0 =", sp.simplify(T3_val / T0),
      "  T_4/T_0 =", sp.simplify(T4_val / T0), " （x = K_0/U_0）")
print("設問Ⅱ(3)  e =", e_KU)
print("ALL ASSERTIONS PASSED")
