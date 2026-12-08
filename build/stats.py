"""Build app/content/stats.json — Statistical Inference, Chapter 1:
Normal law, Chi-square law, Student's law (TEK-UP course + Tutorial 1).

Every table number comes from build/stats_tables.json, which was parsed from the
three official tables given with the course (Table 1 normal, Table 2 chi-square,
Table 3 Student). Run:  python3 build/stats.py
"""
import json, math, random, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TB = json.load(open(ROOT / "build" / "stats_tables.json"))
N, CHI, CA, TT, TA = TB["normal"], TB["chi2"], TB["chi2_alpha"], TB["t"], TB["t_alpha"]


def zt(a):            # table 1: P(Z >= a), a >= 0, two decimals
    return N[f"{abs(a):.2f}"]


def f5(x): return f"{x:.5f}"


def interp(x, x1, y1, x2, y2):  # linear interpolation, course formula
    return y1 + (y2 - y1) * (x - x1) / (x2 - x1)


def chi_row(k): return dict(zip(CA, CHI[str(k)]))
def t_row(k): return dict(zip(TA, TT[str(k)]))


def inv_z(p):         # closest value inside table 1 (course method)
    best = min(N.items(), key=lambda kv: (abs(kv[1] - p), float(kv[0])))
    return float(best[0])


# ---------------------------------------------------------------- drawings
def npdf(z): return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)


def chipdf(x, k):
    if x <= 0: return 0.0
    return x ** (k / 2 - 1) * math.exp(-x / 2) / (2 ** (k / 2) * math.gamma(k / 2))


def tpdf(x, k):
    return math.gamma((k + 1) / 2) / (math.sqrt(k * math.pi) * math.gamma(k / 2)) * (1 + x * x / k) ** (-(k + 1) / 2)


def curve_pts(pdf, lo, hi, x0, base, w, h, peak, n=70):
    out = []
    for i in range(n + 1):
        z = lo + (hi - lo) * i / n
        out.append((x0 + (z - lo) / (hi - lo) * w, base - h * pdf(z) / peak))
    return out


def d_line(pts): return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def d_area(pdf, lo, hi, a, b, x0, base, w, h, peak):
    a, b = max(a, lo), min(b, hi)
    pts = [p for p in curve_pts(pdf, lo, hi, x0, base, w, h, peak, 140)
           if x0 + (a - lo) / (hi - lo) * w - .01 <= p[0] <= x0 + (b - lo) / (hi - lo) * w + .01]
    xa, xb = x0 + (a - lo) / (hi - lo) * w, x0 + (b - lo) / (hi - lo) * w
    return f"M{xa:.1f} {base} L" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f" L{xb:.1f} {base} Z"


def X(z, lo, hi, x0, w): return x0 + (z - lo) / (hi - lo) * w


def bell_dia(shade=(), marks=(), w=500, h=170, title=None, col="red", lo=-3.5, hi=3.5):
    """Board diagram: N(0,1) bell with shaded zones and labelled marks."""
    x0, base, H, pk = 10, h - 30, h - 50, npdf(0)
    items = []
    if title: items.append(["text", w / 2, 10, title, "blue", 16])
    for a, b in shade:
        items.append(["area", d_area(npdf, lo, hi, a, b, x0, base, w - 20, H, pk), col])
    items.append(["curve", d_line(curve_pts(npdf, lo, hi, x0, base, w - 20, H, pk)), "ink"])
    items.append(["curve", f"M{x0} {base} L{x0 + w - 20} {base}", "ink"])
    for z, lab, c in marks:
        xx = X(z, lo, hi, x0, w - 20)
        items.append(["curve", f"M{xx:.1f} {base - 6} L{xx:.1f} {base + 6}", c])
        items.append(["text", xx, base + 18, lab, c, 15])
    return {"w": w, "h": h, "items": items}


def svg_bell(shade=(), marks=(), caption="", pdf=npdf, lo=-3.5, hi=3.5, w=340, h=130, extra=None, col="--red"):
    """Static inline SVG for lessons (hand-drawn look via fonts + colours)."""
    x0, base, H = 10, h - 28, h - 42
    pk = max(pdf(lo + (hi - lo) * i / 200) for i in range(201))
    s = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;max-width:{w + 60}px;display:block;margin:8px auto" role="img" aria-label="{caption}">']
    for a, b in shade:
        s.append(f'<path d="{d_area(pdf, lo, hi, a, b, x0, base, w - 20, H, pk)}" fill="var({col})" fill-opacity=".3"/>')
    s.append(f'<path d="{d_line(curve_pts(pdf, lo, hi, x0, base, w - 20, H, pk))}" fill="none" stroke="var(--ink)" stroke-width="2.2" stroke-linecap="round"/>')
    if extra:
        s.append(f'<path d="{d_line(curve_pts(extra, lo, hi, x0, base, w - 20, H, pk))}" fill="none" stroke="var(--blue)" stroke-width="2" stroke-dasharray="5 4"/>')
    s.append(f'<path d="M{x0} {base} L{x0 + w - 20} {base}" stroke="var(--ink)" stroke-width="1.6"/>')
    for z, lab in marks:
        xx = X(z, lo, hi, x0, w - 20)
        s.append(f'<path d="M{xx:.1f} {base - 5} L{xx:.1f} {base + 5}" stroke="var(--ink)" stroke-width="1.6"/>')
        s.append(f'<text x="{xx:.1f}" y="{base + 18}" text-anchor="middle" font-size="13" fill="var(--ink)">{lab}</text>')
    if caption:
        s.append(f'<text x="{w / 2}" y="12" text-anchor="middle" font-size="13" fill="var(--blue)">{caption}</text>')
    s.append("</svg>")
    return "".join(s)


def box(kind, title, body): return f'<div class="box {kind}"><div class="t">{title}</div>{body}</div>'
def heart(b, t="📌 Learn by heart"): return box("heart", t, b)
def trap(b, t="⚠️ Exam trap"): return box("trap", t, b)
def ex(b, t="✍️ Worked example"): return box("ex", t, b)


def L(title, t, html): return {"title": title, "t": t, "html": html}


# ================================================================ numbers
# course examples (all re-computed from the tables)
c_z04 = 1 - zt(.40)
c_int = zt(1.11) - zt(1.48)
c_m172 = zt(1.72)
c_ge_m2 = 1 - zt(2)
w_a, w_b = zt(2), zt(1.6)
w_c = 1 - zt(1) - zt(1.2)
w_x = 2.4 + inv_z(.05) * .05
r15 = chi_row(15)
chi_ex1 = interp(16, r15[.5], .5, r15[.25], .25)
chi_ex2 = interp(65, 60, chi_row(60)[.05], 70, chi_row(70)[.05])
r6 = chi_row(6)
chi_ex3 = interp(.60, .75, r6[.75], .50, r6[.50])
r7, r10, r20, r12 = t_row(7), t_row(10), t_row(20), chi_row(12)
t_ex1 = interp(1.18, r7[.20], .20, r7[.10], .10)
t_ex2 = interp(2, r10[.05], .05, r10[.025], .025)
# tutorial 1
ex1_k, ex1_p, ex1_E = 1 / 8, 3.5 / 8, 35 / 12
ex2_z = round((100 - 101.2) / 1.1, 2)          # -1.09
ex2_p1 = zt(ex2_z)
ex2_a = inv_z(.04)
ex2_mu = 100 + ex2_a * 1.1
ex3_a = inv_z(.10)
ex3_s = 10000 / ex3_a
ex3_z85 = round(15000 / ex3_s, 2)
ex3_p85 = zt(ex3_z85)
ex3_p6070 = .5 - zt(ex3_a)
ex3_z50 = round(20000 / ex3_s, 2)
ex3_p50 = zt(ex3_z50)
ex4_1 = interp(10.22, r12[.75], .75, r12[.5], .5)
ex4_3g = interp(5, r12[.975], .975, r12[.95], .95)
ex4_3 = 1 - ex4_3g
ex4_2 = t_ex2
ex4_4 = interp(1.5, r20[.10], .10, r20[.05], .05)
peak_n52 = 1 / (math.sqrt(.2) * math.sqrt(2 * math.pi))

# ================================================================ lessons
ch1 = [
 L("1. Why the bell curve is everywhere", "st.normal", f"""
<ul><li>The <b>Normal law</b> (also <b>Laplace–Gauss law</b>) was devised by <b>Carl Friedrich Gauss (1777–1855)</b>. Its density is the famous <b>bell curve</b>.</li>
<li>Why "normal"? Because it models <span class='y'>natural, concrete random phenomena</span>. Rule of thumb from the slides: a phenomenon becomes normal when it is the <b>sum of many small, independent random factors</b> (this is the Central Limit Theorem idea).</li>
<li>Values pile up around the <b>mean μ</b> and become rarer and rarer as you move away from it.</li></ul>
{svg_bell(shade=[(-1, 1)], marks=[(-1, 'μ−σ'), (0, 'μ'), (1, 'μ+σ')], caption='most values sit near μ')}
<h3>Examples from the course</h3>
<ul><li><b>Biology:</b> adult height (≈175 cm men, 163 cm women), birth weight (≈3.3–3.5 kg), blood pressure, heart rate.</li>
<li><b>Plants & animals:</b> size of fruits / leaves / seeds, wingspan or weight of a species.</li>
<li><b>Physics & weather:</b> measurement errors around the true value, velocity of gas molecules (Maxwell–Boltzmann), temperature deviations from the seasonal normal.</li></ul>
{heart("Normal = <b>many small independent causes added up</b> → values centred on μ, symmetric, rare far away.")}"""),

 L("2. The density function f<sub>X</sub>(x)", "st.normal", f"""
<ul><li>A normal random variable can take <b>any real value</b>: X ∈ ℝ.</li>
<li>Parameters: <b>μ<sub>X</sub> ∈ ℝ</b> (any real) and <b>σ<sub>X</sub> ∈ ℝ*<sub>+</sub></b> (strictly positive).</li></ul>
{heart('<p style="font-size:20px;text-align:center">f<sub>X</sub>(x) = <sup>1</sup>⁄<sub>σ<sub>X</sub>√(2π)</sub> · e<sup> −½ ((x − μ<sub>X</sub>)/σ<sub>X</sub>)²</sup> , ∀x ∈ ℝ</p>', "📌 Learn by heart — the PDF")}
<h3>Decode it piece by piece</h3>
<table><tr><th>Piece</th><th>Meaning</th></tr>
<tr><td>(x − μ)/σ</td><td>how many standard deviations x is from the mean (this is the future <b>z</b>)</td></tr>
<tr><td>squared, with a minus, ×½</td><td>far from μ on <i>either</i> side → big square → e<sup>−big</sup> ≈ 0 → <b>rare</b>. Squared ⇒ <b>symmetric</b>.</td></tr>
<tr><td>1/(σ√(2π))</td><td>the constant that makes the total area = 1. It is also the <b>height of the peak</b>.</td></tr></table>
<h3>Notation</h3>
<p><b>X ∼ N(μ<sub>X</sub>, σ²<sub>X</sub>)</b> reads "X follows a normal distribution with parameters μ<sub>X</sub> and σ²<sub>X</sub>".</p>
{trap("In N(μ, σ²) the second number is the <b>variance</b>, not the standard deviation! <br>X ∼ N(5, 0.2) ⇒ σ² = 0.2 ⇒ σ = √0.2 ≈ 0.447. <br>But in a word problem (\"mean 2.4, standard deviation 0.05\") you are given σ directly. Always check which one you have before standardizing.")}
{trap("Memory trick for the constant: <b>\"one over sigma root two pi\"</b>. The √ covers <b>only 2π</b>, σ is outside the root.", "🧠 Memory trick")}"""),

 L("3. Properties P1 → P4", "st.normal", f"""
<p>If X ∼ N(μ<sub>X</sub>, σ²<sub>X</sub>) then:</p>
<ul><li><span class='r'>(P1)</span> E[X] = μ<sub>X</sub> and Var[X] = σ²<sub>X</sub> — the parameters <i>are</i> the mean and the variance.</li>
<li><span class='r'>(P2)</span> f<sub>X</sub>(x) ≥ 0 for all x, and ∫<sub>−∞</sub><sup>+∞</sup> f<sub>X</sub>(x) dx = 1 — it is a real density.</li>
<li><span class='r'>(P3)</span> f<sub>X</sub> is <b>symmetric about the vertical line x = μ<sub>X</sub></b>: ∀a ∈ ℝ, f<sub>X</sub>(μ<sub>X</sub> + a) = f<sub>X</sub>(μ<sub>X</sub> − a).</li>
<li><span class='r'>(P4)</span> f<sub>X</sub> has a <b>unique maximum at x = μ<sub>X</sub></b>, equal to f<sub>X</sub>(μ<sub>X</sub>) = 1/(σ<sub>X</sub>√(2π)).</li></ul>
{svg_bell(marks=[(-1.5, 'μ−a'), (0, 'μ'), (1.5, 'μ+a')], caption='P3: same height at μ−a and μ+a · P4: peak at μ')}
{heart("<b>P1</b> mean & variance · <b>P2</b> positive & area 1 · <b>P3</b> mirror around μ · <b>P4</b> peak at μ, height 1/(σ√2π)<br>🧠 <b>\"Every Proper Mirror Peaks\"</b> → Expectation · Positive · Mirror · Peak")}
{ex(f"X ∼ N(5, 0.2) (the graph in the slides). σ = √0.2 ≈ 0.447.<br>Peak height = 1/(0.447 × 2.507) ≈ <b>{peak_n52:.3f}</b>, reached at x = 5. Symmetry: f(5.3) = f(4.7).")}"""),

 L("4. What μ and σ do to the curve", "st.normal", f"""
<ul><li><b>μ = location.</b> Changing μ <b>slides</b> the bell left/right. The shape doesn't change.</li>
<li><b>σ = spread.</b> Bigger σ → bell <b>wider and lower</b>; smaller σ → <b>narrow and tall</b>. The area always stays 1, so if it gets wider it must get lower — that's why the peak is 1/(σ√2π): σ is in the denominator.</li></ul>
<table><tr><th>Change</th><th>Peak position</th><th>Peak height</th><th>Width</th></tr>
<tr><td>μ ↑</td><td>moves right</td><td>same</td><td>same</td></tr>
<tr><td>σ ↑</td><td>same</td><td>lower</td><td>wider</td></tr>
<tr><td>σ ↓</td><td>same</td><td>higher</td><td>narrower</td></tr></table>
{heart("μ <b>moves</b> it · σ <b>squashes</b> it.")}"""),

 L("5. Reproductive property (linear combinations)", "st.normal", f"""
<p>Let X<sub>1</sub>, …, X<sub>n</sub> be <b>independent</b> normal variables, X<sub>i</sub> ∼ N(μ<sub>i</sub>, σ²<sub>i</sub>), and a<sub>1</sub>, …, a<sub>n</sub>, b ∈ ℝ. Then</p>
{heart('<p style="text-align:center;font-size:18px">Y = Σ a<sub>i</sub>X<sub>i</sub> + b  ∼  N( Σ a<sub>i</sub>μ<sub>i</sub> + b , Σ a<sub>i</sub>²σ<sub>i</sub>² )</p>A linear combination of independent normals is <b>still normal</b>.')}
<ul><li><b>Mean</b>: apply the same combination to the means, <b>keep b</b>.</li>
<li><b>Variance</b>: coefficients get <b>squared</b>, and <b>b disappears</b> (a constant shifts, it doesn't spread).</li></ul>
{ex("X<sub>1</sub> ∼ N(10, 4), X<sub>2</sub> ∼ N(6, 9), independent. Y = 2X<sub>1</sub> − X<sub>2</sub> + 3.<br>E[Y] = 2(10) − 6 + 3 = <b>17</b><br>Var[Y] = 2²·4 + (−1)²·9 = 16 + 9 = <b>25</b> → Y ∼ N(17, 25), so σ<sub>Y</sub> = 5.")}
{trap("Y = X<sub>1</sub> − X<sub>2</sub>: the variance is σ²<sub>1</sub> <b>+</b> σ²<sub>2</sub>, NOT minus! (−1)² = +1. Subtracting two random things adds their uncertainty.<br>Also: you add <b>variances</b>, never standard deviations.")}"""),

 L("6. Standardization: X → Z ∼ N(0, 1)", "st.std", f"""
<p><b>Consequence of the reproductive property:</b> if X ∼ N(μ<sub>X</sub>, σ²<sub>X</sub>) then</p>
{heart('<p style="text-align:center;font-size:22px">Z = (X − μ<sub>X</sub>) / σ<sub>X</sub>  ∼  N(0, 1)</p>Z follows the <b>standard</b> (= <b>reduced centered</b>, "centrée réduite") normal law. Its density: φ(z) = (1/√(2π)) e<sup>−z²/2</sup>.')}
<h3>Proof (asked in exams — learn it)</h3>
<p>Write Z = (1/σ<sub>X</sub>)·X − μ<sub>X</sub>/σ<sub>X</sub>. This is a linear combination with a<sub>1</sub> = 1/σ<sub>X</sub> and b = −μ<sub>X</sub>/σ<sub>X</sub>, so Z is normal (reproductive property) with</p>
<ul><li>E[Z] = (1/σ<sub>X</sub>)·μ<sub>X</sub> − μ<sub>X</sub>/σ<sub>X</sub> = <b>0</b> → "centered"</li>
<li>Var[Z] = (1/σ<sub>X</sub>)²·σ²<sub>X</sub> = <b>1</b> → "reduced"</li></ul>
<p>Hence Z ∼ N(0, 1). ∎</p>
<h3>What a z-score means</h3>
<p>z = <b>number of standard deviations</b> between x and the mean. z = 2 → "2σ above the mean"; z = −1.6 → "1.6σ below".</p>
{svg_bell(marks=[(-2, '−2'), (-1, '−1'), (0, '0'), (1, '1'), (2, '2')], caption='Z ∼ N(0,1): centred at 0, σ = 1')}
{heart("<b>Practical rule:</b> P(x<sub>1</sub> ≤ X ≤ x<sub>2</sub>) = P( (x<sub>1</sub> − μ)/σ ≤ Z ≤ (x<sub>2</sub> − μ)/σ ). Do the same operation on every side of the inequality.<br>🧠 <b>\"Minus the mean, divide by sigma.\"</b>")}
{trap("Divide by <b>σ</b>, not σ². With N(5, 0.2) you divide by √0.2 ≈ 0.447.")}"""),
]

