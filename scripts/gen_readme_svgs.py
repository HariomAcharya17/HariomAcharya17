"""Generates the seasonal, animated SVGs for the GitHub profile README.

Usage: python3 scripts/gen_readme_svgs.py          (run from the repo root)
Writes into assets/: hero, seasons, glance, principles, journey, certs, stack,
quote, divider, and projects/<slug>.svg.

Theme: warm paper backgrounds, serif type and the four seasons. The hero's tree
cycles spring blossom, summer green, autumn orange and winter frost while petals
drift, clouds pass, birds cross and butterflies flutter. Each project card has
its own season and shows its pipeline. The journey is a vine that grows across
the page and blooms at each milestone.
SVGs use SMIL animation only: GitHub renders it inside <img>; no JS, no web fonts.
One-shot animations end in their resting state, so a renderer without SMIL
still shows the finished picture.
"""
import math
import os
import random
from xml.sax.saxutils import escape

OUT = "."
SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
INK = "#3B2A20"
SOFT_INK = "#6B5646"
PAPER_EDGE = "#E9DCCB"
random.seed(7)
os.makedirs(f"{OUT}/assets/projects", exist_ok=True)

PETAL = "M0 -7 C 5 -4, 5 3, 0 7 C -5 3, -5 -4, 0 -7 Z"
LEAF = "M0 -9 C 7 -5, 7 5, 0 9 C -7 5, -7 -5, 0 -9 Z"
FLAKE = "M0 -6 L0 6 M-5.2 -3 L5.2 3 M-5.2 3 L5.2 -3"
MAPLE = ("M0 -22 L5 -10 L14 -14 L11 -3 L22 -2 L12 6 L15 14 L4 10 L2 22 L-2 22 L-4 10 "
         "L-15 14 L-12 6 L-22 -2 L-11 -3 L-14 -14 L-5 -10 Z")

# One colour per season, used across every panel.
S_SPRING, S_SUMMER, S_AUTUMN, S_WINTER = "#1F6FB2", "#C98A06", "#D9531E", "#B42318"


def write(path, svg):
    with open(f"{OUT}/assets/{path}", "w") as f:
        f.write(svg.strip() + "\n")


def wrap(text, width):
    lines, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    return lines


def paper(rid="paper", c1="#FFFBF5", c2="#FBF0E2"):
    return (f'<linearGradient id="{rid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient>')


def blossom(color, r=1.0, center=None):
    """A maple leaf with its stem (the name is kept from the earlier blossom version)."""
    k = 0.4 * r
    return (f'<path d="{MAPLE}" fill="{color}" transform="scale({k:.2f})"/>'
            f'<path d="M0 {-12 * k:.1f} V{26 * k:.1f}" stroke="#00000033" stroke-width="{1.2 * r:.1f}"/>')


def sprout(color="#5E9E3A", s=1.0):
    """A seedling: a stem and two leaves."""
    return (f'<g transform="scale({s})"><path d="M0 16 V-6" stroke="#3F6B22" stroke-width="2.6" stroke-linecap="round"/>'
            f'<g transform="translate(-8 -6) rotate(-60)"><path d="{LEAF}" fill="{color}"/></g>'
            f'<g transform="translate(8 -10) rotate(60)"><path d="{LEAF}" fill="{color}"/></g></g>')


def rise(begin, dist=14, dur=0.9):
    """Fade and lift into place once, ending at rest (visible without SMIL)."""
    return (f'<animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur="{dur}s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 {dist}" to="0 0" begin="{begin:.2f}s" dur="{dur}s" fill="freeze" additive="sum"/>')


def falling(n, x0, x1, top, bottom, colors, shapes=("petal", "leaf"), scale=(0.7, 1.3), dur=(9, 16), opacity=0.9):
    """Petals or leaves drifting down with a gentle sway and spin. `colors` may be a list of
    `values` strings (for season-cycling colour) or plain colours."""
    out = []
    for _ in range(n):
        x = random.uniform(x0, x1)
        d = random.uniform(*dur)
        begin = -random.uniform(0, d)
        s = random.uniform(*scale)
        sway = random.uniform(25, 70) * random.choice([-1, 1])
        spin = random.choice([-1, 1]) * random.uniform(180, 540)
        shape = random.choice(shapes)
        col = random.choice(colors)
        if ";" in col:
            fill = f'fill="{col.split(";")[0]}"'
            anim = f'<animate attributeName="fill" values="{col}" dur="24s" begin="0s" repeatCount="indefinite"/>'
        else:
            fill, anim = f'fill="{col}"', ""
        if shape == "flake":
            body = f'<path d="{FLAKE}" stroke="#94A3B8" stroke-width="1.6" stroke-linecap="round" fill="none"/>'
        else:
            path = PETAL if shape == "petal" else LEAF
            vein = '<path d="M0 -8 L0 8" stroke="#00000022" stroke-width="0.8"/>' if shape == "leaf" else ""
            body = f'<path d="{path}" {fill}>{anim}</path>{vein}'
        out.append(f"""
    <g opacity="0">
      <animate attributeName="opacity" values="0;{opacity};{opacity};0" keyTimes="0;0.1;0.85;1" dur="{d:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="translate" values="{x:.0f} {top};{x + sway:.0f} {(top + bottom) / 2:.0f};{x - sway * 0.4:.0f} {bottom}" dur="{d:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>
      <g transform="scale({s:.2f})">
        <g><animateTransform attributeName="transform" type="rotate" values="0;{spin:.0f}" dur="{d:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite"/>{body}</g>
      </g>
    </g>""")
    return "".join(out)


# Season cycle: spring, summer, autumn, winter (24 s loop, back to spring).
SEASON = dict(
    sky_top="#D6E9F5;#CFE6FA;#F9D9B0;#DDE5EF;#D6E9F5",
    sky_mid="#EEF6FB;#EAF6FF;#FFEBD2;#F2F5F9;#EEF6FB",
    sky_bot="#FFF8F0;#F3FBF1;#FFF5E8;#FAFBFD;#FFF8F0",
    canopy_a="#A3CF62;#4E9A45;#E8772E;#E3E9F1;#A3CF62",
    canopy_b="#C2DE7E;#6DB25C;#F2B33A;#F1F4F8;#C2DE7E",
    canopy_c="#86BC4A;#3D8A3A;#C8341E;#CFD8E3;#86BC4A",
    hill="#BFE3A5;#9ED48A;#E7C590;#EEF2F6;#BFE3A5",
    hill2="#A9D88F;#86C474;#D9AE72;#E2E8EF;#A9D88F",
    grass="#7FBF6A;#5FA34E;#B8935A;#C9D3DE;#7FBF6A",
    accent=f"{S_SPRING};{S_SUMMER};{S_AUTUMN};{S_WINTER};{S_SPRING}",
)


