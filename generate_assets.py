"""Generates the liquid-glass SVG assets for the GitHub profile README."""
import os, textwrap
from xml.sax.saxutils import escape

OUT = "/home/claude/readme/assets"
FONT = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'SF Pro Display', Inter, Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'SF Mono', Menlo, monospace"

# Shared liquid background + glass definitions -------------------------------
def liquid_defs(w, h, uid, blur=38):
    return f"""
  <linearGradient id="bgD{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#070b1a"/><stop offset=".55" stop-color="#120c2e"/><stop offset="1" stop-color="#05121f"/>
  </linearGradient>
  <linearGradient id="bgL{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#eef2ff"/><stop offset=".55" stop-color="#fdf4ff"/><stop offset="1" stop-color="#ecfeff"/>
  </linearGradient>
  <filter id="liq{uid}" x="-30%" y="-30%" width="160%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.008" numOctaves="2" seed="7" result="n">
      <animate attributeName="baseFrequency" dur="18s" values="0.008;0.014;0.008" repeatCount="indefinite"/>
    </feTurbulence>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="70" xChannelSelector="R" yChannelSelector="G"/>
    <feGaussianBlur stdDeviation="{blur}"/>
  </filter>
  <filter id="frost{uid}" x="-20%" y="-20%" width="140%" height="140%">
    <feGaussianBlur stdDeviation="{blur+22}"/>
    <feColorMatrix type="saturate" values="1.6"/>
  </filter>
  <linearGradient id="rim{uid}" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".75"/>
    <stop offset=".35" stop-color="#fff" stop-opacity=".12"/>
    <stop offset=".7" stop-color="#fff" stop-opacity=".05"/>
    <stop offset="1" stop-color="#fff" stop-opacity=".45"/>
  </linearGradient>
  <linearGradient id="sheen{uid}" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".22"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="spec{uid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".28"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>"""

def blobs(w, h, uid, palette=("#22d3ee", "#8b5cf6", "#f472b6", "#f59e0b"), scale=1.0, dur=14):
    pts = [(.18, .35), (.55, .7), (.82, .3), (.4, .15)]
    out = [f'<g id="blobs{uid}">']
    for i, ((px, py), c) in enumerate(zip(pts, palette)):
        cx, cy = px * w, py * h
        r = min(w, h) * (.42 if i % 2 == 0 else .34) * scale
        dx, dy = w * .12, h * .18
        d = dur + i * 3
        out.append(
            f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{c}" class="blob">'
            f'<animate attributeName="cx" dur="{d}s" repeatCount="indefinite" values="{cx:.0f};{cx+dx:.0f};{cx-dx*.6:.0f};{cx:.0f}" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/>'
            f'<animate attributeName="cy" dur="{d+2}s" repeatCount="indefinite" values="{cy:.0f};{cy-dy:.0f};{cy+dy:.0f};{cy:.0f}" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"/>'
            f'<animate attributeName="r" dur="{d-2}s" repeatCount="indefinite" values="{r:.0f};{r*1.18:.0f};{r*.9:.0f};{r:.0f}"/>'
            f'</circle>')
    out.append("</g>")
    return "".join(out)

def theme_css(uid, extra=""):
    return f"""<style>
    .bg{{fill:url(#bgD{uid})}} .t1{{fill:#f8fafc}} .t2{{fill:#cbd5e1}} .t3{{fill:#b6c2d9}}
    .glass{{fill:#0a0f24;fill-opacity:.38}} .chip{{fill:#ffffff;fill-opacity:.09}} .blob{{opacity:.85}}
    .chipt{{fill:#e2e8f0}}
    @media (prefers-color-scheme: light){{
      .bg{{fill:url(#bgL{uid})}} .t1{{fill:#0f172a}} .t2{{fill:#334155}} .t3{{fill:#64748b}}
      .glass{{fill:#ffffff;fill-opacity:.45}} .chip{{fill:#ffffff;fill-opacity:.6}} .blob{{opacity:.55}}
      .chipt{{fill:#1e293b}}
    }}
    text{{font-family:{FONT}}}
    .mono{{font-family:{MONO}}}
    {extra}
  </style>"""