ch2 = [
 L("1. Why we need a table — and what it gives", "st.ztable", f"""
<ul><li>The normal density has <b>no primitive</b> (no closed-form antiderivative). So we cannot compute ∫ by hand → probabilities are obtained by <b>numerical integration</b>, stored in <b>tables</b>.</li>
<li>Tables exist <b>only for Z ∼ N(0, 1)</b> → that's why we always standardize first.</li></ul>
{heart("Your <b>Table 1</b> gives <b>P(Z ≥ a)</b> (upper tail) for <b>a ≥ 0</b>.<br>Read the integer + first decimal of a in the <b>left column</b>, the second decimal in the <b>top row</b>.")}
{svg_bell(shade=[(1.48, 3.5)], marks=[(0, '0'), (1.48, 'a')], caption='Table 1 = this shaded right tail')}
{ex(f"P(Z ≥ 0.4): row 0.40, column 0.00 → <b>{f5(zt(.4))}</b><br>P(Z ≥ 1.48): row 1.40, column 0.08 → <b>{f5(zt(1.48))}</b><br>P(Z ≥ 0): row 0.00 col 0.00 → <b>0.50000</b> (half the bell — makes sense).")}
{trap("This table is an <b>upper-tail</b> table. Some other books give P(Z ≤ a) (values above 0.5). In your course the inside numbers are all ≤ 0.5 — if you get 0.84 from the table you read the wrong table.")}"""),

 L("2. The rules R1 → R5", "st.ztable", f"""
<p>The table only knows <b>P(Z ≥ positive number)</b>. Every other form is converted with these rules (a ≥ 0):</p>
<table><tr><th>Rule</th><th>Formula</th><th>Picture idea</th></tr>
<tr><td><span class='r'>R1</span></td><td>P(Z ≥ a) = <b>table</b></td><td>right tail — read it</td></tr>
<tr><td><span class='r'>R2</span></td><td>P(Z ≤ a) = 1 − P(Z ≥ a)</td><td>everything minus the right tail</td></tr>
<tr><td><span class='r'>R3</span></td><td>P(Z ≤ −a) = P(Z ≥ a)</td><td>left tail = mirror of right tail</td></tr>
<tr><td><span class='r'>R4</span></td><td>P(Z ≥ −a) = 1 − P(Z ≥ a)</td><td>everything minus the left tail</td></tr>
<tr><td><span class='r'>R5</span></td><td>P(a ≤ Z ≤ b) = P(Z ≥ a) − P(Z ≥ b)  (a &lt; b)</td><td>big tail minus small tail</td></tr></table>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:4px">
{svg_bell(shade=[(-3.5, 1)], marks=[(1, 'a')], caption='R2: P(Z ≤ a)', w=240, h=110)}
{svg_bell(shade=[(-3.5, -1)], marks=[(-1, '−a'), (1, 'a')], caption='R3: P(Z ≤ −a)', w=240, h=110)}
{svg_bell(shade=[(-1, 3.5)], marks=[(-1, '−a')], caption='R4: P(Z ≥ −a)', w=240, h=110)}
{svg_bell(shade=[(.6, 1.6)], marks=[(.6, 'a'), (1.6, 'b')], caption='R5: P(a ≤ Z ≤ b)', w=240, h=110)}</div>
{heart("🧠 Two moves only:<br><b>Flip the SIGN → mirror</b> (symmetry, no \"1 −\").<br><b>Flip the DIRECTION (≤ ↔ ≥) → \"1 −\"</b> (complement).<br>Both flipped (R4) → mirror <i>and</i> 1 −.")}
{trap("For continuous laws P(Z = a) = 0, so <b>≤ and &lt; give the same probability</b>. P(Z &gt; 2) = P(Z ≥ 2).", "💡 Good to know")}
{trap("Interval with a negative bound, e.g. P(−1 ≤ Z ≤ 1.2): don't try R5 with a negative a. Use <b>1 − (left tail) − (right tail)</b> = 1 − P(Z ≥ 1) − P(Z ≥ 1.2). (This is exactly how the course solves the washers question c.)")}"""),

 L("3. The 4 course examples", "st.ztable", f"""
{ex(f"<b>P(Z ≤ 0.4)</b> — direction is ≤ → R2<br>= 1 − P(Z ≥ 0.4) = 1 − {f5(zt(.4))} = <b>{f5(c_z04)}</b>")}
{ex(f"<b>P(1.11 ≤ Z ≤ 1.48)</b> — interval, both positive → R5<br>= P(Z ≥ 1.11) − P(Z ≥ 1.48) = {f5(zt(1.11))} − {f5(zt(1.48))} = <b>{f5(c_int)}</b>")}
{ex(f"<b>P(Z ≤ −1.72)</b> — negative, left tail → R3 (symmetry)<br>= P(Z ≥ 1.72) = <b>{f5(c_m172)}</b> (read directly)")}
{ex(f"<b>P(Z ≥ −2)</b> — negative, right side → R4<br>= 1 − P(Z ≤ −2) = 1 − P(Z ≥ 2) = 1 − {f5(zt(2))} = <b>{f5(c_ge_m2)}</b>")}
{heart("Sanity check every answer with a sketch: if the shaded area is <b>more than half</b> the bell, the answer must be <b>&gt; 0.5</b>; if it's a thin tail, it must be small.")}"""),

 L("4. Finding the SIGN of an unknown a", "st.zinv", f"""
<p>When the probability is known and <b>a is unknown</b>, first find the sign of a (the table only works for a ≥ 0).</p>
<table><tr><th>Probability value</th><th>Form P(Z ≥ a)</th><th>Form P(Z ≤ a)</th></tr>
<tr><td>= 0.5</td><td>a = 0</td><td>a = 0</td></tr>
<tr><td>&lt; 0.5</td><td><b>a &gt; 0</b></td><td><b>a &lt; 0</b></td></tr>
<tr><td>&gt; 0.5</td><td><b>a &lt; 0</b></td><td><b>a &gt; 0</b></td></tr></table>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:4px">
{svg_bell(shade=[(1.2, 3.5)], marks=[(1.2, 'a>0')], caption='P(Z ≥ a) < 0.5', w=240, h=110)}
{svg_bell(shade=[(-1.2, 3.5)], marks=[(-1.2, 'a<0')], caption='P(Z ≥ a) > 0.5', w=240, h=110)}</div>
{heart("🧠 <b>Stand at a and look at the shaded side.</b> To see <b>more than half</b> of the bell on your right (≥), you must stand <b>left of 0</b> → a &lt; 0.<br>Small right tail (&lt; 0.5) → you stand right of 0 → a &gt; 0.<br>For ≤ everything is reversed.")}
{ex("P(Z ≥ a) = 0.95 → 0.95 &gt; 0.5 and form ≥ → <b>a &lt; 0</b>. Write a = −b with b &gt; 0: P(Z ≥ −b) = 1 − P(Z ≥ b) = 0.95 → P(Z ≥ b) = 0.05 → b = 1.64 → <b>a = −1.64</b>.")}"""),

 L("5. Reverse reading: from a probability to a", "st.zinv", f"""
<ul><li>Now we search the probability <b>inside</b> the table and read the a on the borders (row + column).</li>
<li>If the exact value isn't there, take the <b>closest value</b> (course method). You may also interpolate for more precision.</li></ul>
<table><tr><th>Wanted P(Z ≥ a)</th><th>Closest inside the table</th><th>a</th></tr>
{''.join(f"<tr><td>{p}</td><td>{f5(zt(inv_z(p)))}</td><td><b>{inv_z(p):.2f}</b></td></tr>" for p in (.10, .05, .04, .025, .01))}</table>
{heart("Famous values to know by heart (they come back in every chapter):<br><b>0.10 → 1.28 · 0.05 → 1.64 (1.645) · 0.025 → 1.96 · 0.01 → 2.33</b><br>🧠 \"<b>1.28 – 1.64 – 1.96 – 2.33</b>\" for 10 % – 5 % – 2.5 % – 1 %.")}
{trap(f"For 0.05 the table has 0.05050 (a = 1.64) and 0.04947 (a = 1.65). 0.05050 is closer → 1.64. The course accepts 1.64 or 1.645 — write the one your teacher uses (slides: <b>1.64</b>).")}"""),

 L("6. Full method on a real problem (washers)", "st.std", f"""
<p><b>Statement:</b> washer diameter X ∼ N(μ = 2.4 cm, σ = 0.05 cm).</p>
{heart("<b>5-step method</b><br>1. Write the law: X ∼ N(μ, σ²).<br>2. Translate the sentence into P(X …).<br>3. Standardize: z = (x − μ)/σ.<br>4. Convert to P(Z ≥ positive) with R1–R5, read the table.<br>5. Conclude with a sentence / percentage.")}
{ex(f"<b>a) exceeds 2.5 cm</b><br>P(X &gt; 2.5) = P(Z &gt; (2.5 − 2.4)/0.05) = P(Z &gt; 2) = <b>{f5(w_a)}</b> ≈ 2.28 % of washers.")}
{ex(f"<b>b) does not exceed 2.32 cm</b> (\"does not exceed\" = ≤)<br>P(X ≤ 2.32) = P(Z ≤ (2.32 − 2.4)/0.05) = P(Z ≤ −1.6) <span class='r'>R3</span> = P(Z ≥ 1.6) = <b>{f5(w_b)}</b> ≈ 5.48 %.")}
{ex(f"<b>c) between 2.35 and 2.46 cm</b><br>P(2.35 ≤ X ≤ 2.46) = P(−1 ≤ Z ≤ 1.2) = 1 − P(Z ≤ −1) − P(Z ≥ 1.2) = 1 − P(Z ≥ 1) − P(Z ≥ 1.2)<br>= 1 − {f5(zt(1))} − {f5(zt(1.2))} = <b>{f5(w_c)}</b> ≈ 72.6 %.")}
{ex(f"<b>2) find x such that 5 % of washers are larger</b><br>P(X &gt; x) = 0.05 ⇒ P(Z &gt; (x − 2.4)/0.05) = 0.05.<br>0.05 &lt; 0.5 and form ≥ ⇒ (x − 2.4)/0.05 &gt; 0 (sign table).<br>Inside the table, 0.05 → 1.64 ⇒ (x − 2.4)/0.05 = 1.64 ⇒ x = 2.4 + 1.64 × 0.05 = <b>{w_x:.3f} cm</b>.")}
{trap("Word → symbol: <b>exceeds / more than / larger</b> → &gt; · <b>does not exceed / at most</b> → ≤ · <b>less than</b> → &lt; · <b>at least</b> → ≥.")}"""),

 L("7. Rounding z to two decimals", "st.std", f"""
<ul><li>The table has <b>two decimals</b>. When z has more, <b>round to 2 decimals</b> before reading: (100 − 101.2)/1.1 = −1.0909… → <b>−1.09</b>.</li>
<li>For a more precise answer you can interpolate between the two neighbours (same idea as the χ² chapter) — but the standard course answer uses the rounded z.</li></ul>
{trap("Keep the <b>sign</b> when rounding (−1.0909 → −1.09, not 1.09), then apply R3/R4.")}"""),
]

ch3 = [
 L("1. Definition: a sum of squared Z's", "st.chi2", f"""
<p>Let Z<sub>1</sub>, Z<sub>2</sub>, …, Z<sub>k</sub> be <b>k independent</b> variables, each ∼ N(0, 1). Then</p>
{heart('<p style="text-align:center;font-size:20px">W = Σ<sub>i=1</sub><sup>k</sup> Z<sub>i</sub>² = Z<sub>1</sub>² + Z<sub>2</sub>² + … + Z<sub>k</sub>²  ∼  χ²(k)</p>W follows a <b>Chi-square law with k degrees of freedom</b> (df, French "dl" = degrés de liberté). Notation W ∼ χ²(k) or W ∼ χ²<sub>k</sub>.')}
<ul><li>A sum of squares is never negative → <span class='y'><b>W ∈ ℝ<sub>+</sub></b></span> (W ≥ 0).</li>
<li>k = number of squared standard normals added = the <b>degrees of freedom</b>.</li></ul>
{ex("If Z ∼ N(0, 1) then Z² ∼ χ²(1). <br>If Z<sub>1</sub>, Z<sub>2</sub>, Z<sub>3</sub> are independent N(0, 1), Z<sub>1</sub>² + Z<sub>2</sub>² + Z<sub>3</sub>² ∼ χ²(3).")}
{trap("The Z<sub>i</sub> must be <b>standard</b> N(0, 1) and <b>independent</b>. A sum of squares of N(5, 4) variables is NOT directly χ² — standardize first.")}"""),

 L("2. Properties, expectation, variance", "st.chi2", f"""
<ul><li><span class='r'>(P1)</span> depends on <b>one</b> parameter k ∈ ℕ* (degrees of freedom).</li>
<li><span class='r'>(P2)</span> when k → +∞, χ²(k) <b>tends to a normal distribution</b>.</li>
<li><span class='r'>(P3)</span> <b>not symmetric</b>: <b>positive skewness</b> (long tail to the right).</li></ul>
{svg_bell(pdf=lambda x: chipdf(x, 4), lo=0, hi=16, marks=[(0, '0'), (4, 'k=4'), (12, '')], caption='χ²(4): starts at 0, long right tail')}
{heart('<p style="text-align:center;font-size:20px">E[W] = k    Var[W] = 2k</p>🧠 "<b>k and double-k</b>". χ²(10): mean 10, variance 20, σ = √20 ≈ 4.47.')}
{ex("Why E[W] = k? Each Z<sub>i</sub>² has mean E[Z<sub>i</sub>²] = Var(Z<sub>i</sub>) + (E Z<sub>i</sub>)² = 1 + 0 = 1, and we add k of them.", "💡 Why it makes sense")}"""),

 L("3. Reading the χ² table", "st.chi2", f"""
<ul><li><b>First column:</b> degrees of freedom m (1 → 30, then 40, 50, …, 100).</li>
<li><b>First row:</b> right-tail probabilities α = P(W ≥ value): 0.990, 0.975, 0.950, 0.900, 0.750, 0.500, 0.250, 0.100, 0.050, 0.025, 0.010.</li>
<li><b>Inside:</b> possible <b>values of W</b> (critical values χ²<sub>α</sub>).</li></ul>
{trap("<b>The opposite of the normal table!</b> Normal table: values of z on the borders, <b>probabilities inside</b>. χ² and t tables: probabilities on the <b>top row</b>, <b>values inside</b>.", "⚠️ Exam trap — table layout")}
{ex(f"Y ∼ χ²(15), P(Y ≥ 18.25)? Go to row 15, find <b>18.25</b> inside the row; its column header is <b>0.25</b> → P(Y ≥ 18.25) = <b>0.25</b>.")}
{ex(f"Critical value: W ∼ χ²(10), find c such that P(W ≥ c) = 0.05 → row 10, column 0.050 → <b>c = {chi_row(10)[.05]}</b>.")}
{heart("Read the χ² table as: <b>\"row = df, column = probability to the right, cell = the value\"</b>.")}"""),

 L("4. Rules R1, R2 — and NO symmetry", "st.chi2", f"""
<p>The table gives P(W ≥ a) with a ≥ 0. Other forms:</p>
<ul><li><span class='r'>R1</span> P(W ≤ a) = 1 − P(W ≥ a)</li>
<li><span class='r'>R2</span> P(a ≤ W ≤ b) = P(W ≥ a) − P(W ≥ b) (a &lt; b)</li></ul>
{trap("χ² is <b>not symmetric</b> and <b>W ≥ 0</b>: there is no \"P(W ≤ −a)\" mirror rule. P(W ≤ −3) = 0. Never use the normal's symmetry rule R3 here!")}
{ex(f"W ∼ χ²(12), P(W ≤ 18.55) = 1 − P(W ≥ 18.55) = 1 − 0.10 = <b>0.90</b>.<br>P(11.34 ≤ W ≤ 21.03) = 0.50 − 0.05 = <b>0.45</b>.")}"""),

 L("5. Linear interpolation (3 course examples)", "st.interp", f"""
<p>When the number you have is <b>between two table entries</b>, assume the table is a straight line between them:</p>
{heart('<p style="text-align:center;font-size:19px">(x − p<sub>1</sub>) / (p<sub>2</sub> − p<sub>1</sub>) = (y − y<sub>1</sub>) / (y<sub>2</sub> − y<sub>1</sub>)</p>🧠 <b>"Same fraction of the way"</b>: if y is 40 % of the way from y<sub>1</sub> to y<sub>2</sub>, the answer is 40 % of the way from p<sub>1</sub> to p<sub>2</sub>.<br>Write the two known pairs <b>in two columns</b> (like the slides) and the unknown under them.')}
{ex(f"<b>Ex 1 — find P(W ≥ 16), df = 15.</b> 16 is between 14.34 (p = 0.50) and 18.25 (p = 0.25).<br>(x − 0.50)/(0.25 − 0.50) = (16 − 14.34)/(18.25 − 14.34) = 1.66/3.91<br>x = 0.50 − 0.25 × 0.4246 ≈ <b>{chi_ex1:.3f}</b>")}
{ex(f"<b>Ex 2 — df = 65 is not in the table</b> (find c with P(Y ≥ c) = 0.05). Interpolate between df = 60 → 79.08 and df = 70 → 90.53:<br>(c − 79.08)/(90.53 − 79.08) = (65 − 60)/(70 − 60) = 0.5 → c = 79.08 + 0.5 × 11.45 = <b>{chi_ex2:.3f}</b>")}
{ex(f"<b>Ex 3 — probability 0.60 is not a column</b> (df = 6, find c with P(Y ≥ c) = 0.60). Between p = 0.75 → 3.45 and p = 0.50 → 5.35:<br>(c − 3.45)/(5.35 − 3.45) = (0.60 − 0.75)/(0.50 − 0.75) = 0.6 → c = 3.45 + 0.6 × 1.90 = <b>{chi_ex3:.2f}</b>")}
{trap("Sanity check: the answer must lie <b>between</b> the two table values you used. If 16 is between 14.34 and 18.25, its probability must be between 0.25 and 0.50 — 0.394 ✓. In χ²/t tables, <b>bigger value ⇒ smaller right-tail probability</b>.")}"""),
]

