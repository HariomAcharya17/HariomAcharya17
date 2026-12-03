"""Generates the animated SVGs for the GitHub profile README.

Usage: python3 scripts/gen_readme_svgs.py          (run from the repo root)
Writes assets/{hero,stack,divider,quote}.svg and assets/projects/*.svg.

Theme: Times Square at night. The hero is the square itself: a giant name
billboard framed by chasing marquee bulbs, side screens that cycle through the
projects, a stack "exchange" board, an LED news zipper, the red TKTS steps, a
crowd and taxis. Project cards are Broadway show posters framed by marquee
bulbs, each with a gold title, a tagline and an animated story scene: Aegis RAG
a castle gate that admits one visitor and turns another away, Research Desk
the project's own poster art under a sweeping reading lamp, HireBench Ava
interviewing on a stage, MIRA a lighthouse whose beam changes colour, PhishGuard
a fish that refuses a baited email, TechnoExpand a watermill with a beating
heart, EaseExpense a piggy bank catching coins;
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
    dict(slug="research-desk", title="Research Desk", tag="Applied AI · Research", accent=GRN, tl=466,
         bill="Papers, gaps & citations",
         text="An AI research assistant: describe an idea and it searches 10+ scholarly databases, ranks and explains the closest papers, finds research gaps and builds verified references.",
         stat="Every summary point links to the passage it came from",
         flow=["Idea", "10+ databases", "BM25 + AI rank", "Explain", "Cite"],
         stack=["Next.js", "Groq", "OpenAlex", "arXiv", "Transformers.js"]),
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


# Left top: project billboard cycling through the projects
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
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer, on a giant Times Square billboard at night. Side screens cycle through his projects: Aegis RAG, Research Desk, HireBench, MIRA AI Studio, PhishGuard, TechnoExpand and EaseExpense. An LED news ticker scrolls his headlines while taxis drive past the red steps and the crowd.">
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


# ── Project cards: Broadway show posters with an animated story scene ─
# Each scene is drawn in a 520 x 270 box (clipped to an arch) and placed on the poster.
import math

GOLD, GOLD_L, CREAM = "#E9B949", "#FFE7A3", "#FFF1D6"
ARCH = "M0 270 V100 Q0 0 100 0 H420 Q520 0 520 100 V270 Z"


def figure(color, skin="#F1C7A0", hair="#3B2416"):
    """A little person standing on (0, 0), facing the viewer."""
    return (f'<rect x="-8" y="-30" width="16" height="22" rx="7" fill="{color}"/>'
            f'<rect x="-7" y="-10" width="5" height="10" rx="2" fill="#2B2340"/><rect x="2" y="-10" width="5" height="10" rx="2" fill="#2B2340"/>'
            f'<circle cy="-38" r="8" fill="{skin}"/><path d="M-8 -40 Q0 -50 8 -40 Q4 -45 0 -44 Q-4 -45 -8 -40 Z" fill="{hair}"/>'
            f'<circle cx="0" cy="-22" r="2.6" fill="#FFFFFF" opacity="0.9"/>')


def twinkle_stars(n, w, h, seed):
    r = random.Random(seed)
    return "".join(f'<circle cx="{r.uniform(0, w):.0f}" cy="{r.uniform(0, h):.0f}" r="{r.uniform(0.7, 1.7):.1f}" fill="#FFFFFF">{blink(r.uniform(2, 5), 0.15, r.uniform(0, 4))}</circle>' for _ in range(n))


def scene_aegis():
    crenels = "".join(f'<rect x="{x}" y="108" width="12" height="14" fill="#5B6A9A"/>' for x in range(172, 350, 20))
    portc = "".join(f'<path d="M{x} 140 V252" stroke="#AEB6D8" stroke-width="2.6"/>' for x in range(232, 290, 9)) + \
            "".join(f'<path d="M226 {y} H294" stroke="#AEB6D8" stroke-width="2.6"/>' for y in range(150, 252, 13))
    torch = lambda x: (f'<rect x="{x - 2}" y="196" width="4" height="18" fill="#6B4A2A"/>'
                       f'<path d="M{x} 182 Q{x + 7} 192 {x} 198 Q{x - 7} 192 {x} 182 Z" fill="#FFB347" filter="url(#glow)">'
                                              f'<animate attributeName="opacity" values="1;0.7;1;0.85;1" dur="0.9s" repeatCount="indefinite"/></path>')
    flag = lambda x, d: (f'<path d="M{x} 30 V6" stroke="#D9D3C0" stroke-width="2"/>'
                         f'<path fill="#E9B949"><animate attributeName="d" values="M{x} 7 Q{x + 12} 2 {x + 24} 9 Q{x + 12} 14 {x} 18 Z;M{x} 7 Q{x + 12} 12 {x + 24} 7 Q{x + 12} 20 {x} 18 Z;M{x} 7 Q{x + 12} 2 {x + 24} 9 Q{x + 12} 14 {x} 18 Z" dur="{d}s" repeatCount="indefinite"/></path>')
    return f"""
