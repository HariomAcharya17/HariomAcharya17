"""Generates the seasonal, animated SVGs for the GitHub profile README.

Usage: python3 scripts/gen_readme_svgs.py          (run from the repo root)
Writes assets/{hero,stack,divider}.svg and assets/projects/*.svg.

Theme: warm paper backgrounds, serif type, and the four seasons. The hero's tree
cycles spring blossom, summer green, autumn orange and winter frost while petals
and leaves drift down. Each project card has its own season.
SVGs use SMIL animation only: GitHub renders it inside <img>; no JS, no web fonts.
"""
import os
import random
from xml.sax.saxutils import escape

OUT = "."
SERIF = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
INK = "#3B2A20"
SOFT_INK = "#6B5646"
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
    sky_top="#FBD5E5;#CFE6FA;#F9D9B0;#DDE5EF;#FBD5E5",
    sky_mid="#FFF1F5;#EAF6FF;#FFEBD2;#F2F5F9;#FFF1F5",
    sky_bot="#FFF8F0;#F3FBF1;#FFF5E8;#FAFBFD;#FFF8F0",
    canopy_a="#F9A8C9;#5FB86A;#E8772E;#E3E9F1;#F9A8C9",
    canopy_b="#FBC4DA;#7BC97F;#F2A33A;#F1F4F8;#FBC4DA",
    canopy_c="#F48FB6;#4CA45A;#D9532B;#CFD8E3;#F48FB6",
    hill="#BFE3A5;#9ED48A;#E7C590;#EEF2F6;#BFE3A5",
    hill2="#A9D88F;#86C474;#D9AE72;#E2E8EF;#A9D88F",
    accent="#D9467A;#2F8F46;#C2410C;#5B7590;#D9467A",
)


def anim_fill(values, dur=24):
    return f'<animate attributeName="fill" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


def anim_stop(values, dur=24):
    return f'<animate attributeName="stop-color" values="{values}" dur="{dur}s" repeatCount="indefinite"/>'


# ── Hero ─────────────────────────────────────────────────────────────
W, H = 1200, 440
tx, ty = 1030, 330  # tree base
canopy = []
for _ in range(46):
    a = random.uniform(0, 6.283)
    r = random.uniform(0, 1) ** 0.6
    cx = tx + r * 118 * __import__("math").cos(a)
    cy = 175 + r * 88 * __import__("math").sin(a)
    rad = random.uniform(16, 30)
    key = random.choice(["canopy_a", "canopy_b", "canopy_c"])
    canopy.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{rad:.0f}" fill="{SEASON[key].split(";")[0]}" opacity="0.92">{anim_fill(SEASON[key])}</circle>')

season_words = ["spring", "summer", "autumn", "winter"]
season_cols = ["#D9467A", "#2F8F46", "#C2410C", "#5B7590"]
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

