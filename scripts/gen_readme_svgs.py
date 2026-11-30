"""Generates the seasonal, animated SVGs for the GitHub profile README.

Usage: python3 scripts/gen_readme_svgs.py          (run from the repo root)
Writes assets/{hero,stack,divider}.svg and assets/projects/*.svg.

Theme: a night café. The hero shows a developer sipping steaming coffee beside a
big window onto a Times Square-style street (LED screens, crowds, taxis,
elevated metro, plane). The
divider is a row of coffee beans. Each project card keeps its own season.
SVGs use SMIL animation only: GitHub renders it inside <img>; no JS, no web fonts.
"""
import os
import random
from xml.sax.saxutils import escape

OUT = "."
SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
INK = "#2B2118"
SOFT_INK = "#5A4A3C"
random.seed(7)
os.makedirs(f"{OUT}/assets/projects", exist_ok=True)

PETAL = "M0 -7 C 5 -4, 5 3, 0 7 C -5 3, -5 -4, 0 -7 Z"
LEAF = "M0 -9 C 7 -5, 7 5, 0 9 C -7 5, -7 -5, 0 -9 Z"
FLAKE = "M0 -6 L0 6 M-5.2 -3 L5.2 3 M-5.2 3 L5.2 -3"


def write(path, svg):
    with open(f"{OUT}/assets/{path}", "w") as f:
        f.write(svg.strip() + "\n")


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
    sky_top="#C9DCC4;#B9D3E6;#E9B97E;#C7D2DD;#C9DCC4",
    sky_mid="#E6EFDF;#DCEAF3;#F4D6AE;#E1E7ED;#E6EFDF",
    sky_bot="#F5F3E8;#F1F5F2;#F9EBD6;#F2F4F6;#F5F3E8",
    canopy_a="#7DB34A;#2F6B3F;#C2410C;#E4E9EF;#7DB34A",
    canopy_b="#9CC65B;#3F7F4A;#D97706;#F1F4F7;#9CC65B",
    canopy_c="#5E9A3A;#24573A;#9A3412;#CBD4DE;#5E9A3A",
    hill="#7FA65A;#4F8A4B;#A8743E;#E8EDF2;#7FA65A",
    hill2="#5F8A55;#3D6E48;#7C5A3A;#CDD6E0;#5F8A55",
    ridge="#7C8FA3;#6C8299;#8C7A6B;#A9B6C4;#7C8FA3",
    ridge2="#5C6F84;#516780;#6B5848;#8E9DAE;#5C6F84",
    accent="#4D7C3A;#2F6B3F;#B45309;#4B6478;#4D7C3A",
)


def anim_fill(values, dur=24):
    return f'<animate attributeName="fill" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


def anim_stop(values, dur=24):
    return f'<animate attributeName="stop-color" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


# ── Hero: night café by a city window ───────────────────────────────
# A developer sips coffee (steam rising) beside a big window. Outside: a Times
# Square-style street with glowing billboards, an elevated metro gliding left to
# right, a plane crossing the sky, taxis, twinkling windows and stars.
W, H = 1200, 440
rng = random.Random(17)
WX0, WY0, WX1, WY1 = 600, 34, 1162, 330  # window opening
CREAM, GOLD, WALL_TOP, WALL_BOT = "#F3E9DC", "#D4A373", "#123F31", "#0B2C23"
EASE = 'calcMode="spline" keySplines="0.4 0 0.2 1;0.4 0 0.2 1;0.4 0 0.2 1;0.4 0 0.2 1;0.4 0 0.2 1"'


def twinkle(lo=0.35, hi=1.0):
    d = rng.uniform(2.5, 6.0)
    return f'<animate attributeName="opacity" values="{hi};{lo};{hi}" dur="{d:.1f}s" begin="-{rng.uniform(0, d):.1f}s" repeatCount="indefinite"/>'


# Times Square street seen through the window: two facades in perspective covered
# in LED screens, a narrow tower with stacked screens at the vanishing point,
# crowds on the sidewalks and taxis driving toward the viewer.
import math as _m

SKY_Y = 92            # facade top at the window edge
VPX = 880             # vanishing x
LIN, RIN = 820, 940   # inner facade edges


def _lt(x): return SKY_Y + 0.227 * (x - WX0)
def _lb(x): return 330 - 0.19 * (x - WX0)
def _rt(x): return SKY_Y + 0.227 * (WX1 - x)
def _rb(x): return 330 - 0.19 * (WX1 - x)


def _pt(side, x, u):
    t, b = (_lt, _lb) if side == "L" else (_rt, _rb)
    return x, t(x) + (b(x) - t(x)) * u


def _poly(side, a, b, u0, u1):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in (_pt(side, a, u0), _pt(side, b, u0), _pt(side, b, u1), _pt(side, a, u1)))


def _skew(side, u):
    s = (1 - u) * 0.227 + u * -0.19
    return _m.degrees(_m.atan(s if side == "L" else -s))


PALETTES = [
    "#FF2E88;#7C4DFF;#00C2FF;#FF2E88", "#00E5A0;#00A3FF;#00E5A0", "#FFB703;#FB5607;#FF006E;#FFB703",
    "#3A86FF;#8338EC;#3A86FF", "#E63946;#F77F00;#E63946", "#06D6A0;#118AB2;#FFD166;#06D6A0",
    "#C1121F;#FF4D6D;#C1121F", "#00704A;#6F4E37;#00704A",
]
_sid = [0]


