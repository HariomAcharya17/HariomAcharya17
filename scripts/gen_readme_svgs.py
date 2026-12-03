"""Generates the SVGs for the GitHub profile README.

Usage: python3 scripts/gen_readme_svgs.py          (run from the repo root)
Writes assets/hero.svg, assets/focus.svg, assets/stack.svg, assets/divider.svg
and assets/projects/<slug>.svg.

Style: a dark engineering console. A dot grid, thin borders, monospace labels
and one accent colour per project. The hero is a terminal session that types
itself; each project card is a small architecture diagram with a request
packet travelling through the pipeline and lighting each stage as it passes.
SVGs use SMIL animation only (GitHub renders it inside <img>): no JS, no web
fonts. Widths are computed from character counts so fallback fonts still fit.
"""
import os
from xml.sax.saxutils import escape

OUT = "."
SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

BG = "#0B0D12"
PANEL = "#10131A"
BORDER = "#1F2430"
GRID = "#1A1F2A"
TEXT = "#E6E8EE"
MUTED = "#9098AC"
FAINT = "#5B6275"
ACCENT = "#7C9CFF"
LIVE = "#3FD68F"

os.makedirs(f"{OUT}/assets/projects", exist_ok=True)


def write(path, svg):
    with open(f"{OUT}/assets/{path}", "w") as f:
        f.write(svg.strip() + "\n")


def mono_w(text, size):
    return len(text) * size * 0.61


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    if cur:
        lines.append(cur)
    return lines