ch4 = [
 L("1. Definition: T = Z / √(W/k)", "st.t", f"""
<p>Let <b>Z ∼ N(0, 1)</b> and <b>W ∼ χ²(k)</b> be <b>independent</b>. Then</p>
{heart('<p style="text-align:center;font-size:22px">T = Z / √(W / k)  ∼  t(k)</p>T follows <b>Student\'s t-distribution</b> with k degrees of freedom; T ∼ t(k) or T ∼ t<sub>k</sub>, <b>T ∈ ℝ</b>.')}
<ul><li>Numerator: a standard normal. Denominator: square root of a χ² <b>divided by its own df</b>.</li>
<li>The df of T is the df of the χ² in the denominator.</li></ul>
{trap("Don't forget the <b>/k inside the root</b>, and the <b>independence</b> of Z and W. T = Z/√W is NOT a Student law.")}
{heart("🧠 Family tree: <b>Z</b> → square & add k of them → <b>χ²(k)</b> → Z divided by √(χ²/k) → <b>t(k)</b>.", "🧠 Memory trick")}"""),

 L("2. Properties, expectation, variance", "st.t", f"""
<ul><li><span class='r'>(P1)</span> one parameter k ∈ ℕ* (df).</li>
<li><span class='r'>(P2)</span> density <b>symmetric about the y-axis (t = 0)</b>, but <b>flatter with heavier tails</b> than N(0, 1).</li>
<li><span class='r'>(P3)</span> when k → +∞, t(k) <b>tends to N(0, 1)</b>.</li></ul>
{svg_bell(extra=lambda x: tpdf(x, 1), lo=-4, hi=4, marks=[(0, '0')], caption='black = N(0,1) · blue dashed = t(1): lower peak, fatter tails')}
{heart('<p style="text-align:center;font-size:19px">E[T] = 0 (k &gt; 1)    Var[T] = k / (k − 2) (k &gt; 2)</p>🧠 k/(k−2) is always <b>&gt; 1</b> → more spread than Z (variance 1). As k grows, k/(k−2) → 1: back to the normal.')}
{ex(f"T ∼ t(10): Var = 10/8 = <b>1.25</b>. T ∼ t(4): Var = 4/2 = 2. T ∼ t(2): variance not defined (k must be &gt; 2).")}
{ex("Look at the last row (∞) of the t table: 1.282, 1.645, 1.960, 2.326 — exactly the normal values 1.28, 1.64, 1.96, 2.33! That's P3 in action.", "💡 Cool check")}"""),

 L("3. Reading the t table + rules R1 → R4", "st.t", f"""
<ul><li>Reading is <b>identical to the χ² table</b>: df in the first column (1 → 30, 40, 60, 120, ∞), right-tail probabilities on the first row (0.40, 0.30, 0.20, 0.10, 0.05, 0.025, 0.01, 0.005), <b>values of T inside</b>.</li>
<li>Because t is <b>symmetric like Z</b>, the rules are the same as the normal ones (a ≥ 0):</li></ul>
<table><tr><th>Rule</th><th>Formula</th></tr>
<tr><td>R1</td><td>P(T ≥ a) = table</td></tr><tr><td>R2</td><td>P(T ≤ a) = 1 − P(T ≥ a)</td></tr>
<tr><td>R3</td><td>P(T ≤ −a) = P(T ≥ a)</td></tr><tr><td>R4</td><td>P(T ≥ −a) = 1 − P(T ≥ a)</td></tr></table>
{heart("t = <b>Z's rules</b> (symmetry) + <b>χ²'s table layout</b> (values inside).")}
{ex(f"T ∼ t(10): P(T ≥ 1.812) = <b>0.05</b> (row 10, value 1.812 is in column 0.05).<br>P(T ≤ −2.228) = P(T ≥ 2.228) = <b>0.025</b>.<br>P(T ≤ 1.372) = 1 − 0.10 = <b>0.90</b>.")}
{trap("The top row of the t table stops at <b>0.40</b> — there is no 0.50+ column. For P(T ≥ c) &gt; 0.5 use the sign rule: c &lt; 0 and R4.")}"""),

 L("4. Course examples (interpolation + sign)", "st.t", f"""
{ex(f"<b>Ex 1 — P(T ≥ 1.18), T ∼ t(7).</b> Row 7: 1.18 is between 0.896 (p = 0.20) and 1.415 (p = 0.10).<br>(x − 0.20)/(0.10 − 0.20) = (1.18 − 0.896)/(1.415 − 0.896) = 0.284/0.519<br>x = 0.20 − 0.10 × 0.547 ≈ <b>{t_ex1:.3f}</b>")}
{ex(f"<b>Ex 2 — P(T ≤ −2), T ∼ t(10).</b> R3: = P(T ≥ 2). Row 10: 2 is between 1.812 (0.05) and 2.228 (0.025).<br>(x − 0.05)/(0.025 − 0.05) = (2 − 1.812)/(2.228 − 1.812) = 0.188/0.416<br>x = 0.05 − 0.025 × 0.452 ≈ <b>{t_ex2:.4f}</b>")}
{ex(f"<b>Ex 3 — sign: P(T ≥ c) = 0.95, T ∼ t(10).</b> 0.95 &gt; 0.5 with form ≥ ⇒ <b>c &lt; 0</b> (same property as N(0,1)).<br>R4: P(T ≥ c) = 1 − P(T ≥ −c) = 0.95 ⇒ P(T ≥ −c) = 0.05, with −c &gt; 0.<br>Row 10, column 0.05 → −c = 1.812 ⇒ <b>c = −1.812</b>.")}"""),

 L("5. Cheat sheet: the 3 laws side by side", "st.t", f"""
<table><tr><th></th><th>Normal N(μ,σ²)</th><th>Chi-square χ²(k)</th><th>Student t(k)</th></tr>
<tr><td>Built from</td><td>many small causes</td><td>Σ of k squared indep. N(0,1)</td><td>Z / √(W/k), Z ⫫ W</td></tr>
<tr><td>Values</td><td>ℝ</td><td>ℝ<sub>+</sub></td><td>ℝ</td></tr>
<tr><td>Parameters</td><td>μ, σ²</td><td>k (df)</td><td>k (df)</td></tr>
<tr><td>Mean</td><td>μ</td><td>k</td><td>0 (k&gt;1)</td></tr>
<tr><td>Variance</td><td>σ²</td><td>2k</td><td>k/(k−2) (k&gt;2)</td></tr>
<tr><td>Symmetric?</td><td>yes, about μ</td><td><b>no</b> (right skew)</td><td>yes, about 0 (flatter)</td></tr>
<tr><td>k → ∞</td><td>—</td><td>→ normal</td><td>→ N(0,1)</td></tr>
<tr><td>Table gives</td><td>P(Z ≥ a): <b>probabilities inside</b></td><td>P(W ≥ value): <b>values inside</b></td><td>P(T ≥ value): <b>values inside</b></td></tr>
<tr><td>Symmetry rules</td><td>R1–R5</td><td>only "1 −" and difference</td><td>R1–R4 (like Z)</td></tr></table>
{heart("If you can rebuild this table from memory on a blank page, you know the chapter. Try it before the test!")}"""),
]

ch5 = [
 L("Ex 1 — density with a constant k", "st.density", f"""
<p>X (network time, in <b>hundreds of hours</b>): f<sub>X</sub>(x) = k(7 − x) if 2 ≤ x ≤ 4, 0 elsewhere.</p>
{heart("For any density: <b>(1)</b> f ≥ 0 and ∫ f = 1 → gives k · <b>(2)</b> P(X &gt; a) = ∫<sub>a</sub> f(x)dx · <b>(3)</b> E[X] = ∫ x f(x) dx.")}
{ex(f"<b>1) k:</b> ∫<sub>2</sub><sup>4</sup> k(7 − x)dx = k[7x − x²/2]<sub>2</sub><sup>4</sup> = k[(28 − 8) − (14 − 2)] = 8k = 1 ⇒ <b>k = 1/8</b>. (and f ≥ 0 on [2,4] since 7 − x &gt; 0 ✓)")}
{ex(f"<b>2) P(X &gt; 3)</b> (\"exceeds 3\" — careful: in hundreds of hours, i.e. 300 h):<br>(1/8)∫<sub>3</sub><sup>4</sup>(7 − x)dx = (1/8)[(28 − 8) − (21 − 4.5)] = (1/8)(3.5) = <b>{ex1_p:.4f}</b>")}
{ex(f"<b>3) E[X]</b> = (1/8)∫<sub>2</sub><sup>4</sup> x(7 − x)dx = (1/8)[7x²/2 − x³/3]<sub>2</sub><sup>4</sup> = (1/8)[(56 − 64/3) − (14 − 8/3)] = (1/8)(70/3) = <b>35/12 ≈ {ex1_E:.4f}</b> hundred hours ≈ 291.7 h.")}
{trap("Integrate only on [2, 4] — outside, f = 0. And keep the unit: x = 3 means 300 hours.")}"""),

 L("Ex 2 — filling vials", "st.std", f"""
<p>Weight X ∼ N(μ, σ = 1.1 mg). Label: 100 mg.</p>
{ex(f"<b>1) μ = 101.2. P(X &lt; 100)?</b><br>z = (100 − 101.2)/1.1 = −1.0909 ≈ <b>−1.09</b><br>P(Z &lt; −1.09) <span class='r'>R3</span> = P(Z ≥ 1.09) = <b>{f5(ex2_p1)}</b> ≈ 13.8 % of vials are under-filled.")}
{ex(f"<b>2) Find μ so that 4 % weigh less than 100 mg.</b><br>P(X &lt; 100) = P(Z &lt; (100 − μ)/1.1) = 0.04.<br>0.04 &lt; 0.5, form ≤ ⇒ (100 − μ)/1.1 &lt; 0. Write it −a (a &gt; 0): P(Z ≤ −a) = P(Z ≥ a) = 0.04.<br>Inside the table, closest to 0.04 is {f5(zt(ex2_a))} → a = <b>{ex2_a:.2f}</b>.<br>(100 − μ)/1.1 = −{ex2_a:.2f} ⇒ μ = 100 + {ex2_a:.2f} × 1.1 = <b>{ex2_mu:.3f} mg</b> ≈ 101.93 mg.")}
{trap("Logic check: to have <i>fewer</i> light vials (4 % instead of 13.8 %) the machine must be set <b>higher</b> → μ &gt; 101.2 ✓.", "✅ Sanity check")}"""),

 L("Ex 3 — Nova Inc. demand", "st.std", f"""
<p>Demand X ∼ N(μ = 70 000, σ unknown) and P(X &gt; 80 000) = 0.10. <i>(The sheet's \"0,000 units … μ = 7\" is a typo for 70 000.)</i></p>
{ex(f"<b>1) σ</b>: P(Z &gt; (80 000 − 70 000)/σ) = 0.10 &lt; 0.5 ⇒ 10 000/σ &gt; 0.<br>Inside the table, 0.10 → closest {f5(zt(ex3_a))} → a = <b>{ex3_a:.2f}</b>.<br>10 000/σ = {ex3_a:.2f} ⇒ σ = 10 000/{ex3_a:.2f} = <b>{ex3_s:.1f}</b> units.")}
{ex(f"<b>2a) over 85 000:</b> z = 15 000/{ex3_s:.1f} = {15000/ex3_s:.3f} ≈ {ex3_z85:.2f} → P(Z &gt; {ex3_z85:.2f}) = <b>{f5(ex3_p85)}</b> ≈ 2.7 %")}
{ex(f"<b>2b) between 60 000 and 70 000:</b> z from −{ex3_a:.2f} to 0 → P(−{ex3_a:.2f} ≤ Z ≤ 0) = 0.5 − P(Z ≥ {ex3_a:.2f}) = 0.5 − {f5(zt(ex3_a))} = <b>{f5(ex3_p6070)}</b> ≈ 40 %")}
{ex(f"<b>2c) less than 50 000:</b> z = −20 000/{ex3_s:.1f} = −{ex3_z50:.2f} → P(Z &lt; −{ex3_z50:.2f}) = P(Z ≥ {ex3_z50:.2f}) = <b>{f5(ex3_p50)}</b> ≈ 0.5 %")}
{heart("Trick for 2b: half of the bell is 0.5, so P(−a ≤ Z ≤ 0) = <b>0.5 − P(Z ≥ a)</b>.")}"""),

 L("Ex 4 — four table probabilities", "st.interp", f"""
{ex(f"<b>1) X ∼ χ²(12), P(X ≥ 10.22)</b>. Row 12: 8.44 (0.75) and 11.34 (0.50).<br>(x − 0.75)/(0.50 − 0.75) = (10.22 − 8.44)/(11.34 − 8.44) = 1.78/2.90 → x = 0.75 − 0.25 × 0.614 ≈ <b>{ex4_1:.3f}</b>")}
{ex(f"<b>2) X ∼ t(10), P(X ≥ 2)</b>. Row 10: 1.812 (0.05) and 2.228 (0.025) → x ≈ <b>{ex4_2:.4f}</b> (same as the course example).")}
{ex(f"<b>3) X ∼ χ²(12), P(X ≤ 5)</b> = 1 − P(X ≥ 5). Row 12: 4.40 (0.975) and 5.23 (0.950).<br>P(X ≥ 5) = 0.975 − 0.025 × (0.60/0.83) ≈ {ex4_3g:.4f} → P(X ≤ 5) ≈ <b>{ex4_3:.4f}</b>")}
{ex(f"<b>4) X ∼ t(20), P(X ≤ −1.5)</b> = P(X ≥ 1.5) (R3). Row 20: 1.325 (0.10) and 1.725 (0.05).<br>x = 0.10 − 0.05 × (0.175/0.400) ≈ <b>{ex4_4:.4f}</b>")}
{trap("Q3 uses the <b>left part</b> of the χ² table (columns 0.990 / 0.975 / 0.950) because 5 is a small value for 12 df. Don't stop at the middle columns!")}"""),

 L("Exam recipes — one page", "st.tut", f"""
{heart("<b>A. Probability for X ∼ N(μ, σ²)</b><br>1. law → 2. sentence → P(X…) → 3. z = (x − μ)/σ, 2 decimals → 4. R1–R5 to P(Z ≥ +) → 5. read, conclude in %.", "📌 Recipe A — normal probability")}
{heart("<b>B. Unknown value (x, μ or σ) from a probability</b><br>1. standardize with the unknown inside → 2. sign of a with the sign table → 3. rewrite as P(Z ≥ positive) = p → 4. search p <b>inside</b> the table (closest) → 5. solve the equation.", "📌 Recipe B — reverse")}
{heart("<b>C. χ² or t probability</b><br>1. row = df → 2. turn into P(≥ positive) (t: symmetry allowed, χ²: only 1 −) → 3. find the value in the row; if between two, interpolate → 4. answer between the two column probabilities.", "📌 Recipe C — χ² / t")}
{trap("Top 5 mistakes: σ² used as σ · forgetting \"1 −\" when the direction flips · using symmetry on χ² · reading χ² like the normal table (values vs probabilities) · an interpolated answer outside its two bounds.")}"""),
]


def html_table(head, rows):
    return "<div style='overflow-x:auto'><table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" + \
        "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>"


zrows = [[f"<b>{i/10:.1f}</b>"] + [f"{N[f'{i/10 + j/100:.2f}']:.5f}" for j in range(10)] for i in range(0, 41)]
crows = [[f"<b>{k}</b>"] + ["—" if v is None else f"{v:.2f}" for v in vals] for k, vals in CHI.items()]
trows = [[f"<b>{k}</b>"] + [f"{v:.3f}" for v in vals] for k, vals in TT.items()]
ch6 = [
 L("Table 1 — N(0,1): P(Z ≥ z)", "st.ztable", "<p>Row = z to one decimal, column = second decimal. Inside = <b>P(Z ≥ z)</b>.</p>" +
   html_table(["z"] + [f"0.0{j}" for j in range(10)], zrows)),
 L("Table 2 — χ²: values with P(W ≥ value) = α", "st.chi2", "<p>Row = df, column = α (right-tail probability), inside = <b>value of W</b>.</p>" +
   html_table(["df \\ α"] + [f"{a:.3f}" for a in CA], crows)),
 L("Table 3 — Student: values with P(T ≥ value) = α", "st.t", "<p>Row = df, column = α, inside = <b>value of T</b>. Last row ∞ = normal values.</p>" +
   html_table(["df \\ α"] + [str(a) for a in TA], trows)),
]

quiz1 = [(1, "Ω discret si fini ou infini dénombrable", "Vrai", "definition"),
 (2, "X, Y continues ⇒ Var(X+Y) = Var X + Var Y", "Faux", "needs <b>independence</b>"),
 (3, "X continue: P(X = a) = 0 seulement si a &gt; 0", "Faux", "P(X = a) = 0 for <b>all</b> a"),
 (4, "graphe d'une densité toujours au-dessus de l'axe", "Vrai", "f(x) ≥ 0"),
 (5, "f = ¾ − ¾x² sur [−1, 1] est une densité", "Vrai", "f ≥ 0 and ∫ = 3/2 − 1/2 = 1"),
 (6, "triangle sommet (0, 1), base [−1, 1] est une densité", "Vrai", "area = ½·2·1 = 1"),
 (7, "P(X ≥ μ) = ½", "Vrai", "symmetry about μ"),
 (8, "P(−a ≤ Z ≤ a) = 1 + 2P(Z ≥ a)", "Faux", "1 <b>−</b> 2P(Z ≥ a)"),
 (9, "P(Z ≤ −0.84) = 0.2 ⇒ P(Z ≥ −0.84) = 0.8", "Vrai", "1 − 0.2"),
 (10, "Z = (X − μ)/σ²", "Faux", "divide by <b>σ</b>")]
ch5.append(L("Quiz 1 (Vrai/Faux) — corrected", "st.vf",
 "<p>A past TEK-UP quiz (2020–21). Each line: decide <b>Vrai</b> or <b>Faux</b>, and be able to say <i>why</i> in one line.</p>" +
 html_table(["N°", "Statement", "Answer", "Why"], [[n, st, f"<span class='{'g' if a == 'Vrai' else 'r'}'>{a}</span>", w] for n, st, a, w in quiz1]) +
 heart("How to beat Vrai/Faux: hunt the <b>one wrong word</b>. Typical swaps: <b>σ ↔ σ²</b>, <b>+ ↔ −</b>, <b>≥ ↔ ≤</b>, <b>\"seulement\"</b> (only), missing <b>\"indépendantes\"</b>, <b>symmetric ↔ not symmetric</b> (χ²), <b>flatter ↔ less flat</b> (t).", "🧠 Vrai/Faux strategy") +
 trap("If a statement gives a <b>probability above 1</b> or a <b>negative variance</b> (like 1 + 2P(…) or σ₁² − σ₂²), it is Faux immediately.")))

chapters = [
 {"id": "ch1", "num": 1, "title": "The Normal law N(μ, σ²)", "lessons": ch1},
 {"id": "ch2", "num": 2, "title": "Reading the N(0,1) table", "lessons": ch2},
 {"id": "ch3", "num": 3, "title": "Chi-square law χ²(k)", "lessons": ch3},
 {"id": "ch4", "num": 4, "title": "Student's law t(k)", "lessons": ch4},
 {"id": "ch5", "num": 5, "title": "Tutorial 1 — solved", "lessons": ch5},
 {"id": "tables", "num": 6, "title": "📋 The 3 tables", "lessons": ch6},
]

topics = {
 "st.normal": "Normal law — PDF & properties",
 "st.std": "Standardization & word problems",
 "st.ztable": "N(0,1) table & rules R1–R5",
 "st.zinv": "Reverse reading & sign of a",
 "st.chi2": "Chi-square law",
 "st.interp": "Linear interpolation",
 "st.t": "Student's t law",
 "st.density": "Density functions (k, P, E)",
 "st.tut": "Exam methods",
 "st.vf": "Vrai / Faux statements",
}