<defs><linearGradient id="skyA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B1433"/><stop offset="1" stop-color="#4A2F6E"/></linearGradient>
<clipPath id="gateA"><path d="M226 252 V186 Q260 146 294 186 V252 Z"/></clipPath></defs>
<rect width="520" height="270" fill="url(#skyA)"/>{twinkle_stars(30, 520, 120, 5)}
<circle cx="440" cy="52" r="34" fill="#FFF1C9" opacity="0.25" filter="url(#haze)"/><circle cx="440" cy="52" r="20" fill="#FFF1C9"/>
<path d="M0 232 Q130 205 260 226 T520 214 V270 H0 Z" fill="#141C44"/>
<rect x="160" y="120" width="200" height="132" fill="#5B6A9A"/>{crenels}
<path d="M160 150 H360 M160 185 H360 M160 220 H360" stroke="#4C5A88" stroke-width="1.5"/>
<rect x="112" y="78" width="58" height="174" fill="#4C5A88"/><rect x="350" y="78" width="58" height="174" fill="#4C5A88"/>
<path d="M104 80 L141 30 L178 80 Z" fill="#9B2C3E"/><path d="M342 80 L379 30 L416 80 Z" fill="#9B2C3E"/>
{flag(141, 2.2)}{flag(379, 2.6)}
<path d="M134 120 V108 Q141 100 148 108 V120 Z M372 120 V108 Q379 100 386 108 V120 Z" fill="#FFD27A">{blink(3, 0.5)}</path>
<path d="M134 170 V158 Q141 150 148 158 V170 Z M372 170 V158 Q379 150 386 158 V170 Z" fill="#FFD27A">{blink(4, 0.5, 1)}</path>
<path d="M226 252 V186 Q260 146 294 186 V252 Z" fill="#170C24"/>
<g clip-path="url(#gateA)"><g>{portc}<animateTransform attributeName="transform" type="translate" values="0 0;0 -78;0 -78;0 0;0 0" keyTimes="0;0.22;0.55;0.75;1" dur="9s" repeatCount="indefinite"/></g></g>
<path d="M226 252 V186 Q260 146 294 186 V252" fill="none" stroke="#3B466E" stroke-width="5"/>
<path d="M248 122 H272 V136 Q272 148 260 152 Q248 148 248 136 Z" fill="#E9B949"/><circle cx="260" cy="134" r="3.4" fill="#5B3A0A"/><path d="M258.5 136 H261.5 L262.5 144 H257.5 Z" fill="#5B3A0A"/>
{torch(214)}{torch(306)}
<path d="M226 252 H294 L340 270 H180 Z" fill="#2A2440"/>
<g transform="translate(30 262)"><g transform="scale(1.25)">{figure("#3FAE6A")}</g>
  <animateTransform attributeName="transform" type="translate" values="30 262;30 262;255 262;255 262;30 262" keyTimes="0;0.05;0.42;0.95;1" dur="9s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;0.45;0.52;0.96;1" dur="9s" repeatCount="indefinite"/></g>
<g transform="translate(540 262)"><g transform="scale(1.25)">{figure("#C8455A", "#C68A5E", "#1A1A1A")}</g>
  <g opacity="0"><circle cy="-74" r="11" fill="#C8455A"/><rect x="-6" y="-76" width="12" height="4" fill="#FFFFFF"/>
    <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.76;0.79;0.9;0.93;1" dur="9s" repeatCount="indefinite"/></g>
  <animateTransform attributeName="transform" type="translate" values="540 262;540 262;318 262;318 262;540 262" keyTimes="0;0.55;0.76;0.92;1" dur="9s" repeatCount="indefinite"/></g>
"""


def scene_hirebench():
    scallops = "".join(f'<circle cx="{x}" cy="24" r="10" fill="#8E0E24"/>' for x in range(10, 521, 20))
    planks = "".join(f'<path d="M0 {y} H520" stroke="#3E1F0C" stroke-width="1.2"/>' for y in (232, 246, 260))
    phase = lambda i: cycle(3, i, 9)
    def bubble(x, y, w, text, tail_x, i):
        return (f'<g opacity="{1 if i == 0 else 0}">{phase(i)}<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="#FFF8EC"/>'
                f'<path d="M{tail_x - 8} {y + 32} L{tail_x} {y + 46} L{tail_x + 8} {y + 32} Z" fill="#FFF8EC"/>'
                f'<text x="{x + w / 2}" y="{y + 22}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="700" fill="#5A1020">{text}</text></g>')
    cone = lambda x, i_on: (f'<path d="M{x - 18} 30 L{x - 80} 230 H{x + 80} L{x + 18} 30 Z" fill="#FFF3C4" opacity="0.08">'
                            f'<animate attributeName="opacity" values="{";".join("0.22" if k in i_on else "0.06" for k in range(3))};{"0.22" if 0 in i_on else "0.06"}" keyTimes="0;0.3333;0.6667;1" calcMode="discrete" dur="9s" repeatCount="indefinite"/></path>')
    return f"""
