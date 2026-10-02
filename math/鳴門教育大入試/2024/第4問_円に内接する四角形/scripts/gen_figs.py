"""naruto2024_q4.html の図（インライン SVG）を生成して、HTML の
<!-- fig:NAME --> ... <!-- /fig:NAME --> の間を書き換える。

幾何は naruto2024_q4.tex の TikZ 図と同じ（弧 AB, BC, CD, DA の中心角を
2a, 2b, 2c, 2d とし、b = t を動かす）。図の下の AC・S の値もここで計算して入れる。

    python scripts/gen_figs.py
"""
import math
import pathlib
import re

HTML = pathlib.Path(__file__).resolve().parent.parent / "naruto2024_q4.html"
MIN_SEP = 17.0  # 頂点ラベルどうしの最小角距離（度）


def pol(r, th):
    return (r * math.cos(math.radians(th)), r * math.sin(math.radians(th)))


def inter(A, C, B, D):
    ax, ay = C[0] - A[0], C[1] - A[1]
    bx, by = D[0] - B[0], D[1] - B[1]
    det = -ax * by + ay * bx
    rx, ry = B[0] - A[0], B[1] - A[1]
    s = (-rx * by + ry * bx) / det
    return (A[0] + s * ax, A[1] + s * ay)


def angle_at(o, p, q):
    v = (p[0] - o[0], p[1] - o[1])
    w = (q[0] - o[0], q[1] - o[1])
    c = (v[0] * w[0] + v[1] * w[1]) / math.hypot(*v) / math.hypot(*w)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def area(ps):
    n = len(ps)
    return abs(sum(ps[i][0] * ps[(i + 1) % n][1] - ps[(i + 1) % n][0] * ps[i][1]
                   for i in range(n))) / 2


def xy(p):
    """数学座標 → SVG 座標（y 反転）"""
    return f"{p[0]:.2f},{-p[1]:.2f}"


def angle_mark(o, p1, p2, r, label, cls, lab_k=1.75):
    """頂点 o で o→p1, o→p2 がなす角の弧と記号"""
    a1 = math.atan2(p1[1] - o[1], p1[0] - o[0])
    a2 = math.atan2(p2[1] - o[1], p2[0] - o[0])
    d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    pts = [(o[0] + r * math.cos(a1 + d * i / 16), o[1] + r * math.sin(a1 + d * i / 16))
           for i in range(17)]
    mid = a1 + d / 2
    lx, ly = o[0] + r * lab_k * math.cos(mid), o[1] + r * lab_k * math.sin(mid)
    return (f'<polyline class="{cls}" points="{" ".join(xy(p) for p in pts)}"/>'
            f'<text class="g {cls}-t" x="{lx:.2f}" y="{-ly:.2f}">{label}</text>')


def spread_labels(groups):
    groups = sorted(groups, key=lambda g: g[0])
    for _ in range(200):
        moved = False
        for i in range(len(groups)):
            j = (i + 1) % len(groups)
            gap = (groups[j][0] - groups[i][0]) % 360
            if len(groups) > 1 and gap < MIN_SEP:
                push = (MIN_SEP - gap) / 2 + 0.01
                groups[i][0] -= push
                groups[j][0] += push
                moved = True
        if not moved:
            break
    return groups


def svg(view, body, label):
    x0, y0, w, h = view
    return (f'<svg class="fig" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" role="img" '
            f'text-anchor="middle" aria-label="{label}">{body}</svg>')


def panel(al, be, t, R=70):
    """α, β を固定し b = t としたときの四角形。退化（t が端）なら点線で描く。"""
    a, b, c, d = 180 - al - be + t, t, al - t, be - t
    arcs = [2 * a, 2 * b, 2 * c, 2 * d]
    k = max(range(4), key=lambda i: arcs[i])  # 一番大きい弧を上に向ける
    th_a = 90 - (sum(arcs[:k]) + arcs[k] / 2)
    th = [th_a, th_a + arcs[0], th_a + arcs[0] + arcs[1], th_a + arcs[0] + arcs[1] + arcs[2]]
    V = [pol(R, x) for x in th]
    A, B, C, D = V
    ymax = max(v[1] for v in V)
    out = [f'<circle class="circ" cx="0" cy="0" r="{R}"/>']
    quad = " ".join(xy(v) for v in V)
    if min(a, b, c, d) < 1e-9:
        out.append(f'<polygon class="edge dash" points="{quad}"/>')
        out.append(f'<line class="diag dash" x1="{A[0]:.2f}" y1="{-A[1]:.2f}" x2="{C[0]:.2f}" y2="{-C[1]:.2f}"/>')
        res = None
    else:
        P = inter(A, C, B, D)
        assert abs(angle_at(A, B, D) - al) < 1e-6 and abs(angle_at(P, A, D) - be) < 1e-6
        res = (math.dist(A, C) / R, area(V) / R ** 2)
        out.append(f'<polygon class="edge" points="{quad}"/>')
        out.append(f'<line class="thin" x1="{B[0]:.2f}" y1="{-B[1]:.2f}" x2="{D[0]:.2f}" y2="{-D[1]:.2f}"/>')
        out.append(f'<line class="diag" x1="{A[0]:.2f}" y1="{-A[1]:.2f}" x2="{C[0]:.2f}" y2="{-C[1]:.2f}"/>')
        out.append(angle_mark(A, B, D, 13, "α", "am"))
        out.append(angle_mark(P, A, D, 9, "β", "bm", 2.0))
    merged = {}
    for n, x in zip("ABCD", th):
        merged.setdefault(round(x % 360, 6), []).append(n)
    for lab_th, text in spread_labels([[k2, "=".join(v)] for k2, v in merged.items()]):
        p = pol(R * 1.2, lab_th)
        out.append(f'<text class="v" x="{p[0]:.2f}" y="{-p[1]:.2f}">{text}</text>')
    top = ymax + 0.33 * R
    view = (-R - 30, -top, 2 * R + 60, top + R + 22)
    return svg(view, "".join(out), f"α={al}°, β={be}°, x={t}° の四角形"), res