hero = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer. A tree cycles through the four seasons as petals and leaves drift down.">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#FBD5E5">{anim_stop(SEASON['sky_top'])}</stop>
      <stop offset="0.55" stop-color="#FFF1F5">{anim_stop(SEASON['sky_mid'])}</stop>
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
    <circle cx="860" cy="80" r="120" fill="url(#sun)"><animate attributeName="r" values="110;125;110" dur="8s" repeatCount="indefinite"/></circle>

    <!-- distant hills -->
    <path d="M0 360 C 180 300, 340 330, 520 312 C 700 294, 860 340, 1200 300 L1200 440 L0 440 Z" fill="#A9D88F" opacity="0.55">{anim_fill(SEASON['hill2'])}</path>
    <path d="M0 392 C 220 350, 420 380, 640 366 C 860 352, 1010 390, 1200 370 L1200 440 L0 440 Z" fill="#BFE3A5">{anim_fill(SEASON['hill'])}</path>

    <!-- the tree -->
    <g>
      <animateTransform attributeName="transform" type="rotate" values="-0.6 {tx} {ty};0.6 {tx} {ty};-0.6 {tx} {ty}" dur="7s" repeatCount="indefinite"/>
      <path d="M{tx - 14} {ty + 40} C {tx - 10} {ty - 40}, {tx - 6} {ty - 90}, {tx - 2} 200 L{tx + 10} 200 C {tx + 10} {ty - 90}, {tx + 14} {ty - 40}, {tx + 20} {ty + 40} Z" fill="#7A5235"/>
      <path d="M{tx} 250 C {tx - 30} 225, {tx - 70} 215, {tx - 95} 200" stroke="#7A5235" stroke-width="9" fill="none" stroke-linecap="round"/>
      <path d="M{tx + 4} 235 C {tx + 40} 210, {tx + 80} 205, {tx + 105} 188" stroke="#7A5235" stroke-width="8" fill="none" stroke-linecap="round"/>
      <path d="M{tx + 2} 215 C {tx + 6} 185, {tx - 10} 160, {tx - 20} 140" stroke="#7A5235" stroke-width="7" fill="none" stroke-linecap="round"/>
      {''.join(canopy)}
    </g>

    <!-- text -->
    <text x="70" y="100" font-family="{SANS}" font-size="15" letter-spacing="5" fill="{SOFT_INK}">APPLIED AI ENGINEER</text>
    <text x="66" y="182" font-family="{SERIF}" font-size="78" font-style="italic" font-weight="700" fill="{INK}">Hariom Acharya</text>
    <rect x="72" y="204" width="300" height="5" rx="2.5" fill="#D9467A">{anim_fill(SEASON['accent'])}</rect>
    <text x="72" y="252" font-family="{SERIF}" font-size="26" fill="{INK}">I build LLM pipelines that grow, carefully, into</text>
    <text x="72" y="286" font-family="{SERIF}" font-size="26" fill="{INK}">products people can trust.</text>
    <text x="72" y="330" font-family="{SANS}" font-size="16" fill="{SOFT_INK}">RAG  ·  guardrails  ·  evaluations  ·  voice agents  ·  full-stack apps</text>
    <text x="72" y="400" font-family="{SERIF}" font-size="17" font-style="italic">{''.join(words)}</text>

    {falling(26, 20, 1180, -30, 470, [SEASON['canopy_a'], SEASON['canopy_b'], SEASON['canopy_c']], shapes=("petal", "leaf"), dur=(10, 18))}
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="#E9DCCB" stroke-width="2"/>
</svg>
"""
write("hero.svg", hero)


# ── Divider: a leafy vine ────────────────────────────────────────────
vine_leaves = []
for i in range(22):
    x = 30 + i * 52
    y = 20 + (8 if i % 2 else -8)
    col = ["#F48FB6", "#7BC97F", "#F2A33A", "#E8772E", "#9FC8E8"][i % 5]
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
        elif kind == "flake":
            parts.append(f'<g transform="translate({sx} {sy})"><circle r="6" fill="{col}"/><path d="{FLAKE}" stroke="#ffffff" stroke-width="1.4" stroke-linecap="round"/></g>')
        else:
            parts.append(f'<g transform="translate({sx} {sy}) rotate({(i * 47) % 90 - 45})"><path d="{LEAF}" fill="{col}">'
                         f'<animateTransform attributeName="transform" type="rotate" values="-10;10;-10" dur="{2.8 + i * 0.3:.1f}s" repeatCount="indefinite"/></path></g>')
    return "".join(parts)


CW, CH = 600, 370
projects = [
    dict(slug="aegis-rag", season="SPRING", title="Aegis RAG", tag="Applied AI · Security",
         bg1="#FFF1F6", bg2="#FFE1EC", ink="#9D1F52", chip="#FCE7F0", chipb="#F7C6DA", kind="blossom", petals=["#F9A8C9", "#FBC4DA", "#F48FB6"],
         text="A company AI assistant where each person only gets answers from the documents their role allows. Postgres Row Level Security filters every row before the model reads anything.",
         stat="0 leaked secrets across every role in the CI eval gate",
         stack=["Next.js", "pgvector", "RLS", "Groq", "Gemini", "Langfuse"]),
    dict(slug="hirebench", season="AUTUMN", title="HireBench", tag="Applied AI · Voice agent",
         bg1="#FFF6EA", bg2="#FDE3C3", ink="#9A3412", chip="#FFEDD5", chipb="#F9C98E", kind="leaf", petals=["#E8772E", "#F2A33A", "#D9532B"],
         text="A hiring platform with Ava, a live voice AI interviewer who has read your resume. She follows up, corrects and teaches, in English or Hindi, then a coding round runs real code.",
         stat="Replies stream and are spoken sentence by sentence",
         stack=["Next.js", "Neon", "Drizzle", "Groq", "Whisper", "Pyodide"]),
    dict(slug="mira", season="SUMMER", title="MIRA AI Studio", tag="Applied AI · Multi-model",
         bg1="#F2FBEF", bg2="#DDF2D6", ink="#256D35", chip="#E5F6E0", chipb="#B6E0A8", kind="leaf", petals=["#5FB86A", "#7BC97F", "#4CA45A"],
         text="A chat studio for open models from Groq and NVIDIA. Switch models mid-conversation without losing context, with answers grounded in live web search and sources.",
         stat="Automatic retries and fallback when a model fails",
         stack=["React", "TypeScript", "Groq", "NVIDIA", "Tavily"]),
    dict(slug="phishguard", season="WINTER", title="PhishGuard", tag="Security · Machine learning",
         bg1="#F5F7FB", bg2="#E3E9F3", ink="#3E5878", chip="#EAF0F7", chipb="#C7D3E3", kind="flake", petals=["#C9D7EA", "#B4C6DE", "#DCE6F2"],
         text="Scores any URL for phishing risk from four independent layers: reputation feeds, about 35 address rules, domain records and a gradient-boosted hostname model.",
         stat="Every verdict explains which layer flagged it",
         stack=["FastAPI", "scikit-learn", "Next.js", "VirusTotal"]),
    dict(slug="technoexpand", season="EARLY SPRING", title="TechnoExpand", tag="IoT · Predictive ML",
         bg1="#F1F8F7", bg2="#D9EFEA", ink="#1F6B5E", chip="#E0F2EE", chipb="#A9DACF", kind="leaf", petals=["#8BD3C1", "#A7E0B5", "#6CC3A8"],
         text="A predictive-maintenance dashboard that classifies machine condition as Healthy, Medium or Fail with a Random Forest and estimates remaining useful life.",
         stat="ESP32 prototype streaming live sensor readings",
         stack=["React", "FastAPI", "scikit-learn", "ESP32"]),
    dict(slug="easeexpense", season="LATE AUTUMN", title="EaseExpense", tag="Full-stack product",
         bg1="#FFF3EE", bg2="#F9D9CC", ink="#8C2F1B", chip="#FCE4DA", chipb="#EFB7A2", kind="leaf", petals=["#C2410C", "#B45309", "#DC6B3A"],
         text="A budgeting app built during my internship at NST: daily spending against category limits, email alerts before you overspend, and monthly PDF statements.",
         stat="AI assistant that suggests where to save",
         stack=["React", "Node.js", "Express", "MongoDB"]),
]

for i, p in enumerate(projects):
    body = "".join(
        f'<text x="36" y="{176 + j * 25}" font-family="{SANS}" font-size="16" fill="{SOFT_INK}">{escape(l)}</text>'
        for j, l in enumerate(wrap(p["text"], 64)[:4])
    )
    shapes = ("flake",) if p["kind"] == "flake" else (("petal",) if p["kind"] == "blossom" else ("leaf",))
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
    <text x="34" y="118" font-family="{SERIF}" font-size="44" font-style="italic" font-weight="700" fill="{INK}">{escape(p['title'])}</text>
    <rect x="36" y="134" width="64" height="4" rx="2" fill="{p['ink']}" opacity="0.6"/>
    {body}
    <g transform="translate(46 {CH - 82})"><path d="{LEAF}" fill="{p['petals'][0]}" transform="rotate(40) scale(0.8)"/></g>
    <text x="62" y="{CH - 77}" font-family="{SERIF}" font-size="16" font-style="italic" fill="{p['ink']}">{escape(p['stat'])}</text>
    {chips(p['stack'], 36, CH - 56, p['chip'], p['chipb'], p['ink'], CW - 72)}
  </g>
  <rect x="1" y="1" width="{CW - 2}" height="{CH - 2}" rx="21" fill="none" stroke="{p['chipb']}" stroke-width="2"/>
</svg>
"""
    write(f"projects/{p['slug']}.svg", card)