<defs><linearGradient id="wallH" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A0812"/><stop offset="1" stop-color="#4E1424"/></linearGradient></defs>
<rect width="520" height="270" fill="url(#wallH)"/>
{cone(170, (0, 2))}{cone(350, (1,))}
<rect y="222" width="520" height="48" fill="#6B3A18"/>{planks}
<ellipse cx="170" cy="230" rx="60" ry="8" fill="#FFF3C4" opacity="0.12"/><ellipse cx="350" cy="230" rx="60" ry="8" fill="#FFF3C4" opacity="0.12"/>
<!-- table with laptop: the coding round -->
<rect x="238" y="196" width="46" height="5" fill="#8A5530"/><rect x="258" y="201" width="6" height="26" fill="#8A5530"/>
<rect x="246" y="178" width="30" height="18" rx="2" fill="#2B2B3A"/><text x="261" y="191" text-anchor="middle" font-family="{SANS}" font-size="10" font-weight="700" fill="#7CE3A1">{{ }}</text>
<!-- Ava, the interviewer -->
<g transform="translate(170 226)">
  <path d="M-22 0 Q-24 -46 0 -50 Q24 -46 22 0 Z" fill="#E9B949"/>
  <circle cy="-66" r="18" fill="#C68A5E"/>
  <path d="M-19 -66 Q-20 -90 0 -88 Q20 -90 19 -66 Q14 -80 0 -80 Q-14 -80 -19 -66 Z" fill="#2A1408"/><circle cx="0" cy="-90" r="8" fill="#2A1408"/>
  <path d="M-20 -66 Q-20 -92 0 -92 Q20 -92 20 -66" fill="none" stroke="#3A3A4A" stroke-width="3"/>
  <rect x="-24" y="-72" width="7" height="12" rx="3" fill="#3A3A4A"/><path d="M-20 -60 Q-16 -52 -6 -54" stroke="#3A3A4A" stroke-width="2" fill="none"/>
  <ellipse cx="-6" cy="-67" rx="2.2" ry="2.4" fill="#2A1408"><animate attributeName="ry" values="2.4;2.4;0.3;2.4" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite"/></ellipse>
  <ellipse cx="7" cy="-67" rx="2.2" ry="2.4" fill="#2A1408"><animate attributeName="ry" values="2.4;2.4;0.3;2.4" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite"/></ellipse>
  <path d="M-6 -58 Q0 -53 6 -58" stroke="#5A2A10" stroke-width="2" fill="none" stroke-linecap="round"/>
  <path d="M18 -40 L34 -58" stroke="#C68A5E" stroke-width="6" stroke-linecap="round"><animateTransform attributeName="transform" type="rotate" values="0 18 -40;-20 18 -40;0 18 -40" dur="1.6s" repeatCount="indefinite"/></path>
</g>
<!-- the candidate, sitting with a resume -->
<g transform="translate(350 226)">
  <path d="M-24 0 V-22 H20 V0 M-24 -22 V-52" stroke="#8A5530" stroke-width="5" fill="none"/>
  <path d="M-16 -22 Q-18 -56 0 -58 Q18 -56 16 -22 Z" fill="#3E6FB8"/>
  <rect x="-12" y="-22" width="9" height="22" rx="3" fill="#2B2340"/><rect x="3" y="-22" width="9" height="22" rx="3" fill="#2B2340"/>
  <circle cy="-72" r="16" fill="#E8B88E"/><path d="M-16 -74 Q-14 -92 0 -90 Q16 -92 16 -74 Q10 -84 0 -84 Q-10 -84 -16 -74 Z" fill="#4A2A14"/>
  <circle cx="-5" cy="-72" r="2" fill="#2A1408"/><circle cx="6" cy="-72" r="2" fill="#2A1408"/><path d="M-5 -64 Q0 -60 5 -64" stroke="#5A2A10" stroke-width="2" fill="none" stroke-linecap="round"/>
  <g transform="rotate(-8)"><rect x="-30" y="-46" width="22" height="28" rx="2" fill="#FFFFFF"/><path d="M-26 -40 H-12 M-26 -34 H-12 M-26 -28 H-16" stroke="#9AA" stroke-width="1.5"/></g>
</g>
{bubble(96, 86, 188, "Hi! I read your resume.", 170, 0)}
{bubble(270, 92, 160, "Great, let's begin!", 350, 1)}
{bubble(96, 86, 188, "Namaste! Hindi mein?", 170, 2)}
<!-- curtains -->
<g><path d="M0 0 H86 Q60 110 92 270 H0 Z" fill="#B3122E"/><path d="M24 0 Q14 130 30 270 M52 0 Q38 120 60 270" stroke="#7E0A20" stroke-width="3" fill="none"/>
  <animateTransform attributeName="transform" type="translate" values="0 0;3 0;0 0" dur="5s" repeatCount="indefinite"/></g>
<g><path d="M520 0 H434 Q460 110 428 270 H520 Z" fill="#B3122E"/><path d="M496 0 Q506 130 490 270 M468 0 Q482 120 460 270" stroke="#7E0A20" stroke-width="3" fill="none"/>
  <animateTransform attributeName="transform" type="translate" values="0 0;-3 0;0 0" dur="5s" repeatCount="indefinite"/></g>
<rect width="520" height="24" fill="#8E0E24"/>{scallops}<rect y="2" width="520" height="3" fill="#E9B949"/>
"""


def scene_research():
    """The project's own poster art, embedded so GitHub's <img> can show it, with a reading-lamp sweep."""
    import base64
    with open(f"{OUT}/assets/projects/research-desk-poster.jpg", "rb") as f:
        data = base64.b64encode(f.read()).decode()
    return f"""
<rect width="520" height="270" fill="#22BB78"/>
<image href="data:image/jpeg;base64,{data}" x="-10" y="0" width="540" height="270" preserveAspectRatio="xMidYMid slice"/>
<path d="M-120 0 H-40 L-110 270 H-190 Z" fill="#FFFFFF" opacity="0.18">
  <animateTransform attributeName="transform" type="translate" values="0 0;0 0;760 0" keyTimes="0;0.55;1" dur="6s" repeatCount="indefinite"/></path>