# ================================================================ flashcards
cards_raw = [
 ("st.normal", "ch1", 1, "Write the density of X ∼ N(μ, σ²).", "f(x) = 1/(σ√(2π)) · e<sup>−½((x−μ)/σ)²</sup>, x ∈ ℝ, μ ∈ ℝ, σ &gt; 0", "Constant = peak height. Squared term = symmetry."),
 ("st.normal", "ch1", 1, "In X ∼ N(4, 9), what are μ, σ² and σ?", "μ = 4, σ² = 9, <b>σ = 3</b>", "Second parameter = variance."),
 ("st.normal", "ch1", 2, "State properties P1–P4 of the normal law.", "P1 E=μ, Var=σ² · P2 f ≥ 0, ∫f = 1 · P3 symmetric about x = μ: f(μ+a)=f(μ−a) · P4 unique max at μ, f(μ)=1/(σ√2π)", "\"Every Proper Mirror Peaks\""),
 ("st.normal", "ch1", 2, "What is the maximum value of the N(μ, σ²) density and where?", "At x = μ, value 1/(σ√(2π))", "Bigger σ → lower peak."),
 ("st.normal", "ch1", 3, "Effect of increasing σ on the bell?", "Wider and lower (same centre μ)", "Area stays 1."),
 ("st.normal", "ch1", 4, "Reproductive property: law of Y = Σ a<sub>i</sub>X<sub>i</sub> + b (independent normals)?", "Y ∼ N(Σa<sub>i</sub>μ<sub>i</sub> + b, Σa<sub>i</sub>²σ<sub>i</sub>²)", "b only in the mean; coefficients squared in the variance."),
 ("st.normal", "ch1", 4, "X<sub>1</sub> ∼ N(3, 1), X<sub>2</sub> ∼ N(1, 4) indep. Law of X<sub>1</sub> − X<sub>2</sub>?", "N(2, 5)", "Variances ADD even when you subtract."),
 ("st.std", "ch1", 5, "Standardization formula and law of Z?", "Z = (X − μ)/σ ∼ N(0, 1)", "\"Minus the mean, divide by sigma\""),
 ("st.std", "ch1", 5, "Prove that Z = (X − μ)/σ has mean 0 and variance 1.", "Z = (1/σ)X − μ/σ (linear, so normal). E[Z] = μ/σ − μ/σ = 0. Var[Z] = (1/σ)²σ² = 1.", "Reproductive property with a = 1/σ, b = −μ/σ."),
 ("st.std", "ch1", 5, "What does z = −1.6 mean?", "x is 1.6 standard deviations <b>below</b> the mean", ""),
 ("st.ztable", "ch2", 0, "Why do we need tables for the normal law?", "Its density has no primitive → probabilities computed by numerical integration, tabulated for N(0,1) only", ""),
 ("st.ztable", "ch2", 0, "What does Table 1 give?", "P(Z ≥ a) for a ≥ 0 (right tail)", "Inside values ≤ 0.5."),
 ("st.ztable", "ch2", 1, "Rules R2, R3, R4 (a ≥ 0)?", "R2 P(Z≤a)=1−P(Z≥a) · R3 P(Z≤−a)=P(Z≥a) · R4 P(Z≥−a)=1−P(Z≥a)", "Flip sign → mirror. Flip direction → 1 −."),
 ("st.ztable", "ch2", 1, "R5: P(a ≤ Z ≤ b) for 0 ≤ a &lt; b?", "P(Z ≥ a) − P(Z ≥ b)", "Big tail minus small tail."),
 ("st.ztable", "ch2", 1, "P(−a ≤ Z ≤ b), a, b &gt; 0?", "1 − P(Z ≥ a) − P(Z ≥ b)", "Whole bell minus both tails."),
 ("st.ztable", "ch2", 2, "P(Z ≤ 0.4)?", f5(c_z04), "1 − 0.34458"),
 ("st.ztable", "ch2", 2, "P(Z ≥ −2)?", f5(c_ge_m2), "R4: 1 − 0.02275"),
 ("st.zinv", "ch2", 3, "Sign table: P(Z ≥ a) &gt; 0.5 ⇒ ? And P(Z ≤ a) &gt; 0.5 ⇒ ?", "P(Z ≥ a) &gt; 0.5 ⇒ a &lt; 0 · P(Z ≤ a) &gt; 0.5 ⇒ a &gt; 0", "Stand at a, look at the shaded side."),
 ("st.zinv", "ch2", 4, "Values of a for P(Z ≥ a) = 0.10, 0.05, 0.025, 0.01?", "1.28 · 1.64 (1.645) · 1.96 · 2.33", "Learn by heart."),
 ("st.std", "ch2", 5, "Washers N(2.4, 0.05²): x such that 5 % are larger?", f"x = 2.4 + 1.64 × 0.05 = {w_x:.3f} cm", ""),
 ("st.chi2", "ch3", 0, "Definition of χ²(k)?", "W = Z<sub>1</sub>² + … + Z<sub>k</sub>², Z<sub>i</sub> independent N(0,1); W ≥ 0", ""),
 ("st.chi2", "ch3", 1, "E and Var of W ∼ χ²(k)?", "E = k, Var = 2k", "\"k and double-k\""),
 ("st.chi2", "ch3", 1, "Three properties of χ²?", "P1 one parameter k (df) · P2 → normal as k → ∞ · P3 not symmetric, positive skew", ""),
 ("st.chi2", "ch3", 2, "χ² table: what is on the borders and what is inside?", "First column df, first row probabilities α = P(W ≥ ·), inside: values of W", "Opposite of the normal table."),
 ("st.chi2", "ch3", 3, "Can we use symmetry with χ²? P(W ≤ a) = ?", "No symmetry. P(W ≤ a) = 1 − P(W ≥ a)", "W ≥ 0 always."),
 ("st.interp", "ch3", 4, "Linear interpolation formula?", "(x − p<sub>1</sub>)/(p<sub>2</sub> − p<sub>1</sub>) = (y − y<sub>1</sub>)/(y<sub>2</sub> − y<sub>1</sub>)", "Same fraction of the way."),
 ("st.interp", "ch3", 4, "W ∼ χ²(15): P(W ≥ 16)?", f"≈ {chi_ex1:.3f}", "between 14.34 (0.50) and 18.25 (0.25)"),
 ("st.interp", "ch3", 4, "χ² critical value for df = 65, α = 0.05?", f"{chi_ex2:.3f}", "midway between 79.08 (df60) and 90.53 (df70)"),
 ("st.t", "ch4", 0, "Definition of Student's t(k)?", "T = Z/√(W/k), Z ∼ N(0,1), W ∼ χ²(k), independent", ""),
 ("st.t", "ch4", 1, "E and Var of T ∼ t(k)?", "E = 0 (k &gt; 1), Var = k/(k − 2) (k &gt; 2)", "Var &gt; 1: heavier tails than Z."),
 ("st.t", "ch4", 1, "Shape of t compared with N(0,1)?", "Symmetric about 0 but flatter, heavier tails; → N(0,1) as k → ∞", ""),
 ("st.t", "ch4", 2, "Which rules apply to t?", "Same as Z: R1–R4 (symmetry) — but table layout like χ² (values inside)", ""),
 ("st.t", "ch4", 3, "T ∼ t(7): P(T ≥ 1.18)?", f"≈ {t_ex1:.3f}", "0.896 (0.20) – 1.415 (0.10)"),
 ("st.t", "ch4", 3, "T ∼ t(10): c such that P(T ≥ c) = 0.95?", "c = −1.812", "&gt; 0.5 ⇒ c &lt; 0, then R4"),
 ("st.density", "ch5", 0, "Tutorial Ex 1: k, P(X &gt; 3), E[X] for f = k(7 − x) on [2,4]?", f"k = 1/8 · P = {ex1_p:.4f} · E = 35/12 ≈ {ex1_E:.3f}", ""),
 ("st.std", "ch5", 1, "Vials N(μ, 1.1²): μ so that 4 % are below 100 mg?", f"μ = 100 + {ex2_a:.2f}×1.1 = {ex2_mu:.3f} mg", ""),
 ("st.std", "ch5", 2, "Nova: μ = 70 000, P(X &gt; 80 000) = 0.10. σ?", f"σ = 10 000/{ex3_a:.2f} ≈ {ex3_s:.1f}", ""),
]
cards = [{"id": f"sc{i}", "t": t, "src": ch, "ls": ls, "lab": 0, "ans": a, "q": q, "code": None, "out": None, "why": w}
         for i, (t, ch, ls, q, a, w) in enumerate(cards_raw)]

# ================================================================ MCQ
mcq = []


def add(t, q, ok, bad, why):
    ok = str(ok); bad = [str(b) for b in bad]
    assert len(bad) in (1, 3) and ok not in bad and len(set(bad)) == len(bad), (q, ok, bad)
    mcq.append({"id": f"sq{len(mcq)}", "t": t, "q": q, "code": None, "ok": ok, "bad": bad, "why": why})


# --- conceptual (hand written)
add("st.normal", "In X ∼ N(μ, σ²), the second parameter is…", "the variance σ²", ["the standard deviation σ", "the mode", "the median minus the mean"], "Notation N(μ, σ²): the second number is the variance. Take its square root to get σ.")
add("st.normal", "X ∼ N(10, 16). What is σ?", "4", ["16", "8", "256"], "σ = √16 = 4.")
add("st.normal", "Which set of values can a normal variable take?", "all of ℝ", ["ℝ<sub>+</sub> only", "[0, 1]", "integers only"], "X ∈ ℝ — the density is positive everywhere.")
add("st.normal", "Where does the N(μ, σ²) density reach its maximum?", "at x = μ", ["at x = σ", "at x = 0 always", "at x = μ + σ"], "P4: unique maximum at the mean.")
add("st.normal", "The maximum value of the N(μ, σ²) density is…", "1/(σ√(2π))", ["1/√(2πσ)", "σ/√(2π)", "1"], "f(μ) = 1/(σ√2π): e⁰ = 1 leaves only the constant.")
add("st.normal", "Property P3 of the normal law states that…", "f(μ + a) = f(μ − a) for all a", ["f(a) = f(−a) for any μ", "f is increasing on ℝ", "∫f = μ"], "Symmetry about the vertical line x = μ (not about 0 unless μ = 0).")
add("st.normal", "If σ increases (μ fixed), the bell curve becomes…", "wider and lower", ["narrower and taller", "shifted to the right", "unchanged"], "Spread grows, and since the area stays 1 the peak 1/(σ√2π) decreases.")
add("st.normal", "X<sub>1</sub> ∼ N(5, 4) and X<sub>2</sub> ∼ N(2, 9) are independent. Law of X<sub>1</sub> − X<sub>2</sub>?", "N(3, 13)", ["N(3, −5)", "N(3, 5)", "N(7, 13)"], "Means subtract (5 − 2 = 3), variances ADD: 4 + 9 = 13 because (−1)² = 1.")
add("st.normal", "X ∼ N(4, 9). Law of Y = 2X + 1?", "N(9, 36)", ["N(9, 18)", "N(8, 36)", "N(9, 37)"], "E = 2·4 + 1 = 9, Var = 2²·9 = 36; the +1 doesn't change the variance.")
add("st.normal", "X<sub>1</sub>, X<sub>2</sub>, X<sub>3</sub> independent, each N(2, 1). Law of the sum?", "N(6, 3)", ["N(6, 1)", "N(6, 9)", "N(2, 3)"], "Means add: 6. Variances add: 3 (coefficients are 1).")
add("st.normal", "In the reproductive property, the constant b appears…", "only in the mean", ["only in the variance", "in both mean and variance", "nowhere"], "Adding a constant shifts the distribution but doesn't spread it.")
add("st.normal", "Why is the normal law called \"normal\"?", "it models many natural random phenomena", ["it was invented by a mathematician named Normal", "its mean is always 0", "it only applies to normal-sized samples"], "Heights, measurement errors, birth weights… the slides' examples.")
add("st.normal", "A phenomenon tends to be normal when it is…", "the sum of many small independent random factors", ["the product of two large factors", "always positive", "a count of rare events"], "That's the central limit theorem idea from the slides.")
add("st.std", "The standardized variable of X ∼ N(μ, σ²) is…", "Z = (X − μ)/σ", ["Z = (X − μ)/σ²", "Z = (X − σ)/μ", "Z = X/σ − μ"], "Minus the mean, divide by the standard deviation.")
add("st.std", "In the proof that Z ∼ N(0,1), Var[Z] = …", "(1/σ)²·σ² = 1", ["(1/σ)·σ = 1", "σ²/σ = σ", "1/σ²"], "Coefficient a = 1/σ is squared in the variance.")
add("st.std", "X ∼ N(50, 100). The z-score of x = 65 is…", "1.5", ["0.15", "15", "0.65"], "σ = 10, z = (65 − 50)/10 = 1.5.")
add("st.std", "X ∼ N(5, 0.2). To standardize x you divide (x − 5) by…", "√0.2 ≈ 0.447", ["0.2", "0.04", "5"], "0.2 is the variance; divide by σ = √0.2.")
add("st.std", "\"Does not exceed 2.32 cm\" translates to…", "P(X ≤ 2.32)", ["P(X ≥ 2.32)", "P(X &lt; 2.32) − P(X = 2.32)", "P(X = 2.32)"], "Not exceeding = at most = ≤.")
add("st.std", "For a continuous variable, P(X &lt; a) compared with P(X ≤ a)…", "they are equal", ["P(X &lt; a) is always smaller", "P(X ≤ a) = 1 − P(X &lt; a)", "it depends on μ"], "P(X = a) = 0 for continuous laws.")
add("st.std", f"Washers X ∼ N(2.4, 0.05²): P(X &gt; 2.5) = ?", f5(w_a), [f5(1 - w_a), f5(zt(.2)), f5(.5 - w_a)], "z = (2.5 − 2.4)/0.05 = 2, read P(Z ≥ 2) directly.")
add("st.std", "Washers: P(X ≤ 2.32) = ?", f5(w_b), [f5(1 - w_b), f5(zt(.16)), f5(.5 - w_b)], "z = −1.6 → R3: P(Z ≥ 1.6).")
add("st.std", "Washers: P(2.35 ≤ X ≤ 2.46) = ?", f5(w_c), [f5(zt(1) - zt(1.2)), f5(1 - zt(1) + zt(1.2)), f5(zt(1) + zt(1.2))], "z from −1 to 1.2 → 1 − P(Z≥1) − P(Z≥1.2).")
add("st.std", "Washers: diameter x exceeded by only 5 % of washers?", f"{w_x:.3f} cm", ["2.318 cm", "2.450 cm", "2.464 cm"], "(x − 2.4)/0.05 = 1.64 ⇒ x = 2.482. 2.318 is the left-tail mistake (−1.64).")
add("st.std", "Vials N(101.2, 1.1²): P(X &lt; 100) ≈ ?", f5(ex2_p1), [f5(1 - ex2_p1), f5(zt(1.1)), f5(.5 - ex2_p1)], "z = −1.09 → R3 → P(Z ≥ 1.09).")
add("st.std", "Vials: μ such that only 4 % weigh less than 100 mg?", f"{ex2_mu:.3f} mg", [f"{100 - ex2_a*1.1:.3f} mg", "101.200 mg", "104.400 mg"], "(100 − μ)/1.1 = −1.75 ⇒ μ = 100 + 1.925. A μ below 100 would make most vials light!")
add("st.std", "Nova: μ = 70 000 and P(X &gt; 80 000) = 0.10. σ ≈ ?", f"{ex3_s:.1f}", ["10 000", "12 800", "6 097.6"], "10 000/σ = 1.28 ⇒ σ = 7 812.5.")
add("st.std", "Nova (σ = 7 812.5): P(60 000 ≤ X ≤ 70 000) ≈ ?", f5(ex3_p6070), [f5(zt(1.28)), f5(1 - zt(1.28)), f5(1 - 2*zt(1.28))], "From z = −1.28 to 0: 0.5 − P(Z ≥ 1.28).")
add("st.ztable", "Table 1 of the course gives…", "P(Z ≥ a) for a ≥ 0", ["P(Z ≤ a) for all a", "the density φ(a)", "values of Z for given probabilities"], "Upper-tail probabilities, inside the table, for positive a.")
add("st.ztable", "Why are normal probabilities read in tables?", "the density has no primitive", ["the density is not continuous", "the integral is always 1", "the mean is unknown"], "No closed-form antiderivative → numerical integration → tables.")
add("st.ztable", "Tables are given only for…", "N(0, 1)", ["N(μ, σ²) for every μ, σ", "N(1, 0)", "N(0, σ²)"], "That's why we always standardize first.")
add("st.ztable", "Rule R3 says P(Z ≤ −a) = …", "P(Z ≥ a)", ["1 − P(Z ≥ a)", "−P(Z ≥ a)", "P(Z ≤ a)"], "Mirror image: left tail at −a = right tail at a.")
add("st.ztable", "Rule R4 says P(Z ≥ −a) = …", "1 − P(Z ≥ a)", ["P(Z ≥ a)", "P(Z ≤ a) − 1", "0.5 − P(Z ≥ a)"], "Sign flip (mirror) and direction flip (1 −).")
add("st.ztable", "P(Z ≥ 0) = ?", "0.5", ["0", "1", "0.34134"], "Half the bell, by symmetry.")
add("st.ztable", "P(−a ≤ Z ≤ a) for a &gt; 0 equals…", "1 − 2P(Z ≥ a)", ["2P(Z ≥ a)", "1 − P(Z ≥ a)", "P(Z ≥ a) − P(Z ≥ −a)"], "Remove two equal tails.")
add("st.zinv", "P(Z ≥ a) = 0.82. Then a is…", "negative", ["positive", "zero", "impossible to know"], "More than half on the right ⇒ you stand left of 0.")
add("st.zinv", "P(Z ≤ a) = 0.30. Then a is…", "negative", ["positive", "zero", "greater than 1"], "Form ≤ with p &lt; 0.5 ⇒ a &lt; 0.")
add("st.zinv", "P(Z ≤ a) = 0.95 ⇒ a = ?", "1.64", ["−1.64", "1.96", "0.95"], "a &gt; 0, R2: P(Z ≥ a) = 0.05 → 1.64.")
add("st.zinv", "P(Z ≥ a) = 0.975 ⇒ a = ?", "−1.96", ["1.96", "−1.64", "0.975"], "a &lt; 0: P(Z ≥ −a) = 0.025 → −a = 1.96.")
add("st.zinv", "In the reverse reading, the known probability is searched…", "inside the table", ["in the first column", "in the first row", "in the χ² table"], "Normal table: probabilities inside, z on the borders.")
add("st.zinv", "Which z leaves 2.5 % in the right tail?", "1.96", ["1.64", "2.33", "1.28"], "Famous value — the ∞ row of the t table confirms 1.960.")
add("st.chi2", "W ∼ χ²(k) is defined as…", "the sum of k squared independent N(0,1)", ["the sum of k independent N(0,1)", "the square of one N(0, k)", "Z divided by √k"], "W = Z₁² + … + Zₖ².")
add("st.chi2", "A χ² variable takes values in…", "ℝ<sub>+</sub>", ["ℝ", "[0, 1]", "ℤ"], "A sum of squares can't be negative.")
add("st.chi2", "W ∼ χ²(8). E[W] and Var[W]?", "8 and 16", ["8 and 8", "16 and 8", "0 and 8"], "E = k, Var = 2k.")
add("st.chi2", "W ∼ χ²(18). Standard deviation of W?", "6", ["36", "18", "4.24"], "Var = 36 ⇒ σ = 6.")
add("st.chi2", "The χ² distribution is…", "right-skewed (positive asymmetry)", ["symmetric about k", "symmetric about 0", "left-skewed"], "P3: not symmetric, long right tail.")
add("st.chi2", "When k → +∞, χ²(k) tends to…", "a normal distribution", ["a Student law", "a uniform law", "zero"], "P2.")
add("st.chi2", "In the χ² table, the numbers inside are…", "values of W", ["probabilities", "degrees of freedom", "densities"], "Probabilities are on the first row.")
add("st.chi2", "W ∼ χ²(15). P(W ≥ 18.25) = ?", "0.25", ["0.75", "0.10", "18.25"], "Row 15, value 18.25 is under the 0.250 column.")
add("st.chi2", "Can you write P(W ≤ −2) = P(W ≥ 2) for χ²?", "No — χ² is not symmetric and P(W ≤ −2) = 0", ["Yes, by R3", "Yes, only if k is even", "Only when k &gt; 30"], "Symmetry rules belong to Z and t only.")
add("st.chi2", "If Z ∼ N(0,1), the law of Z² is…", "χ²(1)", ["N(0, 1)", "χ²(2)", "t(1)"], "One squared standard normal.")
add("st.chi2", "Z₁, Z₂ indep N(0,1), X ∼ N(3, 4) indep. Which is χ²(3)?", "Z₁² + Z₂² + ((X − 3)/2)²", ["Z₁² + Z₂² + X²", "Z₁ + Z₂ + X", "(Z₁ + Z₂ + X)²"], "X must be standardized first: (X − 3)/2 ∼ N(0,1).")
add("st.interp", f"W ∼ χ²(15): P(W ≥ 16) ≈ ?", f"{chi_ex1:.3f}", ["0.606", "0.425", "0.250"], "Between 14.34 (0.50) and 18.25 (0.25): 0.50 − 0.25×1.66/3.91.")
add("st.interp", "χ² critical value, df = 65, α = 0.05 ≈ ?", f"{chi_ex2:.3f}", ["79.080", "90.530", "82.050"], "df = 65 is midway: 79.08 + 0.5×(90.53 − 79.08).")
add("st.interp", "χ²(6): c such that P(Y ≥ c) = 0.60?", f"{chi_ex3:.2f}", ["4.21", "3.45", "5.35"], "Between 0.75 (3.45) and 0.50 (5.35): fraction 0.6.")
add("st.interp", "An interpolated probability for a value between 14.34 (p = 0.50) and 18.25 (p = 0.25) must be…", "between 0.25 and 0.50", ["above 0.50", "below 0.25", "exactly 0.375"], "It sits between its two bounds; exactly 0.375 only at the midpoint.")
add("st.t", "T ∼ t(k) is defined by…", "Z / √(W/k), Z ⫫ W", ["Z / W", "Z² + W", "√(Z/W)·k"], "Standard normal over the root of a χ² divided by its df.")
add("st.t", "T ∼ t(12). Var[T] = ?", "1.2", ["1", "12", "0.83"], "k/(k − 2) = 12/10.")
add("st.t", "E[T] = 0 requires…", "k &gt; 1", ["k &gt; 2", "k &gt; 30", "nothing"], "Course: E[T] = 0 for k &gt; 1, Var for k &gt; 2.")
add("st.t", "Compared with N(0,1), the t density is…", "flatter with heavier tails", ["taller and thinner", "right-skewed", "only defined for t ≥ 0"], "P2.")
add("st.t", "As k → ∞, t(k) tends to…", "N(0, 1)", ["χ²(k)", "N(0, k)", "a uniform law"], "P3: compare the ∞ row with the normal values.")
add("st.t", "Which statement is TRUE?", "t is symmetric about 0, χ² is not symmetric", ["both are symmetric", "χ² is symmetric, t is not", "neither takes negative values"], "")
add("st.t", "T ∼ t(10). P(T ≥ 1.812) = ?", "0.05", ["0.95", "0.025", "0.10"], "Row 10, 1.812 in column 0.05.")
add("st.t", "T ∼ t(10). P(T ≤ −2.228) = ?", "0.025", ["0.975", "0.05", "−0.025"], "R3: = P(T ≥ 2.228).")
add("st.t", f"T ∼ t(7): P(T ≥ 1.18) ≈ ?", f"{t_ex1:.3f}", ["0.155", "0.855", "0.200"], "Interpolate 0.896 (0.20) – 1.415 (0.10).")
add("st.t", "T ∼ t(10): P(T ≥ c) = 0.95 ⇒ c = ?", "−1.812", ["1.812", "−2.228", "1.372"], "&gt; 0.5 ⇒ c &lt; 0, R4: P(T ≥ −c) = 0.05.")
add("st.density", "f(x) = k(7 − x) on [2, 4], 0 elsewhere. k = ?", "1/8", ["1/6", "1/12", "8"], "∫₂⁴(7 − x)dx = 8 ⇒ k = 1/8.")
add("st.density", "Same density: P(X &gt; 3) = ?", f"{ex1_p:.4f}", ["0.5625", "0.5000", "0.3750"], "(1/8)∫₃⁴(7 − x)dx = 3.5/8. 0.5625 = P(X ≤ 3).")
add("st.density", "Same density: E[X] = ?", "35/12 ≈ 2.917", ["3", "35/8", "2.5"], "(1/8)∫₂⁴ x(7 − x)dx = 70/24. It's below 3 because f is larger near 2.")
add("st.density", "For a density f, E[X] = …", "∫ x f(x) dx", ["∫ f(x) dx", "∫ x² f(x) dx", "f(μ)"], "")
add("st.tut", "Most common exam error with X ∼ N(μ, σ²)?", "dividing by σ² instead of σ", ["adding 1 to every probability", "using χ² tables", "forgetting that μ &gt; 0"], "Check whether you were given the variance or the standard deviation.")


