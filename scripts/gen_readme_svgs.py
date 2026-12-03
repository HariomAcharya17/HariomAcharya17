"""Generates the animated SVGs for the GitHub profile README.

Usage: python3 scripts/gen_readme_svgs.py          (run from the repo root)
Writes assets/{hero,stack,divider,quote}.svg and assets/projects/*.svg.

Theme: Times Square at night. The hero is the square itself: a giant name
billboard framed by chasing marquee bulbs, side screens that cycle through the
projects, a stack "exchange" board, an LED news zipper, the red TKTS steps, a
crowd and taxis. Project cards are neon billboards with an animated pipeline;
the stack panel is an LED board where a lit dot means "used in a featured
project".
SVGs use SMIL animation only: GitHub renders it inside <img>; no JS, no web fonts.
Text that must fit a fixed box uses textLength, so fallback fonts cannot overflow.
"""
import os
import random
from xml.sax.saxutils import escape

OUT = "."
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
DISPLAY = "Impact, 'Haettenschweiler', 'Arial Narrow Bold', 'Arial Black', sans-serif"
MONO = "Menlo, Consolas, 'DejaVu Sans Mono', 'Courier New', monospace"
SERIF = "Georgia, 'Times New Roman', serif"

NIGHT = "#0A0C1C"
PANEL = "#12152C"
LINE = "#2A2F55"
DIM = "#AEB3D6"
TEXT = "#E6E8F5"
PINK, CYAN, YEL, GRN, ORG, VIO, RED = "#FF2E88", "#00E5FF", "#FFD23F", "#39FF88", "#FF8A3D", "#A78BFA", "#FF4D6D"
AMBER = "#FFB020"

random.seed(7)
os.makedirs(f"{OUT}/assets/projects", exist_ok=True)


def write(path, svg):
    with open(f"{OUT}/assets/{path}", "w") as f:
        f.write(svg.strip() + "\n")