"""


def scene_mira():
    waves = "".join(
        f'<g><path d="M-80 {y} {" ".join(f"q20 -7 40 0 t40 0" for _ in range(9))}" fill="none" stroke="{c}" stroke-width="2.4" opacity="0.7"/>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;-80 0" dur="{d}s" repeatCount="indefinite"/></g>'
        for y, c, d in ((206, "#3E7BC8", 4), (228, "#2C5FA8", 5.5), (250, "#1E4A8A", 7)))
    return f"""
<defs><linearGradient id="skyM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B0B2E"/><stop offset="1" stop-color="#3A2270"/></linearGradient>
<linearGradient id="seaM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#123A78"/><stop offset="1" stop-color="#061A3A"/></linearGradient>
<linearGradient id="beam" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-opacity="0.85"><animate attributeName="stop-color" values="#FFC56B;#FFC56B;#9CF0C5;#9CF0C5;#C4B5FD;#C4B5FD;#FFC56B" keyTimes="0;0.3;0.34;0.63;0.67;0.96;1" dur="9s" repeatCount="indefinite"/></stop><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient></defs>
<rect width="520" height="270" fill="url(#skyM)"/>{twinkle_stars(40, 520, 170, 9)}
<circle cx="86" cy="54" r="20" fill="#FFF1C9"/><circle cx="96" cy="48" r="18" fill="#191340"/>
<path d="M395 70 L-60 20 L-60 130 Z" fill="url(#beam)">
  <animateTransform attributeName="transform" type="rotate" values="-14 395 70;16 395 70;-14 395 70" dur="9s" repeatCount="indefinite"/></path>
<rect y="192" width="520" height="78" fill="url(#seaM)"/>{waves}
<path d="M330 236 L352 204 L380 198 L420 196 L452 206 L476 238 Z" fill="#241A3A"/><path d="M352 204 L380 198 L392 214 Z" fill="#33284F"/>
<path d="M378 92 H412 L422 202 H368 Z" fill="#F4EEE4"/>
<path d="M375 122 H415 L418 144 H372 Z M371 160 H419 L421 182 H369 Z" fill="#C8314A"/>
<rect x="372" y="84" width="46" height="8" fill="#2B2340"/>
<rect x="381" y="60" width="28" height="24" fill="#FFE08A" filter="url(#glow)"><animate attributeName="opacity" values="1;0.8;1" dur="2s" repeatCount="indefinite"/></rect>
<path d="M376 60 L395 42 L414 60 Z" fill="#C8314A"/>
<rect x="388" y="186" width="14" height="16" rx="2" fill="#2B2340"/>
<path d="M395 205 V262" stroke="#FFE08A" stroke-width="10" opacity="0.18" filter="url(#haze)"/>
<g transform="translate(150 206)"><g>
  <path d="M-34 0 H34 L24 14 H-24 Z" fill="#8A5530"/><path d="M0 0 V-58" stroke="#E9E1D2" stroke-width="2.5"/>
  <path d="M2 -56 Q30 -30 26 -4 H2 Z" fill="#FFF8EC"/><path d="M-2 -46 Q-22 -26 -20 -6 H-2 Z" fill="#E9B949"/>
  <animateTransform attributeName="transform" type="rotate" values="-4;4;-4" dur="3.2s" repeatCount="indefinite"/></g>
  <animateTransform attributeName="transform" type="translate" values="130 206;190 204;130 206" dur="16s" repeatCount="indefinite"/></g>
"""


def scene_phishguard():
    weeds = "".join(f'<path d="M{x} 270 Q{x - 10} 245 {x} 222 Q{x + 10} 200 {x} 180" fill="none" stroke="#2E8B57" stroke-width="5" stroke-linecap="round">'
                    f'<animateTransform attributeName="transform" type="rotate" values="-6 {x} 270;6 {x} 270;-6 {x} 270" dur="{3 + k * 0.6:.1f}s" repeatCount="indefinite"/></path>'
                    for k, x in enumerate((40, 62, 470, 492)))
    bubbles = "".join(f'<circle cx="{x}" cy="260" r="{r}" fill="none" stroke="#BFF3FF" stroke-width="1.4" opacity="0.7">'
                      f'<animate attributeName="cy" values="262;100" dur="{d}s" begin="-{b}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0.8;0" dur="{d}s" begin="-{b}s" repeatCount="indefinite"/></circle>'
                      for x, r, d, b in ((120, 3, 5, 0), (132, 2, 6, 2), (420, 3.5, 5.5, 1), (440, 2, 7, 3), (300, 2.5, 6.5, 4)))
    fish_r = ('<g><ellipse rx="20" ry="12" fill="#FF8A3D"/><path d="M-18 0 L-32 -11 L-32 11 Z" fill="#FF8A3D"/>'
              '<path d="M-4 -11 Q0 0 -4 11 M6 -10 Q10 0 6 10" stroke="#FFFFFF" stroke-width="3" fill="none"/>'
              '<circle cx="12" cy="-3" r="3" fill="#FFFFFF"/><circle cx="13" cy="-3" r="1.6" fill="#1A1A1A"/></g>')
    school = "".join(f'<g opacity="0.55"><path d="M0 0 q8 -5 14 0 q-6 5 -14 0 Z M0 0 l-5 -4 v8 Z" fill="#9FE0F0"/>'
                     f'<animateTransform attributeName="transform" type="translate" values="560 {y};-40 {y}" dur="{d}s" begin="-{b}s" repeatCount="indefinite"/></g>'
                     for y, d, b in ((140, 14, 0), (150, 14, 1), (146, 14, 2.2), (230, 18, 6), (238, 18, 7)))
    return f"""