def anim_fill(values, dur=24):
    return f'<animate attributeName="fill" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


def anim_stroke(values, dur=24):
    return f'<animate attributeName="stroke" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


def anim_stop(values, dur=24):
    return f'<animate attributeName="stop-color" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


# ── Hero ─────────────────────────────────────────────────────────────
W, H = 1200, 500
tx, ty = 1030, 400  # tree base
cy0 = 215  # canopy centre
canopy = []
for _ in range(52):
    a = random.uniform(0, 6.283)
    r = random.uniform(0, 1) ** 0.6
    cx = tx + r * 122 * math.cos(a)
    cy = cy0 + r * 92 * math.sin(a)
    rad = random.uniform(16, 30)
    key = random.choice(["canopy_a", "canopy_b", "canopy_c"])
    canopy.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rad:.0f}" fill="{SEASON[key].split(";")[0]}" opacity="0.92">{anim_fill(SEASON[key])}</circle>')

season_words = ["spring", "summer", "autumn", "winter"]
season_cols = [S_SPRING, S_SUMMER, S_AUTUMN, S_WINTER]
words = []
for i, (wd, col) in enumerate(zip(season_words, season_cols)):
    vals = ["0.28"] * 5
    vals[i] = "1"
    if i == 0:
        vals[4] = "1"
    words.append(
        f'<tspan fill="{col}">{wd}<animate attributeName="opacity" values="{";".join(vals)}" dur="24s" calcMode="discrete" repeatCount="indefinite"/></tspan>'
        + ('<tspan fill="#B9A89A">  ·  </tspan>' if i < 3 else "")
    )


def cloud(y, s, dur, begin):
    puffs = "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{ry}" fill="#FFFFFF"/>'
                    for dx, dy, rx, ry in [(0, 0, 46, 18), (-30, 6, 30, 14), (32, 5, 34, 15), (6, -12, 28, 16)])
    return (f'<g opacity="0.7"><g transform="translate(0 {y}) scale({s})">{puffs}</g>'
            f'<animateTransform attributeName="transform" type="translate" values="-260 0;1460 0" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>')


def bird(y, dur, begin, s=1.0):
    wing = ('<path d="M-9 0 Q-4 -6 0 0 Q4 -6 9 0" stroke="#6B5646" stroke-width="1.8" fill="none" stroke-linecap="round">'
            '<animate attributeName="d" values="M-9 0 Q-4 -6 0 0 Q4 -6 9 0;M-9 -2 Q-4 3 0 0 Q4 3 9 -2;M-9 0 Q-4 -6 0 0 Q4 -6 9 0" dur="0.7s" repeatCount="indefinite"/></path>')
    return (f'<g><g transform="scale({s})">{wing}</g>'
            f'<animateMotion path="M-40 {y} C 300 {y - 30}, 700 {y + 20}, 1240 {y - 10}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>')


def butterfly(path, dur, color, begin=0):
    wings = (f'<g><path d="M0 0 C -10 -14, -20 -6, -14 2 C -10 8, -3 5, 0 0 Z" fill="{color}"/>'
             f'<path d="M0 0 C 10 -14, 20 -6, 14 2 C 10 8, 3 5, 0 0 Z" fill="{color}"/>'
             '<animateTransform attributeName="transform" type="scale" values="1 1;0.25 1;1 1" dur="0.35s" repeatCount="indefinite"/></g>'
             '<path d="M0 -6 L0 6" stroke="#4A3426" stroke-width="2" stroke-linecap="round"/>')
    return f'<g>{wings}<animateMotion path="{path}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></g>'


grass = "".join(
    f'<path d="M{x} 500 Q{x + 3} {488 - (x * 7) % 10} {x + (2 if x % 2 else -2)} {478 - (x * 13) % 14}" stroke="#7FBF6A" stroke-width="2" fill="none" stroke-linecap="round">'
    f'{anim_stroke(SEASON["grass"])}<animateTransform attributeName="transform" type="rotate" values="-4 {x} 500;4 {x} 500;-4 {x} 500" dur="{2.5 + (x % 7) * 0.3:.1f}s" repeatCount="indefinite"/></path>'
    for x in range(6, 1200, 14))

facts = [("8.64", "CPI at LDRP-ITR"), ("7", "live projects"), ("2027", "graduating")]
fact_svg = "".join(
    f'<g>{rise(0.3 + k * 0.25)}'
    f'<text x="{72 + k * 168}" y="392" font-family="{SERIF}" font-size="30" font-weight="700" fill="{INK}">{v}</text>'
    f'<text x="{72 + k * 168}" y="414" font-family="{SANS}" font-size="13" fill="{SOFT_INK}">{escape(lbl)}</text></g>'
    for k, (v, lbl) in enumerate(facts))