def screen(side, a, b, u0, u1, kind, pal, words=(), dur=6):
    _sid[0] += 1
    sid = f"scr{_sid[0]}"
    poly = _poly(side, a, b, u0, u1)
    first = pal.split(";")[0]
    out = [f'<clipPath id="{sid}"><polygon points="{poly}"/></clipPath>',
           f'<polygon points="{poly}" fill="{first}"><animate attributeName="fill" values="{pal}" dur="{dur}s" repeatCount="indefinite"/></polygon>']
    cx = (a + b) / 2
    _, ytop = _pt(side, cx, u0)
    _, ybot = _pt(side, cx, u1)
    h = ybot - ytop
    um = (u0 + u1) / 2
    ang = _skew(side, um)
    if kind == "text":
        n = len(words)
        for k, wd in enumerate(words):
            fs = min(h * 0.5, abs(b - a) * 1.15 / max(len(wd), 1))
            if n > 1:
                vals = ["0"] * (n + 1)
                vals[k] = "1"
                if k == 0:
                    vals[n] = "1"
                anim = f'<animate attributeName="opacity" values="{";".join(vals)}" keyTimes="{";".join(f"{i / n:.3f}" for i in range(n + 1))}" calcMode="discrete" dur="{n * 2.5}s" repeatCount="indefinite"/>'
            else:
                anim = '<animate attributeName="opacity" values="1;1;0.25;1" keyTimes="0;0.85;0.9;1" dur="3.5s" repeatCount="indefinite"/>'
            out.append(f'<g transform="translate({cx:.1f} {(ytop + ybot) / 2:.1f}) skewY({ang:.1f})"><text y="{fs * 0.36:.1f}" text-anchor="middle" '
                       f'font-family="{SANS}" font-size="{fs:.1f}" font-weight="900" fill="#FFFFFF" letter-spacing="1" opacity="{1 if k == 0 else 0}">{escape(wd)}{anim}</text></g>')
    elif kind == "bars":
        bars = []
        xs = [a + (b - a) * (i + 0.5) / 7 for i in range(7)]
        for i, x in enumerate(xs):
            _, yb = _pt(side, x, u1)
            _, yt = _pt(side, x, u0)
            hh = yb - yt
            lo, hi = hh * rng.uniform(0.15, 0.4), hh * rng.uniform(0.6, 0.92)
            d = rng.uniform(0.7, 1.4)
            w = abs(b - a) / 11
            bars.append(f'<rect x="{x - w / 2:.1f}" y="{yb - lo:.1f}" width="{w:.1f}" height="{lo:.1f}" fill="#FFFFFF" opacity="0.85">'
                        f'<animate attributeName="height" values="{lo:.1f};{hi:.1f};{lo:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/>'
                        f'<animate attributeName="y" values="{yb - lo:.1f};{yb - hi:.1f};{yb - lo:.1f}" dur="{d:.2f}s" repeatCount="indefinite"/></rect>')
        out.append(f'<g clip-path="url(#{sid})">{"".join(bars)}</g>')
    elif kind == "chase":
        segs = []
        n = 12
        for i in range(n):
            xa, xb = a + (b - a) * i / n, a + (b - a) * (i + 0.8) / n
            segs.append(f'<polygon points="{_poly(side, xa, xb, u0 + 0.01, u1 - 0.01)}" fill="#FFFFFF" opacity="0.15">'
                        f'<animate attributeName="opacity" values="0.15;0.95;0.15" dur="1.6s" begin="{i * 1.6 / n:.2f}s" repeatCount="indefinite"/></polygon>')
        out.append("".join(segs))
    # frame
    out.append(f'<polygon points="{poly}" fill="none" stroke="#0B0916" stroke-width="2"/>')
    return "".join(out)


SCREENS = "".join([
    screen("L", 604, 748, 0.02, 0.30, "text", PALETTES[0], ("RAG", "AGENTS", "LLM")),
    screen("L", 752, 818, 0.02, 0.30, "bars", PALETTES[3]),
    screen("L", 604, 676, 0.34, 0.60, "text", PALETTES[7], ("COFFEE", "+ CODE")),
    screen("L", 680, 818, 0.34, 0.60, "text", PALETTES[2], ("SHIP IT",)),
    screen("L", 604, 818, 0.64, 0.72, "chase", PALETTES[4], dur=4),
    screen("R", 1158, 1012, 0.02, 0.30, "text", PALETTES[1], ("EVALS", "GUARDRAILS", "PROD")),
    screen("R", 1008, 942, 0.02, 0.30, "text", PALETTES[6], ("24/7",)),
    screen("R", 1158, 1060, 0.34, 0.60, "bars", PALETTES[5]),
    screen("R", 1056, 942, 0.34, 0.60, "text", PALETTES[3], ("HARIOM", "AI ENG")),
    screen("R", 1158, 942, 0.64, 0.72, "chase", PALETTES[0], dur=4),
])

FACADES = (
    f'<polygon points="{WX0},{_lt(WX0):.0f} {LIN},{_lt(LIN):.0f} {LIN},{_lb(LIN):.0f} {WX0},330" fill="#17132B"/>'
    f'<polygon points="{WX1},{_rt(WX1):.0f} {RIN},{_rt(RIN):.0f} {RIN},{_rb(RIN):.0f} {WX1},330" fill="#17132B"/>'
    # rooftop water towers / antennas
    f'<path d="M640 {_lt(640) - 18:.0f} h18 v18 h-18 Z M644 {_lt(640):.0f} v8 M654 {_lt(640):.0f} v8" fill="#17132B" stroke="#17132B" stroke-width="2"/>'
    f'<path d="M1110 {_rt(1110) - 26:.0f} v26" stroke="#17132B" stroke-width="3"/><circle cx="1110" cy="{_rt(1110) - 27:.0f}" r="2.5" fill="#FF3B3B">{twinkle(0.1)}</circle>'
)

# Storefront lights along the sidewalk level (bottom band of each facade)
SHOPS = "".join(
    f'<polygon points="{_poly(s, a, a + (8 if s == "L" else -8), 0.78, 0.9)}" fill="{rng.choice(["#FFD27A", "#FFE9B0", "#FF9EC7", "#9EE6FF"])}" opacity="0.85">{twinkle(0.5)}</polygon>'
    for s, rng_x in (("L", range(608, 812, 13)), ("R", range(1154, 948, -13))) for a in rng_x
)