# --- Vrai / Faux bank (style of TEK-UP Quiz 1)
VF = [
 ("Un ensemble fondamental Ω est dit discret lorsque l'ensemble des résultats possibles est fini ou infini mais dénombrable.", True, "Discrete = finite or countably infinite (you can number the outcomes 1, 2, 3, …)."),
 ("Si X et Y sont deux variables aléatoires continues alors Var(X + Y) = Var(X) + Var(Y).", False, "Only true if X and Y are <b>independent</b>. Being continuous is not enough."),
 ("Si X et Y sont indépendantes alors Var(X + Y) = Var(X) + Var(Y).", True, "Independence is exactly the condition needed."),
 ("Si X et Y sont indépendantes alors Var(X − Y) = Var(X) − Var(Y).", False, "Var(X − Y) = Var(X) + (−1)²Var(Y) = Var(X) <b>+</b> Var(Y)."),
 ("Lorsque X est une variable aléatoire continue, on a P(X = a) = 0 seulement lorsque a &gt; 0.", False, "P(X = a) = 0 for <b>every</b> real a when X is continuous."),
 ("Si X est continue, P(X &lt; a) = P(X ≤ a).", True, "The difference is P(X = a) = 0."),
 ("Le graphique d'une fonction de densité de probabilité est toujours au-dessus de l'axe des abscisses.", True, "f(x) ≥ 0 everywhere: never below the x-axis (it may touch it)."),
 ("Une fonction de densité vérifie toujours f(x) ≤ 1.", False, "A density can exceed 1: f(x) = 2 on [0, 0.5] has area 1. Only the <b>area</b> must be 1."),
 ("f(x) = ¾ − ¾x² si −1 ≤ x ≤ 1, 0 ailleurs, est une fonction de densité.", True, "f ≥ 0 on [−1, 1] and ∫ = 3/2 − 1/2 = 1."),
 ("f(x) = x si −1 ≤ x ≤ 1, 0 ailleurs, est une fonction de densité.", False, "f is negative on [−1, 0) (and ∫ = 0)."),
 ("f(x) = 2x si 0 ≤ x ≤ 1, 0 ailleurs, est une fonction de densité.", True, "f ≥ 0 and ∫₀¹ 2x dx = 1."),
 ("f(x) = 3x² si 0 ≤ x ≤ 2, 0 ailleurs, est une fonction de densité.", False, "∫₀² 3x² dx = 8 ≠ 1."),
 ("La fonction triangle de sommet (0 ; 1) et de base [−1 ; 1] est une fonction de densité.", True, "f ≥ 0 and area = ½ × 2 × 1 = 1."),
 ("La fonction triangle de sommet (0 ; 2) et de base [−1 ; 1] est une fonction de densité.", False, "Area = ½ × 2 × 2 = 2 ≠ 1."),
 ("f(x) = k(7 − x) sur [2 ; 4] est une densité pour k = 1/8.", True, "∫₂⁴(7 − x)dx = 8, so k = 1/8 (Tutorial 1, Ex 1)."),
 ("E(aX + b) = a·E(X) + b.", True, "Expectation is linear."),
 ("Var(aX + b) = a·Var(X) + b.", False, "Var(aX + b) = <b>a²</b>Var(X); the constant b disappears."),
 ("Si X ∼ N(μ<sub>X</sub>, σ²<sub>X</sub>) alors P(X ≥ μ<sub>X</sub>) = ½.", True, "The bell is symmetric about μ: half the area on each side."),
 ("Si Z ∼ N(0, 1) alors P(−a ≤ Z ≤ a) = 1 + 2·P(Z ≥ a).", False, "It is 1 <b>−</b> 2·P(Z ≥ a): the whole bell minus two equal tails. (1 + … would exceed 1!)"),
 ("Si Z ∼ N(0, 1) alors P(−a ≤ Z ≤ a) = 1 − 2·P(Z ≥ a).", True, "Remove the two symmetric tails."),
 ("Si Z ∼ N(0, 1) et P(Z ≤ −0.84) = 0.2 alors P(Z ≥ −0.84) = 0.8.", True, "Direction flips → 1 − 0.2. (Table: P(Z ≥ 0.84) = 0.20045 ≈ 0.2.)"),
 ("Si Z ∼ N(0, 1) et P(Z ≤ −0.84) = 0.2 alors P(Z ≥ 0.84) = 0.8.", False, "Symmetry (R3): P(Z ≥ 0.84) = P(Z ≤ −0.84) = 0.2."),
 ("Pour transformer X ∼ N(μ<sub>X</sub>, σ²<sub>X</sub>) en Z ∼ N(0, 1), il faut que Z = (X − μ<sub>X</sub>)/σ²<sub>X</sub>.", False, "Divide by <b>σ<sub>X</sub></b>, not σ²<sub>X</sub>."),
 ("Si X ∼ N(5, 4) alors l'écart-type de X vaut 4.", False, "4 is the variance; σ = 2."),
 ("La densité de N(μ, σ²) atteint son maximum en x = μ, et ce maximum vaut 1/(σ√(2π)).", True, "Property P4."),
 ("Si Z ∼ N(0, 1), P(Z ≤ −a) = 1 − P(Z ≥ a) pour a ≥ 0.", False, "Sign flip only → mirror: P(Z ≤ −a) = P(Z ≥ a)."),
 ("Si Z ∼ N(0, 1), P(Z ≥ −a) = 1 − P(Z ≥ a) pour a ≥ 0.", True, "Rule R4: mirror + complement."),
 ("Si P(Z ≥ a) &gt; 0.5 alors a &gt; 0.", False, "More than half on the right means you stand left of 0: a &lt; 0."),
 ("Si P(Z ≤ a) = 0.3 alors a &lt; 0.", True, "Form ≤ with a probability &lt; 0.5 ⇒ a &lt; 0."),
 ("Si X₁ ∼ N(μ₁, σ₁²) et X₂ ∼ N(μ₂, σ₂²) sont indépendantes alors X₁ − X₂ ∼ N(μ₁ − μ₂, σ₁² − σ₂²).", False, "The variances add: N(μ₁ − μ₂, σ₁² <b>+</b> σ₂²)."),
 ("Si X ∼ N(1, 4) alors 2X + 3 ∼ N(5, 16).", True, "Mean 2·1 + 3 = 5, variance 2²·4 = 16."),
 ("Une variable normale ne prend que des valeurs positives.", False, "X ∈ ℝ."),
 ("Si Z ∼ N(0, 1) alors P(Z ≥ 0) = 0.5.", True, "Symmetry about 0."),
 ("Quand σ augmente, la courbe de Gauss devient plus haute et plus étroite.", False, "It becomes <b>lower and wider</b> (peak 1/(σ√2π) decreases)."),
 ("Si W ∼ χ²(k), W peut prendre des valeurs négatives.", False, "A sum of squares: W ≥ 0."),
 ("Si W ∼ χ²(k) alors E(W) = k et Var(W) = 2k.", True, "\"k and double-k\"."),
 ("La loi du Khi-deux est symétrique.", False, "It is right-skewed (positive asymmetry)."),
 ("Si W ∼ χ²(k) alors P(W ≤ −a) = P(W ≥ a).", False, "No symmetry for χ²; P(W ≤ −a) = 0 for a &gt; 0."),
 ("Lorsque k → +∞, la loi χ²(k) tend vers une loi normale.", True, "Property P2."),
 ("Si Z ∼ N(0, 1) alors Z² ∼ χ²(1).", True, "One squared standard normal."),
 ("Si Z ∼ N(0, 1) et W ∼ χ²(k) sont indépendantes, T = Z/√(W/k) suit une loi de Student à k dl.", True, "Definition of t(k)."),
 ("Si T ∼ t(k) avec k &gt; 2 alors Var(T) = k/(k − 2).", True, "Always &gt; 1: heavier tails than Z."),
 ("Si T ∼ t(k) alors E(T) = 1.", False, "E(T) = 0 (k &gt; 1), by symmetry about 0."),
 ("La densité de Student est moins aplatie que celle de N(0, 1).", False, "It is <b>flatter</b> with heavier tails."),
 ("Lorsque k → +∞, la loi de Student t(k) tend vers N(0, 1).", True, "Property P3 — see the ∞ row of the table."),
 ("Si T ∼ t(k) alors P(T ≤ −a) = P(T ≥ a).", True, "t is symmetric about 0, like Z."),
 ("Dans la table du Khi-deux, les valeurs à l'intérieur de la table sont des probabilités.", False, "Inside = values of W; probabilities are on the first row (opposite of the normal table)."),
]
for stmt, ans, why in VF:
    add("st.vf", f"<b>Vrai ou Faux ?</b><br>{stmt}", "Vrai" if ans else "Faux", ["Faux" if ans else "Vrai"], why)

# --- generated numeric drills (all from the tables)
rnd = random.Random(42)
used = set()
for i in range(26):
    while True:
        a = round(rnd.choice(range(5, 260)) / 100, 2)
        if a not in used: used.add(a); break
    p = zt(a); kind = i % 5
    nb = zt(round(a + .01, 2))
    if kind == 0:
        add("st.ztable", f"Z ∼ N(0,1). P(Z ≤ −{a:.2f}) = ?", f5(p), [f5(1 - p), f5(.5 - p), f5(nb) if f5(nb) != f5(p) else f5(p / 2)], "R3: = P(Z ≥ a), read directly (no \"1 −\").")
    elif kind == 1:
        add("st.ztable", f"Z ∼ N(0,1). P(Z ≤ {a:.2f}) = ?", f5(1 - p), [f5(p), f5(.5 + p), f5(.5 - p)], "R2: 1 − P(Z ≥ a).")
    elif kind == 2:
        add("st.ztable", f"Z ∼ N(0,1). P(Z ≥ −{a:.2f}) = ?", f5(1 - p), [f5(p), f5(.5 - p), f5(1 - nb) if f5(1 - nb) != f5(1 - p) else f5(1 - p / 2)], "R4: 1 − P(Z ≥ a).")
    elif kind == 3:
        b = round(a + rnd.choice([.2, .35, .5, .8]), 2)
        q = zt(b)
        add("st.ztable", f"Z ∼ N(0,1). P({a:.2f} ≤ Z ≤ {b:.2f}) = ?", f5(p - q), [f5(1 - p - q), f5(p + q), f5(1 - (p - q))], "R5: P(Z ≥ a) − P(Z ≥ b).")
    else:
        b = round(rnd.choice(range(30, 220)) / 100, 2)
        q = zt(b)
        okv = 1 - p - q
        cand = [abs(p - q), p + q, 1 - abs(p - q), .5 - q, .5 + p]
        bad = list(dict.fromkeys(f5(c) for c in cand if 0 < c < 1 and f5(c) != f5(okv)))[:3]
        add("st.ztable", f"Z ∼ N(0,1). P(−{a:.2f} ≤ Z ≤ {b:.2f}) = ?", f5(okv), bad, "1 − (left tail) − (right tail) = 1 − P(Z ≥ a) − P(Z ≥ b).")

for mu, s, x in [(170, 8, 186), (60, 5, 52), (500, 40, 562), (12, 2, 15.4), (80, 10, 66)]:
    z = round((x - mu) / s, 2)
    if z > 0:
        ans = zt(z); qq = f"X ∼ N({mu}, {s}²). P(X ≥ {x}) = ?"; why = f"z = ({x} − {mu})/{s} = {z:.2f} → read P(Z ≥ {z:.2f})."
        bad = [1 - ans, zt(round((x - mu) / s ** 2, 2)), .5 - ans]
    else:
        ans = zt(-z); qq = f"X ∼ N({mu}, {s}²). P(X ≤ {x}) = ?"; why = f"z = ({x} − {mu})/{s} = {z:.2f} → R3 → P(Z ≥ {-z:.2f})."
        bad = [1 - ans, zt(round(abs(x - mu) / s ** 2, 2)), .5 - ans]
    add("st.std", qq, f5(ans), [f5(b) for b in bad], why + " (Wrong options: forgetting the rule, dividing by σ², or 0.5 − p.)")

for k, a_ in [(5, .05), (10, .01), (20, .10), (25, .025), (8, .95), (30, .50)]:
    row = chi_row(k); v = row[a_]
    i = CA.index(a_)
    neigh = [CA[j] for j in (i - 1, i + 1) if 0 <= j < len(CA)]
    bad = [f"{1 - a_:.3f}".rstrip('0').rstrip('.')] + [f"{n:.3f}".rstrip('0').rstrip('.') for n in neigh]
    okp = f"{a_:.3f}".rstrip('0').rstrip('.')
    bad = [b for b in dict.fromkeys(bad) if b != okp]
    for fb in (f"{min(2 * a_, .99):.3f}".rstrip('0'), '0.5', '0.75', '0.25'):
        if len(bad) < 3 and fb != okp and fb not in bad: bad.append(fb)
    add("st.chi2", f"W ∼ χ²({k}). P(W ≥ {v:.2f}) = ?", okp, bad[:3], f"Row {k}: {v:.2f} sits under α = {okp}.")