def glass_panel(x, y, w, h, r, uid, sheen_dur=7):
    """Frosted glass: a heavily blurred copy of the blobs clipped to the panel, plus tint, rim and sheen."""
    return f"""
  <clipPath id="pc{uid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>
  <g clip-path="url(#pc{uid})">
    <use href="#blobs{uid}" filter="url(#frost{uid})" opacity=".9"/>
    <rect x="{x}" y="{y}" width="{w}" height="{h}" class="glass"/>
    <rect x="{x}" y="{y}" width="{w}" height="{h*.45:.0f}" fill="url(#spec{uid})"/>
    <rect x="{x - w*.6:.0f}" y="{y}" width="{w*.35:.0f}" height="{h}" fill="url(#sheen{uid})" transform="skewX(-18)">
      <animate attributeName="x" dur="{sheen_dur}s" repeatCount="indefinite" values="{x - w*.6:.0f};{x + w*1.4:.0f};{x + w*1.4:.0f}" keyTimes="0;.45;1"/>
    </rect>
  </g>
  <rect x="{x+.75}" y="{y+.75}" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="none" stroke="url(#rim{uid})" stroke-width="1.5"/>"""

def svg(w, h, body, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>{body}</svg>\n'

def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)

# 1. Hero ---------------------------------------------------------------------
def hero():
    W, H, u = 1200, 440, "h"
    roles = ["Software Engineer", "Industrial Automation", "Full-Stack Developer", "AI · Computer Vision"]
    n, step = len(roles), 3.0
    total = n * step
    role_css, role_txt = [], []
    for i, r in enumerate(roles):
        a, b = i * step / total, (i + 1) * step / total
        role_css.append(f"@keyframes r{i}{{0%{{opacity:0;transform:translateY(14px)}}"
                        f"{a*100+0.01:.2f}%{{opacity:0;transform:translateY(14px)}}"
                        f"{a*100+3:.2f}%{{opacity:1;transform:translateY(0)}}"
                        f"{b*100-3:.2f}%{{opacity:1;transform:translateY(0)}}"
                        f"{b*100:.2f}%{{opacity:0;transform:translateY(-14px)}}100%{{opacity:0}}}}"
                        f".r{i}{{opacity:0;animation:r{i} {total}s infinite}}")
        role_txt.append(f'<text x="600" y="246" text-anchor="middle" font-size="30" font-weight="600" class="r{i} role">{escape(r)}</text>')
    chips = ["C# / .NET", "Python", "Rust", "Flutter", "TypeScript", "PLC · SCADA", "OpenCV"]
    cw = [len(c) * 9.2 + 36 for c in chips]
    gap, total_w = 12, sum(cw) + 12 * (len(chips) - 1)
    x = 600 - total_w / 2
    chip_svg = []
    for i, (c, w) in enumerate(zip(chips, cw)):
        chip_svg.append(f'<g style="animation:float 6s ease-in-out {i*.4:.1f}s infinite">'
                        f'<rect x="{x:.1f}" y="300" width="{w:.1f}" height="36" rx="18" class="chip" stroke="url(#rimh)" stroke-width="1"/>'
                        f'<text x="{x + w/2:.1f}" y="323" text-anchor="middle" font-size="15" font-weight="500" class="chipt mono">{escape(c)}</text></g>')
        x += w + gap
    extra = "".join(role_css) + """
    .role{fill:url(#roleG)} @media (prefers-color-scheme: light){.role{fill:url(#roleGL)}}
    @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}
    @keyframes wave{0%,60%,100%{transform:rotate(0)}10%,30%{transform:rotate(14deg)}20%{transform:rotate(-8deg)}40%{transform:rotate(-4deg)}50%{transform:rotate(10deg)}}
    .hand{transform-origin:70% 72%;transform-box:fill-box;animation:wave 2.6s ease-in-out infinite}
    @keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
    .dot{animation:pulse 2s ease-in-out infinite}
    """
    body = f"""<defs>{liquid_defs(W, H, u)}
  <linearGradient id="roleG" x1="0" x2="1"><stop offset="0" stop-color="#67e8f9"/><stop offset=".5" stop-color="#c4b5fd"/><stop offset="1" stop-color="#f9a8d4"/></linearGradient>
  <linearGradient id="roleGL" x1="0" x2="1"><stop offset="0" stop-color="#0e7490"/><stop offset=".5" stop-color="#6d28d9"/><stop offset="1" stop-color="#be185d"/></linearGradient>
  <linearGradient id="nameG" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#c4b5fd"/></linearGradient>
  </defs>
  {theme_css(u, extra)}
  <rect width="{W}" height="{H}" rx="28" class="bg"/>
  <clipPath id="outer"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <g clip-path="url(#outer)"><g filter="url(#liqh)">{blobs(W, H, u)}</g></g>
  {glass_panel(70, 52, 1060, 336, 32, u)}
  <g transform="translate(0,0)">
    <text x="600" y="136" text-anchor="middle" font-size="20" letter-spacing="6" font-weight="600" class="t3">HELLO, WORLD — I'M</text>
    <text x="600" y="200" text-anchor="middle" font-size="64" font-weight="800" letter-spacing="-1" class="t1">Nitin Rawat</text>
    <g transform="translate(792,148)"><text font-size="46" class="hand" x="0" y="46">👋</text></g>
    {''.join(role_txt)}
    {''.join(chip_svg)}
    <circle cx="120" cy="92" r="5" fill="#ff5f57"/><circle cx="140" cy="92" r="5" fill="#febc2e"/><circle cx="160" cy="92" r="5" fill="#28c840"/>
    <circle cx="1068" cy="92" r="5" fill="#34d399" class="dot"/>
    <text x="1056" y="97" text-anchor="end" font-size="13" class="t3 mono">open to collaborate</text>
  </g>"""
    write("hero.svg", svg(W, H, body, "Nitin Rawat — Software Engineer, Industrial Automation, Full-Stack, AI and Computer Vision"))