TOWER = f"""
      <!-- tower at the vanishing point -->
      <path d="M852 122 L866 98 L894 98 L908 122 L908 290 L852 290 Z" fill="#1E1838"/>
      <line x1="880" y1="98" x2="880" y2="66" stroke="#2C2650" stroke-width="3"/>
      <circle cx="880" cy="64" r="6" fill="#FFF3C4"><animate attributeName="fill" values="#FFF3C4;#FF2E88;#00C2FF;#FFF3C4" dur="5s" repeatCount="indefinite"/></circle>
      <circle cx="880" cy="64" r="12" fill="#FFF3C4" opacity="0.25"><animate attributeName="r" values="9;14;9" dur="2.5s" repeatCount="indefinite"/></circle>
      <rect x="856" y="126" width="48" height="26" fill="#FF2E88"><animate attributeName="fill" values="{PALETTES[2]}" dur="5s" repeatCount="indefinite"/></rect>
      <text x="880" y="144" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="900" fill="#fff">NYC</text>
      <rect x="856" y="156" width="48" height="34" fill="#00C2FF"><animate attributeName="fill" values="{PALETTES[1]}" dur="4s" repeatCount="indefinite"/></rect>
      <text x="880" y="178" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="900" fill="#fff">☕</text>
      <rect x="856" y="194" width="48" height="16" fill="#0B0916"/>
      <clipPath id="tower-tick"><rect x="856" y="194" width="48" height="16"/></clipPath>
      <g clip-path="url(#tower-tick)">
        <text y="206" font-family="{SANS}" font-size="11" font-weight="800" fill="#FFD60A">BREAKING: MODEL PASSES EVALS ✦ RAG LATENCY DOWN ✦ COFFEE LEVELS NOMINAL ✦
          <animate attributeName="x" values="904;-420" dur="11s" repeatCount="indefinite"/></text>
      </g>
      <rect x="856" y="214" width="48" height="40" fill="#7C4DFF"><animate attributeName="fill" values="{PALETTES[0]}" dur="6s" repeatCount="indefinite"/></rect>
      <text x="880" y="240" text-anchor="middle" font-family="{SANS}" font-size="12" font-weight="900" fill="#fff">AI<animate attributeName="opacity" values="1;0.2;1" dur="1.8s" repeatCount="indefinite"/></text>
"""

STREET = f"""
      <polygon points="{LIN},{_lb(LIN):.0f} {RIN},{_rb(RIN):.0f} {WX1},330 {WX0},330" fill="#1A1626"/>
      <polygon points="{LIN},{_lb(LIN):.0f} {RIN},{_rb(RIN):.0f} {WX1},330 {WX0},330" fill="#FF2E88" opacity="0.10"><animate attributeName="fill" values="#FF2E88;#00C2FF;#FFB703;#FF2E88" dur="6s" repeatCount="indefinite"/></polygon>
      <line x1="{VPX}" y1="290" x2="{VPX}" y2="330" stroke="#FFD27A" stroke-width="2" stroke-dasharray="4 5"/>
      <line x1="858" y1="290" x2="760" y2="330" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="4 6" opacity="0.5"/>
      <line x1="902" y1="290" x2="1000" y2="330" stroke="#FFFFFF" stroke-width="1.2" stroke-dasharray="4 6" opacity="0.5"/>
"""

# Taxi seen from the front, centred on (0, 0), driving toward the viewer
TAXI_FRONT = ('<rect x="-17" y="-14" width="34" height="13" rx="3" fill="#F6C343"/>'
              '<path d="M-12 -14 L-9 -22 H9 L12 -14 Z" fill="#F6C343"/>'
              '<rect x="-8" y="-21" width="16" height="6" rx="1" fill="#3A4A66"/>'
              '<rect x="-5" y="-26" width="10" height="4" rx="1" fill="#FFF6C8"/>'
              '<circle cx="-11" cy="-7" r="2.6" fill="#FFF6C8"/><circle cx="11" cy="-7" r="2.6" fill="#FFF6C8"/>'
              '<rect x="-15" y="-1" width="6" height="4" fill="#111"/><rect x="9" y="-1" width="6" height="4" fill="#111"/>')
TAXI_BACK = ('<rect x="-17" y="-14" width="34" height="13" rx="3" fill="#F6C343"/>'
             '<path d="M-12 -14 L-9 -22 H9 L12 -14 Z" fill="#F6C343"/>'
             '<rect x="-8" y="-21" width="16" height="6" rx="1" fill="#2A3550"/>'
             '<circle cx="-12" cy="-8" r="2.4" fill="#FF3B3B"/><circle cx="12" cy="-8" r="2.4" fill="#FF3B3B"/>'
             '<rect x="-15" y="-1" width="6" height="4" fill="#111"/><rect x="9" y="-1" width="6" height="4" fill="#111"/>')


def lane_car(body, x0, y0, x1, y1, s0, s1, dur, begin):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="{x0} {y0};{x1} {y1}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
            f'<g><animateTransform attributeName="transform" type="scale" values="{s0};{s1}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>{body}</g></g>')


TRAFFIC = (
    lane_car(TAXI_FRONT, 870, 291, 790, 346, 0.2, 1.25, 5, 0)
    + lane_car(TAXI_FRONT, 870, 291, 790, 346, 0.2, 1.25, 5, -2.5)
    + lane_car(TAXI_BACK, 960, 346, 890, 291, 1.25, 0.2, 6, -1)
    + lane_car(TAXI_BACK, 960, 346, 890, 291, 1.25, 0.2, 6, -4)
)

# Crowds on both sidewalks, smaller toward the vanishing point
crowd = []
for side in ("L", "R"):
    for k in range(16):
        t = k / 15
        x = (WX0 + 6 + t * (LIN - WX0 - 14)) if side == "L" else (WX1 - 6 - t * (WX1 - RIN - 14))
        y = (_lb(x) if side == "L" else _rb(x)) + 2
        s = 1.0 - 0.6 * t
        col = rng.choice(["#E85D75", "#5CA8E8", "#F6C343", "#9B7BFF", "#E8E1D6", "#56C596"])
        d = rng.uniform(0.6, 1.1)
        crowd.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.2f})">'
                     f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.5;0 0" dur="{d:.2f}s" begin="-{rng.uniform(0, d):.2f}s" repeatCount="indefinite"/>'
                     f'<rect x="-4" y="-20" width="8" height="14" rx="3" fill="{col}"/><circle cx="0" cy="-23" r="3.6" fill="{col}"/>'
                     f'<rect x="-3.5" y="-7" width="3" height="7" fill="{col}"/><rect x="0.5" y="-7" width="3" height="7" fill="{col}"/></g></g>')