for k, a_ in [(4, .05), (12, .10), (16, .01), (9, .025)]:
    v = chi_row(k)[a_]
    add("st.chi2", f"W ∼ χ²({k}). P(W ≤ {v:.2f}) = ?", f"{1 - a_:.3f}".rstrip('0'), [f"{a_:.3f}".rstrip('0'), f"{1 - 2 * a_:.3f}".rstrip('0'), f"{.5 - a_:.3f}".rstrip('0')], "R1: 1 − P(W ≥ value). No symmetry for χ².")
for k, a_ in [(6, .05), (14, .025), (22, .10)]:
    row = chi_row(k); v = row[a_]
    add("st.chi2", f"W ∼ χ²({k}). Find c such that P(W ≥ c) = {a_}.", f"{v:.2f}", [f"{chi_row(k + 1)[a_]:.2f}", f"{chi_row(k - 1)[a_]:.2f}", f"{row[1 - a_ if (1 - a_) in row else .5]:.2f}"], f"Row {k}, column {a_}.")
for k, a_ in [(5, .05), (15, .025), (24, .01), (8, .10)]:
    v = t_row(k)[a_]
    add("st.t", f"T ∼ t({k}). P(T ≤ −{v:.3f}) = ?", str(a_), [str(round(1 - a_, 3)), str(round(2 * a_, 3)), str(round(.5 - a_, 3))], "R3: = P(T ≥ value), read in the table.")
for k, a_ in [(6, .05), (20, .025), (13, .10)]:
    v = t_row(k)[a_]
    add("st.t", f"T ∼ t({k}). P(T ≥ −{v:.3f}) = ?", str(round(1 - a_, 3)), [str(a_), str(round(1 - 2 * a_, 3)), str(round(.5 + a_, 3))], "R4: 1 − P(T ≥ value).")
add("st.interp", "χ²(12): P(X ≥ 10.22) ≈ ? (Tutorial Ex 4.1)", f"{ex4_1:.3f}", ["0.653", "0.403", "0.500"], "Row 12: 8.44 (0.75) and 11.34 (0.50).")
add("st.interp", "χ²(12): P(X ≤ 5) ≈ ? (Tutorial Ex 4.3)", f"{ex4_3:.3f}", [f"{ex4_3g:.3f}", "0.025", "0.950"], "1 − P(X ≥ 5); P(X ≥ 5) ≈ 0.957 by interpolation between 4.40 and 5.23.")
add("st.interp", "t(10): P(X ≥ 2) ≈ ? (Tutorial Ex 4.2)", f"{ex4_2:.4f}", ["0.0613", "0.9613", "0.0250"], "Between 1.812 (0.05) and 2.228 (0.025).")
add("st.interp", "t(20): P(X ≤ −1.5) ≈ ? (Tutorial Ex 4.4)", f"{ex4_4:.4f}", ["0.9219", "0.0719", "0.1000"], "R3 then interpolate 1.325 (0.10) – 1.725 (0.05).")

# ================================================================ boards (teacher mode)
def B(id, ch, t, title, steps): return {"id": id, "ch": ch, "t": t, "title": title, "steps": steps}


def S(say, *add): return {"say": say, "add": list(add)}


def TRY(q, ok, bad, why): return ["try", {"q": q, "code": None, "ok": ok, "bad": bad, "why": why}]


chi_dia = {"w": 500, "h": 170, "items": []}
x0, base, Wd, H = 10, 140, 480, 115
for kk, col in [(2, "red"), (4, "blue"), (10, "green")]:
    pk = max(chipdf(.05 + i * .1, 2) for i in range(200)) if kk == 2 else max(chipdf(.05 + i * .1, kk) for i in range(250))
    pk = .5  # common scale so curves are comparable
    pts = curve_pts(lambda x: min(chipdf(x, kk), .5), 0.01, 20, x0, base, Wd, H, pk)
    chi_dia["items"].append(["curve", d_line(pts), col])
chi_dia["items"] += [["curve", f"M{x0} {base} L{x0 + Wd} {base}", "ink"], ["text", 90, 40, "k = 2", "red", 15], ["text", 150, 85, "k = 4", "blue", 15], ["text", 250, 108, "k = 10", "green", 15], ["text", 12, 158, "0", "ink", 14]]

pk_n = npdf(0)
tz_dia = {"w": 500, "h": 170, "items": [
    ["curve", d_line(curve_pts(npdf, -4, 4, 10, 140, 480, 115, pk_n)), "ink"],
    ["curve", d_line(curve_pts(lambda x: tpdf(x, 1), -4, 4, 10, 140, 480, 115, pk_n)), "blue"],
    ["curve", "M10 140 L490 140", "ink"],
    ["text", 250, 15, "N(0,1)", "ink", 15], ["text", 380, 105, "t(1): heavier tails", "blue", 15], ["text", 250, 158, "0", "ink", 14]]}

interp_dia = {"w": 500, "h": 150, "items": [
    ["text", 60, 20, "values", "blue", 15], ["text", 60, 110, "prob.", "red", 15],
    ["curve", "M120 30 L470 30", "blue"], ["curve", "M120 120 L470 120", "red"],
    ["text", 130, 50, "14.34", "blue", 15], ["text", 460, 50, "18.25", "blue", 15], ["text", 278, 50, "16", "ink", 16],
    ["text", 130, 100, "0.50", "red", 15], ["text", 460, 100, "0.25", "red", 15], ["text", 278, 100, "x ?", "ink", 16],
    ["arrow", 278, 62, 278, 88, "ink", "same fraction"],
    ["text", 285, 140, "16 is 42 % of the way → x is 42 % of the way", "muted", 14]]}

std_dia = {"w": 500, "h": 130, "items": [
    ["box", 10, 35, 120, 60, "X", "blue", "N(μ, σ²)"],
    ["arrow", 135, 65, 215, 65, "ink", "− μ"],
    ["box", 220, 35, 110, 60, "X − μ", "orange", "N(0, σ²)"],
    ["arrow", 335, 65, 375, 65, "ink", "÷ σ"],
    ["box", 380, 35, 110, 60, "Z", "green", "N(0, 1)"]]}

boards = [
 B("st1", "ch1", "st.normal", "The bell curve and its 4 properties", [
   S("Let's draw the star of this chapter: the normal density. It's a bell centred on the mean mu.",
     ["h", "X ∼ N(μ, σ²) — the bell curve"],
     ["dia", bell_dia(shade=[], marks=[(-1.5, "μ−a", "blue"), (0, "μ", "red"), (1.5, "μ+a", "blue")])],
     ["w", "{b:P1} E[X] = μ and Var[X] = σ²  (σ² is the VARIANCE)"],
     ["w", "{b:P2} f ≥ 0 and the total area under the curve = 1"],
     ["w", "{b:P3} symmetric about x = μ: f(μ + a) = f(μ − a)"],
     ["w", "{b:P4} maximum at x = μ, height {r:1/(σ√2π)}"],
     ["sticky", "Every Proper Mirror Peaks\nE · Positive · Mirror · Peak", "y"]),
   S("Now the formula. Read it as a story: how far x is from mu, in sigmas, squared, inside a decaying exponential.",
     ["h", "The density"],
     ["w", "f(x) = {r:1/(σ√(2π))} · e^( −½ · {b:((x − μ)/σ)}² )"],
     ["w", "{b:(x − μ)/σ} = distance to the mean, counted in σ's"],
     ["w", "squared → same value on both sides → {hl:symmetry}"],
     ["w", "the constant → makes the area 1 → it is the {hl:peak height}"],
     ["sticky", "σ bigger ⇒ wider AND lower\nμ bigger ⇒ shifts right", "b"],
     TRY("X ∼ N(5, 0.2). What is σ?", "√0.2 ≈ 0.447", ["0.2", "0.04", "5"], "The second parameter is the variance, so σ = √0.2.")),
   S("Last idea: the reproductive property. Mix independent normals linearly and you stay normal.",
     ["h", "Reproductive property"],
     ["w", "Y = Σ aᵢXᵢ + b ∼ N( Σ aᵢμᵢ + b , {r:Σ aᵢ²σᵢ²} )"],
     ["w", "b goes in the mean only · coefficients are {o:squared} in the variance"],
     ["sticky", "X₁ − X₂ ⇒ variance σ₁² + σ₂²\n(−1)² = +1 !", "p"],
     TRY("X₁ ∼ N(10, 4), X₂ ∼ N(6, 9) independent. Law of 2X₁ − X₂ + 3?", "N(17, 25)", ["N(17, 7)", "N(17, 1)", "N(14, 25)"], "Mean 20 − 6 + 3 = 17; variance 4·4 + 1·9 = 25."))]),
 B("st2", "ch1", "st.std", "Standardization: every normal becomes Z", [
   S("Tables only exist for one bell: N zero one. So we transform every X into Z with two moves.",
     ["h", "X → Z in two moves"],
     ["dia", std_dia],
     ["w", "Z = {r:(X − μ) / σ} ∼ N(0, 1)"],
     ["sticky", "Minus the mean,\ndivide by sigma.", "y"]),
   S("And you must be able to prove it. Write Z as a linear combination and use the reproductive property.",
     ["h", "Proof (exam classic)"],
     ["w", "Z = (1/σ)·X − μ/σ   → a = 1/σ, b = −μ/σ → Z is normal"],
     ["w", "E[Z] = μ/σ − μ/σ = {g:0}   (centered)"],
     ["w", "Var[Z] = (1/σ)²·σ² = {g:1}   (reduced)"],
     TRY("X ∼ N(2.4, 0.05²). z-score of x = 2.32?", "−1.6", ["1.6", "−0.08", "−32"], "(2.32 − 2.4)/0.05 = −0.08/0.05 = −1.6.")),
 ]),
 B("st3", "ch2", "st.ztable", "The table and the 5 rules — with pictures", [
   S("Our table gives exactly one shape: the right tail after a positive number a. Everything else is built from it.",
     ["h", "Table 1 = P(Z ≥ a), a ≥ 0"],
     ["dia", bell_dia(shade=[(1.2, 3.5)], marks=[(0, "0", "ink"), (1.2, "a", "red")])],
     ["w", "row = a to 1 decimal · column = 2nd decimal · inside = probability"],
     ["w", "P(Z ≥ 1.48): row 1.40, column 0.08 → {r:0.06944}"]),
   S("Rule three: flip the sign, take the mirror. The left tail at minus a is the same size as the right tail at a.",
     ["h", "R3 — mirror"],
     ["dia", bell_dia(shade=[(-3.5, -1.2), (1.2, 3.5)], marks=[(-1.2, "−a", "red"), (1.2, "a", "red")])],
     ["w", "P(Z ≤ −a) = P(Z ≥ a)"],
     ["sticky", "Flip the SIGN → mirror\n(no 1 −)", "b"]),
   S("Rules two and four: when the direction of the inequality flips, take one minus.",
     ["h", "R2 and R4 — complement"],
     ["dia", bell_dia(shade=[(-3.5, 1.2)], marks=[(1.2, "a", "red")])],
     ["w", "R2: P(Z ≤ a) = {r:1 −} P(Z ≥ a)"],
     ["w", "R4: P(Z ≥ −a) = {r:1 −} P(Z ≥ a)   (mirror + complement)"],
     ["sticky", "Flip the DIRECTION → 1 −", "p"],
     TRY("P(Z ≥ −2) = ?", f5(c_ge_m2), [f5(zt(2)), f5(.5 - zt(2)), "−0.02275"], "R4: 1 − P(Z ≥ 2) = 1 − 0.02275.")),
   S("Intervals. Both bounds positive: big tail minus small tail. One bound negative: whole bell minus both tails.",
     ["h", "Intervals"],
     ["dia", bell_dia(shade=[(-1, 1.2)], marks=[(-1, "−1", "red"), (1.2, "1.2", "red")])],
     ["w", "R5: P(a ≤ Z ≤ b) = P(Z ≥ a) − P(Z ≥ b)"],
     ["w", "P(−1 ≤ Z ≤ 1.2) = 1 − P(Z ≥ 1) − P(Z ≥ 1.2) = {r:" + f5(w_c) + "}"],
     TRY("P(1.11 ≤ Z ≤ 1.48) = ?", f5(c_int), [f5(1 - c_int), f5(zt(1.11) + zt(1.48)), f5(1 - zt(1.11) - zt(1.48))], "R5: 0.13350 − 0.06944."))]),
 B("st4", "ch2", "st.zinv", "Going backwards: from a probability to x", [
   S("Sometimes the probability is given and the value is unknown. Step one is always the sign of a.",
     ["h", "Sign of a"],
     ["w", "P(Z ≥ a) < 0.5 → {b:a > 0}    P(Z ≥ a) > 0.5 → {r:a < 0}"],
     ["w", "P(Z ≤ a) < 0.5 → {r:a < 0}    P(Z ≤ a) > 0.5 → {b:a > 0}"],
     ["sticky", "Stand at a.\nMore than half on the side\nyou look at? You're past 0\non the other side.", "y"]),
   S("Then search the probability inside the table and read a on the borders. Let's do the washers question.",
     ["h", "Washers: x with 5 % above"],
     ["dia", bell_dia(shade=[(1.64, 3.5)], marks=[(0, "2.4", "ink"), (1.64, "x ?", "red")])],
     ["w", "P(X > x) = 0.05 → P(Z > (x − 2.4)/0.05) = 0.05"],
     ["w", "0.05 < 0.5, form ≥ → (x − 2.4)/0.05 > 0"],
     ["w", "inside the table: 0.05 ≈ 0.05050 → a = {r:1.64}"],
     ["w", "x = 2.4 + 1.64 × 0.05 = {g:" + f"{w_x:.3f}" + " cm}"],
     ["sticky", "1.28 · 1.64 · 1.96 · 2.33\n10% · 5% · 2.5% · 1%", "g"],
     TRY("P(Z ≤ a) = 0.90. a = ?", "1.28", ["−1.28", "1.64", "0.90"], "a > 0; P(Z ≥ a) = 0.10 → 1.28."))]),
 B("st5", "ch3", "st.chi2", "Chi-square: squares, skew, and the table", [
   S("Take k independent standard normals, square them, add them. That sum is a chi-square with k degrees of freedom.",
     ["h", "W = Z₁² + … + Zₖ² ∼ χ²(k)"],
     ["dia", chi_dia],
     ["w", "W ≥ 0 · right-skewed · → normal when k → ∞"],
     ["w", "E[W] = {r:k}    Var[W] = {r:2k}"],
     ["sticky", "k and double-k", "y"]),
   S("Careful, the chi-square table is built the other way round: probabilities on top, values inside.",
     ["h", "Reading the χ² table"],
     ["w", "row = df · top row = α = P(W ≥ value) · {hl:inside = values}"],
     ["w", "χ²(15): 18.25 is in column 0.25 → P(W ≥ 18.25) = {r:0.25}"],
     ["w", "P(W ≤ a) = 1 − P(W ≥ a) · {r:NO symmetry rule}"],
     TRY("W ∼ χ²(10). c with P(W ≥ c) = 0.05?", "18.31", ["3.94", "15.99", "0.05"], "Row 10, column 0.050.")),
   S("If the number falls between two columns, interpolate: same fraction of the way on both scales.",
     ["h", "Linear interpolation"],
     ["dia", interp_dia],
     ["w", "(x − 0.50)/(0.25 − 0.50) = (16 − 14.34)/(18.25 − 14.34)"],
     ["w", "x ≈ {r:" + f"{chi_ex1:.3f}" + "}  (between 0.25 and 0.50 ✓)"],
     TRY("χ²(6): c with P(Y ≥ c) = 0.60?", f"{chi_ex3:.2f}", ["4.40", "3.45", "5.35"], "0.60 is 60 % of the way from 0.75 to 0.50 → 3.45 + 0.6 × 1.90."))]),
 B("st6", "ch4", "st.t", "Student's t: a Z with heavy tails", [
   S("Divide a standard normal by the square root of an independent chi-square over its degrees of freedom: you get Student's t.",
     ["h", "T = Z / √(W/k) ∼ t(k)"],
     ["dia", tz_dia],
     ["w", "symmetric about 0 · flatter, heavier tails · → N(0,1) when k → ∞"],
     ["w", "E[T] = 0 (k > 1)   Var[T] = {r:k/(k − 2)} (k > 2)"],
     ["sticky", "t = Z's rules\n+ χ²'s table layout", "b"]),
   S("Let's interpolate P of T at most minus two with ten degrees of freedom.",
     ["h", "P(T ≤ −2), T ∼ t(10)"],
     ["w", "R3: = P(T ≥ 2)"],
     ["w", "row 10: 1.812 → 0.05 and 2.228 → 0.025"],
     ["w", "x = 0.05 − 0.025 × 0.188/0.416 ≈ {r:" + f"{t_ex2:.4f}" + "}"],
     TRY("T ∼ t(12). Var[T] = ?", "1.2", ["1", "12", "0.833"], "12/(12 − 2)."))]),
 B("st7", "ch5", "st.std", "Tutorial Ex 3 — Nova demand, step by step", [
   S("Here the standard deviation is the unknown. We use the ten percent information to find it.",
     ["h", "Find σ"],
     ["w", "X ∼ N(70 000, σ²), P(X > 80 000) = 0.10"],
     ["w", "P(Z > 10 000/σ) = 0.10 < 0.5 → 10 000/σ > 0"],
     ["w", "inside the table: 0.10 ≈ 0.10027 → 1.28"],
     ["w", "σ = 10 000 / 1.28 = {r:" + f"{ex3_s:.1f}" + "}"]),
   S("Now the three probabilities. Standardize, round to two decimals, apply the rules.",
     ["h", "The 3 probabilities"],
     ["w", f"P(X > 85 000) = P(Z > {ex3_z85:.2f}) = {{r:{f5(ex3_p85)}}}"],
     ["w", f"P(60 000 ≤ X ≤ 70 000) = 0.5 − P(Z ≥ 1.28) = {{r:{f5(ex3_p6070)}}}"],
     ["w", f"P(X < 50 000) = P(Z ≥ {ex3_z50:.2f}) = {{r:{f5(ex3_p50)}}}"],
     TRY("Why is P(60 000 ≤ X ≤ 70 000) = 0.5 − P(Z ≥ 1.28)?", "70 000 is the mean, so the interval ends at z = 0 (half the bell)", ["because σ = 0.5", "because of R5 with b = 1.28", "because demand is symmetric about 60 000"], "From −1.28 to 0 = left half minus the left tail beyond −1.28."))]),
]