# 2. Section headers ----------------------------------------------------------
def header(name, label, sub, accent):
    W, H, u = 1200, 96, "s" + name
    body = f"""<defs>{liquid_defs(W, H, u, blur=26)}
  <linearGradient id="acc{u}" x1="0" x2="1"><stop offset="0" stop-color="{accent[0]}"/><stop offset="1" stop-color="{accent[1]}"/></linearGradient></defs>
  {theme_css(u, "@keyframes grow{0%{stroke-dashoffset:600}100%{stroke-dashoffset:0}} .ul{stroke-dasharray:600;animation:grow 2.4s cubic-bezier(.2,.8,.2,1) infinite alternate}")}
  <defs>{blobs(W, H, u, palette=(accent[0], accent[1], accent[0], accent[1]), scale=1.6)}</defs>
  {glass_panel(2, 8, W-4, 80, 22, u, sheen_dur=9)}
  <rect x="28" y="30" width="36" height="36" rx="11" fill="url(#acc{u})"/>
  <text x="46" y="55" text-anchor="middle" font-size="17" font-weight="800" fill="#fff" class="mono">{escape(label[0])}</text>
  <text x="82" y="56" font-size="26" font-weight="700" class="t1">{escape(label[1])}</text>
  <text x="{W-30}" y="55" text-anchor="end" font-size="15" class="t3 mono">{escape(sub)}</text>
  <line x1="84" y1="70" x2="{84 + len(label[1])*14}" y2="70" stroke="url(#acc{u})" stroke-width="3" stroke-linecap="round" class="ul"/>"""
    # headers use the blobs only inside the frosted panel (hidden outside) so they sit nicely on any GitHub theme
    write(f"h-{name}.svg", svg(W, H, body, label[1]))

# 3. Project cards ------------------------------------------------------------
LANG = {"Rust": "#dea584", "C#": "#9b4f96", "Dart": "#00B4AB", "TypeScript": "#3178c6",
        "Python": "#3572A5", "HTML": "#e34c26", "React": "#61dafb", "—": "#94a3b8"}
