"""Generates the animated SVGs for the GitHub profile README.

Usage: python3 gen_readme_svgs.py <repo_dir>
Writes <repo_dir>/assets/{hero,stack,divider}.svg and assets/projects/*.svg.
SVGs use SMIL and CSS animations only (GitHub renders them inside <img>; no JS, no web fonts).
"""
import os
import sys
from xml.sax.saxutils import escape

OUT = sys.argv[1]
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
os.makedirs(f"{OUT}/assets/projects", exist_ok=True)


def write(path, svg):
    with open(f"{OUT}/assets/{path}", "w") as f:
        f.write(svg.strip() + "\n")


# ── Hero ─────────────────────────────────────────────────────────────
stages = ["Retrieve", "Guard", "Generate", "Evaluate", "Ship"]
stage_colors = ["#22D3EE", "#A78BFA", "#F472B6", "#FBBF24", "#34D399"]
W, H = 1200, 430
px0, px1, py = 150, 1050, 352
step = (px1 - px0) / (len(stages) - 1)
nodes = []
for i, (name, col) in enumerate(zip(stages, stage_colors)):
    x = px0 + i * step
    begin = f"{i * 0.8:.1f}s"
    nodes.append(f"""
    <g>
      <circle cx="{x:.0f}" cy="{py}" r="22" fill="{col}" opacity="0.18">
        <animate attributeName="r" values="22;30;22" dur="4s" begin="{begin}" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.18;0.05;0.18" dur="4s" begin="{begin}" repeatCount="indefinite"/>
      </circle>
      <circle cx="{x:.0f}" cy="{py}" r="11" fill="#0B1022" stroke="{col}" stroke-width="3"/>
      <circle cx="{x:.0f}" cy="{py}" r="4" fill="{col}">
        <animate attributeName="opacity" values="1;0.3;1" dur="4s" begin="{begin}" repeatCount="indefinite"/>
      </circle>
      <text x="{x:.0f}" y="{py + 44}" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="600" fill="{col}">{name}</text>
    </g>""")

hero = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer building LLM pipelines">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#070A1A"/>
      <stop offset="0.55" stop-color="#0D1030"/>
      <stop offset="1" stop-color="#1A0B2E"/>
    </linearGradient>
    <linearGradient id="name" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#22D3EE"><animate attributeName="stop-color" values="#22D3EE;#A78BFA;#F472B6;#FBBF24;#22D3EE" dur="8s" repeatCount="indefinite"/></stop>
      <stop offset="0.5" stop-color="#A78BFA"><animate attributeName="stop-color" values="#A78BFA;#F472B6;#FBBF24;#22D3EE;#A78BFA" dur="8s" repeatCount="indefinite"/></stop>
      <stop offset="1" stop-color="#F472B6"><animate attributeName="stop-color" values="#F472B6;#FBBF24;#22D3EE;#A78BFA;#F472B6" dur="8s" repeatCount="indefinite"/></stop>
    </linearGradient>
    <linearGradient id="wire" x1="{px0}" y1="0" x2="{px1}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#22D3EE"/><stop offset="0.25" stop-color="#A78BFA"/><stop offset="0.5" stop-color="#F472B6"/><stop offset="0.75" stop-color="#FBBF24"/><stop offset="1" stop-color="#34D399"/>
    </linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#ffffff" opacity="0.07"/></pattern>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <g filter="url(#blur)" opacity="0.75">
      <circle cx="220" cy="90" r="170" fill="#7C3AED"><animate attributeName="cx" values="220;330;220" dur="14s" repeatCount="indefinite"/><animate attributeName="cy" values="90;150;90" dur="11s" repeatCount="indefinite"/></circle>
      <circle cx="980" cy="110" r="160" fill="#0EA5E9"><animate attributeName="cx" values="980;860;980" dur="12s" repeatCount="indefinite"/><animate attributeName="cy" values="110;60;110" dur="9s" repeatCount="indefinite"/></circle>
      <circle cx="620" cy="400" r="190" fill="#DB2777" opacity="0.7"><animate attributeName="cx" values="620;720;560;620" dur="16s" repeatCount="indefinite"/></circle>
    </g>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>

    <text x="600" y="58" text-anchor="middle" font-family="{MONO}" font-size="15" letter-spacing="5" fill="#94A3B8">APPLIED AI ENGINEER</text>
    <text x="600" y="150" text-anchor="middle" font-family="{FONT}" font-size="92" font-weight="800" letter-spacing="-3" fill="url(#name)" filter="url(#glow)">Hariom Acharya</text>
    <text x="600" y="205" text-anchor="middle" font-family="{FONT}" font-size="25" font-weight="500" fill="#E2E8F0">I build LLM pipelines that hold up in production.</text>
    <text x="600" y="243" text-anchor="middle" font-family="{FONT}" font-size="17" fill="#94A3B8">RAG with access control  ·  guardrails  ·  eval gates  ·  real-time voice agents  ·  full-stack apps around them</text>

    <path id="pipe" d="M{px0} {py} L{px1} {py}" stroke="url(#wire)" stroke-width="3" stroke-linecap="round" opacity="0.45"/>
    <path d="M{px0} {py} L{px1} {py}" stroke="url(#wire)" stroke-width="3" stroke-linecap="round" stroke-dasharray="14 18">
      <animate attributeName="stroke-dashoffset" values="0;-64" dur="1.2s" repeatCount="indefinite"/>
    </path>
    {''.join(nodes)}
    <circle r="7" fill="#ffffff" filter="url(#glow)">
      <animateMotion dur="4s" repeatCount="indefinite" path="M{px0} {py} L{px1} {py}"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.92;1" dur="4s" repeatCount="indefinite"/>
    </circle>
  </g>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="27" fill="none" stroke="#ffffff" stroke-opacity="0.08" stroke-width="2"/>