hero = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer. I build LLM pipelines that grow, carefully, into products people can trust: RAG, guardrails, evaluations, voice agents and full-stack apps. 8.64 CPI at LDRP-ITR, 7 live projects, graduating 2027. A tree cycles through the four seasons as petals drift, clouds pass, birds cross and butterflies flutter.">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#D6E9F5">{anim_stop(SEASON['sky_top'])}</stop>
      <stop offset="0.55" stop-color="#EEF6FB">{anim_stop(SEASON['sky_mid'])}</stop>
      <stop offset="1" stop-color="#FFF8F0">{anim_stop(SEASON['sky_bot'])}</stop>
    </linearGradient>
    <radialGradient id="sun" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#FFF7D6" stop-opacity="0.95"/>
      <stop offset="1" stop-color="#FFE7A8" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#sky)"/>
    <circle cx="860" cy="90" r="120" fill="url(#sun)"><animate attributeName="r" values="110;128;110" dur="8s" repeatCount="indefinite"/></circle>
    {cloud(70, 1.0, 90, -20)}{cloud(130, 0.7, 120, -75)}{cloud(46, 0.55, 140, -110)}
    {bird(120, 26, -4)}{bird(140, 26, -5.2, 0.8)}{bird(104, 31, -18, 0.9)}

    <!-- distant hills -->
    <path d="M0 420 C 180 360, 340 390, 520 372 C 700 354, 860 400, 1200 360 L1200 500 L0 500 Z" fill="#A9D88F" opacity="0.55">{anim_fill(SEASON['hill2'])}</path>
    <path d="M0 452 C 220 410, 420 440, 640 426 C 860 412, 1010 450, 1200 430 L1200 500 L0 500 Z" fill="#BFE3A5">{anim_fill(SEASON['hill'])}</path>

    <!-- the tree -->
    <g>
      <animateTransform attributeName="transform" type="rotate" values="-0.6 {tx} {ty};0.6 {tx} {ty};-0.6 {tx} {ty}" dur="7s" repeatCount="indefinite"/>
      <path d="M{tx - 14} {ty + 40} C {tx - 10} {ty - 40}, {tx - 6} {ty - 90}, {tx - 2} {cy0 + 25} L{tx + 10} {cy0 + 25} C {tx + 10} {ty - 90}, {tx + 14} {ty - 40}, {tx + 20} {ty + 40} Z" fill="#7A5235"/>
      <path d="M{tx} {cy0 + 75} C {tx - 30} {cy0 + 50}, {tx - 70} {cy0 + 40}, {tx - 95} {cy0 + 25}" stroke="#7A5235" stroke-width="9" fill="none" stroke-linecap="round"/>
      <path d="M{tx + 4} {cy0 + 60} C {tx + 40} {cy0 + 35}, {tx + 80} {cy0 + 30}, {tx + 105} {cy0 + 13}" stroke="#7A5235" stroke-width="8" fill="none" stroke-linecap="round"/>
      <path d="M{tx + 2} {cy0 + 40} C {tx + 6} {cy0 + 10}, {tx - 10} {cy0 - 15}, {tx - 20} {cy0 - 35}" stroke="#7A5235" stroke-width="7" fill="none" stroke-linecap="round"/>
      {''.join(canopy)}
    </g>
    {butterfly("M780 330 C 830 280, 880 360, 840 300 S 760 260, 800 320 S 860 380, 780 330", 9, "#3B82C4")}
    {butterfly("M700 380 C 740 340, 640 320, 690 360 S 760 400, 720 350 S 660 330, 700 380", 11, "#FDBA74", -3)}
    {grass}

    <!-- text -->
    <text x="72" y="96" font-family="{SANS}" font-size="15" letter-spacing="5" fill="{SOFT_INK}">APPLIED AI ENGINEER</text>
    <text x="66" y="178" font-family="{SERIF}" font-size="78" font-style="italic" font-weight="700" fill="{INK}">Hariom Acharya</text>
    <rect x="72" y="200" width="300" height="5" rx="2.5" fill="{S_SPRING}">{anim_fill(SEASON['accent'])}
      <animate attributeName="width" from="0" to="300" dur="1.4s" fill="freeze"/></rect>
    <text x="72" y="248" font-family="{SERIF}" font-size="26" fill="{INK}">I build LLM pipelines that grow, carefully, into</text>
    <text x="72" y="282" font-family="{SERIF}" font-size="26" fill="{INK}">products people can trust.</text>
    <text x="72" y="324" font-family="{SANS}" font-size="16" fill="{SOFT_INK}">RAG  ·  guardrails  ·  evaluations  ·  voice agents  ·  full-stack apps</text>
    <path d="M72 352 H560" stroke="{PAPER_EDGE}" stroke-width="1.5"/>
    {fact_svg}
    <text x="72" y="462" font-family="{SERIF}" font-size="17" font-style="italic">{''.join(words)}</text>

    {falling(30, 20, 1180, -30, 530, [SEASON['canopy_a'], SEASON['canopy_b'], SEASON['canopy_c']], shapes=("petal", "leaf"), dur=(10, 18))}
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="{PAPER_EDGE}" stroke-width="2"/>
</svg>
"""
write("hero.svg", hero)


# ── Divider: a leafy vine ────────────────────────────────────────────
vine_leaves = []
for i in range(22):
    x = 30 + i * 52
    y = 20 + (8 if i % 2 else -8)
    col = ["#5B9BD5", "#86BC4A", "#E8B023", "#E8772E", "#C8341E"][i % 5]
    ang = -35 if i % 2 else 35
    vine_leaves.append(
        f'<g transform="translate({x} {y}) rotate({ang})"><path d="{LEAF}" fill="{col}">'
        f'<animateTransform attributeName="transform" type="rotate" values="-8;8;-8" dur="{3 + (i % 4) * 0.5}s" repeatCount="indefinite"/></path></g>'
    )
write("divider.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="40" viewBox="0 0 1200 40" role="img" aria-label="">
  <path d="M0 20 C 50 4, 100 36, 150 20 S 250 4, 300 20 S 400 36, 450 20 S 550 4, 600 20 S 700 36, 750 20 S 850 4, 900 20 S 1000 36, 1050 20 S 1150 4, 1200 20" stroke="#8A6A4F" stroke-width="2" fill="none" opacity="0.7"/>
  {''.join(vine_leaves)}
</svg>
""")


# ── Seasons strip: what I focus on ───────────────────────────────────
def icon_spring():
    return f'<g transform="translate(0 4)"><g>{sprout("#5E9E3A", 1.9)}<animateTransform attributeName="transform" type="rotate" values="-5;5;-5" dur="4s" repeatCount="indefinite"/></g></g>'


def icon_summer():
    rays = "".join(f'<path d="M0 -22 V-30" stroke="#E0A100" stroke-width="3" stroke-linecap="round" transform="rotate({k * 30})"/>' for k in range(12))
    return (f'<g>{rays}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="40s" repeatCount="indefinite"/></g>'
            f'<circle r="16" fill="#FBBF24"><animate attributeName="r" values="15;17;15" dur="3s" repeatCount="indefinite"/></circle>')


def icon_autumn():
    return (f'<g><path d="{MAPLE}" fill="#E8772E"/><path d="M0 -14 V22" stroke="#9A3412" stroke-width="1.6"/>'
            '<animateTransform attributeName="transform" type="rotate" values="-12;12;-12" dur="4s" repeatCount="indefinite"/></g>')


def icon_winter():
    arms = "".join(f'<g transform="rotate({k * 60})"><path d="M0 0 V-24 M0 -14 L-6 -20 M0 -14 L6 -20" stroke="#7C93B0" stroke-width="2.6" stroke-linecap="round" fill="none"/></g>' for k in range(6))
    return f'<g>{arms}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="24s" repeatCount="indefinite"/></g>'