missions = [
 {"title": "The Normal law", "sub": "PDF, properties, reproductive property, standardization", "tasks": [
   {"k": "read", "label": "Read the 6 lessons", "ch": "ch1", "from": 0, "to": 5},
   {"k": "boards", "label": "Teacher mode: bell curve + standardization", "ids": ["st1", "st2"]},
   {"k": "quiz", "label": "Quiz: 10 questions", "pick": {"ts": ["st.normal", "st.std"]}, "n": 10, "pass": .7},
   {"k": "cards", "label": "Flashcards: 8 cards", "chs": ["ch1"], "n": 8}]},
 {"title": "Reading the N(0,1) table", "sub": "R1–R5, sign of a, reverse reading", "tasks": [
   {"k": "read", "label": "Read the 7 lessons", "ch": "ch2", "from": 0, "to": 6},
   {"k": "boards", "label": "Teacher mode: rules + going backwards", "ids": ["st3", "st4"]},
   {"k": "quiz", "label": "Quiz: 15 table questions", "pick": {"ts": ["st.ztable", "st.zinv"]}, "n": 15, "pass": .7},
   {"k": "cards", "label": "Flashcards: 8 cards", "chs": ["ch2"], "n": 8}]},
 {"title": "Chi-square law", "sub": "definition, k & 2k, table, interpolation", "tasks": [
   {"k": "read", "label": "Read the 5 lessons", "ch": "ch3", "from": 0, "to": 4},
   {"k": "boards", "label": "Teacher mode: χ²", "ids": ["st5"]},
   {"k": "quiz", "label": "Quiz: 10 questions", "pick": {"ts": ["st.chi2", "st.interp"]}, "n": 10, "pass": .7},
   {"k": "cards", "label": "Flashcards: 6 cards", "chs": ["ch3"], "n": 6}]},
 {"title": "Student's law", "sub": "definition, k/(k−2), symmetry rules", "tasks": [
   {"k": "read", "label": "Read the 5 lessons", "ch": "ch4", "from": 0, "to": 4},
   {"k": "boards", "label": "Teacher mode: Student", "ids": ["st6"]},
   {"k": "quiz", "label": "Quiz: 10 questions", "pick": {"ts": ["st.t"]}, "n": 10, "pass": .7},
   {"k": "cards", "label": "Flashcards: 6 cards", "chs": ["ch4"], "n": 6}]},
 {"title": "Tutorial 1 — solved", "sub": "densities, vials, Nova, table probabilities", "tasks": [
   {"k": "read", "label": "Read the 5 solutions", "ch": "ch5", "from": 0, "to": 4},
   {"k": "boards", "label": "Teacher mode: Nova", "ids": ["st7"]},
   {"k": "quiz", "label": "Quiz: 10 questions", "pick": {"ts": ["st.density", "st.std", "st.interp", "st.tut"]}, "n": 10, "pass": .7}]},
 {"title": "Vrai / Faux drill", "sub": "quiz-style statements, hunt the wrong word", "tasks": [
   {"k": "read", "label": "Read Quiz 1 corrected", "ch": "ch5", "from": 5, "to": 5},
   {"k": "quiz", "label": "Vrai/Faux: 20 statements", "pick": {"ts": ["st.vf"]}, "n": 20, "pass": .8}]},
 {"title": "Mock test", "sub": "30 mixed questions, timed", "tasks": [{"k": "mock", "label": "Mock test: 30 questions"}]},
 {"title": "Fix weak spots", "sub": "drill what the mock showed", "tasks": [
   {"k": "weak", "label": "Weak-spot drill: 15 questions", "n": 15, "pass": .7},
   {"k": "review", "label": "Redo your mistakes", "n": 15}]},
]

# ================================================================ CHAPTER 2 — SAMPLING DISTRIBUTION
# (spliced into stats.py before `content = {`)
pop = [8, 3, 6, 11]
mu4 = sum(pop) / 4
var4 = sum(x * x for x in pop) / 4 - mu4 ** 2
means = [(a + b) / 2 for a in pop for b in pop]
from collections import Counter
cnt = sorted(Counter(means).items())
EXb = sum(means) / 16
VXb = sum(m * m for m in means) / 16 - EXb ** 2
e1_p = zt(2.00)
e2_z = round(2 / math.sqrt(40 / 36), 2); e2_p = zt(e2_z)
e3_t = (188 - 185) / math.sqrt(60 / 20); e3_p = .05  # row 19: 1.729 → 0.05
v_y = 50 * 112.66 / 100; v_p = 1 - .25
pr_s = math.sqrt(.03 * .97 / 300)
pr_z1, pr_z2 = round(-.01 / pr_s, 2), round(.005 / pr_s, 2)
pr_p = 1 - zt(-pr_z1) - zt(pr_z2)
td1_s = 3 / 10
td1_za, td1_zb = round(.5 / td1_s, 2), round(.9 / td1_s, 2)
td1_a = zt(td1_za); td1_b = zt(td1_za) - zt(td1_zb)
td2_s = math.sqrt(.52 * .48 / 400)
td2_z = round(.02 / td2_s, 2); td2_a = 1 - 2 * zt(td2_z)
td2_zb = round(.03 / td2_s, 2); td2_b = zt(td2_zb)

decision = html_table(["n", "Law of X", "σ²", "Law of X̄", "Reduced law"], [
 ["n ≥ 30", "any", "<b>known</b>", "N(μ, σ²/n)", "(X̄ − μ)/(σ/√n) ∼ <b>N(0,1)</b>"],
 ["n ≥ 30", "any", "<b>unknown</b>", "N(μ, s²/n)", "(X̄ − μ)/(s/√n) ∼ <b>N(0,1)</b>"],
 ["n &lt; 30", "any (not normal)", "—", "<span class='r'>unknown</span>", "no result"],
 ["n &lt; 30", "<b>normal</b>", "<b>known</b>", "N(μ, σ²/n)", "(X̄ − μ)/(σ/√n) ∼ <b>N(0,1)</b>"],
 ["n &lt; 30", "<b>normal</b>", "<b>unknown</b>", "—", "(X̄ − μ)/(s/√n) ∼ <b>t(n − 1) dl</b>"]])

c2a = [
 L("1. Why sample? Census vs sampling", "st.samp", f"""
<p>We want a characteristic of a <b>population</b> (average salary, unemployment rate…) but the population is too big → we <b>estimate</b> it from a smaller <b>sample</b>.</p>
<ul><li><b>Exhaustive method (census):</b> every individual of the population is studied.</li>
<li><b>Sampling:</b> only a fraction (a sample) is studied.</li></ul>
<h3>4 reasons to sample</h3>
<ol><li>the population is <b>infinite</b></li><li><b>cost</b> savings</li><li>the test is <b>destructive</b> (you can't crash-test every car)</li><li>get the information <b>fast</b></li></ol>
{heart("🧠 <b>I-C-D-F</b>: Infinite · Cost · Destructive · Fast")}
<p style="font-style:italic">« Estimer ne coûte presque rien, estimer incorrectement coûte cher. »</p>"""),

 L("2. Random vs non-random sampling", "st.samp", f"""
<ul><li><b>Non-random (non-probabilistic):</b> the analyst <b>chooses</b> the units using experience, the ones he thinks represent the population.</li>
<li><b>Random (probabilistic):</b> chosen by a probability mechanism, so we know <b>in advance</b> the (non-zero) probability that any individual is included.</li></ul>
{heart("<b>Simple random sampling</b> (the only one in this course): every individual has the <b>same probability</b> of being selected. A table of random numbers is often used.")}"""),

 L("3. With vs without replacement", "st.samp", f"""
<table><tr><th></th><th>With replacement (avec remise)</th><th>Without replacement (sans remise)</th></tr>
<tr><td>French name</td><td><b>non exhaustif</b></td><td><b>exhaustif</b></td></tr>
<tr><td>How</td><td>n successive draws, individual put back each time</td><td>n draws not put back, or n taken at once</td></tr>
<tr><td>Same individual twice?</td><td>yes</td><td>no, at most once</td></tr>
<tr><td>Number of samples of size n (population N)</td><td><b>N<sup>n</sup></b></td><td><b>A<sup>n</sup><sub>N</sub> = N!/(N − n)!</b></td></tr></table>
{ex("N = 4 students, n = 2: with replacement 4² = <b>16</b> samples; without replacement 4!/2! = <b>12</b> samples.")}
{trap("The names are counter-intuitive: <b>avec remise = NON exhaustif</b>, <b>sans remise = exhaustif</b>. 🧠 \"Exhaustif\" = you exhaust (use up) the population, nobody goes back.")}"""),

 L("4. Parameters and the 3 sample random variables", "st.samp", f"""
<p><b>Parameter</b> = a characteristic measure computed on the <b>population</b>. Three are estimated in this chapter:</p>
<table><tr><th>Parameter (population)</th><th>Random variable (samples)</th><th>Realisation (one sample)</th></tr>
<tr><td>mean <b>μ<sub>X</sub></b></td><td><b>X̄</b> sample mean (moyenne empirique)</td><td>x̄ = (1/n) Σ x<sub>i</sub></td></tr>
<tr><td>variance <b>σ²<sub>X</sub></b></td><td><b>S²</b> sample variance (variance empirique)</td><td>s² = <b>1/(n − 1)</b> Σ (x<sub>i</sub> − x̄)²</td></tr>
<tr><td>proportion <b>p</b></td><td><b>P̂</b> sample proportion</td><td>p̂ = k/n (k = individuals with the characteristic)</td></tr></table>
{heart("Each sample gives a different x̄, s², p̂ → so <b>X̄, S², P̂ are random variables</b>. Their probability laws are the <b>sampling distributions</b>.<br>Greek letters (μ, σ², p) = population, fixed. Latin letters (x̄, s², p̂) = sample, they change.")}
{trap("s² divides by <b>n − 1</b>, not n. (That's what makes S² unbiased, see the variance lesson.)")}"""),
]

c2b = [
 L("1. E(X̄) and Var(X̄)", "st.mean", f"""
{heart('<p style="text-align:center;font-size:20px">E(X̄) = μ<sub>X</sub>    Var(X̄) = σ²<sub>X</sub> / n</p>🧠 The average of the averages is the true mean; averages are <b>n times less spread</b> than single values.')}
<ul><li>Standard deviation of X̄ (the <b>standard error</b>): σ<sub>X̄</sub> = σ<sub>X</sub>/<b>√n</b>.</li>
<li>Bigger sample → smaller Var(X̄) → x̄ closer to μ. That's why big samples are precise.</li></ul>
{trap("Var(X̄) = σ²/<b>n</b>, but when you standardize you divide by σ/<b>√n</b>. Don't mix the two.")}"""),

 L("2. The 4-students example (slides 20–22)", "st.mean", f"""
<p>Study times: A = 8, B = 3, C = 6, D = 11 hours. Samples of size 2, <b>with replacement</b>.</p>
{ex(f"<b>1) Population:</b> μ = 28/4 = <b>{mu4:g}</b> · σ² = (8² + 3² + 6² + 11²)/4 − 7² = 57.5 − 49 = <b>{var4:g}</b>")}
<p><b>2) All 4² = 16 samples</b> and their means (AA → 8, AB → 5.5, …, DD → 11). Grouping the 16 means:</p>
{html_table(["x̄", "frequency", "P(X̄ = x̄)"], [[f"{m:g}", c, f"{c/16:g}"] for m, c in cnt] + [["Total", 16, 1]])}
{ex(f"E(X̄) = Σ x̄·P = 3×0.0625 + 4.5×0.125 + … + 11×0.0625 = <b>{EXb:g}</b> = μ ✓<br>Var(X̄) = Σ x̄²·P − 7² = {VXb + 49:g} − 49 = <b>{VXb:g}</b> = 8.5/2 = σ²/n ✓")}
{heart("This example <b>verifies</b> the two formulas by brute force. On a test: list samples → table of x̄ with probabilities → E and Var like any discrete variable.")}"""),

 L("3. Which law for X̄? The decision table", "st.mean", f"""
<p>Slide 23 (with replacement or infinite population). Ask <b>two questions</b>: <b>n ≥ 30?</b> and <b>σ² known?</b></p>
{decision}
{heart("🧠 <b>\"Small and unknown → t\"</b>: Student only when <b>n &lt; 30</b>, <b>X normal</b>, <b>σ² unknown</b>. Then dl = <b>n − 1</b>.<br>Every other usable case → <b>N(0,1)</b>. If σ² is unknown, put <b>s</b> where σ was.")}
{trap("n ≥ 30 → the law of X doesn't matter (\"quelconque\"): the Central Limit Theorem makes X̄ normal. n &lt; 30 → X <b>must</b> be normal, otherwise the law of X̄ is unknown.")}"""),

 L("4. Examples 1, 2, 3 (slides 24–26)", "st.mean", f"""
{ex(f"<b>Ex 1 — σ² known.</b> X ∼ N(170, 25), n = 25. P(X̄ ≥ 172)?<br>X̄ ∼ N(170, 25/25 = 1) → P(Z ≥ (172 − 170)/√1) = P(Z ≥ 2) = <b>{e1_p:.3f}</b>")}
{ex(f"<b>Ex 2 — σ² unknown, n = 36 ≥ 30.</b> μ = 185, s² = 40. P(X̄ ≥ 187)?<br>X̄ ∼ N(185, 40/36 = 1.11) → z = (187 − 185)/√1.11 = {e2_z:.2f} → P(Z ≥ {e2_z:.2f}) = <b>{e2_p:.3f}</b>")}
{ex(f"<b>Ex 3 — σ² unknown, n = 20 &lt; 30, X normal.</b> μ = 185, s² = 60. P(X̄ ≥ 188)?<br>T = (X̄ − 185)/(s/√n) ∼ t(19) · s/√n = √60/√20 = √3 ≈ 1.73<br>t = (188 − 185)/1.73 ≈ 1.73 → row 19: 1.729 is in column 0.05 → P(T ≥ 1.73) ≈ <b>0.05</b>")}
{heart("Method: <b>1</b> read n, σ² known?, X normal? → <b>2</b> pick the line of the table → <b>3</b> standardize with σ/√n or s/√n → <b>4</b> Z table or t table (dl = n − 1).")}"""),
]

c2c = [
 L("1. Sampling distribution of the variance S²", "st.var2", f"""
{heart('<p style="text-align:center;font-size:19px">E(S²) = σ²<sub>X</sub></p>We say S² is an <b>unbiased estimator</b> (estimateur sans biais) of σ²<sub>X</sub>. That\'s why s² divides by n − 1.')}
<ul><li>Var(S²) general formula (with β₂ = μ₄/σ⁴) is rarely used.</li>
<li>If X is <b>normal</b>: <b>Var(S²) ≃ 2σ⁴/(n − 1)</b> (formula 2bis).</li></ul>
{heart('<p style="text-align:center;font-size:20px">Y = (n − 1)S² / σ²<sub>X</sub>  ∼  χ²(n − 1) dl</p>Theorem: valid when <b>X ∼ N(μ, σ²)</b>.', "📌 Learn by heart — theorem")}
{trap("The chi-square has <b>n − 1</b> dl, and you multiply by (n − 1), then divide by the <b>population</b> variance σ², not s².")}"""),

 L("2. Variance exercise (slide 29)", "st.var2", f"""
<p>Heights X ∼ N(175, 100), n = 51. P(S² ≤ 112.66)?</p>
{ex(f"Multiply both sides by (n − 1)/σ² = 50/100:<br>P(S² ≤ 112.66) = P((n−1)S²/σ² ≤ 50×112.66/100) = P(Y ≤ {v_y:.2f}), Y ∼ χ²(50)<br>= 1 − P(Y ≥ {v_y:.2f}) → row 50: 56.33 is in column 0.25 → 1 − 0.25 = <b>{v_p:.2f}</b>")}
{heart("Method for S²: <b>(n − 1)/σ²</b> on both sides → Y ∼ χ²(n − 1) → χ² table (remember: only \"1 −\", no symmetry).")}"""),

 L("3. Sampling distribution of a proportion P̂", "st.prop", f"""
{heart('<p style="text-align:center;font-size:19px">E(P̂) = p    Var(P̂) = p(1 − p)/n</p>')}
{heart('If <b>n ≥ 30</b>, <b>np ≥ 5</b> and <b>n(1 − p) ≥ 5</b> (with replacement):<p style="text-align:center;font-size:19px">P̂ ∼ N( p , p(1 − p)/n )  →  Z = (P̂ − p)/√(p(1−p)/n) ∼ N(0,1)</p>', "📌 Learn by heart — normal approximation")}
{trap("Always <b>check the 3 conditions</b> first and write them on your copy (teachers give points for it).<br>Divide by √(p(1−p)/n), not by p(1−p)/n.")}"""),

 L("4. Defective nails (slide 32)", "st.prop", f"""
<p>p = 3 % defective, n = 300, with replacement. P(0.02 ≤ P̂ ≤ 0.035)?</p>
{ex(f"Conditions: n = 300 ≥ 30 ✓ · np = 9 ≥ 5 ✓ · n(1 − p) = 291 ≥ 5 ✓<br>P̂ ∼ N(0.03, 0.03×0.97/300 = 0.000097), σ = √0.000097 ≈ {pr_s:.5f}<br>z₁ = (0.02 − 0.03)/{pr_s:.5f} ≈ {pr_z1:.2f} · z₂ = (0.035 − 0.03)/{pr_s:.5f} ≈ {pr_z2:.2f}<br>P(−1.02 ≤ Z ≤ 0.51) = 1 − P(Z ≥ 1.02) − P(Z ≥ 0.51) = 1 − {zt(1.02):.3f} − {zt(.51):.3f} = <b>{pr_p:.3f}</b>")}"""),
]

c2d = [
 L("TD2 Ex 1 — grades", "st.mean", f"""
<p>Population: μ = 12, σ = 3 (large population). Samples of n = 100, with replacement.</p>
{ex(f"<b>1) Law of X̄:</b> n = 100 ≥ 30, σ known → X̄ ∼ N(12, 3²/100) = <b>N(12, 0.09)</b>, σ<sub>X̄</sub> = 3/√100 = <b>0.3</b>")}
{ex(f"<b>2a) P(X̄ &gt; 12.5)</b> = P(Z &gt; 0.5/0.3) = P(Z &gt; {td1_za:.2f}) = <b>{f5(td1_a)}</b>")}
{ex(f"<b>2b) P(12.5 ≤ X̄ ≤ 12.9)</b> = P({td1_za:.2f} ≤ Z ≤ {td1_zb:.2f}) = P(Z ≥ {td1_za:.2f}) − P(Z ≥ {td1_zb:.2f}) = {f5(zt(td1_za))} − {f5(zt(td1_zb))} = <b>{f5(td1_b)}</b>")}
{trap("Given: standard deviation 3 → σ² = 9. Var(X̄) = 9/100 = 0.09 and σ<sub>X̄</sub> = 0.3. Divide by 0.3, not 0.09.")}"""),

 L("TD2 Ex 2 — boys and girls", "st.prop", f"""
<p>p = 0.52 boys, n = 400, with replacement.</p>
{ex(f"<b>1) Law of P̂:</b> n = 400 ≥ 30 ✓, np = 208 ≥ 5 ✓, n(1 − p) = 192 ≥ 5 ✓<br>P̂ ∼ N(0.52, 0.52×0.48/400 = 0.000624), σ<sub>P̂</sub> = √0.000624 ≈ <b>{td2_s:.4f}</b>")}
{ex(f"<b>2a) boys between 50 % and 54 %:</b> z = ±0.02/{td2_s:.4f} ≈ ±{td2_z:.2f}<br>P(−{td2_z:.2f} ≤ Z ≤ {td2_z:.2f}) = 1 − 2P(Z ≥ {td2_z:.2f}) = 1 − 2×{f5(zt(td2_z))} = <b>{f5(td2_a)}</b>")}
{ex(f"<b>2b) girls below 45 %</b> ⇔ boys <b>above 55 %</b>: P(P̂ &gt; 0.55) = P(Z &gt; 0.03/{td2_s:.4f}) = P(Z &gt; {td2_zb:.2f}) = <b>{f5(td2_b)}</b>")}
{trap("Q 2b is about <b>girls</b> but P̂ counts <b>boys</b>: translate first (girls &lt; 45 % ⇔ boys &gt; 55 %). Or use p<sub>girls</sub> = 0.48, same answer.")}"""),

 L("Chapter 2 — one-page cheat sheet", "st.mean", f"""
{html_table(["", "Mean X̄", "Variance S²", "Proportion P̂"], [
 ["Expectation", "μ", "σ² (unbiased)", "p"],
 ["Variance", "σ²/n", "≃ 2σ⁴/(n−1) if X normal", "p(1−p)/n"],
 ["Law used", "N(0,1) or t(n−1): decision table", "(n−1)S²/σ² ∼ χ²(n−1), X normal", "N(p, p(1−p)/n) if n≥30, np≥5, n(1−p)≥5"],
 ["Table", "Z or t", "χ²", "Z"]])}
{heart("Three laws of Chapter 1, three uses in Chapter 2: <b>Z</b> for means and proportions, <b>t</b> for small samples with unknown σ², <b>χ²</b> for variances.")}"""),
]