</svg>
"""
write("hero.svg", hero)


# ── Divider ──────────────────────────────────────────────────────────
write("divider.svg", """
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="14" viewBox="0 0 1200 14" role="img" aria-label="">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1200" y2="0" gradientUnits="userSpaceOnUse" spreadMethod="repeat">
      <stop offset="0" stop-color="#22D3EE"/><stop offset="0.25" stop-color="#A78BFA"/><stop offset="0.5" stop-color="#F472B6"/><stop offset="0.75" stop-color="#FBBF24"/><stop offset="1" stop-color="#22D3EE"/>
      <animateTransform attributeName="gradientTransform" type="translate" values="0 0;1200 0" dur="6s" repeatCount="indefinite"/>
    </linearGradient>
  </defs>
  <rect x="0" y="4" width="1200" height="6" rx="3" fill="url(#g)"/>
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


def chips(items, x, y, color, maxw):
    out, cx = [], x
    for it in items:
        w = len(it) * 7.6 + 22
        if cx + w > x + maxw:
            break
        out.append(f'<rect x="{cx:.0f}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{color}" fill-opacity="0.14" stroke="{color}" stroke-opacity="0.45"/>'
                   f'<text x="{cx + w/2:.0f}" y="{y + 17.5}" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="#E2E8F0">{escape(it)}</text>')
        cx += w + 8
    return "".join(out)


CW, CH = 600, 360
projects = [
    dict(slug="aegis-rag", icon="🛡️", title="Aegis RAG", tag="APPLIED AI · SECURITY", c1="#7C5CFF", c2="#22D3EE",
         text="A company AI assistant where each person only gets answers from documents their role allows. Postgres Row Level Security filters every row before the model reads anything.",
         stat="0 leaked secrets across every role in the CI eval gate",
         stack=["Next.js", "pgvector", "RLS", "Groq", "Gemini", "Langfuse"]),
    dict(slug="hirebench", icon="🎙️", title="HireBench", tag="APPLIED AI · VOICE AGENT", c1="#F59E0B", c2="#FB7185",
         text="A hiring platform with Ava, a live voice AI interviewer who has read your resume. She follows up, corrects and teaches, in English or Hindi, then a real coding round runs your code.",
         stat="Replies stream and are spoken sentence by sentence",
         stack=["Next.js", "Neon", "Drizzle", "Groq", "Whisper", "Pyodide"]),
    dict(slug="mira", icon="✨", title="MIRA AI Studio", tag="APPLIED AI · MULTI-MODEL", c1="#10B981", c2="#2DD4BF",
         text="A chat studio for open models from Groq and NVIDIA. Switch models mid-conversation without losing context, with answers grounded in live web search and sources.",
         stat="Automatic retries and fallback when a model fails",
         stack=["React", "TypeScript", "Groq", "NVIDIA", "Tavily"]),
    dict(slug="phishguard", icon="🎣", title="PhishGuard", tag="SECURITY · MACHINE LEARNING", c1="#E11D74", c2="#A855F7",
         text="Scores any URL for phishing risk from four independent layers: reputation feeds, about 35 address rules, domain records and a gradient-boosted hostname model.",
         stat="Every verdict explains which layer flagged it",
         stack=["FastAPI", "scikit-learn", "Next.js", "VirusTotal"]),
    dict(slug="technoexpand", icon="⚙️", title="TechnoExpand", tag="IOT · PREDICTIVE ML", c1="#3B82F6", c2="#38BDF8",
         text="A predictive-maintenance dashboard that classifies machine condition as Healthy, Medium or Fail with a Random Forest and estimates remaining useful life.",
         stat="ESP32 prototype streaming live sensor readings",
         stack=["React", "FastAPI", "scikit-learn", "ESP32"]),
    dict(slug="easeexpense", icon="💸", title="EaseExpense", tag="FULL-STACK PRODUCT", c1="#F43F5E", c2="#FB923C",
         text="A budgeting app built during my internship at NST: daily spending against category limits, email alerts before you overspend, and monthly PDF statements.",
         stat="AI assistant that suggests where to save",
         stack=["React", "Node.js", "Express", "MongoDB"]),
]