focus = [
    ("SPRING", "Retrieval", "Answers that respect who is asking, from the documents a person may see.", S_SPRING, "#EFF6FD", "#DCEAF8", "#B5D0EC", icon_spring),
    ("SUMMER", "Guardrails", "Checks before and after the model: injection guards, canaries, PII masking.", S_SUMMER, "#FFFBEB", "#FDF0C2", "#F2D885", icon_summer),
    ("AUTUMN", "Evaluations", "Eval suites and red-team cases that run on every release.", S_AUTUMN, "#FFF6EA", "#FDE3C3", "#F9C98E", icon_autumn),
    ("WINTER", "Products", "Quiet, reliable full-stack apps around the model, with fallbacks.", S_WINTER, "#FEF4F2", "#F9DCD6", "#EDB8AE", icon_winter),
]
PW_, GAP, FH = 285, 20, 236
panels = []
for k, (season, title, sub, ink, b1, b2, edge, icon) in enumerate(focus):
    x = k * (PW_ + GAP)
    lines = "".join(f'<text x="24" y="{170 + j * 21}" font-family="{SANS}" font-size="14" fill="{SOFT_INK}">{escape(l)}</text>' for j, l in enumerate(wrap(sub, 32)[:3]))
    panels.append(
        f'<g transform="translate({x} 0)"><defs><linearGradient id="sg{k}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{b1}"/><stop offset="1" stop-color="{b2}"/></linearGradient></defs>'
        f'<rect x="1" y="1" width="{PW_ - 2}" height="{FH - 2}" rx="20" fill="url(#sg{k})" stroke="{edge}" stroke-width="2"/>'
        f'<g transform="translate(56 60)">{icon()}</g>'
        f'<text x="{PW_ - 24}" y="40" text-anchor="end" font-family="{SANS}" font-size="11.5" font-weight="700" letter-spacing="3" fill="{ink}" opacity="0.8">{season}</text>'
        f'<text x="24" y="132" font-family="{SERIF}" font-size="27" font-style="italic" font-weight="700" fill="{INK}">{title}</text>'
        f'<rect x="24" y="144" width="44" height="3.5" rx="1.75" fill="{ink}" opacity="0.6"/>{lines}</g>')
write("seasons.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{FH}" viewBox="0 0 1200 {FH}" role="img" aria-label="What I focus on. Spring, retrieval: answers that respect who is asking. Summer, guardrails before and after the model. Autumn, evaluations on every release. Winter, quiet and reliable products around the model.">
  {''.join(panels)}
</svg>
""")


# ── At a glance: numbers ─────────────────────────────────────────────
glance = [("8.64", "CPI", "B.Tech Computer Engineering", S_SPRING),
          ("9.29", "latest SPI", "Grades trending upward", S_SUMMER),
          ("7", "live projects", "All deployed, code on GitHub", S_AUTUMN),
          ("2027", "graduating", "LDRP-ITR, Gandhinagar", S_WINTER)]
GH = 150
tiles = []
for k, (num, lbl, sub, ink) in enumerate(glance):
    x = k * 305
    tiles.append(
        f'<g transform="translate({x} 0)"><rect x="1" y="1" width="283" height="{GH - 2}" rx="20" fill="url(#paper)" stroke="{PAPER_EDGE}" stroke-width="2"/>'
        f'<g transform="translate(250 34) rotate(30)"><path d="{LEAF}" fill="{ink}" opacity="0.35"/></g>'
        f'<g>{rise(0.2 + k * 0.2)}<text x="26" y="80" font-family="{SERIF}" font-size="46" font-weight="700" fill="{ink}">{num}</text>'
        f'<text x="{38 + sum(13 if c == "." else 28.5 for c in num):.0f}" y="80" font-family="{SERIF}" font-size="17" font-style="italic" fill="{INK}">{escape(lbl)}</text>'
        f'<text x="28" y="114" font-family="{SANS}" font-size="14" fill="{SOFT_INK}">{escape(sub)}</text></g></g>')
write("glance.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{GH}" viewBox="0 0 1200 {GH}" role="img" aria-label="At a glance: 8.64 CPI in B.Tech Computer Engineering, 9.29 latest SPI, 7 live projects, graduating in 2027 from LDRP-ITR, Gandhinagar.">
  <defs>{paper()}</defs>
  {''.join(tiles)}
</svg>
""")


# ── Project cards ────────────────────────────────────────────────────
def chips(items, x, y, fill, stroke, ink, maxw):
    out, cx = [], x
    for it in items:
        w = len(it) * 7.4 + 24
        if cx + w > x + maxw:
            break
        out.append(f'<rect x="{cx:.0f}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{fill}" stroke="{stroke}"/>'
                   f'<text x="{cx + w / 2:.0f}" y="{y + 17.5}" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="{ink}">{escape(it)}</text>')
        cx += w + 8
    return "".join(out)


def sprig(x, y, colors, kind):
    """A small branch with blossoms or leaves in the card's corner."""
    parts = [f'<path d="M{x} {y} C {x - 40} {y + 20}, {x - 80} {y + 18}, {x - 120} {y + 46}" stroke="#7A5235" stroke-width="3.5" fill="none" stroke-linecap="round"/>',
             f'<path d="M{x - 55} {y + 22} C {x - 62} {y + 40}, {x - 70} {y + 52}, {x - 76} {y + 66}" stroke="#7A5235" stroke-width="2.5" fill="none" stroke-linecap="round"/>']
    spots = [(x - 20, y + 4), (x - 45, y + 14), (x - 72, y + 22), (x - 100, y + 34), (x - 120, y + 46), (x - 66, y + 46), (x - 78, y + 66), (x - 30, y + 24)]
    for i, (sx, sy) in enumerate(spots):
        col = colors[i % len(colors)]
        if kind == "blossom":
            parts.append(f'<g transform="translate({sx} {sy})"><g>{blossom(col)}'
                         f'<animateTransform attributeName="transform" type="rotate" values="-6;6;-6" dur="{3 + i * 0.3:.1f}s" repeatCount="indefinite"/></g></g>')
        elif kind == "flake":
            parts.append(f'<g transform="translate({sx} {sy})"><circle r="6" fill="{col}"/><path d="{FLAKE}" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round"/></g>')
        else:
            parts.append(f'<g transform="translate({sx} {sy}) rotate({(i * 47) % 90 - 45})"><path d="{LEAF}" fill="{col}">'
                         f'<animateTransform attributeName="transform" type="rotate" values="-10;10;-10" dur="{2.8 + i * 0.3:.1f}s" repeatCount="indefinite"/></path></g>')
    return "".join(parts)