chapters[-1:-1] = [
 {"id": "s1", "num": 7, "title": "Ch2 · Sampling basics", "lessons": c2a},
 {"id": "s2", "num": 8, "title": "Ch2 · Distribution of the mean X̄", "lessons": c2b},
 {"id": "s3", "num": 9, "title": "Ch2 · Variance S² & proportion P̂", "lessons": c2c},
 {"id": "s4", "num": 10, "title": "Ch2 · TD2 solved", "lessons": c2d},
]
chapters[-1]["num"] = 11
topics.update({"st.samp": "Sampling methods & vocabulary", "st.mean": "Sampling distribution of X̄",
               "st.var2": "Sampling distribution of S²", "st.prop": "Sampling distribution of P̂"})

for t, ch, ls, q, a, w in [
 ("st.samp", "s1", 0, "4 reasons to sample instead of a census?", "infinite population · cost · destructive test · speed", "I-C-D-F"),
 ("st.samp", "s1", 1, "Simple random sampling?", "every individual has the same probability of being selected", ""),
 ("st.samp", "s1", 2, "Number of samples of size n from N: with / without replacement?", "N<sup>n</sup> / A<sup>n</sup><sub>N</sub> = N!/(N−n)!", ""),
 ("st.samp", "s1", 2, "Exhaustif = with or without replacement?", "without replacement (sans remise)", "you exhaust the population"),
 ("st.samp", "s1", 3, "Formula of s²?", "s² = 1/(n − 1) Σ(x<sub>i</sub> − x̄)²", "n − 1!"),
 ("st.mean", "s2", 0, "E(X̄) and Var(X̄)?", "E = μ, Var = σ²/n", ""),
 ("st.mean", "s2", 1, "4 students (8, 3, 6, 11), n = 2 with replacement: E(X̄), Var(X̄)?", "7 and 4.25 (= 8.5/2)", ""),
 ("st.mean", "s2", 2, "When do we use Student for X̄?", "n &lt; 30, X normal, σ² unknown → (X̄−μ)/(s/√n) ∼ t(n−1)", "Small and unknown → t"),
 ("st.mean", "s2", 2, "n ≥ 30, σ² unknown: law of (X̄ − μ)/(s/√n)?", "N(0, 1)", ""),
 ("st.mean", "s2", 2, "n &lt; 30 and X not normal?", "law of X̄ unknown, no result", ""),
 ("st.var2", "s3", 0, "E(S²)? What does it mean?", "E(S²) = σ² → S² is an unbiased estimator of σ²", ""),
 ("st.var2", "s3", 0, "Theorem for S² (X normal)?", "(n − 1)S²/σ² ∼ χ²(n − 1)", ""),
 ("st.var2", "s3", 0, "Var(S²) if X normal?", "≃ 2σ⁴/(n − 1)", ""),
 ("st.prop", "s3", 2, "E(P̂), Var(P̂)?", "p and p(1 − p)/n", ""),
 ("st.prop", "s3", 2, "Conditions for P̂ normal?", "n ≥ 30, np ≥ 5, n(1 − p) ≥ 5", ""),
 ("st.mean", "s4", 0, "TD2 Ex1: law of X̄ (μ = 12, σ = 3, n = 100)?", "N(12, 0.09), σ<sub>X̄</sub> = 0.3", ""),
]:
    cards.append({"id": f"sc{len(cards)}", "t": t, "src": ch, "ls": ls, "lab": 0, "ans": a, "q": q, "code": None, "out": None, "why": w})

add("st.samp", "Avec remise is also called…", "non exhaustif", ["exhaustif", "stratifié", "systématique"], "Avec remise = non exhaustif; sans remise = exhaustif.")
add("st.samp", "Population N = 5, samples of size 3 with replacement. How many samples?", "125", ["60", "10", "15"], "N<sup>n</sup> = 5³ = 125. (60 = A³₅ without replacement.)")
add("st.samp", "Population N = 5, samples of size 3 without replacement (ordered). How many?", "60", ["125", "10", "15"], "A³₅ = 5!/2! = 60.")
add("st.samp", "Which is NOT a reason to sample?", "the population is very small", ["the test is destructive", "the population is infinite", "to save cost"], "Reasons: infinite, cost, destructive, speed.")
add("st.samp", "In simple random sampling…", "every individual has the same probability of selection", ["the analyst picks representative people", "only the first n individuals are taken", "individuals are chosen by age"], "")
add("st.samp", "A parameter is computed on…", "the population", ["one sample", "all samples", "the table"], "μ, σ², p are parameters.")
add("st.samp", "The sample variance s² divides the sum of squares by…", "n − 1", ["n", "n + 1", "√n"], "That makes S² unbiased.")
add("st.mean", "E(X̄) = ?", "μ<sub>X</sub>", ["μ<sub>X</sub>/n", "σ²<sub>X</sub>/n", "0"], "")
add("st.mean", "Var(X̄) = ?", "σ²<sub>X</sub>/n", ["σ²<sub>X</sub>/√n", "σ²<sub>X</sub>", "σ<sub>X</sub>/n"], "")
add("st.mean", "σ = 3, n = 100. Standard deviation of X̄?", "0.3", ["0.09", "0.03", "3"], "3/√100.")
add("st.mean", "4 students (8, 3, 6, 11), n = 2 with replacement: Var(X̄)?", f"{VXb:g}", [f"{var4:g}", "2.125", "7"], "σ²/n = 8.5/2.")
add("st.mean", "n = 50, X any law, σ² unknown. Law of (X̄ − μ)/(s/√n)?", "N(0, 1)", ["t(49)", "χ²(49)", "unknown"], "n ≥ 30: s replaces σ and stays normal.")
add("st.mean", "n = 15, X normal, σ² = 9 known. Law of (X̄ − μ)/(σ/√n)?", "N(0, 1)", ["t(14)", "t(15)", "χ²(14)"], "σ² known → N(0,1) even for small n.")
add("st.mean", "n = 12, X normal, σ² unknown. Law of (X̄ − μ)/(s/√n)?", "t(11)", ["t(12)", "N(0, 1)", "χ²(11)"], "Small and unknown → t, dl = n − 1.")
add("st.mean", "n = 10, X not normal, σ² known. Law of X̄?", "unknown (no result)", ["N(μ, σ²/10)", "t(9)", "χ²(9)"], "n &lt; 30 requires X normal.")
add("st.mean", "X ∼ N(170, 25), n = 25. P(X̄ ≥ 172)?", f"{e1_p:.3f}", ["0.345", "0.977", "0.655"], "Var(X̄) = 1 → z = 2. (0.345 = forgot to divide by √n: z = 0.4.)")
add("st.mean", "μ = 185, n = 36, s² = 40. P(X̄ ≥ 187)?", f"{e2_p:.3f}", ["0.035", "0.971", "0.376"], f"z = 2/√(40/36) = {e2_z:.2f}.")
add("st.mean", "X normal, μ = 185, n = 20, s² = 60. P(X̄ ≥ 188)?", "0.05", ["0.025", "0.10", "0.95"], "t(19), t = 3/√3 ≈ 1.73 → column 0.05.")
add("st.mean", "TD2 Ex1 (μ = 12, σ = 3, n = 100): P(X̄ &gt; 12.5)?", f5(td1_a), [f5(1 - td1_a), f5(zt(.17)), f5(zt(.56))], "z = 0.5/0.3 = 1.67.")
add("st.mean", "TD2 Ex1: P(12.5 ≤ X̄ ≤ 12.9)?", f5(td1_b), [f5(zt(td1_za)), f5(1 - td1_b), f5(zt(td1_zb))], "P(Z ≥ 1.67) − P(Z ≥ 3).")
add("st.var2", "E(S²) = ?", "σ²<sub>X</sub>", ["σ²<sub>X</sub>/n", "(n − 1)σ²", "s²"], "S² is unbiased.")
add("st.var2", "If X ∼ N(μ, σ²), (n − 1)S²/σ² follows…", "χ²(n − 1)", ["χ²(n)", "t(n − 1)", "N(0, 1)"], "")
add("st.var2", "X ∼ N(175, 100), n = 51. P(S² ≤ 112.66)?", f"{v_p:.2f}", ["0.25", "0.50", "0.90"], "Y = 50×112.66/100 = 56.33 ∼ χ²(50); P(Y ≥ 56.33) = 0.25.")
add("st.var2", "X normal, σ² = 20, n = 11. Var(S²) ≃ ?", "80", ["40", "800", "4"], "2σ⁴/(n − 1) = 2×400/10.")
add("st.prop", "Var(P̂) = ?", "p(1 − p)/n", ["p(1 − p)", "np(1 − p)", "p/n"], "")
add("st.prop", "Which is NOT a condition for P̂ ≈ normal?", "p ≥ 0.5", ["n ≥ 30", "np ≥ 5", "n(1 − p) ≥ 5"], "")
add("st.prop", "p = 0.03, n = 100. Can we use the normal approximation?", "No, np = 3 &lt; 5", ["Yes, n ≥ 30", "Yes, always", "No, n &lt; 30"], "All three conditions must hold.")
add("st.prop", "Nails (p = 0.03, n = 300): P(0.02 ≤ P̂ ≤ 0.035)?", f"{pr_p:.3f}", ["0.459", "0.151", "0.305"], "1 − P(Z ≥ 1.02) − P(Z ≥ 0.51).")
add("st.prop", "TD2 Ex2 (p = 0.52, n = 400): σ of P̂?", f"{td2_s:.4f}", ["0.000624", "0.0012", "0.2496"], "√(0.52×0.48/400).")
add("st.prop", "TD2 Ex2: P(0.50 ≤ P̂ ≤ 0.54)?", f5(td2_a), [f5(zt(td2_z)), f5(1 - zt(td2_z)), f5(2 * zt(td2_z))], "1 − 2P(Z ≥ 0.80).")
add("st.prop", "TD2 Ex2: P(girls &lt; 45 %)?", f5(td2_b), [f5(1 - td2_b), f5(zt(2.8)), f5(zt(1.0))], "Girls &lt; 45 % ⇔ boys &gt; 55 % → z = 0.03/0.025 = 1.2.")
for stmt, ans, why in [
 ("Le tirage avec remise est appelé tirage exhaustif.", False, "Avec remise = <b>non</b> exhaustif."),
 ("Avec remise, le nombre d'échantillons de taille n est Nⁿ.", True, ""),
 ("E(X̄) = μ<sub>X</sub>.", True, ""),
 ("Var(X̄) = σ²<sub>X</sub>/√n.", False, "Var(X̄) = σ²/<b>n</b>; it's the standard deviation that is σ/√n."),
 ("Si n ≥ 30, la loi de X̄ est approximativement normale quelle que soit la loi de X.", True, "Central Limit Theorem."),
 ("Si n &lt; 30, X normale et σ² inconnue, (X̄ − μ)/(s/√n) suit une loi de Student à n dl.", False, "n − 1 dl."),
 ("Si n &lt; 30, X normale et σ² connue, (X̄ − μ)/(σ/√n) ∼ N(0, 1).", True, ""),
 ("S² est un estimateur sans biais de σ².", True, "E(S²) = σ²."),
 ("Si X est normale, (n − 1)S²/σ² suit une loi du Khi-deux à n dl.", False, "n − 1 dl."),
 ("Var(P̂) = p(1 − p)/n.", True, ""),
 ("P̂ suit approximativement une loi normale dès que n ≥ 30.", False, "Also need np ≥ 5 and n(1 − p) ≥ 5."),
 ("s² = (1/n) Σ (x<sub>i</sub> − x̄)².", False, "Divide by n − 1."),
]:
    add("st.vf", f"<b>Vrai ou Faux ?</b><br>{stmt}", "Vrai" if ans else "Faux", ["Faux" if ans else "Vrai"], why or "Course formula.")

tree = {"w": 500, "h": 230, "items": [
 ["box", 180, 5, 140, 40, "n ≥ 30 ?", "blue"],
 ["arrow", 220, 45, 110, 80, "green", "yes"], ["arrow", 290, 45, 380, 80, "red", "no"],
 ["box", 20, 82, 190, 50, "N(0,1)", "green", "σ or s, X any law"],
 ["box", 300, 82, 170, 40, "X normal ?", "blue"],
 ["arrow", 340, 122, 300, 160, "red", "no"], ["arrow", 430, 122, 450, 160, "green", "yes"],
 ["box", 220, 162, 120, 50, "unknown", "red", "no result"],
 ["box", 370, 162, 125, 60, "σ² known ?", "orange", "yes → N(0,1) · no → t(n−1)"]]}
boards += [
 B("st8", "s2", "st.mean", "Which law for X̄? The decision tree", [
   S("Two formulas first: the mean of X bar is mu, and its variance is sigma squared over n.",
     ["h", "E(X̄) = μ   Var(X̄) = σ²/n"],
     ["w", "standard error σ(X̄) = σ / {r:√n}"],
     ["sticky", "averages are n times\nless spread", "y"],
     TRY("σ² = 16, n = 64. Standard deviation of X̄?", "0.5", ["0.25", "2", "4"], "σ/√n = 4/8.")),
   S("Now the decision tree. Two questions: is n at least thirty, and is sigma squared known.",
     ["h", "Decision tree"],
     ["dia", tree],
     ["w", "dl of Student = {r:n − 1}"],
     ["sticky", "Small and unknown → t", "p"],
     TRY("n = 12, X normal, σ² unknown?", "t(11)", ["t(12)", "N(0,1)", "unknown"], "Small and unknown → t with n − 1 dl.")),
 ]),
 B("st9", "s3", "st.var2", "S² and P̂ in 2 formulas", [
   S("For the variance, the trick is to multiply by n minus one and divide by sigma squared: you get a chi-square.",
     ["h", "S² → χ²"],
     ["w", "E(S²) = σ²  (unbiased)"],
     ["w", "{r:(n − 1)S² / σ² ∼ χ²(n − 1)}   if X normal"],
     ["w", "n = 51, σ² = 100: P(S² ≤ 112.66) = P(Y ≤ 56.33) = 1 − 0.25 = {g:0.75}"]),
   S("For a proportion: mean p, variance p times one minus p over n, normal if three conditions hold.",
     ["h", "P̂ → normal"],
     ["w", "P̂ ∼ N( p , {r:p(1 − p)/n} )"],
     ["w", "if {b:n ≥ 30}, {b:np ≥ 5}, {b:n(1 − p) ≥ 5}"],
     ["sticky", "check the 3 conditions\non your copy!", "y"],
     TRY("p = 0.52, n = 400. Var(P̂)?", "0.000624", ["0.2496", "0.0013", "0.025"], "0.52×0.48/400.")),
 ]),
]

missions[-2:-2] = [
 {"title": "Ch2 · Sampling & the mean X̄", "sub": "vocabulary, E/Var of X̄, decision table, examples", "tasks": [
   {"k": "read", "label": "Read sampling basics", "ch": "s1", "from": 0, "to": 3},
   {"k": "read", "label": "Read distribution of X̄", "ch": "s2", "from": 0, "to": 3},
   {"k": "boards", "label": "Teacher mode: decision tree", "ids": ["st8"]},
   {"k": "quiz", "label": "Quiz: 12 questions", "pick": {"ts": ["st.samp", "st.mean"]}, "n": 12, "pass": .7},
   {"k": "cards", "label": "Flashcards: 8 cards", "chs": ["s1", "s2"], "n": 8}]},
 {"title": "Ch2 · S², P̂ and TD2", "sub": "χ² for variances, normal for proportions", "tasks": [
   {"k": "read", "label": "Read S² and P̂", "ch": "s3", "from": 0, "to": 3},
   {"k": "boards", "label": "Teacher mode: S² and P̂", "ids": ["st9"]},
   {"k": "read", "label": "Read TD2 solved", "ch": "s4", "from": 0, "to": 2},
   {"k": "quiz", "label": "Quiz: 12 questions", "pick": {"ts": ["st.var2", "st.prop", "st.mean"]}, "n": 12, "pass": .7}]},
]

content = {
 "meta": {"id": "stats", "name": "Statistical Inference", "icon": "🔔", "type": "theory",
          "examFormat": "Written test · Normal, χ², Student · tables provided",
          "color": "purple", "description": "Ch.1 Normal, χ², Student · Ch.2 Sampling distributions (TEK-UP)"},
 "examWeights": {"ch1": .1, "ch2": .15, "ch3": .1, "ch4": .1, "ch5": .05, "s1": .1, "s2": .2, "s3": .15, "s4": .05, "tables": .001},
 "mockCount": 30,
 "topics": topics, "chapters": chapters, "cards": cards, "mcq": mcq, "boards": boards, "missions": missions,
}

if __name__ == "__main__":
    out = ROOT / "app" / "content" / "stats.json"
    out.write_text(json.dumps(content, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {out}: {sum(len(c['lessons']) for c in chapters)} lessons, {len(cards)} cards, {len(mcq)} mcq, {len(boards)} boards")
    for name, v in [("P(Z<=0.4)", c_z04), ("P(1.11..1.48)", c_int), ("washers c", w_c), ("washer x", w_x), ("chi ex1", chi_ex1), ("chi ex2", chi_ex2), ("chi ex3", chi_ex3), ("t ex1", t_ex1), ("t ex2", t_ex2),
                    ("ex2 p", ex2_p1), ("ex2 a", ex2_a), ("ex2 mu", ex2_mu), ("ex3 a", ex3_a), ("ex3 s", ex3_s), ("p85", ex3_p85), ("p6070", ex3_p6070), ("p50", ex3_p50), ("ex4", (ex4_1, ex4_2, ex4_3, ex4_4))]:
        print(name, v)