def fmt_caption(t, res, degenerate):
    if res is None:
        return f'<span class="f">x = {t}°</span>：{degenerate}'
    ac, s = res
    return f'<span class="f">x = {t}°</span>：<span class="f">AC ≈ {ac:.3f}</span>，<span class="f">S ≈ {s:.3f}</span>'


def grid(al, be, ts, degenerate):
    cells = []
    for t in ts:
        fig, res = panel(al, be, t)
        cells.append(f'<figure>{fig}<figcaption>{fmt_caption(t, res, degenerate)}</figcaption></figure>')
    return '<div class="figgrid">' + "".join(cells) + "</div>"


def main_figure(R=95):
    th = {"A": 205, "B": 285, "C": 20, "D": 115}
    V = {k: pol(R, v) for k, v in th.items()}
    A, B, C, D = V["A"], V["B"], V["C"], V["D"]
    P = inter(A, C, B, D)
    out = [f'<circle class="circ main" cx="0" cy="0" r="{R}"/>',
           f'<polygon class="edge" points="{" ".join(xy(V[k]) for k in "ABCD")}"/>',
           f'<line class="thin" x1="{A[0]:.2f}" y1="{-A[1]:.2f}" x2="{C[0]:.2f}" y2="{-C[1]:.2f}"/>',
           f'<line class="thin" x1="{B[0]:.2f}" y1="{-B[1]:.2f}" x2="{D[0]:.2f}" y2="{-D[1]:.2f}"/>',
           angle_mark(A, B, D, 17, "α", "am"),
           angle_mark(P, A, D, 13, "β", "bmr", 1.9)]
    for k, v in V.items():
        p = pol(R * 1.13, th[k])
        out.append(f'<circle class="dot" cx="{v[0]:.2f}" cy="{-v[1]:.2f}" r="2.6"/>')
        out.append(f'<text class="v" x="{p[0]:.2f}" y="{-p[1]:.2f}">{k}</text>')
    out.append(f'<circle class="dot" cx="{P[0]:.2f}" cy="{-P[1]:.2f}" r="2.6"/>')
    out.append(f'<text class="v" x="{P[0] + 11:.2f}" y="{-P[1] + 13:.2f}">P</text>')
    for lab, deg in (("2a", 245), ("2b", 332.5), ("2c", 67.5), ("2d", 160)):
        p = pol(R * 1.3, deg)
        out.append(f'<text class="arc-t" x="{p[0]:.2f}" y="{-p[1]:.2f}">{lab}</text>')
    s = R * 1.48
    return svg((-s, -s, 2 * s, 2 * s), "".join(out), "円に内接する四角形 ABCD と対角線の交点 P")