CW, CH = 600, 430
projects = [
    dict(slug="aegis-rag", season="SPRING", title="Aegis RAG", tag="Applied AI · Security",
         bg1="#EFF6FD", bg2="#D9E8F7", ink="#1D4E89", chip="#E3EEF9", chipb="#B5CFEA", kind="leaf", petals=["#86BC4A", "#A3CF62", "#5E9E3A"],
         text="A company AI assistant where each person only gets answers from the documents their role allows. Postgres Row Level Security filters every row before the model reads anything.",
         flow=["User + role", "RLS filter", "pgvector", "LLM", "Eval gate"],
         stat="0 leaked secrets across every role in the CI eval gate",
         stack=["Next.js", "pgvector", "RLS", "Groq", "Gemini", "Langfuse"]),
    dict(slug="research-desk", season="HIGH SUMMER", title="Research Desk", tag="Applied AI · Research",
         bg1="#FFFAEB", bg2="#FCEBB8", ink="#7A4E00", chip="#FEF3D0", chipb="#F0CF75", kind="leaf", petals=["#E8B023", "#F2C94C", "#D4930D"],
         text="An AI research assistant. It searches 10+ scholarly databases, ranks and explains the closest papers, finds research gaps and builds verified references.",
         flow=["Idea", "10+ sources", "BM25 + AI", "Explain", "Cite"],
         stat="Every summary point links to the passage it came from",
         stack=["Next.js", "Groq", "OpenAlex", "arXiv", "Transformers.js"]),
    dict(slug="vigil", season="DUSK", title="Vigil", tag="Applied AI · Red-teaming",
         bg1="#F4F3FE", bg2="#E1DEFA", ink="#3730A3", chip="#ECEAFD", chipb="#C4BEF3", kind="leaf", petals=["#6D63E8", "#8E86F0", "#4F46E5"],
         text="Red-teaming for AI apps. Paste a chatbot's API URL and it runs 60 attack and quality probes, from prompt injection to hallucination, then grades the app and shows how to fix each failure.",
         flow=["URL or cURL", "Connect", "60 probes", "Canary check", "Grade + fix"],
         stat="Fresh canary tokens every run make leak checks exact",
         stack=["FastAPI", "Next.js", "Claude", "SQLite", "pytest"]),
    dict(slug="hirebench", season="AUTUMN", title="HireBench", tag="Applied AI · Voice agent",
         bg1="#FFF6EA", bg2="#FDE3C3", ink="#9A3412", chip="#FFEDD5", chipb="#F9C98E", kind="leaf", petals=["#E8772E", "#F2A33A", "#D9532B"],
         text="A hiring platform with Ava, a live voice AI interviewer who has read your resume. She follows up, corrects and teaches, in English or Hindi, then a coding round runs real code.",
         flow=["Resume", "Whisper", "Groq LLM", "Ava speaks", "Code round"],
         stat="Replies stream and are spoken sentence by sentence",
         stack=["Next.js", "Neon", "Drizzle", "Groq", "Whisper", "Pyodide"]),
    dict(slug="mira", season="SUMMER", title="MIRA AI Studio", tag="Applied AI · Multi-model",
         bg1="#F2FBEF", bg2="#DDF2D6", ink="#256D35", chip="#E5F6E0", chipb="#B6E0A8", kind="leaf", petals=["#5FB86A", "#7BC97F", "#4CA45A"],
         text="A chat studio for open models from Groq and NVIDIA. Switch models mid-conversation without losing context, with answers grounded in live web search and sources.",
         flow=["Prompt", "Pick model", "Web search", "Answer", "Sources"],
         stat="Automatic retries and fallback when a model fails",
         stack=["React", "TypeScript", "Groq", "NVIDIA", "Tavily"]),
    dict(slug="phishguard", season="WINTER", title="PhishGuard", tag="Security · Machine learning",
         bg1="#F5F7FB", bg2="#E3E9F3", ink="#3E5878", chip="#EAF0F7", chipb="#C7D3E3", kind="flake", petals=["#C9D7EA", "#B4C6DE", "#DCE6F2"],
         text="Scores any URL for phishing risk from four independent layers: reputation feeds, about 35 address rules, domain records and a gradient-boosted hostname model.",
         flow=["URL", "Feeds", "~35 rules", "Domain", "GBM", "Verdict"],
         stat="Every verdict explains which layer flagged it",
         stack=["FastAPI", "scikit-learn", "Next.js", "VirusTotal"]),
    dict(slug="technoexpand", season="EARLY SPRING", title="TechnoExpand", tag="IoT · Predictive ML",
         bg1="#F1F8F7", bg2="#D9EFEA", ink="#1F6B5E", chip="#E0F2EE", chipb="#A9DACF", kind="leaf", petals=["#8BD3C1", "#A7E0B5", "#6CC3A8"],
         text="A predictive-maintenance dashboard that classifies machine condition as Healthy, Medium or Fail with a Random Forest and estimates remaining useful life.",
         flow=["ESP32", "FastAPI", "Random Forest", "Condition", "Useful life"],
         stat="ESP32 prototype streaming live sensor readings",
         stack=["React", "FastAPI", "scikit-learn", "ESP32"]),
    dict(slug="easeexpense", season="LATE AUTUMN", title="EaseExpense", tag="Full-stack product",
         bg1="#FEF2F0", bg2="#F8D3CC", ink="#8F1D14", chip="#FCE3DE", chipb="#EBAFA4", kind="leaf", petals=["#B91C1C", "#DC2626", "#E4572E"],
         text="A budgeting app built during my internship at NST: daily spending against category limits, email alerts before you overspend, and monthly PDF statements.",
         flow=["Expenses", "Limits", "Email alerts", "Statement", "AI tips"],
         stat="AI assistant that suggests where to save",
         stack=["React", "Node.js", "Express", "MongoDB"]),
]