CROWD = "".join(crowd)

# Stars in the strip of sky above the street
stars = "".join(
    f'<circle cx="{rng.uniform(WX0 + 10, WX1 - 10):.0f}" cy="{rng.uniform(WY0 + 6, 96):.0f}" r="{rng.choice([0.9, 1.2, 1.5])}" fill="#FFF6E0">{twinkle(0.2)}</circle>'
    for _ in range(22)
)


def train_car(x0, front=False):
    wins = "".join(f'<rect x="{x0 + 10 + k * 15}" y="244" width="10" height="8" rx="1.5" fill="#FFE9B0"/>' for k in range(5))
    nose = (f'<path d="M{x0 + 88} 238 h6 q8 0 8 10 v6 q0 6 -8 6 h-6 Z" fill="#C9D0DA"/>'
            f'<circle cx="{x0 + 100}" cy="254" r="2.2" fill="#FFF6C8"/>'
            f'<path d="M{x0 + 102} 250 L{x0 + 150} 240 L{x0 + 150} 266 Z" fill="#FFF6C8" opacity="0.18"/>') if front else ""
    return (f'<rect x="{x0}" y="236" width="90" height="26" rx="5" fill="#D9DEE6"/>'
            f'<rect x="{x0}" y="255" width="90" height="3" fill="#7C3AED"/>'
            f'{wins}{nose}'
            f'<circle cx="{x0 + 16}" cy="263" r="3" fill="#2A2A35"/><circle cx="{x0 + 74}" cy="263" r="3" fill="#2A2A35"/>')


TRAIN = "".join(train_car(k * 94, front=(k == 2)) for k in range(3)) + \
    '<circle cx="14" cy="244" r="6" fill="#7C3AED"/><text x="14" y="248" text-anchor="middle" font-family="Arial, sans-serif" font-size="9" font-weight="700" fill="#fff">7</text>'

PLANE = """
      <rect x="-150" y="-1" width="122" height="2" rx="1" fill="url(#trail)"/>
      <path d="M-28 0 Q-28 -5 -18 -5 L20 -5 Q30 -5 34 0 Q30 5 20 5 L-18 5 Q-28 5 -28 0 Z" fill="#E8ECF3"/>
      <path d="M-2 -1 L-14 -18 L-6 -18 L12 -1 Z" fill="#C9D0DA"/>
      <path d="M-2 1 L-10 13 L-4 13 L10 1 Z" fill="#B7BFCB"/>
      <path d="M-26 -2 L-30 -14 L-22 -14 L-16 -3 Z" fill="#C9D0DA"/>
      <g fill="#5CA8E8">""" + "".join(f'<rect x="{-12 + k * 6}" y="-2.5" width="3" height="2.5" rx="0.6"/>' for k in range(6)) + """</g>
      <circle cx="-14" cy="-18" r="1.8" fill="#FF3B3B"><animate attributeName="opacity" values="1;0;1" dur="1.2s" repeatCount="indefinite"/></circle>
      <circle cx="34" cy="0" r="1.5" fill="#FFFFFF"><animate attributeName="opacity" values="0;1;0" dur="1.6s" repeatCount="indefinite"/></circle>
"""


def taxi(color, lights):
    return (f'<rect x="0" y="-9" width="34" height="9" rx="3" fill="{color}"/>'
            f'<path d="M7 -9 L11 -15 H23 L27 -9 Z" fill="{color}"/>'
            f'<rect x="12" y="-14" width="5" height="4" fill="#BFE3FF" opacity="0.8"/><rect x="18" y="-14" width="5" height="4" fill="#BFE3FF" opacity="0.8"/>'
            f'<circle cx="8" cy="0" r="3" fill="#1A1A1A"/><circle cx="26" cy="0" r="3" fill="#1A1A1A"/>{lights}')


# Steam: three wavy wisps rising and fading above a cup whose rim is at (cx, rim)
def steam(cx, rim, scale=1.0, width=2.6):
    out = []
    for k, dx in enumerate((-6, 0, 6)):
        d = 2.8
        h = 14 * scale
        path = f"M{cx + dx} {rim - 2} q-{4 * scale:.1f} -{h / 2:.1f} 0 -{h:.1f} q{4 * scale:.1f} -{h / 2:.1f} 0 -{h:.1f} q-{4 * scale:.1f} -{h / 2:.1f} 0 -{h:.1f}"
        path2 = f"M{cx + dx} {rim - 2} q{4 * scale:.1f} -{h / 2:.1f} 0 -{h:.1f} q-{4 * scale:.1f} -{h / 2:.1f} 0 -{h:.1f} q{4 * scale:.1f} -{h / 2:.1f} 0 -{h:.1f}"
        b = f"-{k * d / 3:.2f}s"
        out.append(
            f'<path d="{path}" stroke="#FFFFFF" stroke-width="{width}" fill="none" stroke-linecap="round" opacity="0">'
            f'<animate attributeName="d" values="{path};{path2};{path}" dur="{d}s" begin="{b}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.75;0" dur="{d}s" begin="{b}" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 4;0 -10" dur="{d}s" begin="{b}" repeatCount="indefinite"/></path>'
        )
    return "".join(out)


# Sip cycle (8 s): rest, lift cup to mouth, hold, lower, rest.
SIP_T = "0;0.38;0.52;0.68;0.82;1"
SHX, SHY = 520, 258      # shoulder pivot
HX, HY = 576, 284        # hand / cup pivot
ARM_ROT = ";".join(f"{a} {SHX} {SHY}" for a in (0, 0, -66, -66, 0, 0))
CUP_ROT = ";".join(f"{a} {HX} {HY}" for a in (0, 0, 66, 66, 0, 0))
HEAD_ROT = ";".join(f"{a} 518 240" for a in (0, 0, -7, -7, 0, 0))