PROJECTS = [
    ("kairo", "Kairo", "A beautifully engineered Windows notch experience.", "Rust", "★ desktop"),
    ("faplbackend", "FaplBackend", "Backend services supporting FAPL applications and workflows.", "C#", "api"),
    ("faplapp", "FaplApp", "Application platform in the FAPL ecosystem.", "—", "platform"),
    ("face-recognition", "Face Recognition · Flutter", "Face-recognition capabilities integrated into a Flutter application.", "Dart", "vision"),
    ("webapp-uml-kkd", "WebApp UML KKD", "Web app for managing UML KKD and model-variant operations.", "TypeScript", "web"),
    ("unominda-api", "UnoMinda API", "API backend for managing UML-KKD model variants for wheels.", "C#", "api"),
    ("fapl-license", "FAPL License", "Windows licensing that validates machine, date and private license values.", "C#", "security"),
    ("onsokki-noise", "Onosokki Noise Capture", "Reads octave and FFT analysis values from an Onosokki DS-5000.", "C#", "hardware"),
    ("onsokki-console", "Onosokki Console App", "Console utility for controlling the Onosokki DS-5000 externally.", "C#", "hardware"),
    ("traceability-sim", "Traceability Simulator", "Simulates real PLC read/write behaviour for WinForms apps.", "Python", "plc"),
    ("glue-detection", "Glue Detection", "Detects dripping liquid or fluid from machines in real time.", "Python", "vision"),
    ("wi-llm", "WI LLM & Script", "Converts work-instruction Excel files into formatted PNG documents.", "HTML", "ai"),
    ("react-donut", "React Donut Chart", "A React donut-chart visualisation built for Grasim (Aditya Birla).", "React", "dataviz"),
    ("test", "Test Lab", "Experimental workspace and prototype repository.", "Python", "lab"),
]
PALS = [("#22d3ee", "#8b5cf6"), ("#f472b6", "#8b5cf6"), ("#34d399", "#22d3ee"), ("#f59e0b", "#f472b6")]

def card(i, slug, name, desc, lang, tag):
    W, H, u = 440, 170, f"c{i}"
    a, b = PALS[i % len(PALS)]
    lines = textwrap.wrap(desc, 46)[:2]
    color = LANG[lang]
    desc_svg = "".join(f'<text x="30" y="{94 + k*22}" font-size="14.5" class="t2">{escape(l)}</text>' for k, l in enumerate(lines))
    lang_label = "Multi" if lang == "—" else lang
    body = f"""<defs>{liquid_defs(W, H, u, blur=24)}</defs>
  {theme_css(u, "@keyframes bob{0%,100%{transform:translate(0,0)}50%{transform:translate(3px,-3px)}} .arr{animation:bob 2.4s ease-in-out infinite}")}
  <rect width="{W}" height="{H}" rx="24" class="bg"/>
  <clipPath id="o{u}"><rect width="{W}" height="{H}" rx="24"/></clipPath>
  <g clip-path="url(#o{u})"><g filter="url(#liq{u})">{blobs(W, H, u, palette=(a, b, a, b), scale=.8, dur=10 + i % 5)}</g></g>
  {glass_panel(10, 10, W-20, H-20, 18, u, sheen_dur=6 + (i % 4))}
  <text x="30" y="56" font-size="21" font-weight="700" class="t1">{escape(name)}</text>
  <g class="arr"><text x="{W-34}" y="54" text-anchor="end" font-size="20" class="t3">↗</text></g>
  {desc_svg}
  <circle cx="36" cy="140" r="6" fill="{color}"/>
  <text x="50" y="145" font-size="13.5" font-weight="600" class="t2">{escape(lang_label)}</text>
  <rect x="{W-30-len(tag)*8.4-22:.0f}" y="126" width="{len(tag)*8.4+22:.0f}" height="26" rx="13" class="chip"/>
  <text x="{W-30-(len(tag)*8.4+22)/2:.0f}" y="144" text-anchor="middle" font-size="12.5" class="chipt mono">{escape(tag)}</text>"""
    write(f"card-{slug}.svg", svg(W, H, body, f"{name} — {desc}"))