for i, p in enumerate(projects):
    body = "".join(
        f'<text x="36" y="{176 + j * 25}" font-family="{SANS}" font-size="16" fill="{SOFT_INK}">{escape(l)}</text>'
        for j, l in enumerate(wrap(p["text"], 64)[:4])
    )
    shapes = ("flake",) if p["kind"] == "flake" else (("petal",) if p["kind"] == "blossom" else ("leaf",))
    # The pipeline: small stages joined by a stem, lit one after another.
    fy = 290
    widths = [len(f) * 6.9 + 20 for f in p["flow"]]
    gap = (CW - 72 - sum(widths)) / (len(widths) - 1)
    fx, stages = 36.0, []
    n = len(p["flow"])
    for k, (f, w) in enumerate(zip(p["flow"], widths)):
        a0, a1 = k / n, (k + 0.9) / n
        stages.append(
            f'<rect x="{fx:.1f}" y="{fy}" width="{w:.1f}" height="28" rx="14" fill="#FFFFFF" fill-opacity="0.75" stroke="{p["chipb"]}" stroke-width="1.5"/>'
            f'<rect x="{fx:.1f}" y="{fy}" width="{w:.1f}" height="28" rx="14" fill="{p["petals"][0]}" fill-opacity="0.35" stroke="{p["ink"]}" stroke-opacity="0.6" stroke-width="1.5" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{max(a0, 0.001):.3f};{(a0 + a1) / 2:.3f};{a1:.3f};1" dur="{n * 1.1:.1f}s" repeatCount="indefinite"/></rect>'
            f'<text x="{fx + w / 2:.1f}" y="{fy + 18.5}" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="600" fill="{p["ink"]}">{escape(f)}</text>')
        if k < n - 1:
            mx = fx + w + gap / 2
            stages.append(f'<path d="M{fx + w + 3:.1f} {fy + 14} H{fx + w + gap - 3:.1f}" stroke="{p["chipb"]}" stroke-width="1.5"/>'
                          f'<g transform="translate({mx:.1f} {fy + 14}) rotate(90) scale(0.42)"><path d="{LEAF}" fill="{p["petals"][1]}"/></g>')
        fx += w + gap
    card = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{escape(p['title'])}: {escape(p['text'])} Pipeline: {escape(' to '.join(p['flow']))}. {escape(p['stat'])}. Built with {escape(', '.join(p['stack']))}.">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['bg1']}"/><stop offset="1" stop-color="{p['bg2']}"/></linearGradient>
    <clipPath id="c"><rect width="{CW}" height="{CH}" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{CW}" height="{CH}" fill="url(#bg)"/>
    {sprig(CW + 6, 18, p['petals'], p['kind'])}
    {falling(8, 330, 590, -20, CH + 20, p['petals'], shapes=shapes, scale=(0.6, 1.0), dur=(8, 13), opacity=0.75)}
    <text x="36" y="52" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing="3" fill="{p['ink']}" opacity="0.75">{i + 1:02d}  ·  {escape(p['season'])}  ·  {escape(p['tag'].upper())}</text>
    <text x="34" y="118" font-family="{SERIF}" font-size="44" font-style="italic" font-weight="700" fill="{INK}">{escape(p['title'])}</text>
    <rect x="36" y="134" width="64" height="4" rx="2" fill="{p['ink']}" opacity="0.6"/>
    {body}
    {''.join(stages)}
    <g transform="translate(46 {CH - 87})"><path d="{LEAF}" fill="{p['petals'][0]}" transform="rotate(40) scale(0.8)"/></g>
    <text x="62" y="{CH - 82}" font-family="{SERIF}" font-size="16" font-style="italic" fill="{p['ink']}">{escape(p['stat'])}</text>
    {chips(p['stack'], 36, CH - 58, p['chip'], p['chipb'], p['ink'], CW - 72)}
  </g>
  <rect x="1" y="1" width="{CW - 2}" height="{CH - 2}" rx="21" fill="none" stroke="{p['chipb']}" stroke-width="2"/>
</svg>
"""
    write(f"projects/{p['slug']}.svg", card)


# ── How I build: principles from the projects ────────────────────────
principles = [
    ("Enforce access below the model", S_SPRING,
     "In Aegis RAG, retrieval runs as the signed-in user, so Postgres Row Level Security removes restricted documents before the model sees them. A prompt can be talked around; a database policy cannot."),
    ("Measure every release", S_AUTUMN,
     "Aegis RAG replays its eval suite as every role after each deployment and fails the check if anything leaks or correctness drops. Successful red-team attacks become permanent tests."),
    ("Ground every claim", "#1D4E89",
     "Research Desk links each summary point to the passage it came from, and keeps a quoted limitation only when the server finds it word for word in the paper."),
    ("Stream for latency", "#9A3412",
     "In HireBench the model writes its decision first and then the words to speak, and the browser speaks each sentence as it arrives, so Ava answers after the first sentence."),
    ("Design for failure", S_SUMMER,
     "Model calls fail, so every workflow has a fallback. MIRA retries transient errors with backoff and switches to another model from the same provider when one fails."),
    ("Pair models with classical methods", S_WINTER,
     "PhishGuard combines a gradient-boosted hostname model with reputation feeds, domain records and address rules, and every verdict says which layer flagged it."),
]
PH_ROW, PW2 = 168, 540
PRH = 3 * PH_ROW + 40
blocks = []
for k, (title, ink, body) in enumerate(principles):
    col, row = k % 2, k // 2
    x, y = 40 + col * (PW2 + 80), 34 + row * PH_ROW
    lines = "".join(f'<text x="40" y="{64 + j * 22}" font-family="{SANS}" font-size="14.5" fill="{SOFT_INK}">{escape(l)}</text>'
                    for j, l in enumerate(wrap(body, 68)[:4]))
    blocks.append(
        f'<g transform="translate({x} {y})"><g>{rise(0.15 * k, 10)}'
        f'<g transform="translate(14 22) rotate(40)"><path d="{LEAF}" fill="{ink}" opacity="0.85">'
        f'<animateTransform attributeName="transform" type="rotate" values="-8;8;-8" dur="{3 + k * 0.4:.1f}s" repeatCount="indefinite"/></path></g>'
        f'<text x="40" y="30" font-family="{SERIF}" font-size="21" font-style="italic" font-weight="700" fill="{INK}">{escape(title)}</text>'
        f'<text x="{PW2}" y="30" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing="2" fill="{ink}" opacity="0.7">{k + 1:02d}</text>'
        f'{lines}</g></g>')
seps = (f'<path d="M600 40 V{PRH - 40}" stroke="{PAPER_EDGE}" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/>'
        + "".join(f'<path d="M40 {34 + r * PH_ROW - 16} H1160" stroke="{PAPER_EDGE}" stroke-width="1.2"/>' for r in (1, 2)))
write("principles.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{PRH}" viewBox="0 0 1200 {PRH}" role="img" aria-label="How I build. {escape(' '.join(f'{t}: {b}' for t, _, b in principles))}">
  <defs>{paper()}<clipPath id="c"><rect width="1200" height="{PRH}" rx="24"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="{PRH}" fill="url(#paper)"/>
    {falling(8, 1000, 1190, -20, PRH + 20, ["#86BC4A", "#E8B023", "#E8772E", "#C8341E"], shapes=("petal", "leaf"), scale=(0.6, 0.9), dur=(10, 15), opacity=0.5)}
    {seps}
    {''.join(blocks)}
  </g>
  <rect x="1" y="1" width="1198" height="{PRH - 2}" rx="23" fill="none" stroke="{PAPER_EDGE}" stroke-width="2"/>
</svg>
""")


