# -*- coding: utf-8 -*-
"""東大2026(令和8)物理 第1問 を解析力学で解く際の検算."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
import sympy as sp

t = sp.Symbol('t')
m, L, g, R, mu, phi, a, v0 = sp.symbols('m L g R mu phi a v_0', positive=True)
th = sp.Function('theta')(t)
psi = sp.Function('psi')(t)

# ---------- 設問II/III: 円運動 ----------
# 棒上の接地点から距離 s の点: rho = R - s cos th, z = z0 + s sin th, 方位角 psi
s = sp.Symbol('s', positive=True)
rho = R - s*sp.cos(th)
z = s*sp.sin(th)
v2 = sp.diff(rho, t)**2 + rho**2*sp.diff(psi, t)**2 + sp.diff(z, t)**2
T = sp.integrate(sp.Rational(1,2)*(m/L)*v2, (s, 0, L)).expand()
T_expect = sp.Rational(1,2)*m*(L**2/3*sp.diff(th,t)**2
        + sp.diff(psi,t)**2*(R**2 - R*L*sp.cos(th) + L**2*sp.cos(th)**2/3))
assert sp.simplify(T - T_expect) == 0, "T mismatch"
V = sp.integrate((m/L)*g*z, (s, 0, L))
assert sp.simplify(V - m*g*L*sp.sin(th)/2) == 0

Lag = T - V
EOM = sp.diff(sp.diff(Lag, sp.diff(th,t)), t) - sp.diff(Lag, th)
# 定常円運動: psi' = omega 一定, th' = th'' = 0
om = sp.Symbol('omega', positive=True)
TH = sp.Symbol('Theta')
steady = EOM.subs({sp.diff(th,t,2):0, sp.diff(th,t):0, sp.diff(psi,t,2):0,
                   sp.diff(psi,t):om, th:TH})
steady = sp.simplify(steady)
print("定常条件 (厳密):", sp.factor(steady))
# L << R の極限
lead = sp.simplify(sp.expand(steady/(m*L/2)).subs(L,0))
print("L<<R での定常条件:", lead)
chk = sp.simplify(lead.subs(om, v0/R).subs(TH, sp.atan(g*R/v0**2)))
print("tan(theta)=gR/v0^2 を代入 ->", chk)
assert chk == 0

# 安定性: d(theta'')/d(theta) の符号（>0 なら不安定）
# L<<R での theta の運動方程式: theta'' = (3/2L)(R om^2 sin - g cos)
TH2 = sp.Symbol('Theta')
acc_lead = sp.Rational(3,2)/L*(R*om**2*sp.sin(TH2) - g*sp.cos(TH2))
# 厳密 EOM を (m L^2/3) で割り, L->0 とした主要項と一致することを確認
exact_acc = sp.solve(sp.Eq(EOM.subs({sp.diff(psi,t,2):0, sp.diff(psi,t):om}), 0),
                     sp.diff(th,t,2))[0]
exact_acc = sp.expand(exact_acc.subs({sp.diff(th,t):0}).subs(th, TH2))
assert sp.simplify(sp.limit(exact_acc*L - acc_lead*L, L, 0)) == 0, exact_acc
dacc = sp.diff(acc_lead, TH2)
print("d(theta'')/d(theta) =", sp.simplify(dacc.subs(om, v0/R)),
      "-> 0<Theta<pi/2 で正 (不安定平衡)")
chk_unstable = float(dacc.subs({om:sp.Rational(1,1), R:2, g:sp.Rational(98,10),
                                L:1, TH2:sp.atan(sp.Rational(98,10)*2/(2**2*1))}))
assert chk_unstable > 0, chk_unstable

# ---------- 設問I: 直線加速 ----------
xP = sp.Function('x')(t)
xs = xP + s*sp.cos(th); zs = s*sp.sin(th)
v2b = sp.diff(xs,t)**2 + sp.diff(zs,t)**2
Tb = sp.integrate(sp.Rational(1,2)*(m/L)*v2b, (s,0,L))
Vb = m*g*L*sp.sin(th)/2
Lb = Tb - Vb
EOMb = sp.diff(sp.diff(Lb, sp.diff(th,t)), t) - sp.diff(Lb, th)
steadyb = sp.simplify(EOMb.subs({sp.diff(th,t,2):0, sp.diff(th,t):0,
                                 sp.diff(xP,t,2):a, th:TH}))
print("設問I 定常条件:", sp.factor(steadyb))
chkb = sp.simplify(steadyb.subs(TH, sp.atan(g/a)))
print("設問I tan(theta)=g/a を代入 ->", chkb)
assert chkb == 0

# ---------- III(2): バンク路の最大速さ ----------
N, f, v = sp.symbols('N f v', positive=True)
eqs = [sp.Eq(N*sp.sin(phi) + f*sp.cos(phi), m*v**2/R),
       sp.Eq(N*sp.cos(phi) - f*sp.sin(phi), m*g)]
solc = sp.solve(eqs, [N, f], dict=True)[0]
print("N =", sp.simplify(solc[N]), "  f =", sp.simplify(solc[f]))
assert sp.simplify(solc[N] - m*(v**2*sp.sin(phi)/R + g*sp.cos(phi))) == 0
assert sp.simplify(solc[f] - m*(v**2*sp.cos(phi)/R - g*sp.sin(phi))) == 0
vsq = sp.solve(sp.Eq(solc[f], mu*solc[N]), v**2)[0]
v2max = sp.simplify(sp.sqrt(sp.simplify(vsq)))
print("v_2 =", v2max)
target = sp.sqrt(g*R*(mu + sp.tan(phi))/(1 - mu*sp.tan(phi)))
assert sp.simplify(sp.expand_trig(v2max**2 - target**2)) == 0, (v2max, target)
# phi -> 0 で v_1 に一致
assert sp.simplify(v2max.subs(phi, 0) - sp.sqrt(mu*g*R)) == 0
# tan(phi+arctan mu) 表現
assert sp.simplify(sp.expand_trig(sp.tan(phi + sp.atan(mu))) - (mu+sp.tan(phi))/(1-mu*sp.tan(phi))) == 0

# ---------- II(4): 加速の上限 ----------
amax = sp.sqrt((mu*g)**2 - (v0**2/R)**2)
assert sp.simplify(sp.sqrt(amax**2 + (v0**2/R)**2) - mu*g) == 0
print("a_max(II) =", amax)

# ---------- 数値例 (mu=0.8, R=20m, g=9.8) ----------
num = {g:9.8, R:20, mu:sp.Rational(8,10)}
v1n = float(sp.sqrt(mu*g*R).subs(num))
print(f"v_1 = {v1n:.3f} m/s = {v1n*3.6:.1f} km/h")
for pd in (0, 10, 20, 30, 40):
    val = float(v2max.subs(num).subs(phi, sp.rad(pd)))
    print(f"  phi={pd:2d}deg : v_2 = {val:6.3f} m/s = {val*3.6:5.1f} km/h  (v2/v1={val/v1n:.3f})")
    assert val >= v1n - 1e-9
print("ALL ASSERTIONS PASSED")