PERSON = f"""
    <!-- chair -->
    <g stroke="#6B4423" stroke-width="5" stroke-linecap="round" fill="none">
      <path d="M468 236 L472 380"/><path d="M470 330 L548 330"/><path d="M478 334 L470 382"/><path d="M540 334 L550 382"/>
      <path d="M470 262 L486 262"/><path d="M470 292 L486 292"/>
    </g>
    <rect x="466" y="318" width="86" height="11" rx="5" fill="#8B5A33"/>
    <!-- legs -->
    <path d="M496 314 L584 314 Q596 314 596 326 L596 330 L500 334 Q488 334 488 324 Z" fill="#2E3A55"/>
    <rect x="577" y="318" width="20" height="58" rx="8" fill="#2E3A55"/>
    <path d="M574 372 h28 q10 0 10 8 v3 h-38 Z" fill="#F3E9DC"/>
    <!-- torso (hoodie) -->
    <path d="M488 322 L494 256 Q500 240 520 240 Q540 240 546 256 L550 322 Z" fill="#1F6E52"/>
    <path d="M506 250 Q520 262 534 250" stroke="#17533E" stroke-width="3" fill="none"/>
    <!-- head -->
    <g>
      <animateTransform attributeName="transform" type="rotate" values="{HEAD_ROT}" keyTimes="{SIP_T}" dur="8s" repeatCount="indefinite" {EASE}/>
      <rect x="512" y="228" width="13" height="16" rx="4" fill="#B87A52"/>
      <circle cx="522" cy="214" r="21" fill="#C98E64"/>
      <path d="M500 212 Q500 188 524 188 Q546 189 544 206 Q532 198 520 202 Q512 206 508 218 Z" fill="#2A1C14"/>
      <circle cx="510" cy="216" r="4.5" fill="#B87A52"/>
      <ellipse cx="535" cy="212" rx="2" ry="2.4" fill="#2A1C14">
        <animate attributeName="ry" values="2.4;2.4;0.3;2.4;2.4" keyTimes="0;0.46;0.48;0.5;1" dur="5s" repeatCount="indefinite"/>
      </ellipse>
      <path d="M531 205 q4 -2 8 0" stroke="#2A1C14" stroke-width="1.6" fill="none" stroke-linecap="round"/>
      <path d="M534 224 q4 2 7 -1" stroke="#7A3E2A" stroke-width="1.8" fill="none" stroke-linecap="round"/>
      <path d="M520 200 Q540 186 548 200" stroke="#3A3A3A" stroke-width="3" fill="none"/>
      <rect x="503" y="206" width="8" height="14" rx="4" fill="#3A3A3A"/>
    </g>
    <!-- arm + cup -->
    <g>
      <animateTransform attributeName="transform" type="rotate" values="{ARM_ROT}" keyTimes="{SIP_T}" dur="8s" repeatCount="indefinite" {EASE}/>
      <path d="M{SHX} {SHY} L534 300" stroke="#1F6E52" stroke-width="17" stroke-linecap="round"/>
      <path d="M534 300 L{HX} {HY}" stroke="#1F6E52" stroke-width="15" stroke-linecap="round"/>
      <g>
        <animateTransform attributeName="transform" type="rotate" values="{CUP_ROT}" keyTimes="{SIP_T}" dur="8s" repeatCount="indefinite" {EASE}/>
        <path d="M568 266 L586 266 L583 292 L571 292 Z" fill="#F7F3EC"/>
        <rect x="567" y="262" width="20" height="5" rx="2" fill="#E8E1D6"/>
        <rect x="569.5" y="274" width="15" height="9" fill="#6F4E37"/>
        <circle cx="577" cy="278.5" r="2.6" fill="{GOLD}"/>
        {steam(577, 262, 1.0, 2.4)}
      </g>
      <circle cx="{HX - 2}" cy="{HY}" r="7.5" fill="#C98E64"/>
    </g>
    <!-- table -->
    <rect x="602" y="300" width="112" height="7" rx="3" fill="#8B5A33"/>
    <rect x="654" y="306" width="8" height="72" fill="#5A3A22"/>
    <ellipse cx="658" cy="380" rx="28" ry="5" fill="#3A2416"/>
    <!-- laptop (side view, screen facing the person) -->
    <rect x="614" y="295" width="54" height="5" rx="1.5" fill="#9AA3AE"/>
    <path d="M666 297 L676 256 L680 257 L670 298 Z" fill="#B7BFCB"/>
    <path d="M666 262 L560 220 L560 290 L666 296 Z" fill="#9EE6FF" opacity="0.04"><animate attributeName="opacity" values="0.03;0.06;0.03" dur="3s" repeatCount="indefinite"/></path>
    <!-- plant -->
    <path d="M694 300 L690 286 L706 286 L702 300 Z" fill="#C46A3A"/>
    <path d="M698 287 q-10 -12 -6 -20 q6 6 6 20 q2 -16 10 -20 q2 10 -10 20" fill="#3F8F5A"/>
"""

# Pendant lamp over the table
LAMP = f"""
    <g>
      <animateTransform attributeName="transform" type="rotate" values="-1.5 690 0;1.5 690 0;-1.5 690 0" dur="6s" repeatCount="indefinite"/>
      <line x1="690" y1="0" x2="690" y2="96" stroke="#2A1C14" stroke-width="2"/>
      <path d="M676 96 L704 96 L716 116 L664 116 Z" fill="#B87333"/>
      <ellipse cx="690" cy="118" rx="9" ry="4" fill="#FFE7A8"/>
      <path d="M664 116 L716 116 L770 300 L610 300 Z" fill="url(#lampGlow)"/>
    </g>
"""