# ── Journey: a vine that grows and blooms at each milestone ─────────
EDU, WORK, PROJ, CERT, VOL = "#1F6FB2", "#3D8A3A", "#B42318", "#E08A00", "#8A6A4F"
milestones = [
    ("2023", "Started B.Tech", "Computer Eng., LDRP-ITR", EDU),
    ("OCT 2024", "Event volunteer", "College event logistics", VOL),
    ("DEC 2024", "STTP photographer", "Workshop documentation", VOL),
    ("AUG 2025", "Python for DS", "NPTEL · IIT Madras", CERT),
    ("2025", "MIRA AI Studio", "Multi-model chat", PROJ),
    ("FEB 2026", "AI Engineer course", "Udemy certificate", CERT),
    ("MAY 2026", "Intern at NST", "Built EaseExpense", WORK),
    ("2026", "Aegis · HireBench", "PhishGuard · TechnoExpand", PROJ),
    ("DEC 2026", "Research Desk", "Vigil · LLM red-teaming", PROJ),
    ("JUN 2027", "Graduation", "B.Tech CE, LDRP-ITR", EDU),
]
JW, JH = 1200, 480
VY = 250
n = len(milestones)
xs = [80 + k * (JW - 160) / (n - 1) for k in range(n)]
vine = f"M20 {VY}" + "".join(
    f" C {xs[k] - 40:.0f} {VY + (26 if k % 2 else -26)}, {xs[k] - 20:.0f} {VY + (26 if k % 2 else -26)}, {xs[k]:.0f} {VY}" for k in range(n)) + f" S {JW - 40} {VY - 10}, {JW - 20} {VY}"
GROW = 5.0
items = []
for k, (date, title, sub, ink) in enumerate(milestones):
    x = xs[k]
    up = k % 2 == 0
    t = 0.3 + GROW * (k + 0.5) / n
    stem_end = VY - 62 if up else VY + 62
    ty_ = VY - 160 if up else VY + 96
    last = k == n - 1
    flower = (f'<circle r="9" fill="{ink}" opacity="0.25"><animate attributeName="r" values="8;14;8" dur="2.4s" repeatCount="indefinite"/></circle>'
              f'<ellipse rx="6" ry="9" fill="{ink}"/>') if last else (
        f'<g>{blossom(ink, 1.5, "#FFF3C4")}<animateTransform attributeName="transform" type="rotate" values="-8;8;-8" dur="{3 + k * 0.3:.1f}s" repeatCount="indefinite"/></g>')
    items.append(
        f'<path d="M{x:.0f} {VY} L{x:.0f} {stem_end}" stroke="#8A6A4F" stroke-width="1.6" stroke-dasharray="3 4"/>'
        f'<g transform="translate({x:.0f} {VY})"><g>{flower}'
        f'<animateTransform attributeName="transform" type="scale" from="0" to="1" begin="{t:.2f}s" dur="0.6s" fill="freeze"/></g></g>'
        f'<g>{rise(t, 10 if up else -10, 0.7)}'
        f'<text x="{x:.0f}" y="{ty_}" text-anchor="middle" font-family="{SANS}" font-size="11.5" font-weight="700" letter-spacing="2" fill="{ink}">{escape(date)}</text>'
        f'<text x="{x:.0f}" y="{ty_ + 26}" text-anchor="middle" font-family="{SERIF}" font-size="16" font-style="italic" font-weight="700" fill="{INK}">{escape(title)}</text>'
        f'<text x="{x:.0f}" y="{ty_ + 47}" text-anchor="middle" font-family="{SANS}" font-size="12" fill="{SOFT_INK}">{escape(sub)}</text></g>')
legend = "".join(
    f'<g transform="translate({330 + k * 120} {JH - 28})"><circle r="5" fill="{c}"/><text x="11" y="4.5" font-family="{SANS}" font-size="12.5" fill="{SOFT_INK}">{lbl}</text></g>'
    for k, (lbl, c) in enumerate([("Education", EDU), ("Work", WORK), ("Projects", PROJ), ("Certificates", CERT), ("Volunteering", VOL)]))
jleaves = "".join(
    f'<g transform="translate({(xs[k] + xs[k + 1]) / 2:.0f} {VY + (14 if k % 2 else -14)}) rotate({60 if k % 2 else -60}) scale(0.8)"><path d="{LEAF}" fill="#7BC97F">'
    f'<animate attributeName="opacity" from="0" to="1" begin="{0.3 + GROW * (k + 1) / n:.2f}s" dur="0.5s" fill="freeze"/></path></g>'
    for k in range(n - 1))
write("journey.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{JW}" height="{JH}" viewBox="0 0 {JW} {JH}" role="img" aria-label="Journey: {escape('; '.join(f'{d.title()}, {t}, {s}' for d, t, s, _ in milestones))}.">
  <defs>{paper()}<clipPath id="c"><rect width="{JW}" height="{JH}" rx="24"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="{JW}" height="{JH}" fill="url(#paper)"/>
    <path d="{vine}" stroke="#8A6A4F" stroke-width="4" fill="none" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="0">
      <animate attributeName="stroke-dashoffset" from="1" to="0" begin="0.3s" dur="{GROW}s" fill="freeze"/></path>
    {jleaves}
    {''.join(items)}
    {legend}
  </g>
  <rect x="1" y="1" width="{JW - 2}" height="{JH - 2}" rx="23" fill="none" stroke="{PAPER_EDGE}" stroke-width="2"/>
</svg>
""")


# ── Certificates ─────────────────────────────────────────────────────
certs = [("The AI Engineer Course Bootcamp", "Udemy", "Feb 2026", "Python, NLP, transformers, LLMs", S_SPRING),
         ("Probability & Statistics", "Udemy", "Feb 2026", "Distributions, testing, inference", S_AUTUMN),
         ("Python for Data Science", "NPTEL · IIT Madras", "Aug 2025", "NumPy, pandas, intro ML", S_SUMMER)]
CTH = 170
ctiles = []
for k, (name, issuer, date, sub, ink) in enumerate(certs):
    x = k * 406
    ribbon = (f'<g transform="translate(48 70)"><path d="M-9 8 L-14 36 L-5 30 L0 38 L3 10 Z M9 8 L14 36 L5 30 L0 38 L-3 10 Z" fill="{ink}" opacity="0.7"/>'
              f'<circle r="19" fill="{ink}"/><circle r="13" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="0.85"/>'
              f'<g>{blossom("#FFFFFF", 0.8, ink)}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="20s" repeatCount="indefinite"/></g></g>')
    nl = wrap(name, 26)[:2]
    ctiles.append(
        f'<g transform="translate({x} 0)"><rect x="1" y="1" width="386" height="{CTH - 2}" rx="20" fill="url(#paper)" stroke="{PAPER_EDGE}" stroke-width="2"/>'
        f'{ribbon}'
        f'<text x="90" y="48" font-family="{SANS}" font-size="11.5" font-weight="700" letter-spacing="2.5" fill="{ink}">{escape(issuer.upper())}</text>'
        + "".join(f'<text x="90" y="{78 + j * 25}" font-family="{SERIF}" font-size="19.5" font-style="italic" font-weight="700" fill="{INK}">{escape(l)}</text>' for j, l in enumerate(nl))
        + f'<text x="90" y="{78 + len(nl) * 25 + 12}" font-family="{SANS}" font-size="13" fill="{SOFT_INK}">{escape(date)}  ·  {escape(sub)}</text></g>')
write("certs.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{CTH}" viewBox="0 0 1200 {CTH}" role="img" aria-label="Certificates: {escape('; '.join(f'{c[0]}, {c[1]}, {c[2]}' for c in certs))}.">
  <defs>{paper()}</defs>
  {''.join(ctiles)}
</svg>
""")


