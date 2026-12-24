import json
import math
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GH_USER", "Adnan9-63")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = "assets"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "border": "#21262d",
        "ink": "#f0f6fc",
        "sub": "#8b949e",
        "muted": "#6e7681",
        "line": "#21262d",
        "accent": "#e5484d",
        "ring_outer": "#30363d",
        "ring_mid": "#484f58",
        "dots": ["#161b22", "#30363d", "#6e7681", "#c9d1d9", "#e5484d"],
    },
    "light": {
        "bg": "#ffffff",
        "border": "#e5e7eb",
        "ink": "#111827",
        "sub": "#4b5563",
        "muted": "#6b7280",
        "line": "#e5e7eb",
        "accent": "#c8322b",
        "ring_outer": "#d1d5db",
        "ring_mid": "#9ca3af",
        "dots": ["#f3f4f6", "#d1d5db", "#9ca3af", "#374151", "#c8322b"],
    },
}

RECORD_ITEMS = [
    ("01", "Winter Research Intern", "FOSSEE Osdag · IIT Bombay"),
    ("02", "1st Place, RookieCTF 2026", "IIT Patna · 3,648 pts"),
    ("03", "Upstream Open Source", "Kubeflow &amp; AboutCode"),
    ("04", "1st Place, BYTEHACK 2026", "ClassroomAI Monitor"),
    ("05", "Top 9% Nationwide", "Adobe Hackathon · 301K teams"),
    ("06", "300 Days of AI/ML", "Day 294 / 300 · From scratch"),
    ("07", "BS-MS AI &amp; Cyber Security", "IIT Patna"),
]


def fetch_contributions():
    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json",
                "User-Agent": "profile-svg-generator",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
                weeks = [
                    [d["contributionCount"] for d in w["contributionDays"]]
                    for w in cal["weeks"][-52:]
                ]
                return cal["totalContributions"], weeks, True
        except Exception as exc:
            print(f"GraphQL fetch skipped ({exc}); using preview grid.")

    # Deterministic preview grid when run locally without GITHUB_TOKEN
    weeks = []
    for w in range(52):
        col = []
        for d in range(7):
            val = (w * 11 + d * 7 + (w * d)) % 17
            if w > 38:
                val = (val + 5) % 14
            count = 0 if val < 5 else (1 if val < 9 else (4 if val < 13 else 9))
            col.append(count)
        weeks.append(col)
    return None, weeks, False