# 4. What I build tiles -------------------------------------------------------
def build_grid():
    W, H, u = 1200, 330, "b"
    items = [("⚙️", "Industrial Automation", "PLC, sensing, monitoring, traceability"),
             ("🖥️", "Desktop & Console", "Apps for external hardware control"),
             ("🔌", "Backend APIs", "Systems for manufacturing workflows"),
             ("🤖", "AI-assisted Apps", "Document conversion, smart automation"),
             ("👁️", "Computer Vision", "Glue / fluid detection, face recognition"),
             ("📊", "Modern Web", "Visualising operational data")]
    tiles = []
    tw, th, gx, gy = 372, 130, 22, 22
    for k, (ic, t, s) in enumerate(items):
        x = 18 + (k % 3) * (tw + gx); y = 22 + (k // 3) * (th + gy)
        tiles.append(f"""<g style="animation:rise 5s ease-in-out {k*.35:.2f}s infinite">
      <rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="22" class="glass"/>
      <rect x="{x}" y="{y}" width="{tw}" height="{th*.5:.0f}" rx="22" fill="url(#specb)"/>
      <rect x="{x+.75}" y="{y+.75}" width="{tw-1.5}" height="{th-1.5}" rx="22" fill="none" stroke="url(#rimb)" stroke-width="1.3"/>
      <rect x="{x+22}" y="{y+24}" width="52" height="52" rx="16" class="chip" stroke="url(#rimb)"/>
      <text x="{x+48}" y="{y+60}" text-anchor="middle" font-size="26">{ic}</text>
      <text x="{x+92}" y="{y+52}" font-size="19" font-weight="700" class="t1">{escape(t)}</text>
      <text x="{x+92}" y="{y+76}" font-size="14" class="t2">{escape(s)}</text>
      <rect x="{x+22}" y="{y+100}" width="{tw-44}" height="4" rx="2" class="chip"/>
      <rect x="{x+22}" y="{y+100}" width="60" height="4" rx="2" fill="url(#barb)"><animate attributeName="width" dur="{4+k%3}s" values="40;{tw-44};40" repeatCount="indefinite" calcMode="spline" keySplines=".4 0 .2 1;.4 0 .2 1"/></rect>
    </g>""")
    body = f"""<defs>{liquid_defs(W, H, u, blur=40)}
  <linearGradient id="barb" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#f472b6"/></linearGradient></defs>
  {theme_css(u, "@keyframes rise{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}")}
  <rect width="{W}" height="{H}" rx="28" class="bg"/>
  <clipPath id="ob"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <g clip-path="url(#ob)"><g filter="url(#liqb)">{blobs(W, H, u)}</g></g>
  {''.join(tiles)}"""
    write("build.svg", svg(W, H, body, "What I build"))

# 5. Footer -------------------------------------------------------------------
def footer():
    W, H, u = 1200, 220, "f"
    waves = []
    for k, (c, op, d, amp) in enumerate([("#22d3ee", .45, 9, 18), ("#8b5cf6", .45, 12, 24), ("#f472b6", .35, 15, 14)]):
        def path(phase):
            pts = []
            for s in range(0, 13):
                x = s * 100
                y = 150 + amp * (1 if (s + phase) % 2 else -1)
                pts.append((x, y))
            dstr = f"M0 {pts[0][1]} " + " ".join(f"Q {x-50} {pts[j][1] - amp*1.6*(1 if j%2 else -1)} {x} {y}" for j, (x, y) in enumerate(pts[1:], 1))
            return dstr + f" L1200 {H} L0 {H} Z"
        waves.append(f'<path d="{path(k)}" fill="{c}" opacity="{op}"><animate attributeName="d" dur="{d}s" repeatCount="indefinite" values="{path(k)};{path(k+1)};{path(k)}"/></path>')
    body = f"""<defs>{liquid_defs(W, H, u, blur=10)}</defs>
  {theme_css(u)}
  <rect width="{W}" height="{H}" rx="28" class="bg"/>
  <clipPath id="of"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <defs>{blobs(W, H, u)}</defs><g clip-path="url(#of)"><g style="filter:blur(2px)">{''.join(waves)}</g></g>
  {glass_panel(160, 34, 880, 92, 46, u, sheen_dur=8)}
  <text x="600" y="78" text-anchor="middle" font-size="22" font-style="italic" font-weight="600" class="t1">“Turning complex industrial problems into simple, useful software.”</text>
  <text x="600" y="104" text-anchor="middle" font-size="13" letter-spacing="4" class="t3 mono">— NITIN RAWAT · GURUGRAM, INDIA</text>"""
    write("footer.svg", svg(W, H, body, "Turning complex industrial problems into simple, useful software."))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero()
    header("projects", ("01", "Featured Projects"), "14 repos · industry-grade", ("#22d3ee", "#8b5cf6"))
    header("stack", ("02", "Technology Toolkit"), "from PLC to pixels", ("#34d399", "#22d3ee"))
    header("build", ("03", "What I Build"), "engineering × automation × AI", ("#f59e0b", "#f472b6"))
    header("stats", ("04", "GitHub Statistics"), "live from the API", ("#8b5cf6", "#f472b6"))
    header("connect", ("05", "Let's Connect"), "PRs & ideas welcome", ("#f472b6", "#22d3ee"))
    for i, p in enumerate(PROJECTS):
        card(i, *p)
    build_grid()
    footer()
    print(sorted(os.listdir(OUT)))