# ── Stack panel: one season per group ────────────────────────────────
def season_icon(kind, ink):
    if kind == "spring":
        return f'<g transform="translate(0 -2) scale(0.75)">{sprout("#5E9E3A")}</g>'
    if kind == "summer":
        return f'<g transform="rotate(35)"><path d="{LEAF}" fill="#E0A100"/><path d="M0 -8 L0 8" stroke="#00000022"/></g>'
    if kind == "autumn":
        return f'<g transform="scale(0.5)"><path d="{MAPLE}" fill="#E8772E"/></g>'
    return f'<g transform="scale(1.3)"><path d="{FLAKE}" stroke="{ink}" stroke-width="1.8" stroke-linecap="round"/></g>'


groups = [
    ("spring", "Applied AI & LLMs", "#1D4E89", "#E3EEF9", "#B5CFEA", ["RAG", "pgvector", "Guardrails", "LLM evals", "Voice agents", "Prompt engineering", "Groq", "Gemini", "Langfuse"]),
    ("summer", "Machine learning", "#7A4E00", "#FEF3D0", "#F0CF75", ["Python", "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy", "Transformers.js"]),
    ("autumn", "Full-stack", "#9A3412", "#FFEDD5", "#F9C98E", ["TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Tailwind CSS"]),
    ("winter", "Data & shipping", "#8F1D14", "#FCE3DE", "#EBAFA4", ["PostgreSQL", "Supabase", "Neon", "Drizzle", "MongoDB", "GitHub Actions", "Vercel", "Docker"]),
]
rows, y = [], 84
for kind, label, ink, fill, stroke, items_ in groups:
    rows.append(f'<g transform="translate(56 {y + 12})">{season_icon(kind, ink)}</g>'
                f'<text x="80" y="{y + 18}" font-family="{SERIF}" font-size="18" font-style="italic" font-weight="700" fill="{ink}">{escape(label)}</text>')
    rows.append(chips(items_, 290, y, fill, stroke, ink, 880))
    y += 54
SH = y + 30
write("stack.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{SH}" viewBox="0 0 1200 {SH}" role="img" aria-label="Tech stack: {escape('; '.join(g[1] + ': ' + ', '.join(g[5]) for g in groups))}">
  <defs>{paper()}<clipPath id="c"><rect width="1200" height="{SH}" rx="24"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="{SH}" fill="url(#paper)"/>
    {falling(10, 900, 1190, -20, SH + 20, ["#86BC4A", "#E8B023", "#E8772E", "#C8341E"], shapes=("petal", "leaf"), scale=(0.6, 0.9), dur=(9, 14), opacity=0.6)}
    <text x="44" y="52" font-family="{SERIF}" font-size="26" font-style="italic" font-weight="700" fill="{INK}">What I grow things with</text>
    {''.join(rows)}
  </g>
  <rect x="1" y="1" width="1198" height="{SH - 2}" rx="23" fill="none" stroke="{PAPER_EDGE}" stroke-width="2"/>
</svg>
""")


# ── Closing quote ────────────────────────────────────────────────────
QH = 190


def branch(x, flip, flowers):
    tr = f"translate({x} 96)" + (" scale(-1 1)" if flip else "")
    return (f'<g transform="{tr}"><path d="M-40 34 C -10 12, 10 -10, 40 -28" stroke="#7A5235" stroke-width="3.5" fill="none" stroke-linecap="round"/>'
            + "".join(f'<g transform="translate({bx} {by})"><g>{f}<animateTransform attributeName="transform" type="rotate" values="-8;8;-8" dur="{3 + j * 0.4:.1f}s" repeatCount="indefinite"/></g></g>'
                      for j, (bx, by, f) in enumerate(flowers)) + "</g>")


quote_l = branch(80, False, [(-22, 18, blossom("#86BC4A", 1.3)), (6, -2, blossom("#E8B023", 1.3)), (34, -22, blossom("#5E9E3A", 1.3))])
quote_r = branch(1120, True, [(-22, 18, f'<path d="{MAPLE}" fill="#E8772E" transform="scale(0.6)"/>'),
                              (6, -2, f'<path d="{MAPLE}" fill="#F2A33A" transform="scale(0.6)"/>'),
                              (34, -22, f'<path d="{MAPLE}" fill="#D9532B" transform="scale(0.6)"/>')])
write("quote.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{QH}" viewBox="0 0 1200 {QH}" role="img" aria-label="Push first. Ask forgiveness in the PR. Thanks for visiting.">
  <defs>{paper()}
    <linearGradient id="qt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{S_SPRING}"/><stop offset="0.5" stop-color="#C98A06"/><stop offset="1" stop-color="{S_AUTUMN}"/></linearGradient>
    <clipPath id="c"><rect width="1200" height="{QH}" rx="24"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="{QH}" fill="url(#paper)"/>
    {falling(12, 40, 1160, -20, QH + 20, ["#86BC4A", "#E8B023", "#E8772E", "#C8341E"], shapes=("petal", "leaf"), scale=(0.6, 0.9), dur=(8, 13), opacity=0.5)}
    {quote_l}{quote_r}
    <text x="600" y="104" text-anchor="middle" font-family="{SERIF}" font-size="48" font-style="italic" font-weight="700" fill="url(#qt)" textLength="820" lengthAdjust="spacingAndGlyphs">Push first. Ask forgiveness in the PR.</text>
    <text x="600" y="146" text-anchor="middle" font-family="{SANS}" font-size="13" letter-spacing="4" fill="{SOFT_INK}">THANKS FOR VISITING  ·  SEE YOU NEXT SEASON</text>
  </g>
  <rect x="1" y="1" width="1198" height="{QH - 2}" rx="23" fill="none" stroke="{PAPER_EDGE}" stroke-width="2"/>
</svg>
""")
print("ok")