<defs><linearGradient id="skyP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF9E7A"/><stop offset="1" stop-color="#FFD9A8"/></linearGradient>
<linearGradient id="seaP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1C8A9C"/><stop offset="1" stop-color="#0A3A4F"/></linearGradient></defs>
<rect width="520" height="86" fill="url(#skyP)"/><circle cx="430" cy="84" r="30" fill="#FFE8A8"/>
<rect y="84" width="520" height="186" fill="url(#seaP)"/>
<path d="M0 86 {" ".join("q13 -5 26 0 t26 0" for _ in range(11))}" fill="none" stroke="#BFF3FF" stroke-width="2"><animateTransform attributeName="transform" type="translate" values="0 0;-52 0" dur="3s" repeatCount="indefinite"/></path>
{school}{weeds}{bubbles}
<g><path d="M110 80 H232 L218 98 H124 Z" fill="#8A5530"/><rect x="118" y="76" width="118" height="5" fill="#A8703F"/>
  <g transform="translate(176 76)"><rect x="-8" y="-24" width="16" height="22" rx="6" fill="#E9B949"/><circle cy="-31" r="8" fill="#E8B88E"/>
    <path d="M-12 -34 H12 L8 -40 H-8 Z" fill="#3B2416"/></g>
  <path d="M184 62 L300 22" stroke="#6B4A2A" stroke-width="3" stroke-linecap="round"/>
  <animateTransform attributeName="transform" type="rotate" values="-2 170 90;2 170 90;-2 170 90" dur="3s" repeatCount="indefinite"/></g>
<g><path d="M300 22 V168" stroke="#E9E1D2" stroke-width="1.2"/>
  <path d="M300 168 V178 Q300 188 292 188 Q286 188 286 182" stroke="#D0D4DC" stroke-width="2.6" fill="none" stroke-linecap="round"/>
  <g transform="translate(300 196)"><rect x="-17" y="-2" width="34" height="23" rx="3" fill="#FFF8EC"/><path d="M-17 0 L0 12 L17 0" stroke="#C8455A" stroke-width="2" fill="none"/>
    <text y="33" text-anchor="middle" font-family="{SANS}" font-size="9" font-weight="800" fill="#FFE8A8">"verify now!"</text></g>
  <animateTransform attributeName="transform" type="translate" values="0 0;0 6;0 0" dur="2.8s" repeatCount="indefinite"/></g>
<g opacity="1"><g transform="translate(40 206)">{fish_r}<animateTransform attributeName="transform" type="translate" values="-40 206;240 206;240 206" keyTimes="0;0.4;1" dur="9s" repeatCount="indefinite"/></g>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" dur="9s" repeatCount="indefinite"/></g>
<g opacity="0"><g transform="translate(240 206)"><g transform="scale(-1 1)">{fish_r}</g><animateTransform attributeName="transform" type="translate" values="240 206;240 206;-60 206" keyTimes="0;0.55;1" dur="9s" repeatCount="indefinite"/></g>
  <animate attributeName="opacity" values="0;0;1;1" keyTimes="0;0.5;0.51;1" dur="9s" repeatCount="indefinite"/></g>
<g opacity="0"><circle cx="262" cy="172" r="11" fill="#FFFFFF"/><text x="262" y="177.5" text-anchor="middle" font-family="{SANS}" font-size="15" font-weight="900" fill="#C8455A">!</text>
  <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.4;0.42;0.6;0.62;1" dur="9s" repeatCount="indefinite"/></g>
"""


def scene_technoexpand():
    spokes = "".join(f'<path d="M0 0 L{46 * math.cos(k * math.pi / 4):.1f} {46 * math.sin(k * math.pi / 4):.1f}" stroke="#7A4A2A" stroke-width="4"/>'
                     f'<rect x="{46 * math.cos(k * math.pi / 4) - 7:.1f}" y="{46 * math.sin(k * math.pi / 4) - 7:.1f}" width="14" height="14" fill="#A8703F" transform="rotate({k * 45} {46 * math.cos(k * math.pi / 4):.1f} {46 * math.sin(k * math.pi / 4):.1f})"/>'
                     for k in range(8))
    smoke = "".join(f'<circle cx="358" cy="86" r="7" fill="#E4E0DA" opacity="0"><animate attributeName="cy" values="86;20" dur="4s" begin="-{k * 1.33:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="r" values="6;16" dur="4s" begin="-{k * 1.33:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0.9;0" dur="4s" begin="-{k * 1.33:.2f}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="cx" values="358;372" dur="4s" begin="-{k * 1.33:.2f}s" repeatCount="indefinite"/></circle>' for k in range(3))
    clouds = "".join(f'<g opacity="0.9"><path d="M0 0 a12 12 0 0 1 20 -8 a16 16 0 0 1 30 4 a10 10 0 0 1 4 18 H0 a8 8 0 0 1 0 -14 Z" fill="#FFFFFF"/>'
                     f'<animateTransform attributeName="transform" type="translate" values="{x0} {y};{x0 + 600} {y}" dur="{d}s" begin="-{b}s" repeatCount="indefinite"/></g>'
                     for x0, y, d, b in ((-80, 40, 40, 0), (-80, 70, 55, 25), (-80, 28, 48, 12)))
    rays = "".join(f'<path d="M0 -30 V-40" stroke="#FFC94A" stroke-width="3" stroke-linecap="round" transform="rotate({k * 30})"/>' for k in range(12))
    return f"""