def glow_defs(sd=3.2, big=9):
    return (f'<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="{sd}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'<filter id="haze" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{big}"/></filter>')


def cycle(n, i, dur):
    """Discrete opacity cycle: item i of n is visible for dur/n seconds."""
    vals = ";".join("1" if k == i else "0" for k in range(n)) + ";" + ("1" if i == 0 else "0")
    times = ";".join(f"{k / n:.4f}" for k in range(n)) + ";1"
    return f'<animate attributeName="opacity" values="{vals}" keyTimes="{times}" calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'


def blink(dur=1.2, lo=0.25, begin=0.0):
    return f'<animate attributeName="opacity" values="1;{lo};1" dur="{dur}s" begin="{-begin:.2f}s" repeatCount="indefinite"/>'


def bulbs(x0, y0, x1, y1, step=18, r=3.2, color=YEL):
    """Marquee bulbs around a rectangle, chasing in three phases."""
    pts = []
    for x in range(int(x0), int(x1) + 1, step):
        pts += [(x, y0), (x, y1)]
    for y in range(int(y0) + step, int(y1), step):
        pts += [(x0, y), (x1, y)]
    out = []
    for i, (x, y) in enumerate(pts):
        ph = (x // step + y // step) % 3
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}">{blink(0.9, 0.2, ph * 0.3)}</circle>')
    return f'<g filter="url(#glow)">{"".join(out)}</g>'


def ticker(text, x, y, width_px, size, color, speed=70, clip_id="tk", clip=(0, 0, 1200, 40)):
    """Seamless scrolling LED text: two copies of a fixed-length run slide left."""
    L = round(len(text) * size * 0.62)
    cx, cy, cw, ch = clip
    run = (f'<text x="0" y="0" font-family="{MONO}" font-size="{size}" font-weight="700" fill="{color}" '
           f'textLength="{L}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{escape(text)}</text>')
    dur = L / speed
    copies = "".join(f'<g transform="translate({k * L} 0)">{run}</g>' for k in range(max(2, width_px // L + 2)))
    return (f'<clipPath id="{clip_id}"><rect x="{cx}" y="{cy}" width="{cw}" height="{ch}"/></clipPath>'
            f'<g clip-path="url(#{clip_id})"><g transform="translate({x} {y})"><g filter="url(#glow)">{copies}'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{-L} 0" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'</g></g></g>')


# ── Project data (shared by hero, cards and stack board) ─────────────
projects = [
    dict(slug="aegis-rag", title="Aegis RAG", tag="Applied AI · Security", accent=CYAN,
         bill="Role-aware RAG · 0 leaks",
         text="A company AI assistant where each person only gets answers from the documents their role allows. Postgres Row Level Security filters every row before the model reads anything.",
         stat="0 leaked secrets across every role in the CI eval gate",
         flow=["User + role", "RLS filter", "pgvector", "LLM answer", "CI eval gate"],
         stack=["Next.js", "pgvector", "RLS", "Groq", "Gemini", "Langfuse"]),
    dict(slug="hirebench", title="HireBench", tag="Applied AI · Voice agent", accent=ORG,
         bill="Voice AI interviewer",
         text="A hiring platform with Ava, a live voice AI interviewer who has read your resume. She follows up, corrects and teaches, in English or Hindi, then a coding round runs real code.",
         stat="Replies stream and are spoken sentence by sentence",
         flow=["Resume", "Whisper", "Groq LLM", "Ava speaks", "Code round"],
         stack=["Next.js", "Neon", "Drizzle", "Groq", "Whisper", "Pyodide"]),
    dict(slug="mira", title="MIRA AI Studio", tag="Applied AI · Multi-model", accent=VIO,
         bill="Switch models mid-chat",
         text="A chat studio for open models from Groq and NVIDIA. Switch models mid-conversation without losing context, with answers grounded in live web search and sources.",
         stat="Automatic retries and fallback when a model fails",
         flow=["Prompt", "Pick model", "Web search", "Groq / NVIDIA", "Sources"],
         stack=["React", "TypeScript", "Groq", "NVIDIA", "Tavily"]),
    dict(slug="phishguard", title="PhishGuard", tag="Security · Machine learning", accent=RED,
         bill="4-layer URL risk score",
         text="Scores any URL for phishing risk from four independent layers: reputation feeds, about 35 address rules, domain records and a gradient-boosted hostname model.",
         stat="Every verdict explains which layer flagged it",
         flow=["URL", "Feeds", "~35 rules", "Domain", "GBM model", "Verdict"],
         stack=["FastAPI", "scikit-learn", "Next.js", "VirusTotal"]),
    dict(slug="technoexpand", title="TechnoExpand", tag="IoT · Predictive ML", accent=GRN,
         bill="Predict machine failure",
         text="A predictive-maintenance dashboard that classifies machine condition as Healthy, Medium or Fail with a Random Forest and estimates remaining useful life.",
         stat="ESP32 prototype streaming live sensor readings",
         flow=["ESP32", "FastAPI", "Random Forest", "Condition", "Useful life"],
         stack=["React", "FastAPI", "scikit-learn", "ESP32"]),
    dict(slug="easeexpense", title="EaseExpense", tag="Full-stack product", accent=YEL,
         bill="Budgets with AI tips",
         text="A budgeting app built during my internship at NST: daily spending against category limits, email alerts before you overspend, and monthly PDF statements.",
         stat="AI assistant that suggests where to save",
         flow=["Expenses", "Limits", "Email alerts", "PDF statement", "AI tips"],
         stack=["React", "Node.js", "Express", "MongoDB"]),
]

# ── Hero: Times Square at night ──────────────────────────────────────
W, H = 1200, 560


def windows(x0, x1, y0, y1, cols, rows, seed):
    rnd = random.Random(seed)
    out = []
    cw, rh = (x1 - x0) / cols, (y1 - y0) / rows
    for c in range(cols):
        for r in range(rows):
            if rnd.random() < 0.55:
                col = rnd.choice(["#FFE7A8", "#FFD27A", "#9FD8FF", "#FFC2E0"])
                anim = blink(rnd.uniform(3, 7), 0.3, rnd.uniform(0, 5)) if rnd.random() < 0.25 else ""
                out.append(f'<rect x="{x0 + c * cw + cw * 0.22:.1f}" y="{y0 + r * rh + rh * 0.2:.1f}" width="{cw * 0.56:.1f}" height="{rh * 0.5:.1f}" fill="{col}" opacity="0.75">{anim}</rect>')
    return "".join(out)


def screen_box(x, y, w, h, color, rid):
    """A screen panel: dark glass, coloured edge, scanlines."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#07081A"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="none" stroke="{color}" stroke-width="2" opacity="0.9" filter="url(#glow)"/>'
            f'<clipPath id="{rid}"><rect x="{x + 2}" y="{y + 2}" width="{w - 4}" height="{h - 4}" rx="3"/></clipPath>')


# Left top: project billboard cycling through the six projects
NP = len(projects)
proj_slides = []
for i, p in enumerate(projects):
    a = p["accent"]
    proj_slides.append(
        f'<g opacity="{1 if i == 0 else 0}">{cycle(NP, i, NP * 3)}'
        f'<rect x="22" y="72" width="252" height="96" fill="{a}" opacity="0.13"/>'
        f'<text x="34" y="92" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{a}" letter-spacing="2">FEATURED · {i + 1:02d}/{NP:02d}</text>'
        f'<text x="34" y="132" font-family="{DISPLAY}" font-size="34" fill="#FFFFFF" textLength="{min(228, len(p["title"]) * 17)}" lengthAdjust="spacingAndGlyphs">{escape(p["title"].upper())}</text>'
        f'<text x="34" y="156" font-family="{SANS}" font-size="13" font-weight="700" fill="{a}">{escape(p["bill"])}</text></g>')

# Right top: stack exchange board (vertical scroll)
TICK = ["PYTHON", "TYPESCRIPT", "NEXT.JS", "FASTAPI", "PGVECTOR", "GROQ", "LANGFUSE", "PYTORCH"]
rows_ = []
for k, t in enumerate(TICK * 2):
    yy = 108 + k * 22
    spark = " ".join(f"{934 + 150 + j * 9},{yy - 4 - ((k * 7 + j * 5) % 9)}" for j in range(8))
    rows_.append(f'<text x="936" y="{yy}" font-family="{MONO}" font-size="13" font-weight="700" fill="{GRN}">{t}</text>'
                 f'<polyline points="{spark}" fill="none" stroke="{GRN}" stroke-width="1.6" opacity="0.8"/>'
                 f'<text x="1166" y="{yy}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{GRN}">▲</text>')
stock = (f'<g clip-path="url(#sR1b)"><g>{"".join(rows_)}'
         f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-22 * len(TICK)}" dur="{len(TICK) * 1.6}s" repeatCount="indefinite"/></g></g>')

# Tagline lines on the main billboard
TAGS = ["I build LLM pipelines that hold up in production",
        "Retrieval that respects who is asking",
        "Guardrails before and after the model",
        "Evaluations on every release",
        "Voice agents that talk back in real time"]
tag_slides = "".join(
    f'<g opacity="{1 if i == 0 else 0}">{cycle(len(TAGS), i, len(TAGS) * 3.2)}'
    f'<text x="600" y="252" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="600" fill="{YEL}">{escape(t)}</text></g>'
    for i, t in enumerate(TAGS))

# Crowd on the sidewalk
crowd = []
rnd = random.Random(3)
for k in range(70):
    x = rnd.uniform(4, 1196)
    if 410 < x < 790 and rnd.random() < 0.6:
        continue
    s = rnd.uniform(0.85, 1.15)
    col = rnd.choice(["#1B1E3A", "#23264A", "#2A1E3F", "#1E2A3A", "#30224A"])
    rim = rnd.choice([PINK, CYAN, YEL, VIO])
    walk = ""
    if rnd.random() < 0.3:
        d = rnd.choice([-1, 1]) * rnd.uniform(30, 70)
        walk = f'<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;{d:.0f} 0;0 0" dur="{rnd.uniform(9, 16):.1f}s" repeatCount="indefinite"/>'
    crowd.append(f'<g transform="translate({x:.0f} 440) scale({s:.2f})">'
                 f'<rect x="-6" y="-30" width="12" height="24" rx="6" fill="{col}"/><circle cx="0" cy="-35" r="5.2" fill="{col}"/>'
                 f'<path d="M-6 -24 v-2 a6 6 0 0 1 6 -6" stroke="{rim}" stroke-width="1.2" fill="none" opacity="0.7"/>'
                 f'<rect x="-5" y="-8" width="4" height="8" fill="{col}"/><rect x="1" y="-8" width="4" height="8" fill="{col}"/>{walk}</g>')

# People sitting on the red steps
sitters = []
for k in range(18):
    rr = k % 4
    x = 440 + (k * 37) % 320
    y = 352 + rr * 18
    col = random.choice(["#1B1E3A", "#2A1E3F", "#1E2A3A"])
    sitters.append(f'<circle cx="{x}" cy="{y - 9}" r="3.6" fill="{col}"/><rect x="{x - 4}" y="{y - 5}" width="8" height="10" rx="3" fill="{col}"/>')


def taxi(flip=False):
    body = ('<g>'
            '<path d="M-44 0 V-12 Q-44 -16 -38 -17 L-24 -18 L-14 -30 Q-12 -32 -8 -32 H14 Q18 -32 20 -29 L28 -18 L40 -16 Q46 -15 46 -9 V0 Z" fill="#FFC21A"/>'
            '<path d="M-11 -28 H-1 V-19 H-19 Z M2 -28 H13 L19 -19 H2 Z" fill="#1A2B4A" opacity="0.9"/>'
            '<rect x="-30" y="-12" width="60" height="4" fill="#1A1A1A" opacity="0.65"/>'
            '<rect x="-4" y="-38" width="14" height="6" rx="1.5" fill="#FFF6C8"/>'
            '<circle cx="-27" cy="0" r="7.5" fill="#111"/><circle cx="-27" cy="0" r="3" fill="#555"/>'
            '<circle cx="28" cy="0" r="7.5" fill="#111"/><circle cx="28" cy="0" r="3" fill="#555"/>'
            '<circle cx="44" cy="-10" r="2.6" fill="#FFF4B0"/>'
            '<path d="M46 -11 L120 -24 L120 6 Z" fill="#FFF4B0" opacity="0.13"/>'
            '<rect x="-46" y="-12" width="3" height="4" fill="#FF3B3B"/>'
            '</g>')
    return f'<g transform="scale(-1 1)">{body}</g>' if flip else body


def lane(y, flip, dur, begin, scale=1.0):
    x0, x1 = (1350, -150) if flip else (-150, 1350)
    return (f'<g><g transform="scale({scale})">{taxi(flip)}</g>'
            f'<animateTransform attributeName="transform" type="translate" values="{x0} {y};{x1} {y}" dur="{dur}s" begin="{-begin}s" repeatCount="indefinite"/></g>')


stars = "".join(f'<circle cx="{random.uniform(0, 1200):.0f}" cy="{random.uniform(4, 48):.0f}" r="{random.uniform(0.6, 1.4):.1f}" fill="#FFFFFF">{blink(random.uniform(2, 5), 0.2, random.uniform(0, 4))}</circle>' for _ in range(40))

ZIP = ("BREAKING ◆ FINAL-YEAR COMPUTER ENGINEERING STUDENT SHIPS LLM PIPELINES THAT HOLD UP IN PRODUCTION ◆ "
       "AEGIS RAG: ANSWERS ONLY FROM THE DOCUMENTS YOUR ROLE ALLOWS ◆ HIREBENCH: A LIVE VOICE AI INTERVIEWER IN ENGLISH OR HINDI ◆ "
       "MIRA: SWITCH MODELS MID-CONVERSATION ◆ PHISHGUARD: FOUR-LAYER URL RISK SCORING ◆ "
       "NOW BREWING: AI AGENTS · LLM EVALUATION · RETRIEVAL QUALITY ◆ GANDHINAGAR, INDIA ◆ ")

hero = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer, on a giant Times Square billboard at night. Side screens cycle through his projects: Aegis RAG, HireBench, MIRA AI Studio, PhishGuard, TechnoExpand and EaseExpense. An LED news ticker scrolls his headlines while taxis drive past the red steps and the crowd.">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#04050F"/><stop offset="0.6" stop-color="#140F38"/><stop offset="1" stop-color="#2B1350"/></linearGradient>
    <linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#15162A"/><stop offset="1" stop-color="#08090F"/></linearGradient>
    <linearGradient id="bldg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#151836"/><stop offset="1" stop-color="#0C0E22"/></linearGradient>
    <linearGradient id="main" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1A0B33"/><stop offset="0.55" stop-color="#0B0A26"/><stop offset="1" stop-color="#05061A"/></linearGradient>
    <linearGradient id="refl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.9"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>
    <radialGradient id="ball" cx="40%" cy="35%" r="65%"><stop offset="0" stop-color="#FFFFFF"/><stop offset="0.45" stop-color="#9FE8FF"/><stop offset="1" stop-color="#3A4C9A"/></radialGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.3" fill="#000000" opacity="0.28"/></pattern>
    <mask id="reflm"><rect y="440" width="1200" height="120" fill="url(#refl)"/></mask>
    {glow_defs()}
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="26"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#sky)"/>
    {stars}
    <!-- plane -->
    <g><circle r="1.8" fill="#FF5A5A">{blink(1, 0, 0)}</circle><circle cx="-6" r="1.4" fill="#FFFFFF"/>
      <animateTransform attributeName="transform" type="translate" values="-40 22;1240 12" dur="38s" repeatCount="indefinite"/></g>

    <!-- skyline -->
    <rect x="0" y="34" width="170" height="410" fill="url(#bldg)"/><rect x="160" y="54" width="140" height="390" fill="#101331"/>
    <rect x="1030" y="30" width="170" height="414" fill="url(#bldg)"/><rect x="900" y="50" width="140" height="394" fill="#101331"/>
    <rect x="520" y="44" width="160" height="400" fill="#13163A"/>
    <rect x="300" y="86" width="230" height="360" fill="#0F1230"/><rect x="670" y="80" width="230" height="366" fill="#0F1230"/>
    <!-- the ball on its mast -->
    <rect x="598" y="26" width="4" height="20" fill="#8A93C8"/>
    <g transform="translate(600 20)"><circle r="12" fill="url(#ball)" filter="url(#glow)"/>
      <g stroke="#FFFFFF" stroke-width="1" opacity="0.8"><path d="M-17 0 H17 M0 -17 V17"/>
        <animateTransform attributeName="transform" type="rotate" values="0;90" dur="4s" repeatCount="indefinite"/></g>
      <animate attributeName="opacity" values="1;0.75;1" dur="2s" repeatCount="indefinite"/></g>

    <!-- left screens -->
    {screen_box(20, 70, 256, 100, CYAN, "sL1")}
    <g clip-path="url(#sL1)">{"".join(proj_slides)}<rect x="20" y="70" width="256" height="100" fill="url(#scan)"/></g>
    {screen_box(20, 182, 120, 100, ORG, "sL2")}
    <g clip-path="url(#sL2)">
      <rect x="20" y="182" width="120" height="100" fill="#3B1D0E"/>
      <path d="M58 236 H92 L88 266 Q87 270 83 270 H67 Q63 270 62 266 Z" fill="#F5E6D3"/><path d="M92 242 q10 0 10 8 q0 8 -12 8" stroke="#F5E6D3" stroke-width="3.5" fill="none"/>
      {''.join(f'<path d="M{67 + k * 8} 228 q-4 -5 0 -10 q4 -5 0 -10" stroke="#FFE2C0" stroke-width="2" fill="none" stroke-linecap="round" opacity="0"><animate attributeName="opacity" values="0;0.9;0" dur="2.4s" begin="-{k * 0.8:.1f}s" repeatCount="indefinite"/><animateTransform attributeName="transform" type="translate" values="0 4;0 -6" dur="2.4s" begin="-{k * 0.8:.1f}s" repeatCount="indefinite"/></path>' for k in range(3))}
      <text x="80" y="202" text-anchor="middle" font-family="{DISPLAY}" font-size="17" fill="{ORG}" textLength="100" lengthAdjust="spacingAndGlyphs">CODE ON TAP</text>
      <rect x="20" y="182" width="120" height="100" fill="url(#scan)"/></g>
    {screen_box(152, 182, 124, 100, PINK, "sL3")}
    <g clip-path="url(#sL3)">
      <rect x="152" y="182" width="124" height="100" fill="{PINK}" opacity="0.12"/>
      <text x="214" y="206" text-anchor="middle" font-family="{MONO}" font-size="10" font-weight="700" fill="{PINK}" letter-spacing="2">FINAL YEAR</text>
      <text x="214" y="236" text-anchor="middle" font-family="{DISPLAY}" font-size="24" fill="#FFFFFF" textLength="100" lengthAdjust="spacingAndGlyphs">LDRP-ITR</text>
      <text x="214" y="256" text-anchor="middle" font-family="{SANS}" font-size="10.5" font-weight="700" fill="{TEXT}" textLength="104" lengthAdjust="spacingAndGlyphs">Computer Engineering</text>
      <text x="214" y="273" text-anchor="middle" font-family="{SANS}" font-size="10.5" fill="{PINK}">Gandhinagar · India</text>
      <rect x="152" y="182" width="124" height="100" fill="url(#scan)"/></g>

    <!-- right screens -->
    {screen_box(924, 70, 256, 100, GRN, "sR1")}
    <clipPath id="sR1b"><rect x="926" y="92" width="252" height="76"/></clipPath>
    <g clip-path="url(#sR1)">
      <rect x="924" y="70" width="256" height="22" fill="{GRN}" opacity="0.16"/>
      <text x="936" y="86" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{GRN}" letter-spacing="2">STACK EXCHANGE · LIVE</text>
      <circle cx="1166" cy="81" r="4" fill="{GRN}">{blink(1, 0.15)}</circle>
      {stock}
      <rect x="924" y="70" width="256" height="100" fill="url(#scan)"/></g>
    {screen_box(924, 182, 120, 100, VIO, "sR2")}
    <g clip-path="url(#sR2)">
      <rect x="924" y="182" width="120" height="100" fill="{VIO}" opacity="0.14"/>
      <text x="984" y="230" text-anchor="middle" font-family="{DISPLAY}" font-size="36" fill="#FFFFFF" textLength="92" lengthAdjust="spacingAndGlyphs">EVALS</text>
      <text x="984" y="266" text-anchor="middle" font-family="{DISPLAY}" font-size="26" fill="{YEL}" textLength="56" lengthAdjust="spacingAndGlyphs">24/7{blink(1.4, 0.3)}</text>
      <rect x="924" y="182" width="120" height="100" fill="url(#scan)"/></g>
    {screen_box(1056, 182, 124, 100, YEL, "sR3")}
    <g clip-path="url(#sR3)">
      {''.join(f'<rect x="{1068 + k * 13}" y="230" width="9" height="40" fill="{[YEL, ORG, PINK, CYAN, GRN, VIO, YEL, ORG][k]}"><animate attributeName="height" values="{12 + (k * 7) % 25};{34 - (k * 5) % 20};{8 + (k * 3) % 14};{12 + (k * 7) % 25}" dur="{1.1 + k * 0.13:.2f}s" repeatCount="indefinite"/><animate attributeName="y" values="{270 - 12 - (k * 7) % 25};{270 - 34 + (k * 5) % 20};{270 - 8 - (k * 3) % 14};{270 - 12 - (k * 7) % 25}" dur="{1.1 + k * 0.13:.2f}s" repeatCount="indefinite"/></rect>' for k in range(8))}
      <text x="1118" y="212" text-anchor="middle" font-family="{DISPLAY}" font-size="24" fill="{YEL}" textLength="88" lengthAdjust="spacingAndGlyphs">SHIP IT</text>
      <rect x="1056" y="182" width="124" height="100" fill="url(#scan)"/></g>

    <!-- main billboard -->
    <rect x="290" y="58" width="620" height="230" rx="12" fill="#1C1230"/>
    {bulbs(298, 66, 902, 280)}
    <rect x="312" y="80" width="576" height="186" rx="6" fill="url(#main)"/>
    <text x="330" y="102" font-family="{MONO}" font-size="11" font-weight="700" fill="{CYAN}" letter-spacing="3">NOW SHOWING</text>
    <circle cx="828" cy="98" r="4.5" fill="{RED}">{blink(1, 0.15)}</circle>
    <text x="870" y="102" text-anchor="end" font-family="{MONO}" font-size="11" font-weight="700" fill="{RED}" letter-spacing="2">LIVE</text>
    <text x="600" y="172" text-anchor="middle" font-family="{DISPLAY}" font-size="66" fill="{PINK}" textLength="520" lengthAdjust="spacingAndGlyphs" filter="url(#haze)" opacity="0.9">HARIOM ACHARYA</text>
    <text x="600" y="172" text-anchor="middle" font-family="{DISPLAY}" font-size="66" fill="#FFFFFF" textLength="520" lengthAdjust="spacingAndGlyphs">HARIOM ACHARYA<animate attributeName="opacity" values="1;1;0.82;1;1;0.9;1" keyTimes="0;0.6;0.62;0.64;0.9;0.92;1" dur="7s" repeatCount="indefinite"/></text>
    <text x="600" y="206" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="800" fill="{CYAN}" letter-spacing="9" textLength="400" lengthAdjust="spacing" filter="url(#glow)">APPLIED AI ENGINEER</text>
    <rect x="560" y="220" width="80" height="2.5" rx="1.25" fill="{PINK}"/>
    {tag_slides}
    <rect x="312" y="80" width="576" height="186" rx="6" fill="url(#scan)"/>

    <!-- LED news zipper -->
    <rect x="0" y="296" width="1200" height="34" fill="#05050A"/>
    <rect x="0" y="296" width="1200" height="2" fill="{AMBER}" opacity="0.5"/><rect x="0" y="328" width="1200" height="2" fill="{AMBER}" opacity="0.5"/>
    {ticker(ZIP, 0, 320, 1200, 17, AMBER, speed=75, clip_id="zip", clip=(0, 298, 1200, 30))}

    <!-- lower floors -->
    <rect x="0" y="330" width="1200" height="110" fill="#0B0D22"/>
    {windows(0, 300, 338, 410, 10, 4, 11)}{windows(900, 1200, 338, 410, 10, 4, 12)}
    <!-- storefront neon -->
    <g filter="url(#glow)">
      <rect x="318" y="350" width="84" height="30" rx="15" fill="none" stroke="{RED}" stroke-width="2.4"/>
      <text x="360" y="371" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="800" fill="{RED}">OPEN{blink(2.2, 0.2)}</text>
      <rect x="798" y="350" width="84" height="30" rx="6" fill="none" stroke="{CYAN}" stroke-width="2.4"/>
      <text x="840" y="371" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="800" fill="{CYAN}">24 HRS</text>
    </g>
    <!-- red steps -->
    <path d="M420 420 V404 H436 V386 H452 V368 H468 V350 H732 V368 H748 V386 H764 V404 H780 V420 Z" fill="#C8102E"/>
    <path d="M420 420 V404 H436 V386 H452 V368 H468 V350 H732 V368 H748 V386 H764 V404 H780 V420 Z" fill="none" stroke="#FF5A6E" stroke-width="2" filter="url(#glow)"/>
    <path d="M436 404 H764 M452 386 H748 M468 368 H732" stroke="#FF8A99" stroke-width="1.5" opacity="0.7"/>
    {''.join(sitters)}

    <!-- street -->
    <rect x="0" y="440" width="1200" height="120" fill="url(#road)"/>
    <g mask="url(#reflm)" filter="url(#haze)" opacity="0.32">
      <rect x="20" y="440" width="256" height="120" fill="{CYAN}"/><rect x="290" y="440" width="620" height="120" fill="{PINK}"/>
      <rect x="924" y="440" width="256" height="120" fill="{GRN}"/><rect x="420" y="440" width="360" height="60" fill="#C8102E"/>
    </g>
    <rect x="0" y="440" width="1200" height="6" fill="#262842"/>
    {''.join(f'<rect x="{x}" y="500" width="34" height="3" fill="{YEL}" opacity="0.55"/>' for x in range(10, 1200, 70))}
    {lane(486, False, 11, 0)}{lane(486, False, 11, 5.5)}
    {lane(540, True, 9, 2)}{lane(540, True, 9, 6.5)}
    {''.join(crowd)}
  </g>
  <rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="25" fill="none" stroke="#2A2F55" stroke-width="2"/>
</svg>
"""
write("hero.svg", hero)


# ── Divider: a strip of chasing marquee bulbs ────────────────────────
dots = []
for i, x in enumerate(range(12, 1200, 24)):
    if 576 < x < 624:
        continue
    col = [YEL, PINK, CYAN][i % 3]
    dots.append(f'<circle cx="{x}" cy="14" r="3.4" fill="{col}">{blink(1.2, 0.15, (i % 3) * 0.4)}</circle>')
write("divider.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="28" viewBox="0 0 1200 28" role="img" aria-label="">
  <defs>{glow_defs(2.2)}</defs>
  <rect x="0" y="12.5" width="1200" height="3" rx="1.5" fill="#2A2F55" opacity="0.35"/>
  <g filter="url(#glow)">{''.join(dots)}
    <path d="M600 4 L610 14 L600 24 L590 14 Z" fill="{PINK}">{blink(2, 0.5)}</path></g>
</svg>
""")


# ── Project cards: neon billboards with an animated pipeline ─────────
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


def chip_w(it, size=12.5):
    return len(it) * size * 0.64 + 36


def chips(items, x, y, accent, maxw, lit=None, size=12.5):
    """Dark keycap chips with a status dot. lit=None: all dots in the accent colour."""
    out, cx, cy = [], x, y
    for it in items:
        w = chip_w(it, size)
        if cx + w > x + maxw:
            cx, cy = x, cy + 36
        on = lit is None or it in lit
        dot = (f'<circle cx="{cx + 13:.0f}" cy="{cy + 13}" r="3.6" fill="{accent}" filter="url(#glow)">{blink(2.4, 0.45, (len(out) % 5) * 0.4)}</circle>'
               if on else f'<circle cx="{cx + 13:.0f}" cy="{cy + 13}" r="3.4" fill="none" stroke="#4A5080" stroke-width="1.3"/>')
        out.append(f'<rect x="{cx:.0f}" y="{cy}" width="{w:.0f}" height="26" rx="7" fill="{PANEL}" stroke="{accent if on else LINE}" stroke-opacity="{0.75 if on else 1}"/>'
                   f'{dot}<text x="{cx + 24:.0f}" y="{cy + 17.5}" font-family="{SANS}" font-size="{size}" font-weight="600" fill="{TEXT if on else DIM}">{escape(it)}</text>')
        cx += w + 8
    return "".join(out), cy + 26


def pulse(i, n, peak):
    """Opacity keyframes that light node i of n when the travelling dot reaches it."""
    t = i / (n - 1)
    if i == 0:
        return f'values="{peak};0;0" keyTimes="0;0.12;1"'
    if i == n - 1:
        return f'values="0;0;{peak}" keyTimes="0;0.88;1"'
    return f'values="0;0;{peak};0;0" keyTimes="0;{t - 0.1:.3f};{t:.3f};{t + 0.1:.3f};1"'


CW, CH = 600, 420
for idx, p in enumerate(projects):
    a = p["accent"]
    desc = "".join(f'<text x="36" y="{158 + j * 23}" font-family="{SANS}" font-size="15" fill="#C7CBE6">{escape(l)}</text>'
                   for j, l in enumerate(wrap(p["text"], 66)[:4]))
    n = len(p["flow"])
    gap = 14
    nw = (528 - (n - 1) * gap) / n
    fy = 268
    nodes, arrows = [], []
    dur = 4.5
    for i, lab in enumerate(p["flow"]):
        nx = 36 + i * (nw + gap)
        fs = 12 if len(lab) * 7 < nw - 8 else 10.5
        nodes.append(f'<rect x="{nx:.1f}" y="{fy}" width="{nw:.1f}" height="38" rx="8" fill="{PANEL}" stroke="{a}" stroke-opacity="0.55"/>'
                     f'<rect x="{nx:.1f}" y="{fy}" width="{nw:.1f}" height="38" rx="8" fill="{a}" opacity="0"><animate attributeName="opacity" {pulse(i, n, 0.28)} dur="{dur}s" repeatCount="indefinite"/></rect>'
                     f'<text x="{nx + nw / 2:.1f}" y="{fy + 23.5}" text-anchor="middle" font-family="{SANS}" font-size="{fs}" font-weight="700" fill="{TEXT}">{escape(lab)}</text>')
        if i < n - 1:
            ax = nx + nw
            arrows.append(f'<path d="M{ax + 2:.1f} {fy + 19} H{ax + gap - 2:.1f} M{ax + gap - 6:.1f} {fy + 15} L{ax + gap - 2:.1f} {fy + 19} L{ax + gap - 6:.1f} {fy + 23}" stroke="{a}" stroke-width="1.6" fill="none" opacity="0.8"/>')
    x_first, x_last = 36 + nw / 2, 36 + (n - 1) * (nw + gap) + nw / 2
    dot = (f'<circle r="4.5" fill="{a}" filter="url(#glow)"><animateMotion path="M{x_first:.1f} {fy + 38 + 7} H{x_last:.1f}" dur="{dur}s" repeatCount="indefinite"/></circle>')
    # one row of chips: shrink the type until the whole stack fits
    csz = next(z for z in (12.5, 12, 11.5, 11, 10.5) if sum(chip_w(t, z) for t in p["stack"]) + 8 * (len(p["stack"]) - 1) <= CW - 72)
    chip_svg, _ = chips(p["stack"], 36, CH - 50, a, CW - 72, size=csz)
    card = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{escape(p['title'])}: {escape(p['text'])} Pipeline: {escape(' to '.join(p['flow']))}. {escape(p['stat'])}. Stack: {escape(', '.join(p['stack']))}.">
  <defs>
    {glow_defs(2.6, 14)}
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0 H0 V24" fill="none" stroke="#FFFFFF" stroke-opacity="0.035"/></pattern>
    <linearGradient id="top" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a}" stop-opacity="0.22"/><stop offset="1" stop-color="{a}" stop-opacity="0.02"/></linearGradient>
    <clipPath id="c"><rect width="{CW}" height="{CH}" rx="20"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{CW}" height="{CH}" fill="{NIGHT}"/>
    <rect width="{CW}" height="{CH}" fill="url(#grid)"/>
    <circle cx="{CW - 40}" cy="40" r="120" fill="{a}" opacity="0.10" filter="url(#haze)"/>
    <rect width="{CW}" height="46" fill="url(#top)"/>
    <text x="36" y="29" font-family="{MONO}" font-size="12" font-weight="700" fill="{a}" letter-spacing="2">◆ {idx + 1:02d}/{len(projects):02d}  ·  {escape(p['tag'].upper())}</text>
    <rect x="{CW - 124}" y="12" width="96" height="22" rx="11" fill="{PANEL}" stroke="{GRN}" stroke-opacity="0.6"/>
    <circle cx="{CW - 110}" cy="23" r="4" fill="{GRN}" filter="url(#glow)">{blink(1.1, 0.15)}</circle>
    <text x="{CW - 99}" y="27.5" font-family="{MONO}" font-size="11" font-weight="700" fill="{GRN}" letter-spacing="1">LIVE DEMO</text>
    <text x="34" y="100" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="-0.5" fill="{a}" filter="url(#haze)" opacity="0.55">{escape(p['title'])}</text>
    <text x="34" y="100" font-family="{SANS}" font-size="40" font-weight="800" letter-spacing="-0.5" fill="#FFFFFF">{escape(p['title'])}</text>
    <rect x="36" y="116" width="70" height="3.5" rx="1.75" fill="{a}" filter="url(#glow)"/>
    {desc}
    <text x="36" y="258" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{DIM}" letter-spacing="3">HOW IT WORKS</text>
    {''.join(nodes)}{''.join(arrows)}{dot}
    <rect x="36" y="{CH - 98}" width="528" height="34" rx="8" fill="{a}" fill-opacity="0.10" stroke="{a}" stroke-opacity="0.5"/>
    <text x="52" y="{CH - 76}" font-family="{SANS}" font-size="14" font-weight="700" fill="{a}">★</text>
    <text x="72" y="{CH - 76}" font-family="{SANS}" font-size="14" font-weight="600" fill="#FFFFFF">{escape(p['stat'])}</text>
    {chip_svg}
  </g>
  <rect x="1" y="1" width="{CW - 2}" height="{CH - 2}" rx="19" fill="none" stroke="{a}" stroke-width="2"><animate attributeName="stroke-opacity" values="0.35;0.9;0.35" dur="3.2s" repeatCount="indefinite"/></rect>
</svg>
"""
    write(f"projects/{p['slug']}.svg", card)


# ── Stack board: four LED panels; a lit dot = used in a featured project ─
groups = [
    ("AI", "Applied AI & LLMs", PINK, ["RAG", "pgvector", "Guardrails", "LLM evals", "Voice agents", "Prompt engineering", "Groq", "Gemini", "Langfuse"]),
    ("ML", "Machine learning", GRN, ["Python", "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy"]),
    ("FS", "Full-stack", CYAN, ["TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Tailwind CSS"]),
    ("OPS", "Data & shipping", YEL, ["PostgreSQL", "Supabase", "Neon", "Drizzle", "MongoDB", "GitHub Actions", "Vercel", "Docker"]),
]
# Shipped = named in a featured project's stack, or what its description shows:
# RAG + LLM evals (Aegis RAG's CI eval gate), voice agents (HireBench), Python (FastAPI and
# scikit-learn projects), PostgreSQL (Aegis RAG's Row Level Security).
shipped = {s for p in projects for s in p["stack"]} | {"RAG", "LLM evals", "Voice agents", "Python", "PostgreSQL"}

PW_, GAPX = 556, 24
panels, heights = [], []
for gi, (code, label, acc, items) in enumerate(groups):
    _, bottom = chips(items, 0, 0, acc, PW_ - 40)
    heights.append(bottom + 78)
row_h = [max(heights[0], heights[1]), max(heights[2], heights[3])]
TOPY = 86
for gi, (code, label, acc, items) in enumerate(groups):
    col, row = gi % 2, gi // 2
    px = 32 + col * (PW_ + GAPX)
    py = TOPY + (0 if row == 0 else row_h[0] + 20)
    ph = row_h[row]
    n_on = sum(1 for it in items if it in shipped)
    chip_svg, _ = chips(items, px + 20, py + 60, acc, PW_ - 40, lit=shipped)
    iw = 30 + len(code) * 9
    panels.append(
        f'<rect x="{px}" y="{py}" width="{PW_}" height="{ph}" rx="14" fill="#0E1126" stroke="{acc}" stroke-opacity="0.45"/>'
        f'<rect x="{px}" y="{py}" width="{PW_}" height="44" rx="14" fill="{acc}" fill-opacity="0.10"/>'
        f'<rect x="{px + 16}" y="{py + 11}" width="{iw}" height="22" rx="6" fill="{acc}" fill-opacity="0.18" stroke="{acc}"/>'
        f'<text x="{px + 16 + iw / 2}" y="{py + 26.5}" text-anchor="middle" font-family="{MONO}" font-size="12" font-weight="700" fill="{acc}">{code}</text>'
        f'<text x="{px + 28 + iw}" y="{py + 28}" font-family="{SANS}" font-size="17" font-weight="800" fill="#FFFFFF">{escape(label)}</text>'
        f'<text x="{px + PW_ - 16}" y="{py + 27}" text-anchor="end" font-family="{MONO}" font-size="11" font-weight="700" fill="{DIM}">{n_on}/{len(items)} SHIPPED</text>'
        f'{chip_svg}')
SH = TOPY + row_h[0] + 20 + row_h[1] + 70
all_tools = "  ◆  ".join(it.upper() for g in groups for it in g[3]) + "  ◆  "
stack = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{SH}" viewBox="0 0 1200 {SH}" role="img" aria-label="Tech stack. {escape('; '.join(g[1] + ': ' + ', '.join(g[3]) for g in groups))}. A lit dot marks tools used in a featured project.">
  <defs>
    {glow_defs(2.4, 16)}
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0 H0 V24" fill="none" stroke="#FFFFFF" stroke-opacity="0.035"/></pattern>
    <clipPath id="c"><rect width="1200" height="{SH}" rx="24"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="{SH}" fill="{NIGHT}"/>
    <rect width="1200" height="{SH}" fill="url(#grid)"/>
    <circle cx="80" cy="0" r="160" fill="{PINK}" opacity="0.10" filter="url(#haze)"/>
    <circle cx="1120" cy="{SH}" r="180" fill="{CYAN}" opacity="0.08" filter="url(#haze)"/>
    <text x="34" y="54" font-family="{DISPLAY}" font-size="30" fill="{PINK}" filter="url(#haze)" opacity="0.6" textLength="250" lengthAdjust="spacingAndGlyphs">THE STACK BOARD</text>
    <text x="34" y="54" font-family="{DISPLAY}" font-size="30" fill="#FFFFFF" textLength="250" lengthAdjust="spacingAndGlyphs">THE STACK BOARD</text>
    <circle cx="806" cy="44" r="4.5" fill="{YEL}" filter="url(#glow)">{blink(2, 0.4)}</circle>
    <text x="818" y="48.5" font-family="{MONO}" font-size="12" font-weight="700" fill="{TEXT}">used in a featured project</text>
    <circle cx="1048" cy="44" r="4.3" fill="none" stroke="#4A5080" stroke-width="1.3"/>
    <text x="1060" y="48.5" font-family="{MONO}" font-size="12" font-weight="700" fill="{DIM}">also in my kit</text>
    {''.join(panels)}
    <rect x="0" y="{SH - 44}" width="1200" height="44" fill="#05050A"/>
    <rect x="0" y="{SH - 44}" width="1200" height="2" fill="{AMBER}" opacity="0.45"/>
    {ticker(all_tools, 0, SH - 16, 1200, 15, AMBER, speed=60, clip_id="tk", clip=(0, SH - 42, 1200, 42))}
  </g>
  <rect x="1" y="1" width="1198" height="{SH - 2}" rx="23" fill="none" stroke="#2A2F55" stroke-width="2"/>
</svg>
"""
write("stack.svg", stack)


# ── Quote: a neon sign on a brick wall ───────────────────────────────
bricks = "".join(
    f'<rect x="{(c * 80 + (40 if r % 2 else 0)) - 40}" y="{r * 26}" width="78" height="24" rx="2" fill="#1A1020" stroke="#120A17"/>'
    for r in range(7) for c in range(17))
write("quote.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="170" viewBox="0 0 1200 170" role="img" aria-label="Push first. Ask forgiveness in the PR.">
  <defs>
    {glow_defs(3, 12)}
    <clipPath id="c"><rect width="1200" height="170" rx="24"/></clipPath>
    <radialGradient id="v" cx="50%" cy="50%" r="60%"><stop offset="0" stop-color="#000000" stop-opacity="0"/><stop offset="1" stop-color="#000000" stop-opacity="0.65"/></radialGradient>
  </defs>
  <g clip-path="url(#c)">
    <rect width="1200" height="170" fill="#0C0710"/>{bricks}
    <ellipse cx="600" cy="88" rx="470" ry="70" fill="{PINK}" opacity="0.14" filter="url(#haze)"/>
    <rect width="1200" height="170" fill="url(#v)"/>
    <rect x="150" y="34" width="900" height="104" rx="52" fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)" opacity="0.85"/>
    <text x="600" y="102" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="44" fill="{PINK}" textLength="760" lengthAdjust="spacingAndGlyphs" filter="url(#haze)" opacity="0.8">Push first. Ask forgiveness in the PR.</text>
    <text x="600" y="102" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-weight="700" font-size="44" fill="#FFE3F0" textLength="760" lengthAdjust="spacingAndGlyphs" filter="url(#glow)">Push first. <tspan fill="#FFE3F0">Ask forgiveness<animate attributeName="opacity" values="1;1;0.2;1;0.35;1;1" keyTimes="0;0.7;0.72;0.74;0.76;0.78;1" dur="6s" repeatCount="indefinite"/></tspan> in the PR.</text>
  </g>
  <rect x="1" y="1" width="1198" height="168" rx="23" fill="none" stroke="#2A2F55" stroke-width="2"/>
</svg>
""")
print("ok")