def graph():
    sx, sy, x0, y0 = 2.4, 62.0, 40.0, 185.0  # 1° あたり px / AC 1 あたり px / 原点

    def P(deg, ac):
        return (x0 + deg * sx, y0 - ac * sy)

    def curve(d0, d1, cls):
        pts = [P(d0 + (d1 - d0) * i / 60, 2 * math.sin(math.radians(d0 + (d1 - d0) * i / 60)))
               for i in range(61)]
        return f'<polyline class="{cls}" points="{" ".join(f"{x:.2f},{y:.2f}" for x, y in pts)}"/>'

    r3 = math.sqrt(3)
    o = []
    gx0, gy0 = P(0, 0)
    gx1, gy1 = P(120, 2.1)
    o.append(f'<rect class="okzone" x="{gx0:.1f}" y="{gy1:.1f}" width="{gx1 - gx0:.1f}" height="{gy0 - gy1:.1f}"/>')
    o.append(f'<line class="axis" x1="{x0}" y1="{y0}" x2="{P(192, 0)[0]:.1f}" y2="{y0}"/>')
    o.append(f'<line class="axis" x1="{x0}" y1="{y0}" x2="{x0}" y2="{P(0, 2.35)[1]:.1f}"/>')
    o.append(f'<text class="ax-t" x="{P(192, 0)[0] + 4:.1f}" y="{y0 + 4}" text-anchor="start">∠ABC</text>')
    o.append(f'<text class="ax-t" x="{x0 - 6}" y="{P(0, 2.35)[1] - 4:.1f}">AC</text>')
    for deg in (60, 90, 120, 180):
        x, _ = P(deg, 0)
        o.append(f'<line class="axis" x1="{x:.1f}" y1="{y0 - 3}" x2="{x:.1f}" y2="{y0 + 3}"/>')
        o.append(f'<text class="tick" x="{x:.1f}" y="{y0 + 16}">{deg}°</text>')
    for val, lab, d1 in ((2, "2", 90), (r3, "√3", 120)):
        _, y = P(0, val)
        o.append(f'<line class="guide" x1="{x0}" y1="{y:.1f}" x2="{P(d1, 0)[0]:.1f}" y2="{y:.1f}"/>')
        o.append(f'<text class="tick" x="{x0 - 14}" y="{y + 4:.1f}">{lab}</text>')
    o.append(f'<line class="guide" x1="{P(90, 0)[0]:.1f}" y1="{y0}" x2="{P(90, 0)[0]:.1f}" y2="{P(90, 2)[1]:.1f}"/>')
    o.append(curve(0, 180, "sin"))
    o.append(curve(0, 60, "sin ex1"))
    o.append(curve(120, 180, "sin ex2"))
    px, py = P(90, 2)
    o.append(f'<circle class="pk" cx="{px:.1f}" cy="{py:.1f}" r="4"/>')
    o.append(f'<text class="ok-t" x="{px:.1f}" y="{py - 10:.1f}">比較：取れる</text>')
    for deg, cls in ((60, "ex1"), (120, "ex2")):
        x, y = P(deg, r3)
        o.append(f'<circle class="open {cls}" cx="{x:.1f}" cy="{y:.1f}" r="4.5"/>')
    for deg, lx, cls, lab in ((60, 30, "ex1", "例1：近づくが取れない"),
                              (120, 150, "ex2", "例2：近づくが取れない")):
        tx, ty = P(lx, 2.62)
        px_, py_ = P(deg, r3)
        o.append(f'<line class="lead {cls}" x1="{tx:.1f}" y1="{ty + 9:.1f}" x2="{px_ + (tx - px_) * 0.12:.1f}" y2="{py_ - 7:.1f}"/>')
        o.append(f'<text class="{cls}-t" x="{tx:.1f}" y="{ty:.1f}">{lab}</text>')
    for i, (d0, d1, cls, lab) in enumerate(((0, 120, "ok", "比較 (0°, 120°)"),
                                            (0, 60, "ex1", "例1 (0°, 60°)"),
                                            (120, 180, "ex2", "例2 (120°, 180°)"))):
        y = y0 + 38 + 18 * i
        xa, xb = P(d0, 0)[0], P(d1, 0)[0]
        o.append(f'<line class="rng {cls}" x1="{xa:.1f}" y1="{y}" x2="{xb:.1f}" y2="{y}"/>')
        o.append(f'<circle class="open {cls}" cx="{xa:.1f}" cy="{y}" r="3.5"/>')
        o.append(f'<circle class="open {cls}" cx="{xb:.1f}" cy="{y}" r="3.5"/>')
        o.append(f'<text class="{cls}-t" x="{P(180, 0)[0] + 12:.1f}" y="{y + 4}" text-anchor="start">{lab}</text>')
    return svg((0, 0, 620, y0 + 100), "".join(o), "AC = 2 sin∠ABC のグラフと、各例で ∠ABC が動ける範囲")


def figures():
    ok_fig, ok_res = panel(60, 60, 15)
    assert abs(ok_res[0] - 2) < 1e-9 and abs(ok_res[1] - 1.5) < 1e-9
    return {
        "main": main_figure(),
        "ex1": grid(30, 30, [20, 10, 3, 0], 'B=C で三角形に退化（<span class="f">AC = √3</span>）'),
        "ex2": grid(150, 30, [10, 20, 27, 30], 'D=A で三角形に退化（<span class="f">AC = √3</span>）'),
        "ok": f'<figure class="single">{ok_fig}<figcaption><span class="f">x = 15°</span>：'
              f'<span class="f">AC = 2</span>（直径），<span class="f">S = 1.5</span></figcaption></figure>',
        "graph": graph(),
    }


def main():
    html = HTML.read_text(encoding="utf-8")
    for name, body in figures().items():
        pat = re.compile(rf"(<!-- fig:{name} -->).*?(<!-- /fig:{name} -->)", re.S)
        html, n = pat.subn(lambda m: m.group(1) + body + m.group(2), html)
        assert n == 1, f"marker fig:{name} が {n} 個"
    HTML.write_text(html, encoding="utf-8", newline="")
    print("figures written:", HTML.name)


if __name__ == "__main__":
    main()