<defs><linearGradient id="skyT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFE3F5"/><stop offset="1" stop-color="#FDF1D6"/></linearGradient></defs>
<rect width="520" height="270" fill="url(#skyT)"/>
<g transform="translate(70 52)"><circle r="22" fill="#FFC94A"/><g>{rays}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="30s" repeatCount="indefinite"/></g></g>
{clouds}
<path d="M0 190 Q120 140 260 176 T520 160 V270 H0 Z" fill="#8BC07A"/>
<path d="M0 230 Q160 200 300 222 T520 212 V270 H0 Z" fill="#5E9A4A"/>
<path d="M520 200 Q470 220 452 250 L446 270 H520 Z" fill="#5DADE2"/>
<path d="M512 206 Q468 226 456 262" stroke="#FFFFFF" stroke-width="2" stroke-dasharray="8 10" fill="none" opacity="0.8"><animate attributeName="stroke-dashoffset" values="0;-36" dur="1.2s" repeatCount="indefinite"/></path>
<rect x="250" y="128" width="130" height="102" fill="#E9D6B4"/><path d="M240 130 L315 76 L390 130 Z" fill="#A0442C"/>
<rect x="350" y="88" width="16" height="30" fill="#7A3A22"/>{smoke}
<rect x="300" y="182" width="30" height="48" rx="3" fill="#7A4A2A"/><rect x="264" y="148" width="24" height="22" fill="#FFE8A8"/><rect x="340" y="148" width="24" height="22" fill="#FFE8A8"/>
<path d="M276 148 V170 M264 159 H288 M352 148 V170 M340 159 H364" stroke="#A0442C" stroke-width="2"/>
<g transform="translate(410 192)"><circle r="46" fill="none" stroke="#7A4A2A" stroke-width="6"/><g>{spokes}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="7s" repeatCount="indefinite"/></g><circle r="8" fill="#5A3418"/></g>
<g transform="translate(220 230)">
  <rect x="-9" y="-34" width="18" height="26" rx="6" fill="#3E6FB8"/><rect x="-6" y="-34" width="12" height="10" fill="#3E6FB8"/>
  <rect x="-8" y="-10" width="6" height="10" fill="#2B2340"/><rect x="2" y="-10" width="6" height="10" fill="#2B2340"/>
  <circle cy="-42" r="8" fill="#C68A5E"/><path d="M-9 -44 Q0 -54 9 -44 Z" fill="#E9B949"/><rect x="-11" y="-45" width="22" height="3" rx="1.5" fill="#E9B949"/>
  <rect x="-22" y="-30" width="12" height="16" rx="1.5" fill="#FFFFFF"/><path d="M-20 -26 H-12 M-20 -22 H-12" stroke="#5E9A4A" stroke-width="1.5"/>
</g>
<g transform="translate(150 66)"><path d="M-46 14 a14 14 0 0 1 10 -24 a20 20 0 0 1 36 -6 a18 18 0 0 1 34 10 a12 12 0 0 1 2 24 H-40 a10 10 0 0 1 -6 -4 Z" fill="#FFFFFF"/>
  <path d="M8 26 L18 40 L22 24" fill="#FFFFFF"/>
  <g transform="translate(-14 10)"><path d="M0 6 C-12 -4 -6 -16 0 -9 C6 -16 12 -4 0 6 Z" fill="#E5484D">
    <animateTransform attributeName="transform" type="scale" values="1;1.25;1;1.15;1" keyTimes="0;0.15;0.3;0.45;1" dur="1.2s" repeatCount="indefinite"/></path></g>
  <polyline points="0,10 8,10 12,2 16,18 20,6 24,10 34,10" fill="none" stroke="#3FAE6A" stroke-width="2.2" stroke-linejoin="round"/></g>
"""


def scene_easeexpense():
    bars = "".join(f'<text x="78" y="{150 + k * 22}" font-family="{SANS}" font-size="10" font-weight="700" fill="#6B4A2A">{lab}</text>'
                   f'<rect x="112" y="{142 + k * 22}" width="60" height="9" rx="4.5" fill="#F2E3C8"/>'
                   f'<rect x="112" y="{142 + k * 22}" width="10" height="9" rx="4.5" fill="{c}"><animate attributeName="width" values="6;{w};{w};6" keyTimes="0;0.6;0.95;1" dur="8s" begin="-{k * 0.5}s" repeatCount="indefinite"/></rect>'
                   for k, (lab, w, c) in enumerate((("Food", 44, "#3FAE6A"), ("Travel", 30, "#3FAE6A"), ("Bills", 58, "#E5484D"))))
    leaves = "".join(f'<path d="M454 196 Q{454 + dx} {150 + dy} {454 + dx * 1.6:.0f} {140 + dy}" stroke="#3E8A4A" stroke-width="7" fill="none" stroke-linecap="round">'
                     f'<animateTransform attributeName="transform" type="rotate" values="-4 454 196;4 454 196;-4 454 196" dur="{3 + k * 0.4:.1f}s" repeatCount="indefinite"/></path>'
                     for k, (dx, dy) in enumerate(((-22, 0), (-6, -18), (14, -6), (24, 10))))
    return f"""