def hero_svg(t):
    ticks = []
    for i in range(12):
        ang = math.radians(i * 30)
        r1 = 92 if i % 3 == 0 else 95
        r2 = 101
        x1, y1 = round(r1 * math.cos(ang), 1), round(r1 * math.sin(ang), 1)
        x2, y2 = round(r2 * math.cos(ang), 1), round(r2 * math.sin(ang), 1)
        stroke = t["accent"] if i % 3 == 0 else t["ring_mid"]
        width = "1.4" if i % 3 == 0 else "0.9"
        ticks.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{width}"/>')

    hex_pts = []
    for i in range(6):
        ang = math.radians(i * 60 - 90)
        hex_pts.append(f"{round(68 * math.cos(ang), 1)},{round(68 * math.sin(ang), 1)}")
    hex_poly = " ".join(hex_pts)

    tomoe = []
    for deg in (0, 120, 240):
        tomoe.append(
            f'<g transform="rotate({deg})">'
            f'<circle cx="0" cy="-34" r="3.4" fill="{t["accent"]}"/>'
            f'<path d="M 0 -37.4 C 5.2 -36.8 6.4 -31.8 2.6 -29.6 C 4.2 -32.4 2.8 -34.6 0 -34.6 Z" fill="{t["accent"]}"/>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 286" width="100%" height="286">
  <defs>
    <style>
      .serif {{ font-family: Georgia, "Times New Roman", Times, serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .rot-cw {{ transform-origin: 0px 0px; animation: cw 52s linear infinite; }}
      .rot-ccw {{ transform-origin: 0px 0px; animation: ccw 34s linear infinite; }}
      .rot-inner {{ transform-origin: 0px 0px; animation: cw 16s linear infinite; }}
      .pulse {{ animation: breathe 2.6s ease-in-out infinite; }}
      .sonar {{ transform-origin: 0px 0px; animation: ping 3.2s cubic-bezier(0, 0, 0.2, 1) infinite; }}
      @keyframes cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes breathe {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: 0.65; }} 100% {{ transform: scale(2.8); opacity: 0; }} }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="879" height="285" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Top metadata bar -->
  <text x="36" y="38" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.2" class="mono">AI SYSTEMS &amp; SECURITY  /  IIT PATNA</text>
  <circle cx="578" cy="34" r="3.4" fill="{t["accent"]}" class="pulse"/>
  <text x="590" y="38" fill="{t["sub"]}" font-size="10.5" letter-spacing="1.8" class="mono">INTERN @ FOSSEE OSDAG (IITB)</text>

  <!-- Editorial display name -->
  <text x="34" y="130" fill="{t["ink"]}" font-size="68" font-style="italic" font-weight="400" letter-spacing="-1" class="serif">Md</text>
  <text x="34" y="196" fill="{t["ink"]}" font-size="68" font-style="italic" font-weight="400" letter-spacing="-1" class="serif">Adnan</text>

  <!-- Crisp bottom strip -->
  <line x1="36" y1="234" x2="530" y2="234" stroke="{t["line"]}" stroke-width="1"/>
  <text x="36" y="258" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.6" class="mono">FORMAL VERIFICATION · CALIBRATED SECURITY ML · MCP</text>

  <!-- Right Japanese Ink / Shonen Geometric Seal -->
  <g transform="translate(716, 152)">
    <!-- Outer sealing ring -->
    <g class="rot-cw">
      <circle cx="0" cy="0" r="96" fill="none" stroke="{t["ring_outer"]}" stroke-width="1" stroke-dasharray="3 6"/>
      <circle cx="0" cy="0" r="84" fill="none" stroke="{t["ring_outer"]}" stroke-width="0.9"/>
      {"".join(ticks)}
    </g>

    <!-- Middle arcane hexagram -->
    <g class="rot-ccw">
      <polygon points="{hex_poly}" fill="none" stroke="{t["ring_mid"]}" stroke-width="0.85" opacity="0.65"/>
      <polygon points="0,-68 58.9,34 -58.9,34" fill="none" stroke="{t["ring_outer"]}" stroke-width="0.8"/>
      <polygon points="0,68 58.9,-34 -58.9,-34" fill="none" stroke="{t["ring_outer"]}" stroke-width="0.8"/>
    </g>

    <!-- Inner tomoe ring -->
    <circle cx="0" cy="0" r="46" fill="none" stroke="{t["ring_mid"]}" stroke-width="0.9" opacity="0.75"/>
    <g class="rot-inner">
      <circle cx="0" cy="0" r="34" fill="none" stroke="{t["accent"]}" stroke-width="0.85" opacity="0.55"/>
      {"".join(tomoe)}
    </g>

    <!-- Core sonar + hanko dot -->
    <circle cx="0" cy="0" r="9" fill="none" stroke="{t["accent"]}" stroke-width="1" class="sonar"/>
    <circle cx="0" cy="0" r="5" fill="{t["accent"]}"/>
  </g>
</svg>
"""


def record_svg(t):
    rows = []
    y = 68
    for idx, title, detail in RECORD_ITEMS:
        rows.append(
            f'<text x="36" y="{y}" fill="{t["accent"]}" font-size="11" letter-spacing="1.4" class="mono">{idx}</text>'
            f'<text x="80" y="{y}" fill="{t["ink"]}" font-size="14" font-weight="600" class="sans">{title}</text>'
            f'<text x="844" y="{y}" text-anchor="end" fill="{t["sub"]}" font-size="11.5" letter-spacing="0.4" class="mono">{detail}</text>'
            f'<line x1="36" y1="{y + 13}" x2="844" y2="{y + 13}" stroke="{t["line"]}" stroke-width="1"/>'
        )
        y += 37

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 326" width="100%" height="326">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="325" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="36" y="32" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.4" class="mono">RECORD</text>
  <text x="844" y="32" text-anchor="end" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.6" class="mono">記録 // 2025 — 2026</text>
  <line x1="36" y1="44" x2="844" y2="44" stroke="{t["line"]}" stroke-width="1"/>
  {"".join(rows)}
</svg>
"""


def signal_svg(t, total, weeks, is_live):
    dots = []
    start_x = 44
    start_y = 66
    step_x = 15.5
    step_y = 15.0

    for w_idx, col in enumerate(weeks):
        for d_idx, count in enumerate(col[:7]):
            if count == 0:
                lvl, r = 0, 2.0
            elif count <= 2:
                lvl, r = 1, 2.7
            elif count <= 5:
                lvl, r = 2, 3.3
            elif count <= 9:
                lvl, r = 3, 3.8
            else:
                lvl, r = 4, 4.3
            cx = round(start_x + w_idx * step_x, 1)
            cy = round(start_y + d_idx * step_y, 1)
            dots.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{t["dots"][lvl]}"/>')

    right_label = (
        f"{total:,} CONTRIBUTIONS · LAST 52 WEEKS"
        if is_live and total is not None
        else "52-WEEK DOT MATRIX · SYNC VIA GITHUB ACTIONS"
    )
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 198" width="100%" height="198">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="197" rx="10" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="36" y="32" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.4" class="mono">SIGNAL</text>
  <text x="844" y="32" text-anchor="end" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.6" class="mono">{right_label}</text>
  <line x1="36" y1="44" x2="844" y2="44" stroke="{t["line"]}" stroke-width="1"/>
  {"".join(dots)}
  <text x="36" y="182" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.2" class="mono">UPDATED {updated} UTC</text>
  <g transform="translate(736, 178)">
    <text x="-10" y="3" text-anchor="end" fill="{t["muted"]}" font-size="9.5" letter-spacing="1" class="mono">LESS</text>
    <circle cx="6" cy="0" r="2.2" fill="{t["dots"][0]}"/>
    <circle cx="22" cy="0" r="2.8" fill="{t["dots"][1]}"/>
    <circle cx="38" cy="0" r="3.4" fill="{t["dots"][2]}"/>
    <circle cx="54" cy="0" r="3.8" fill="{t["dots"][3]}"/>
    <circle cx="70" cy="0" r="4.2" fill="{t["dots"][4]}"/>
    <text x="82" y="3" fill="{t["muted"]}" font-size="9.5" letter-spacing="1" class="mono">MORE</text>
  </g>
</svg>
"""


def section_svg(t, label, tag):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 38" width="100%" height="38">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    </style>
  </defs>
  <rect x="0" y="11" width="6" height="6" rx="1" fill="{t["accent"]}"/>
  <text x="16" y="18" fill="{t["ink"]}" font-size="11" font-weight="600" letter-spacing="2.6" class="mono">{label}</text>
  <text x="880" y="18" text-anchor="end" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.8" class="mono">{tag}</text>
  <line x1="0" y1="30" x2="880" y2="30" stroke="{t["line"]}" stroke-width="1"/>
</svg>
"""


def footer_svg(t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 74" width="100%" height="74">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .wave {{ stroke-dasharray: 90 790; animation: sweep 5.5s linear infinite; }}
      @keyframes sweep {{ from {{ stroke-dashoffset: 880; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <line x1="0" y1="12" x2="880" y2="12" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="0" y1="12" x2="880" y2="12" stroke="{t["accent"]}" stroke-width="1.4" class="wave"/>
  <text x="440" y="48" text-anchor="middle" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.6" class="mono">PROVE THE OUTPUT  ·  SURPASS YOUR LIMITS  ·  BUILT IN INDIA</text>
</svg>
"""


def write_svg(name, content):
    path = os.path.join(ASSETS_DIR, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    os.makedirs(ASSETS_DIR, exist_ok=True)
    total, weeks, is_live = fetch_contributions()

    for mode, t in THEMES.items():
        write_svg(f"hero-{mode}.svg", hero_svg(t))
        write_svg(f"record-{mode}.svg", record_svg(t))
        write_svg(f"signal-{mode}.svg", signal_svg(t, total, weeks, is_live))
        write_svg(f"oss-{mode}.svg", section_svg(t, "OPEN SOURCE", "開放 // UPSTREAM"))
        write_svg(f"work-{mode}.svg", section_svg(t, "SELECTED WORK", "作品 // SYSTEMS"))
        write_svg(f"links-{mode}.svg", section_svg(t, "ELSEWHERE", "連絡 // LINKS"))
        write_svg(f"footer-{mode}.svg", footer_svg(t))

    status = "live GitHub data" if is_live else "local preview grid"
    print(f"Generated 14 SVGs in {ASSETS_DIR}/ ({status}).")


if __name__ == "__main__":
    main()