hero = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer. A developer sips steaming coffee in a café beside a big window. Outside, a Times Square-style street glows with giant LED screens, crowds and taxis while a metro train glides by and a plane crosses the sky.">
  <defs>
    <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{WALL_TOP}"/><stop offset="1" stop-color="{WALL_BOT}"/></linearGradient>
    <linearGradient id="nsky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0B1230"/><stop offset="0.22" stop-color="#2A2052"/><stop offset="1" stop-color="#3A2A62"/>
    </linearGradient>
    <linearGradient id="trail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0.55"/></linearGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.10"/><stop offset="0.4" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
    <linearGradient id="lampGlow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE7A8" stop-opacity="0.32"/><stop offset="1" stop-color="#FFE7A8" stop-opacity="0"/></linearGradient>
    <radialGradient id="moon" cx="50%" cy="50%" r="50%"><stop offset="0.45" stop-color="#FFF3D6"/><stop offset="1" stop-color="#FFF3D6" stop-opacity="0"/></radialGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="26"/></clipPath>
    <clipPath id="win"><rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <!-- café wall -->
    <rect width="{W}" height="{H}" fill="url(#wall)"/>
    {''.join(f'<rect x="{x}" y="0" width="1" height="344" fill="#FFFFFF" opacity="0.035"/>' for x in range(30, 600, 38))}

    <!-- city through the window: a Times Square street at night -->
    <g clip-path="url(#win)">
      <rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}" fill="url(#nsky)"/>
      {stars}
      <circle cx="1104" cy="58" r="24" fill="url(#moon)"/>
      <circle cx="1104" cy="58" r="11" fill="#FFF3D6"/>
      <g>
        <animateTransform attributeName="transform" type="translate" values="540 66;1240 50" dur="18s" repeatCount="indefinite"/>
        {PLANE}
      </g>
      {FACADES}
      {SCREENS}
      {SHOPS}
      {TOWER}
      {STREET}
      {CROWD}
      {TRAFFIC}
      <!-- elevated metro -->
      <rect x="{WX0}" y="265" width="{WX1 - WX0}" height="7" fill="#3B3552"/>
      {''.join(f'<rect x="{x}" y="272" width="7" height="58" fill="#2E2944"/>' for x in range(WX0 + 20, WX1, 96) if abs(x - VPX) > 70)}
      <g>
        <animateTransform attributeName="transform" type="translate" values="300 0;1180 0;1180 0" keyTimes="0;0.72;1" dur="11s" repeatCount="indefinite"/>
        {TRAIN}
      </g>
      <rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}" fill="#FF2E88" opacity="0.06"><animate attributeName="fill" values="#FF2E88;#00C2FF;#FFB703;#FF2E88" dur="6s" repeatCount="indefinite"/></rect>
      <rect x="{WX0}" y="{WY0}" width="{WX1 - WX0}" height="{WY1 - WY0}" fill="url(#glass)"/>
    </g>
    <!-- window frame -->
    <rect x="{WX0 - 7}" y="{WY0 - 7}" width="{WX1 - WX0 + 14}" height="{WY1 - WY0 + 14}" rx="6" fill="none" stroke="#6B4423" stroke-width="14"/>
    <rect x="{WX0 - 18}" y="{WY1 + 4}" width="{WX1 - WX0 + 36}" height="12" rx="3" fill="#8B5A33"/>

    <!-- wainscot + floor -->
    <rect x="0" y="346" width="{W}" height="40" fill="#4A2E1F"/>
    {''.join(f'<rect x="{x}" y="346" width="2" height="40" fill="#3A2416"/>' for x in range(0, W, 60))}
    <rect x="0" y="384" width="{W}" height="56" fill="#33201A"/>
    {''.join(f'<rect x="0" y="{y}" width="{W}" height="1.5" fill="#24160F"/>' for y in (398, 414, 430))}

    <polygon points="600,346 1162,346 1200,440 520,440" fill="#FF2E88" opacity="0.07"><animate attributeName="fill" values="#FF2E88;#00C2FF;#FFB703;#FF2E88" dur="6s" repeatCount="indefinite"/></polygon>
    {LAMP}
    {PERSON}

    <!-- neon sign -->
    <g>
      <rect x="388" y="28" width="150" height="40" rx="20" fill="none" stroke="#FF6B9A" stroke-width="3">
        <animate attributeName="opacity" values="1;1;0.3;1;0.4;1;1" keyTimes="0;0.7;0.72;0.74;0.76;0.78;1" dur="7s" repeatCount="indefinite"/></rect>
      <text x="463" y="55" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="800" letter-spacing="3" fill="#FFD1E0">CODE ON TAP
        <animate attributeName="opacity" values="1;1;0.3;1;0.4;1;1" keyTimes="0;0.7;0.72;0.74;0.76;0.78;1" dur="7s" repeatCount="indefinite"/></text>
    </g>

    <!-- text -->
    <text x="64" y="100" font-family="{SANS}" font-size="14" letter-spacing="5" fill="{GOLD}">APPLIED AI ENGINEER</text>
    <text x="60" y="162" font-family="{SERIF}" font-size="58" font-weight="700" letter-spacing="-1" fill="{CREAM}">Hariom Acharya</text>
    <rect x="64" y="180" width="120" height="5" rx="2.5" fill="{GOLD}"><animate attributeName="width" values="120;260;120" dur="8s" repeatCount="indefinite"/></rect>
    <text x="64" y="222" font-family="{SERIF}" font-size="22" fill="{CREAM}">I build LLM pipelines that hold up</text>
    <text x="64" y="250" font-family="{SERIF}" font-size="22" fill="{CREAM}">in production, one cup at a time.</text>

    <!-- menu board -->
    <rect x="64" y="276" width="360" height="86" rx="8" fill="#1C2623" stroke="#8B5A33" stroke-width="4"/>
    <text x="84" y="300" font-family="{SANS}" font-size="12" letter-spacing="3" fill="{GOLD}">TODAY'S BREW</text>
    <text x="84" y="324" font-family="{SERIF}" font-size="15" fill="{CREAM}">RAG latte  ·  Eval espresso</text>
    <text x="84" y="346" font-family="{SERIF}" font-size="15" fill="{CREAM}">Guardrail mocha  ·  Voice-agent cold brew</text>
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="#6B4423" stroke-width="2"/>
</svg>
"""
write("hero.svg", hero)


# ── Divider: coffee beans and a little cup ───────────────────────────
BEAN = "M0 -7 C 6 -7, 8 -2, 8 0 C 8 4, 4 7, 0 7 C -6 7, -8 2, -8 0 C -8 -4, -4 -7, 0 -7 Z"
beans = []
for i in range(23):
    x = 26 + i * 50
    if 570 < x < 630:
        continue
    y = 20 + (5 if i % 2 else -5)
    col = ["#6F4E37", "#4A2E1F", "#8B5A33"][i % 3]
    beans.append(
        f'<g transform="translate({x} {y}) rotate({30 if i % 2 else -30})"><path d="{BEAN}" fill="{col}"/>'
        f'<path d="M0 -6 C -3 -2, 3 2, 0 6" stroke="#E8D5BF" stroke-width="1.4" fill="none" opacity="0.7"/>'
        f'<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;0 -3;0 0" dur="{2.4 + (i % 4) * 0.4}s" repeatCount="indefinite"/></g>'
    )
write("divider.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="40" viewBox="0 0 1200 40" role="img" aria-label="">
  <path d="M0 20 H560 M640 20 H1200" stroke="#C9A27E" stroke-width="1.5" stroke-dasharray="2 8" stroke-linecap="round"/>
  {''.join(beans)}
  <path d="M588 18 H612 L609 34 Q608 37 605 37 H595 Q592 37 591 34 Z" fill="#6F4E37"/>
  <path d="M612 22 q7 0 7 5 q0 5 -8 5" stroke="#6F4E37" stroke-width="2.5" fill="none"/>
  {''.join(f'<path d="M{595 + k * 5} 14 q-3 -4 0 -8 q3 -4 0 -8" stroke="#B08968" stroke-width="1.6" fill="none" stroke-linecap="round" opacity="0"><animate attributeName="opacity" values="0;0.9;0" dur="2.4s" begin="-{k * 0.8:.1f}s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 3;0 -4" dur="2.4s" begin="-{k * 0.8:.1f}s" repeatCount="indefinite"/></path>' for k in range(3))}
</svg>
""")