<defs><linearGradient id="wallE" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDE8C8"/><stop offset="1" stop-color="#F3C88F"/></linearGradient></defs>
<rect width="520" height="270" fill="url(#wallE)"/>
<rect x="330" y="26" width="110" height="80" rx="6" fill="#BFE3F5" stroke="#A8703F" stroke-width="6"/><path d="M385 26 V106 M330 66 H440" stroke="#A8703F" stroke-width="4"/>
<rect y="222" width="520" height="48" fill="#8A5A35"/><rect y="218" width="520" height="8" fill="#A8703F"/>
<g><rect x="66" y="112" width="118" height="104" rx="6" fill="#FFF8EC" stroke="#D9B98A" stroke-width="2"/>
  <text x="125" y="132" text-anchor="middle" font-family="{SERIF}" font-size="13" font-weight="700" fill="#6B4A2A">Budget</text>{bars}</g>
<g opacity="0"><g><rect x="-13" y="-9" width="26" height="18" rx="2" fill="#FFFFFF" stroke="#E5484D" stroke-width="1.6"/><path d="M-13 -9 L0 2 L13 -9" stroke="#E5484D" stroke-width="1.6" fill="none"/>
  <animateTransform attributeName="transform" type="translate" values="170 150;230 70" keyTimes="0;1" dur="8s" repeatCount="indefinite"/></g>
  <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.58;0.62;0.85;1" dur="8s" repeatCount="indefinite"/></g>
<g><g transform="translate(280 172)">
  <ellipse rx="78" ry="56" fill="#F7A1B5"/><ellipse cx="-10" cy="-8" rx="54" ry="34" fill="#FFC2D1" opacity="0.5"/>
  <path d="M28 -48 L42 -70 L50 -42 Z M-6 -54 L2 -76 L14 -50 Z" fill="#F28AA4"/>
  <ellipse cx="74" cy="4" rx="18" ry="15" fill="#F27E9A"/><ellipse cx="69" cy="3" rx="3" ry="5" fill="#B04A64"/><ellipse cx="80" cy="3" rx="3" ry="5" fill="#B04A64"/>
  <ellipse cx="40" cy="-18" rx="4" ry="5" fill="#3A1A24"><animate attributeName="ry" values="5;5;0.6;5" keyTimes="0;0.9;0.95;1" dur="4s" repeatCount="indefinite"/></ellipse>
  <rect x="-20" y="-58" width="40" height="7" rx="3.5" fill="#B04A64"/>
  <rect x="-54" y="40" width="18" height="22" rx="6" fill="#F28AA4"/><rect x="-20" y="44" width="18" height="20" rx="6" fill="#F28AA4"/><rect x="24" y="44" width="18" height="20" rx="6" fill="#F28AA4"/><rect x="50" y="38" width="18" height="22" rx="6" fill="#F28AA4"/>
  <path d="M-78 -6 q-14 -6 -8 -16 q8 -4 6 6" stroke="#F28AA4" stroke-width="4" fill="none" stroke-linecap="round"/>
</g><animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -7;0 0;0 0" keyTimes="0;0.5;0.62;0.75;1" dur="2s" repeatCount="indefinite"/></g>
<g><circle r="11" fill="#FFD23F" stroke="#B8860B" stroke-width="2"/><text y="4.5" text-anchor="middle" font-family="{SANS}" font-size="13" font-weight="900" fill="#8A6200">₹</text>
  <animateTransform attributeName="transform" type="translate" values="280 -20;280 112;280 112" keyTimes="0;0.5;1" dur="2s" repeatCount="indefinite"/>
  <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.52;1" dur="2s" repeatCount="indefinite"/></g>