for i, p in enumerate(projects):
    body = "".join(
        f'<text x="36" y="{170 + j * 25}" font-family="{FONT}" font-size="16.5" fill="#CBD5E1">{escape(l)}</text>'
        for j, l in enumerate(wrap(p["text"], 62)[:4])
    )
    card = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{escape(p['title'])}: {escape(p['text'])}">
  <defs>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{p['c1']}"><animate attributeName="stop-color" values="{p['c1']};{p['c2']};{p['c1']}" dur="5s" repeatCount="indefinite"/></stop>
      <stop offset="1" stop-color="{p['c2']}"><animate attributeName="stop-color" values="{p['c2']};{p['c1']};{p['c2']}" dur="5s" repeatCount="indefinite"/></stop>
    </linearGradient>
    <linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="{p['c2']}"/></linearGradient>
    <radialGradient id="glow" cx="85%" cy="0%" r="75%"><stop offset="0" stop-color="{p['c1']}" stop-opacity="0.55"/><stop offset="1" stop-color="{p['c1']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="glow2" cx="0%" cy="100%" r="60%"><stop offset="0" stop-color="{p['c2']}" stop-opacity="0.22"/><stop offset="1" stop-color="{p['c2']}" stop-opacity="0"/></radialGradient>
    <clipPath id="c"><rect width="{CW}" height="{CH}" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#c)">
    <rect width="{CW}" height="{CH}" fill="#0B1022"/>
    <rect width="{CW}" height="{CH}" fill="url(#glow)"><animate attributeName="opacity" values="1;0.6;1" dur="6s" begin="{i * 0.7:.1f}s" repeatCount="indefinite"/></rect>
    <rect width="{CW}" height="{CH}" fill="url(#glow2)"/>
    <text x="{CW - 40}" y="96" text-anchor="end" font-size="64" opacity="0.9">{p['icon']}</text>
    <rect x="36" y="34" width="{len(p['tag']) * 8.4 + 26:.0f}" height="26" rx="13" fill="{p['c1']}" fill-opacity="0.18"/>
    <text x="49" y="51.5" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.5" fill="{p['c2']}">{escape(p['tag'])}</text>
    <text x="36" y="122" font-family="{FONT}" font-size="40" font-weight="800" letter-spacing="-1" fill="url(#title)">{escape(p['title'])}</text>
    {body}
    <circle cx="44" cy="{CH - 80}" r="4" fill="{p['c2']}"><animate attributeName="opacity" values="1;0.2;1" dur="1.6s" repeatCount="indefinite"/></circle>
    <text x="58" y="{CH - 75}" font-family="{FONT}" font-size="14.5" font-weight="600" fill="{p['c2']}">{escape(p['stat'])}</text>
    {chips(p['stack'], 36, CH - 54, p['c1'], CW - 72)}
  </g>
  <rect x="1.5" y="1.5" width="{CW - 3}" height="{CH - 3}" rx="21" fill="none" stroke="url(#edge)" stroke-width="3"/>
  <rect x="1.5" y="1.5" width="{CW - 3}" height="{CH - 3}" rx="21" fill="none" stroke="#ffffff" stroke-width="3" stroke-dasharray="80 1900" stroke-linecap="round" opacity="0.85">
    <animate attributeName="stroke-dashoffset" values="0;-1980" dur="{5 + i * 0.4:.1f}s" repeatCount="indefinite"/>
  </rect>
</svg>
"""
    write(f"projects/{p['slug']}.svg", card)


# ── Stack panel ──────────────────────────────────────────────────────
groups = [
    ("Applied AI & LLMs", "#A78BFA", ["RAG", "pgvector", "Guardrails", "LLM evals", "Voice agents", "Prompt engineering", "Groq", "Gemini", "Langfuse"]),
    ("Machine learning", "#22D3EE", ["Python", "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy"]),
    ("Full-stack", "#F472B6", ["TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Tailwind CSS"]),
    ("Data & shipping", "#FBBF24", ["PostgreSQL", "Supabase", "Neon", "Drizzle", "MongoDB", "GitHub Actions", "Vercel", "Docker"]),
]
rows, y = [], 70
for label, col, items in groups:
    rows.append(f'<text x="40" y="{y + 18}" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="1.5" fill="{col}">{escape(label.upper())}</text>')
    rows.append(chips(items, 270, y, col, 900))
    y += 52
stack = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{y + 24}" viewBox="0 0 1200 {y + 24}" role="img" aria-label="Tech stack: {escape('; '.join(l + ': ' + ', '.join(i) for l, _, i in groups))}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0B1022"/><stop offset="1" stop-color="#160B2E"/></linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A78BFA"/><stop offset="0.33" stop-color="#22D3EE"/><stop offset="0.66" stop-color="#F472B6"/><stop offset="1" stop-color="#FBBF24"/></linearGradient>
  </defs>
  <rect width="1200" height="{y + 24}" rx="24" fill="url(#bg)"/>
  <rect x="1.5" y="1.5" width="1197" height="{y + 21}" rx="23" fill="none" stroke="url(#edge)" stroke-width="2" opacity="0.7"/>
  <text x="40" y="44" font-family="{MONO}" font-size="14" fill="#64748B">$ cat stack.txt<tspan fill="#E2E8F0">▍<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite"/></tspan></text>
  {''.join(rows)}
</svg>
"""
write("stack.svg", stack)
print("ok")