# ── Stack panel: one season per group ────────────────────────────────
groups = [
    ("🌸", "Applied AI & LLMs", "#9D1F52", "#FCE7F0", "#F7C6DA", ["RAG", "pgvector", "Guardrails", "LLM evals", "Voice agents", "Prompt engineering", "Groq", "Gemini", "Langfuse"]),
    ("🌿", "Machine learning", "#256D35", "#E5F6E0", "#B6E0A8", ["Python", "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy"]),
    ("🍂", "Full-stack", "#9A3412", "#FFEDD5", "#F9C98E", ["TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Tailwind CSS"]),
    ("❄️", "Data & shipping", "#3E5878", "#EAF0F7", "#C7D3E3", ["PostgreSQL", "Supabase", "Neon", "Drizzle", "MongoDB", "GitHub Actions", "Vercel", "Docker"]),
]
rows, y = [], 84
for icon, label, ink, fill, stroke, items in groups:
    rows.append(f'<text x="44" y="{y + 19}" font-size="18">{icon}</text>'
                f'<text x="76" y="{y + 18}" font-family="{SERIF}" font-size="18" font-style="italic" font-weight="700" fill="{ink}">{escape(label)}</text>')
    rows.append(chips(items, 290, y, fill, stroke, ink, 880))
    y += 54
SH = y + 30
stack = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{SH}" viewBox="0 0 1200 {SH}" role="img" aria-label="Tech stack: {escape('; '.join(g[1] + ': ' + ', '.join(g[5]) for g in groups))}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFBF5"/><stop offset="1" stop-color="#FBF0E2"/></linearGradient>
    <clipPath id="c"><rect width="1200" height="{SH}" rx="24"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="{SH}" fill="url(#bg)"/>
    {falling(10, 900, 1190, -20, SH + 20, ["#F9A8C9", "#7BC97F", "#F2A33A", "#E8772E"], shapes=("petal", "leaf"), scale=(0.6, 0.9), dur=(9, 14), opacity=0.6)}
    <text x="44" y="52" font-family="{SERIF}" font-size="26" font-style="italic" font-weight="700" fill="{INK}">What I grow things with</text>
    {''.join(rows)}
  </g>
  <rect x="1" y="1" width="1198" height="{SH - 2}" rx="23" fill="none" stroke="#E9DCCB" stroke-width="2"/>
</svg>
"""
write("stack.svg", stack)
print("ok")