<rect x="436" y="196" width="36" height="26" rx="4" fill="#C8643A"/>{leaves}
"""


SHOWS = {
    "aegis-rag": dict(scene=scene_aegis, bg=("#0E1A3A", "#24356F"), line="Every answer knows who is asking."),
    "research-desk": dict(scene=scene_research, bg=("#0B3324", "#17654A"), line="Every source found. Every quote checked."),
    "hirebench": dict(scene=scene_hirebench, bg=("#3E0A18", "#7A1A2E"), line="The interviewer who read your resume."),
    "mira": dict(scene=scene_mira, bg=("#1A0F40", "#3D2280"), line="Change the model. Keep the conversation."),
    "phishguard": dict(scene=scene_phishguard, bg=("#06303A", "#0F5A66"), line="Four layers between you and the bait."),
    "technoexpand": dict(scene=scene_technoexpand, bg=("#0F2E1E", "#1F5A36"), line="Hears trouble before the machine breaks."),
    "easeexpense": dict(scene=scene_easeexpense, bg=("#3A1E0A", "#7A4512"), line="Your budget, with a friendly nudge."),
}


def deco_corner(x, y, sx, sy):
    rays = "".join(f'<path d="M0 0 L{34 * math.cos(math.radians(a)):.1f} {34 * math.sin(math.radians(a)):.1f}" stroke="{GOLD}" stroke-width="1.2"/>' for a in range(0, 91, 15))
    return (f'<g transform="translate({x} {y}) scale({sx} {sy})" opacity="0.75">{rays}'
            f'<path d="M34 0 A34 34 0 0 1 0 34" fill="none" stroke="{GOLD}" stroke-width="1.6"/><path d="M20 0 A20 20 0 0 1 0 20" fill="none" stroke="{GOLD}" stroke-width="1.2"/></g>')


def lining(t):
    """Georgia has old-style figures ("0" looks like "o"): set digits in the sans font."""
    import re
    return re.sub(r"\d+", lambda m: f'<tspan font-family="{SANS}">{m.group(0)}</tspan>', escape(t))


CW, CH = 600, 720
for idx, p in enumerate(projects):
    show = SHOWS[p["slug"]]
    c1, c2 = show["bg"]
    syn = "".join(f'<text x="300" y="{486 + j * 21}" text-anchor="middle" font-family="{SERIF}" font-size="14.5" fill="{CREAM}" opacity="0.85">{escape(l)}</text>'
                  for j, l in enumerate(wrap(p["text"], 62)[:3]))
    title = p["title"].upper()
    # Wide letters (W, M, D) need more room than the per-letter estimate: a card can set "tl".
    tl = p.get("tl", min(len(title) * 33, 470))
    starring = "  ·  ".join(s.upper() for s in p["stack"])
    st_len = len(starring) * 9.6
    st_attr = f' textLength="440" lengthAdjust="spacingAndGlyphs"' if st_len > 440 else ""
    rays = "".join(f'<path d="M0 0 L{400 * math.cos(math.radians(a)):.0f} {400 * math.sin(math.radians(a)):.0f} L{400 * math.cos(math.radians(a + 6)):.0f} {400 * math.sin(math.radians(a + 6)):.0f} Z" fill="{GOLD}" opacity="0.07"/>' for a in range(0, 360, 12))
    card = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="Show poster for {escape(p['title'])}: {escape(show['line'])} {escape(p['text'])} {escape(p['stat'])}. Starring {escape(', '.join(p['stack']))}.">
  <defs>
    {glow_defs(2.4, 10)}
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD_L}"/><stop offset="0.55" stop-color="{GOLD}"/><stop offset="1" stop-color="#B07A1E"/></linearGradient>
    <clipPath id="arch"><path d="{ARCH}"/></clipPath>
    <clipPath id="inner"><rect x="34" y="34" width="532" height="652" rx="8"/></clipPath>
  </defs>
  <rect width="{CW}" height="{CH}" rx="20" fill="#1A0E08"/>
  {bulbs(20, 20, 580, 700, step=20, r=3.4, color="#FFE08A")}
  <rect x="34" y="34" width="532" height="652" rx="8" fill="url(#bg)"/>
  <g clip-path="url(#inner)">
    <g transform="translate(300 210)"><g>{rays}<animateTransform attributeName="transform" type="rotate" values="0;360" dur="90s" repeatCount="indefinite"/></g></g>
    <path d="M60 686 L180 120 L260 686 Z" fill="#FFF3C4" opacity="0.05"><animateTransform attributeName="transform" type="rotate" values="-8 60 686;8 60 686;-8 60 686" dur="10s" repeatCount="indefinite"/></path>
    <path d="M540 686 L420 120 L340 686 Z" fill="#FFF3C4" opacity="0.05"><animateTransform attributeName="transform" type="rotate" values="8 540 686;-8 540 686;8 540 686" dur="11s" repeatCount="indefinite"/></path>
  </g>
  <rect x="42" y="42" width="516" height="636" rx="5" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity="0.8"/>
  <rect x="47" y="47" width="506" height="626" rx="4" fill="none" stroke="{GOLD}" stroke-width="0.8" opacity="0.6"/>
  {deco_corner(47, 47, 1, 1)}{deco_corner(553, 47, -1, 1)}{deco_corner(47, 673, 1, -1)}{deco_corner(553, 673, -1, -1)}
  <text x="300" y="74" text-anchor="middle" font-family="{SERIF}" font-size="11.5" font-weight="700" fill="{GOLD}" letter-spacing="5">A HARIOM ACHARYA PRODUCTION</text>
  <g transform="translate(66 88) scale(0.9)">
    <g clip-path="url(#arch)">{show['scene']()}</g>
    <path d="{ARCH}" fill="none" stroke="url(#gold)" stroke-width="6"/>
  </g>
  <text x="302" y="396" text-anchor="middle" font-family="{SERIF}" font-size="50" font-weight="700" fill="#000000" opacity="0.45" textLength="{tl}" lengthAdjust="spacingAndGlyphs">{escape(title)}</text>
  <text x="300" y="393" text-anchor="middle" font-family="{SERIF}" font-size="50" font-weight="700" fill="url(#gold)" textLength="{tl}" lengthAdjust="spacingAndGlyphs">{escape(title)}</text>
  <text x="300" y="430" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="19" fill="{CREAM}">“{escape(show['line'])}”</text>
  <path d="M170 452 H284 M316 452 H430" stroke="{GOLD}" stroke-width="1.2"/><path d="M300 444 L308 452 L300 460 L292 452 Z" fill="{GOLD}"/>
  {syn}
  <rect x="78" y="554" width="444" height="34" rx="17" fill="#000000" fill-opacity="0.25" stroke="{GOLD}" stroke-opacity="0.8"/>
  <text x="300" y="576" text-anchor="middle" font-family="{SERIF}" font-size="14" font-weight="700" fill="{GOLD_L}">★ {lining(p['stat'])}</text>
  <text x="300" y="616" text-anchor="middle" font-family="{SERIF}" font-size="11" font-weight="700" fill="{GOLD}" letter-spacing="6">STARRING</text>
  <text x="300" y="640" text-anchor="middle" font-family="{SERIF}" font-size="16" font-weight="700" fill="{CREAM}"{st_attr}>{escape(starring)}</text>
  <circle cx="226" cy="661" r="3.5" fill="#FF5A6E" filter="url(#glow)">{blink(1.2, 0.2)}</circle>
  <text x="236" y="665" font-family="{SANS}" font-size="10.5" font-weight="700" fill="{GOLD}" letter-spacing="3">NOW PLAYING · LIVE DEMO</text>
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