# ── Project cards ────────────────────────────────────────────────────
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
            petals = "".join(f'<ellipse cx="0" cy="-6" rx="4.2" ry="6.5" fill="{col}" transform="rotate({k * 72})"/>' for k in range(5))
            parts.append(f'<g transform="translate({sx} {sy})"><g>{petals}<circle r="2.6" fill="#FDE68A"/>'
                         f'<animateTransform attributeName="transform" type="rotate" values="-6;6;-6" dur="{3 + i * 0.3:.1f}s" repeatCount="indefinite"/></g></g>')
        elif kind == "pine":
            needles = "".join(f'<path d="M0 0 L{6 * __import__("math").cos(k * 0.52 - 1.57):.1f} {6 * __import__("math").sin(k * 0.52 - 1.57) + 9:.1f}" stroke="{col}" stroke-width="2" stroke-linecap="round"/>' for k in range(7))
            parts.append(f'<g transform="translate({sx} {sy}) rotate({(i * 37) % 60 - 30})"><g>{needles}'
                         f'<animateTransform attributeName="transform" type="rotate" values="-5;5;-5" dur="{3 + i * 0.3:.1f}s" repeatCount="indefinite"/></g></g>')
        elif kind == "flake":
            parts.append(f'<g transform="translate({sx} {sy})"><circle r="6" fill="{col}"/><path d="{FLAKE}" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round"/></g>')
        else:
            parts.append(f'<g transform="translate({sx} {sy}) rotate({(i * 47) % 90 - 45})"><path d="{LEAF}" fill="{col}">'
                         f'<animateTransform attributeName="transform" type="rotate" values="-10;10;-10" dur="{2.8 + i * 0.3:.1f}s" repeatCount="indefinite"/></path></g>')
    return "".join(parts)


CW, CH = 600, 370
projects = [
    dict(slug="aegis-rag", season="PINE FOREST", title="Aegis RAG", tag="Applied AI · Security",
         bg1="#F2F5EE", bg2="#DCE6D3", ink="#2E5A3A", chip="#E4EDDD", chipb="#B9CDAE", kind="pine", petals=["#2E5A3A", "#3F7350", "#24573A"],
         text="A company AI assistant where each person only gets answers from the documents their role allows. Postgres Row Level Security filters every row before the model reads anything.",
         stat="0 leaked secrets across every role in the CI eval gate",
         stack=["Next.js", "pgvector", "RLS", "Groq", "Gemini", "Langfuse"]),
    dict(slug="hirebench", season="AUTUMN", title="HireBench", tag="Applied AI · Voice agent",
         bg1="#FBF3E6", bg2="#F1DDBC", ink="#8A3B12", chip="#F7E6CC", chipb="#E2BE8A", kind="leaf", petals=["#C2410C", "#D97706", "#9A3412"],
         text="A hiring platform with Ava, a live voice AI interviewer who has read your resume. She follows up, corrects and teaches, in English or Hindi, then a coding round runs real code.",
         stat="Replies stream and are spoken sentence by sentence",
         stack=["Next.js", "Neon", "Drizzle", "Groq", "Whisper", "Pyodide"]),
    dict(slug="mira", season="SUMMER", title="MIRA AI Studio", tag="Applied AI · Multi-model",
         bg1="#F1F5EC", bg2="#DAE8CF", ink="#2F5F2F", chip="#E2EED9", chipb="#B5D19F", kind="leaf", petals=["#3F7F4A", "#5E9A3A", "#2F6B3F"],
         text="A chat studio for open models from Groq and NVIDIA. Switch models mid-conversation without losing context, with answers grounded in live web search and sources.",
         stat="Automatic retries and fallback when a model fails",
         stack=["React", "TypeScript", "Groq", "NVIDIA", "Tavily"]),
    dict(slug="phishguard", season="WINTER", title="PhishGuard", tag="Security · Machine learning",
         bg1="#F2F4F7", bg2="#DDE3EA", ink="#34485E", chip="#E6EBF1", chipb="#BCC8D6", kind="flake", petals=["#AFBDCD", "#C5D0DC", "#94A6BA"],
         text="Scores any URL for phishing risk from four independent layers: reputation feeds, about 35 address rules, domain records and a gradient-boosted hostname model.",
         stat="Every verdict explains which layer flagged it",
         stack=["FastAPI", "scikit-learn", "Next.js", "VirusTotal"]),
    dict(slug="technoexpand", season="SPRING", title="TechnoExpand", tag="IoT · Predictive ML",
         bg1="#F3F6EA", bg2="#E0EBC9", ink="#3F6B22", chip="#E8F0D8", chipb="#C2D6A0", kind="leaf", petals=["#7DB34A", "#9CC65B", "#5E9A3A"],
         text="A predictive-maintenance dashboard that classifies machine condition as Healthy, Medium or Fail with a Random Forest and estimates remaining useful life.",
         stat="ESP32 prototype streaming live sensor readings",
         stack=["React", "FastAPI", "scikit-learn", "ESP32"]),
    dict(slug="easeexpense", season="HARVEST", title="EaseExpense", tag="Full-stack product",
         bg1="#F8F0E8", bg2="#EAD5C1", ink="#6E3416", chip="#F1E2D3", chipb="#D6B394", kind="leaf", petals=["#9A3412", "#B45309", "#7C2D12"],
         text="A budgeting app built during my internship at NST: daily spending against category limits, email alerts before you overspend, and monthly PDF statements.",
         stat="AI assistant that suggests where to save",
         stack=["React", "Node.js", "Express", "MongoDB"]),
]