def grid_defs(pid, step=22):
    return (f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="{GRID}"/></pattern>')


GLOW = ('<filter id="glow" x="-100%" y="-100%" width="300%" height="300%">'
        '<feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def pulse(dur=2.0):
    return f'<animate attributeName="opacity" values="1;0.35;1" dur="{dur}s" repeatCount="indefinite"/>'


def sweep(w, y, color, dur=6, rid="sw"):
    """A thin highlight that travels along a border line."""
    return (f'<defs><linearGradient id="{rid}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="0"/><stop offset="0.5" stop-color="{color}" stop-opacity="0.9"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="-240" y="{y}" width="240" height="1.2" fill="url(#{rid})">'
            f'<animate attributeName="x" values="-240;{w}" dur="{dur}s" repeatCount="indefinite"/></rect>')


# ── Project data ─────────────────────────────────────────────────────
projects = [
    dict(slug="aegis-rag", title="Aegis RAG", tag="Applied AI · Security", accent="#7C9CFF",
         text="A company AI assistant where each person only gets answers from documents their role allows. Postgres Row Level Security filters every row before the model reads anything.",
         stat="0 leaked secrets across every role in the CI eval gate",
         flow=["User + role", "RLS filter", "pgvector", "LLM", "Eval gate"],
         stack=["Next.js", "pgvector", "RLS", "Groq", "Gemini", "Langfuse"]),
    dict(slug="research-desk", title="Research Desk", tag="Applied AI · Research", accent="#4FD1A5",
         text="An AI research assistant. Searches 10+ scholarly databases, ranks and explains the closest papers with links to the source passages, finds research gaps and builds verified references.",
         stat="Every summary point links to the passage it came from",
         flow=["Idea", "10+ sources", "BM25 + AI", "Explain", "Cite"],
         stack=["Next.js", "Groq", "OpenAlex", "arXiv", "Transformers.js"]),
    dict(slug="hirebench", title="HireBench", tag="Applied AI · Voice agent", accent="#F0A15B",
         text="A hiring platform with Ava, a live voice AI interviewer who has read your resume. She follows up, corrects and teaches, in English or Hindi, then a coding round runs real code.",
         stat="Replies stream and are spoken sentence by sentence",
         flow=["Resume", "Whisper", "Groq LLM", "Voice", "Code round"],
         stack=["Next.js", "Neon", "Drizzle", "Groq", "Whisper", "Pyodide"]),
    dict(slug="mira", title="MIRA AI Studio", tag="Applied AI · Multi-model", accent="#B392F0",
         text="A chat studio for open models from Groq and NVIDIA. Switch models mid-conversation without losing context, with answers grounded in live web search and sources.",
         stat="Automatic retries and fallback when a model fails",
         flow=["Prompt", "Model", "Web search", "Answer", "Sources"],
         stack=["React", "TypeScript", "Groq", "NVIDIA", "Tavily"]),
    dict(slug="phishguard", title="PhishGuard", tag="Security · Machine learning", accent="#F07178",
         text="Scores any URL for phishing risk from four independent layers: reputation feeds, about 35 address rules, domain records and a gradient-boosted hostname model.",
         stat="Every verdict explains which layer flagged it",
         flow=["URL", "Feeds", "Rules", "Domain", "GBM", "Verdict"],
         stack=["FastAPI", "scikit-learn", "Next.js", "VirusTotal"]),
    dict(slug="technoexpand", title="TechnoExpand", tag="IoT · Predictive ML", accent="#5CC8E0",
         text="A predictive-maintenance dashboard that classifies machine condition as Healthy, Medium or Fail with a Random Forest and estimates remaining useful life.",
         stat="ESP32 prototype streaming live sensor readings",
         flow=["ESP32", "FastAPI", "Forest", "Condition", "RUL"],
         stack=["React", "FastAPI", "scikit-learn", "ESP32"]),
    dict(slug="easeexpense", title="EaseExpense", tag="Full-stack product", accent="#E8C468",
         text="A budgeting app built during my internship at NST: daily spending against category limits, email alerts before you overspend, and monthly PDF statements.",
         stat="AI assistant that suggests where to save",
         flow=["Expense", "Limits", "Alerts", "Statement", "AI tips"],
         stack=["React", "Node.js", "Express", "MongoDB"]),
]

# ── Hero: a terminal session that types itself ───────────────────────
W, H = 1200, 440
LOOP = 16.0
term = [
    ("cmd", "whoami"),
    ("out", "hariom acharya · applied ai engineer"),
    ("cmd", "cat focus.txt"),
    ("out", "retrieval · guardrails · evals · voice agents"),
    ("cmd", "ls ~/projects"),
    ("out", "aegis-rag  research-desk  hirebench  mira"),
    ("out", "phishguard  technoexpand  easeexpense"),
    ("cmd", "git log --oneline -1"),
    ("out", "ship llm pipelines that hold up in production"),
]
TX, TY, TW, TH = 690, 70, 446, 316
lines_svg, t = [], 0.6
for i, (kind, txt) in enumerate(term):
    y = TY + 64 + i * 25
    start = t / LOOP
    end = 0.94
    if kind == "cmd":
        full = mono_w("$ " + txt, 13) + 4
        dur = 0.08 * len(txt) + 0.2
        lines_svg.append(
            f'<clipPath id="c{i}"><rect x="{TX + 22}" y="{y - 14}" height="20" width="{full:.0f}">'
            f'<animate attributeName="width" values="0;0;{full:.0f};{full:.0f};0" keyTimes="0;{start:.3f};{(t + dur) / LOOP:.3f};{end};1" dur="{LOOP}s" repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="{TX + 22}" y="{y}" font-family="{MONO}" font-size="13" clip-path="url(#c{i})">'
            f'<tspan fill="{ACCENT}">$</tspan><tspan fill="{TEXT}"> {escape(txt)}</tspan></text>')
        t += dur + 0.35
    else:
        lines_svg.append(
            f'<text x="{TX + 22}" y="{y}" font-family="{MONO}" font-size="13" fill="{MUTED}" xml:space="preserve">{escape(txt)}'
            f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{start:.3f};{start + 0.004:.3f};{end};1" dur="{LOOP}s" repeatCount="indefinite"/></text>')
        t += 0.3
prompt_y = TY + 64 + len(term) * 25
lines_svg.append(
    f'<g><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;{t / LOOP:.3f};{t / LOOP + 0.004:.3f};{0.94};1" dur="{LOOP}s" repeatCount="indefinite"/>'
    f'<text x="{TX + 22}" y="{prompt_y}" font-family="{MONO}" font-size="13" fill="{ACCENT}">$</text>'
    f'<rect x="{TX + 38}" y="{prompt_y - 11}" width="8" height="14" fill="{TEXT}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1s" repeatCount="indefinite"/></rect></g>')

facts = [("8.64", "CPI · B.Tech CE"), ("7", "projects shipped"), ("2027", "graduating")]
fact_svg = "".join(
    f'<text x="{64 + k * 170}" y="352" font-family="{SANS}" font-size="26" font-weight="700" fill="{TEXT}">{v}</text>'
    f'<text x="{64 + k * 170}" y="374" font-family="{MONO}" font-size="11.5" fill="{FAINT}" letter-spacing="0.5">{escape(lbl)}</text>'
    for k, (v, lbl) in enumerate(facts))

STATUS = "open to roles · Gandhinagar, IN"
STATUS_W = mono_w(STATUS, 12)
hero = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hariom Acharya, Applied AI Engineer. I build LLM pipelines that hold up in production: retrieval, guardrails, evaluations and the products around them. A terminal lists his focus areas and projects: Aegis RAG, Research Desk, HireBench, MIRA, PhishGuard, TechnoExpand and EaseExpense.">
  <defs>
    {grid_defs("dots")}{GLOW}
    <radialGradient id="halo" cx="0.18" cy="0.1" r="0.7"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0.16"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    <rect width="{W}" height="{H}" fill="url(#halo)"/>
    {sweep(W, H - 1.2, ACCENT, 7, "swh")}
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="{BORDER}"/>

  <text x="64" y="44" font-family="{MONO}" font-size="12" fill="{FAINT}">hariomacharya.vercel.app</text>
  <circle cx="{W - 64 - STATUS_W - 14:.0f}" cy="40" r="4" fill="{LIVE}" filter="url(#glow)">{pulse()}</circle>
  <text x="{W - 64}" y="44" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">{STATUS}</text>

  <text x="64" y="124" font-family="{MONO}" font-size="13" font-weight="700" fill="{ACCENT}" letter-spacing="3">APPLIED AI ENGINEER</text>
  <text x="62" y="190" font-family="{SANS}" font-size="62" font-weight="800" fill="{TEXT}" letter-spacing="-1.5">Hariom Acharya</text>
  <text x="64" y="236" font-family="{SANS}" font-size="19" fill="{MUTED}">I build LLM pipelines that hold up in production:</text>
  <text x="64" y="262" font-family="{SANS}" font-size="19" fill="{MUTED}">retrieval, guardrails, evaluations and the products around them.</text>
  <path d="M64 306 H560" stroke="{BORDER}"/>
  {fact_svg}

  <rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
  <path d="M{TX} {TY + 36} H{TX + TW}" stroke="{BORDER}"/>
  <circle cx="{TX + 20}" cy="{TY + 18}" r="4.5" fill="#2A2F3C"/><circle cx="{TX + 36}" cy="{TY + 18}" r="4.5" fill="#2A2F3C"/><circle cx="{TX + 52}" cy="{TY + 18}" r="4.5" fill="#2A2F3C"/>
  <text x="{TX + TW / 2}" y="{TY + 22}" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{FAINT}">~/hariom — zsh</text>
  {''.join(lines_svg)}
</svg>
"""
write("hero.svg", hero)

# ── Focus strip ──────────────────────────────────────────────────────
focus = [
    ("01", "Retrieval", "Answers that respect who is asking"),
    ("02", "Guardrails", "Checks before and after the model"),
    ("03", "Evaluations", "Tests that run on every release"),
    ("04", "Products", "Reliable apps around the model"),
]
FW, FH = 1200, 128
cols = "".join(
    f'<g transform="translate({k * 300} 0)">'
    + (f'<path d="M0 28 V100" stroke="{BORDER}"/>' if k else "")
    + f'<text x="32" y="48" font-family="{MONO}" font-size="12" fill="{ACCENT}">{n}</text>'
    f'<text x="32" y="76" font-family="{SANS}" font-size="20" font-weight="700" fill="{TEXT}">{name}</text>'
    f'<text x="32" y="100" font-family="{SANS}" font-size="14" fill="{MUTED}">{escape(sub)}</text></g>'
    for k, (n, name, sub) in enumerate(focus))
write("focus.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{FW}" height="{FH}" viewBox="0 0 {FW} {FH}" role="img" aria-label="Focus: retrieval that respects who is asking, guardrails before and after the model, evaluations on every release, and reliable products around the model.">
  <rect x="0.5" y="0.5" width="{FW - 1}" height="{FH - 1}" rx="14" fill="{BG}" stroke="{BORDER}"/>
  {cols}
</svg>
""")

# ── Project cards: an architecture diagram with a travelling packet ─
CW, CH = 600, 340
for idx, p in enumerate(projects):
    a = p["accent"]
    desc = "".join(f'<text x="32" y="{124 + j * 22}" font-family="{SANS}" font-size="14.5" fill="{MUTED}">{escape(l)}</text>'
                   for j, l in enumerate(wrap(p["text"], 70)[:3]))
    # Pipeline nodes sized to their labels and spread across the card.
    fs = 11
    widths = [mono_w(f, fs) + 20 for f in p["flow"]]
    avail = CW - 64
    gap = (avail - sum(widths)) / (len(widths) - 1)
    if gap < 14:
        fs = 10
        widths = [mono_w(f, fs) + 16 for f in p["flow"]]
        gap = (avail - sum(widths)) / (len(widths) - 1)
    ny, nh, x = 220, 28, 32.0
    nodes, centers = [], []
    DUR = 4.0
    x0, x1 = 32 + widths[0] / 2, CW - 32 - widths[-1] / 2
    for k, (f, w) in enumerate(zip(p["flow"], widths)):
        cx = x + w / 2
        centers.append(cx)
        frac = (cx - x0) / (x1 - x0)
        k1, k2 = max(frac - 0.06, 0.001), min(frac + 0.12, 0.999)
        nodes.append(
            f'<rect x="{x:.1f}" y="{ny}" width="{w:.1f}" height="{nh}" rx="6" fill="{PANEL}" stroke="{BORDER}"/>'
            f'<rect x="{x:.1f}" y="{ny}" width="{w:.1f}" height="{nh}" rx="6" fill="{a}" fill-opacity="0.14" stroke="{a}" stroke-opacity="0.8" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;{k1:.3f};{min(frac + 0.01, 0.995):.3f};{k2:.3f};1" dur="{DUR}s" repeatCount="indefinite"/></rect>'
            f'<text x="{cx:.1f}" y="{ny + 18.5}" text-anchor="middle" font-family="{MONO}" font-size="{fs}" fill="{TEXT}">{escape(f)}</text>')
        x += w + gap
    wire = f'<path d="M{x0:.1f} {ny + nh / 2} H{x1:.1f}" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="3 4"/>'
    packet = (f'<circle r="3.6" fill="{a}" filter="url(#glow)">'
              f'<animateMotion path="M{x0:.1f} {ny + nh / 2} H{x1:.1f}" dur="{DUR}s" repeatCount="indefinite"/></circle>')
    # Stack chips along the bottom.
    chips, cx_ = [], 32.0
    for s in p["stack"]:
        w = mono_w(s, 11) + 18
        if cx_ + w > CW - 32:
            break
        chips.append(f'<rect x="{cx_:.1f}" y="288" width="{w:.1f}" height="24" rx="12" fill="none" stroke="{BORDER}"/>'
                     f'<text x="{cx_ + w / 2:.1f}" y="304" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{escape(s)}</text>')
        cx_ += w + 8
    tag_w = mono_w(p["tag"].upper(), 10.5) + 4
    card = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{CW}" height="{CH}" viewBox="0 0 {CW} {CH}" role="img" aria-label="{escape(p['title'])}: {escape(p['text'])} {escape(p['stat'])}. Pipeline: {escape(' to '.join(p['flow']))}. Built with {escape(', '.join(p['stack']))}.">
  <defs>
    {grid_defs("dots", 20)}{GLOW}
    <radialGradient id="halo" cx="1" cy="0" r="0.9"><stop offset="0" stop-color="{a}" stop-opacity="0.13"/><stop offset="1" stop-color="{a}" stop-opacity="0"/></radialGradient>
    <clipPath id="card"><rect width="{CW}" height="{CH}" rx="14"/></clipPath>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{CW}" height="{CH}" fill="{BG}"/>
    <rect width="{CW}" height="{CH}" fill="url(#dots)" opacity="0.7"/>
    <rect width="{CW}" height="{CH}" fill="url(#halo)"/>
    <rect width="{CW}" height="2" fill="{a}" opacity="0.85"/>
  </g>
  <rect x="0.5" y="0.5" width="{CW - 1}" height="{CH - 1}" rx="14" fill="none" stroke="{BORDER}"/>
  <text x="32" y="44" font-family="{MONO}" font-size="11.5" fill="{FAINT}">{idx + 1:02d}</text>
  <text x="58" y="44" font-family="{MONO}" font-size="10.5" font-weight="700" fill="{a}" letter-spacing="1.5" textLength="{tag_w:.0f}" lengthAdjust="spacingAndGlyphs">{escape(p['tag'].upper())}</text>
  <circle cx="{CW - 74}" cy="40" r="3.5" fill="{LIVE}" filter="url(#glow)">{pulse()}</circle>
  <text x="{CW - 64}" y="44" font-family="{MONO}" font-size="11" fill="{MUTED}">live</text>
  <text x="31" y="88" font-family="{SANS}" font-size="28" font-weight="800" fill="{TEXT}" letter-spacing="-0.5">{escape(p['title'])}</text>
  {desc}
  {wire}{packet}{''.join(nodes)}
  <text x="32" y="{ny + nh + 24}" font-family="{MONO}" font-size="11.5" fill="{a}">→ <tspan fill="{MUTED}">{escape(p['stat'])}</tspan></text>
  {''.join(chips)}
</svg>
"""
    write(f"projects/{p['slug']}.svg", card)

# ── Stack: four panels of chips ──────────────────────────────────────
groups = [
    ("ai", "Applied AI & LLMs", "#7C9CFF", ["RAG", "pgvector", "Guardrails", "LLM evals", "Voice agents", "Prompt engineering", "Groq", "Gemini", "Langfuse"]),
    ("ml", "Machine learning", "#4FD1A5", ["Python", "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy"]),
    ("web", "Full-stack", "#5CC8E0", ["TypeScript", "React", "Next.js", "Node.js", "FastAPI", "Tailwind CSS"]),
    ("ops", "Data & shipping", "#E8C468", ["PostgreSQL", "Supabase", "Neon", "Drizzle", "MongoDB", "GitHub Actions", "Vercel", "Docker"]),
]
SW, PW, GAPX = 1200, 588, 24
panels, heights = [], []
for gi, (code, label, acc, items) in enumerate(groups):
    rows, cx_, cy_ = [], 24.0, 70
    for it in items:
        w = mono_w(it, 12) + 22
        if cx_ + w > PW - 24:
            cx_, cy_ = 24.0, cy_ + 36
        rows.append(f'<rect x="{cx_:.1f}" y="{cy_}" width="{w:.1f}" height="26" rx="13" fill="{acc}" fill-opacity="0.08" stroke="{acc}" stroke-opacity="0.35"/>'
                    f'<text x="{cx_ + w / 2:.1f}" y="{cy_ + 17.5}" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{TEXT}">{escape(it)}</text>')
        cx_ += w + 8
    h = cy_ + 26 + 24
    heights.append(h)
    panels.append((code, label, acc, "".join(rows)))
row_h = [max(heights[0], heights[1]), max(heights[2], heights[3])]
SH = row_h[0] + 20 + row_h[1]
body = ""
for gi, (code, label, acc, rows) in enumerate(panels):
    col, row = gi % 2, gi // 2
    x = col * (PW + GAPX)
    y = 0 if row == 0 else row_h[0] + 20
    h = row_h[row]
    body += (f'<g transform="translate({x} {y})"><rect x="0.5" y="0.5" width="{PW - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="{BORDER}"/>'
             f'<text x="24" y="40" font-family="{MONO}" font-size="12" fill="{acc}">{code}/</text>'
             f'<text x="{24 + mono_w(code + "/", 12) + 8:.0f}" y="40" font-family="{SANS}" font-size="16" font-weight="700" fill="{TEXT}">{escape(label)}</text>'
             f'{rows}</g>')
write("stack.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}" role="img" aria-label="Tech stack. {escape(' '.join(f'{g[1]}: {", ".join(g[3])}.' for g in groups))}">
  {body}
</svg>
""")

# ── Divider ──────────────────────────────────────────────────────────
write("divider.svg", f"""
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="24" viewBox="0 0 1200 24" role="presentation">
  <defs><linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{MUTED}" stop-opacity="0"/><stop offset="0.5" stop-color="{MUTED}" stop-opacity="0.45"/><stop offset="1" stop-color="{MUTED}" stop-opacity="0"/></linearGradient></defs>
  <rect y="11.5" width="1200" height="1" fill="url(#fade)"/>
  {sweep(1200, 11.5, ACCENT, 8, "swd")}
</svg>
""")
print("ok")