for i, p in enumerate(projects):
    body = "".join(
        f'<text x="36" y="{176 + j * 25}" font-family="{SANS}" font-size="16" fill="{SOFT_INK}">{escape(l)}</text>'
        for j, l in enumerate(wrap(p["text"], 64)[:4])
    )
    shapes = ("flake",) if p["kind"] == "flake" else ("leaf",)
    card = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{escape(p['title'])}: {escape(p['text'])}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p['bg1']}"/><stop offset="1" stop-color="{p['bg2']}"/></linearGradient>
    <clipPath id="c"><rect width="{CW}" height="{CH}" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{CW}" height="{CH}" fill="url(#bg)"/>
    {sprig(CW + 6, 18, p['petals'], p['kind'])}
    {falling(7, 330, 590, -20, CH + 20, p['petals'], shapes=shapes, scale=(0.6, 1.0), dur=(8, 13), opacity=0.75)}
    <text x="36" y="52" font-family="{SANS}" font-size="12" font-weight="700" letter-spacing="3" fill="{p['ink']}" opacity="0.75">{escape(p['season'])}  ·  {escape(p['tag'].upper())}</text>
    <text x="34" y="118" font-family="{SERIF}" font-size="42" font-weight="700" letter-spacing="-0.5" fill="{INK}">{escape(p['title'])}</text>
    <rect x="36" y="134" width="64" height="4" rx="2" fill="{p['ink']}" opacity="0.6"/>
    {body}
    <g transform="translate(46 {CH - 82})"><path d="{LEAF}" fill="{p['petals'][0]}" transform="rotate(40) scale(0.8)"/></g>
    <text x="62" y="{CH - 77}" font-family="{SANS}" font-size="15" font-weight="600" fill="{p['ink']}">{escape(p['stat'])}</text>
    {chips(p['stack'], 36, CH - 56, p['chip'], p['chipb'], p['ink'], CW - 72)}
  </g>
  <rect x="1" y="1" width="{CW - 2}" height="{CH - 2}" rx="21" fill="none" stroke="{p['chipb']}" stroke-width="2"/>
</svg>
"""
    write(f"projects/{p['slug']}.svg", card)


# ── Stack panel: one season per group ────────────────────────────────
groups = [
    ("🌲", "Applied AI & LLMs", "#2E5A3A", "#E4EDDD", "#B9CDAE", ["RAG", "pgvector", "Guardrails", "LLM evals", "Voice agents", "Prompt engineering", "Groq", "Gemini", "Langfuse"]),
    ("🌿", "Machine learning", "#3F6B22", "#E8F0D8", "#C2D6A0", ["Python", "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy"]),
    ("🍂", "Full-stack", "#8A3B12", "#F7E6CC", "#E2BE8A", ["TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Tailwind CSS"]),
    ("🏔️", "Data & shipping", "#34485E", "#E6EBF1", "#BCC8D6", ["PostgreSQL", "Supabase", "Neon", "Drizzle", "MongoDB", "GitHub Actions", "Vercel", "Docker"]),
]
rows, y = [], 84
for icon, label, ink, fill, stroke, items in groups:
    rows.append(f'<text x="44" y="{y + 19}" font-size="18">{icon}</text>'
                f'<text x="76" y="{y + 18}" font-family="{SERIF}" font-size="18" font-weight="700" fill="{ink}">{escape(label)}</text>')
    rows.append(chips(items, 290, y, fill, stroke, ink, 880))
    y += 54
SH = y + 30
stack = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{SH}" viewBox="0 0 1200 {SH}" role="img" aria-label="Tech stack: {escape('; '.join(g[1] + ': ' + ', '.join(g[5]) for g in groups))}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F7F5EE"/><stop offset="1" stop-color="#ECE6D8"/></linearGradient>
    <clipPath id="c"><rect width="1200" height="{SH}" rx="24"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="{SH}" fill="url(#bg)"/>
    {falling(10, 900, 1190, -20, SH + 20, ["#5E9A3A", "#D97706", "#9A3412", "#2F6B3F"], shapes=("leaf",), scale=(0.6, 0.9), dur=(9, 14), opacity=0.6)}
    <text x="44" y="52" font-family="{SERIF}" font-size="26" font-weight="700" fill="{INK}">Field kit</text>
    {''.join(rows)}
  </g>
  <rect x="1" y="1" width="1198" height="{SH - 2}" rx="23" fill="none" stroke="#D8CBB8" stroke-width="2"/>
</svg>
"""
write("stack.svg", stack)
print("ok")
