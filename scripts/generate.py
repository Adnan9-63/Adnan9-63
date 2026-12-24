import json
import math
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GH_USER", "Adnan9-63")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = "assets"

# Strictly zero blue/cyan/purple tones: warm Sumi charcoal, Washi paper,
# Vermilion hanko red, and aged Kintsugi gold.
THEMES = {
    "dark": {
        "bg": "#0C0B0A",
        "surface": "#151311",
        "border": "#26221E",
        "ink": "#F2EDE4",
        "sub": "#A89F91",
        "muted": "#736A60",
        "line": "#24201C",
        "accent": "#D13B2E",
        "gold": "#C79A43",
        "ring_outer": "#38322C",
        "ring_mid": "#574E45",
        "levels": ["#181513", "#362F29", "#695C4E", "#C79A43", "#D13B2E"],
    },
    "light": {
        "bg": "#FAF7F0",
        "surface": "#F2EDE2",
        "border": "#DFD8CA",
        "ink": "#171411",
        "sub": "#595147",
        "muted": "#8A8073",
        "line": "#E5DFD2",
        "accent": "#B82A1E",
        "gold": "#9C7222",
        "ring_outer": "#D4CCBD",
        "ring_mid": "#9C9182",
        "levels": ["#EFEAE0", "#D6CEC0", "#9E9281", "#9C7222", "#B82A1E"],
    },
}

LEDGER_ITEMS = [
    ("I", "FOSSEE Osdag · IIT Bombay", "Winter Intern · validator.py &amp; OpenSees CI"),
    ("II", "1st Place · RookieCTF 2026", "IIT Patna · 3,648 pts (Crypto/Web/OSINT)"),
    ("III", "Upstream OSS &amp; Maintainership", "37 merged PRs · 26 reviews · 911 contribs"),
    ("IV", "1st Place · BYTEHACK &amp; Youth Fest", "ClassroomAI Monitor · CampusGigs"),
    ("V", "Top 9% · Adobe Hackathon 2026", "Round 2 selected out of 301,082 teams"),
    ("VI", "BS-MS AI &amp; Cyber Security", "IIT Patna · 300-Days-of-AI-ML (295/300)"),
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
                "User-Agent": "adnan-editorial-svg-gen",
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
            print(f"GraphQL fetch skipped ({exc}); using calibrated local preview.")

    # Local preview mirrors the real 2026 Oct-Dec surge until GitHub Actions syncs
    weeks = []
    for w in range(52):
        col = []
        for d in range(7):
            seed = (w * 13 + d * 7 + w * d) % 19
            if w < 14:
                c = 0 if seed < 14 else 1
            elif w < 38:
                c = 0 if seed < 8 else (2 if seed < 14 else 5)
            else:
                c = 1 if seed < 4 else (4 if seed < 10 else (8 if seed < 15 else 14))
            col.append(c)
        weeks.append(col)
    return 911, weeks, False


def hero_svg(t):
    # 12 compass tick marks
    ticks = []
    for i in range(12):
        ang = math.radians(i * 30)
        is_cardinal = i % 3 == 0
        r1 = 91 if is_cardinal else 95
        r2 = 102
        x1, y1 = round(r1 * math.cos(ang), 1), round(r1 * math.sin(ang), 1)
        x2, y2 = round(r2 * math.cos(ang), 1), round(r2 * math.sin(ang), 1)
        color = t["accent"] if is_cardinal else t["ring_mid"]
        width = "1.4" if is_cardinal else "0.85"
        ticks.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    # 5-pointed Grimoire star (pentagram vertices connected by step 2)
    star_pts = []
    for i in range(5):
        ang = math.radians((i * 144) - 90)
        star_pts.append(f"{round(68 * math.cos(ang), 1)},{round(68 * math.sin(ang), 1)}")
    star_poly = " ".join(star_pts)

    # Outer pentagon nodes
    pent_dots = []
    for i in range(5):
        ang = math.radians((i * 72) - 90)
        px, py = round(68 * math.cos(ang), 1), round(68 * math.sin(ang), 1)
        pent_dots.append(f'<circle cx="{px}" cy="{py}" r="2.1" fill="{t["gold"]}"/>')

    # 3 subtle crimson tomoe arcs
    tomoe = []
    for deg in (0, 120, 240):
        tomoe.append(
            f'<g transform="rotate({deg})">'
            f'<circle cx="0" cy="-35" r="3.3" fill="{t["accent"]}"/>'
            f'<path d="M 0 -38.3 C 5.2 -37.7 6.3 -32.6 2.5 -30.5 C 4.1 -33.3 2.8 -35.5 0 -35.5 Z" fill="{t["accent"]}"/>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 296" width="100%" height="296">
  <defs>
    <clipPath id="heroClip">
      <rect x="0.5" y="0.5" width="879" height="295" rx="8"/>
    </clipPath>
    <radialGradient id="warmWash" cx="81%" cy="52%" r="32%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.11"/>
      <stop offset="55%" stop-color="{t["gold"]}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{t["bg"]}" stop-opacity="0"/>
    </radialGradient>
    <style>
      .serif {{ font-family: Georgia, "Times New Roman", Times, serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .rot-cw {{ transform-origin: 0px 0px; animation: cw 56s linear infinite; }}
      .rot-ccw {{ transform-origin: 0px 0px; animation: ccw 38s linear infinite; }}
      .rot-inner {{ transform-origin: 0px 0px; animation: cw 18s linear infinite; }}
      .pulse {{ animation: breathe 2.8s ease-in-out infinite; }}
      .sonar {{ transform-origin: 0px 0px; animation: ping 3.6s cubic-bezier(0, 0, 0.2, 1) infinite; }}
      .ember1 {{ animation: rise 5.2s ease-in infinite; }}
      .ember2 {{ animation: rise 6.4s ease-in infinite 1.8s; }}
      .ember3 {{ animation: rise 4.8s ease-in infinite 3.1s; }}
      @keyframes cw {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
      @keyframes ccw {{ from {{ transform: rotate(360deg); }} to {{ transform: rotate(0deg); }} }}
      @keyframes breathe {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: 0.65; }} 100% {{ transform: scale(2.9); opacity: 0; }} }}
      @keyframes rise {{
        0% {{ transform: translateY(18px); opacity: 0; }}
        25% {{ opacity: 0.75; }}
        80% {{ opacity: 0.35; }}
        100% {{ transform: translateY(-130px); opacity: 0; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#heroClip)">
    <rect width="880" height="296" fill="{t["bg"]}"/>
    <rect width="880" height="296" fill="url(#warmWash)"/>

    <!-- Subtle rising ash/gold embers on right edge -->
    <circle cx="628" cy="256" r="1.4" fill="{t["gold"]}" class="ember1"/>
    <circle cx="776" cy="264" r="1.6" fill="{t["accent"]}" class="ember2"/>
    <circle cx="826" cy="248" r="1.2" fill="{t["gold"]}" class="ember3"/>

    <!-- Top monograph bar -->
    <text x="36" y="38" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.2" class="mono">NO. 0963  //  AI SYSTEMS &amp; SECURITY · IIT PATNA</text>
    <circle cx="572" cy="34" r="3.3" fill="{t["accent"]}" class="pulse"/>
    <text x="584" y="38" fill="{t["sub"]}" font-size="10.5" letter-spacing="1.7" class="mono">WINTER INTERN · FOSSEE OSDAG (IITB)</text>
    <line x1="36" y1="52" x2="844" y2="52" stroke="{t["line"]}" stroke-width="1"/>

    <!-- Editorial Serif Name -->
    <text x="34" y="128" fill="{t["ink"]}" font-size="66" font-style="italic" font-weight="400" letter-spacing="-1" class="serif">Md</text>
    <text x="34" y="192" fill="{t["ink"]}" font-size="66" font-style="italic" font-weight="400" letter-spacing="-1" class="serif">Adnan</text>

    <!-- Traditional Vermilion Hanko Stamp ("証" = Proof / Verification) -->
    <g transform="translate(268, 134)">
      <rect x="0" y="0" width="28" height="54" rx="3" fill="none" stroke="{t["accent"]}" stroke-width="1.6"/>
      <rect x="2.5" y="2.5" width="23" height="49" rx="1.5" fill="none" stroke="{t["accent"]}" stroke-width="0.6" opacity="0.65"/>
      <text x="14" y="25" text-anchor="middle" fill="{t["accent"]}" font-size="15" font-weight="700" class="serif">証</text>
      <text x="14" y="45" text-anchor="middle" fill="{t["accent"]}" font-size="9" font-weight="700" letter-spacing="0.5" class="mono">Z3</text>
    </g>

    <!-- Crisp bottom telemetry strip -->
    <line x1="36" y1="234" x2="546" y2="234" stroke="{t["line"]}" stroke-width="1"/>
    <text x="36" y="259" fill="{t["sub"]}" font-size="10.5" letter-spacing="1.5" class="mono">911 CONTRIBUTIONS (2026)  ·  37 MERGED PRs  ·  26 REVIEWS</text>
    <text x="36" y="277" fill="{t["muted"]}" font-size="10" letter-spacing="1.5" class="mono">FORMAL VERIFICATION · CALIBRATED NIDS · MCP INFRASTRUCTURE</text>

    <!-- Right Hinokami / Grimoire Orbital Astrolabe -->
    <g transform="translate(712, 168)">
      <!-- Outer Sealing Compass -->
      <g class="rot-cw">
        <circle cx="0" cy="0" r="96" fill="none" stroke="{t["ring_outer"]}" stroke-width="1" stroke-dasharray="2 6"/>
        <circle cx="0" cy="0" r="84" fill="none" stroke="{t["ring_outer"]}" stroke-width="0.9"/>
        {"".join(ticks)}
      </g>

      <!-- Middle 5-Point Grimoire Star -->
      <g class="rot-ccw">
        <circle cx="0" cy="0" r="68" fill="none" stroke="{t["gold"]}" stroke-width="0.7" opacity="0.45"/>
        <polygon points="{star_poly}" fill="none" stroke="{t["ring_mid"]}" stroke-width="0.9" opacity="0.75"/>
        {"".join(pent_dots)}
      </g>

      <!-- Inner Tomoe Ring -->
      <circle cx="0" cy="0" r="46" fill="none" stroke="{t["ring_mid"]}" stroke-width="0.85" opacity="0.65"/>
      <g class="rot-inner">
        <circle cx="0" cy="0" r="35" fill="none" stroke="{t["accent"]}" stroke-width="0.85" opacity="0.55"/>
        {"".join(tomoe)}
      </g>

      <!-- Pulsing Vermilion Core -->
      <circle cx="0" cy="0" r="9" fill="none" stroke="{t["accent"]}" stroke-width="1" class="sonar"/>
      <circle cx="0" cy="0" r="4.8" fill="{t["accent"]}"/>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="879" height="295" rx="8" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def record_svg(t):
    cells = []
    # 2 columns x 3 rows architectural ledger
    for idx, (num, title, detail) in enumerate(LEDGER_ITEMS):
        col = idx % 2
        row = idx // 2
        x = 36 if col == 0 else 458
        y = 80 + row * 68

        cells.append(
            f'<text x="{x}" y="{y}" fill="{t["accent"]}" font-size="10.5" font-weight="700" letter-spacing="1.4" class="mono">{num}</text>'
            f'<text x="{x + 30}" y="{y}" fill="{t["ink"]}" font-size="14" font-weight="600" class="sans">{title}</text>'
            f'<text x="{x + 30}" y="{y + 20}" fill="{t["sub"]}" font-size="11" letter-spacing="0.2" class="mono">{detail}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 268" width="100%" height="268">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="267" rx="8" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>

  <text x="36" y="32" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.4" class="mono">LEDGER</text>
  <text x="844" y="32" text-anchor="end" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.6" class="mono">記録 // VERIFIED 2026</text>
  <line x1="36" y1="45" x2="844" y2="45" stroke="{t["line"]}" stroke-width="1"/>

  <!-- Row dividers & vertical spine -->
  <line x1="36" y1="117" x2="844" y2="117" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="36" y1="185" x2="844" y2="185" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="440" y1="56" x2="440" y2="252" stroke="{t["line"]}" stroke-width="1"/>

  {"".join(cells)}
</svg>
"""


def signal_svg(t, total, weeks, is_live):
    weekly_totals = [sum(col[:7]) for col in weeks]
    max_week = max(weekly_totals) if weekly_totals and max(weekly_totals) > 0 else 1

    bars = []
    tiles = []
    start_x = 40
    step_x = 15.5

    for w_idx, col in enumerate(weeks):
        x = round(start_x + w_idx * step_x, 1)
        w_sum = weekly_totals[w_idx]

        # Top seismograph bar
        bar_h = 3.0 if w_sum == 0 else max(5.0, round((w_sum / max_week) * 44.0, 1))
        bar_y = round(106.0 - bar_h, 1)
        if w_sum == 0:
            b_col = t["levels"][0]
        elif w_sum >= max_week * 0.72:
            b_col = t["accent"]
        elif w_sum >= max_week * 0.42:
            b_col = t["gold"]
        else:
            b_col = t["levels"][2]
        bars.append(f'<rect x="{x}" y="{bar_y}" width="9" height="{bar_h}" rx="1.5" fill="{b_col}"/>')

        # Bottom 7-day ink-tile matrix
        for d_idx, count in enumerate(col[:7]):
            if count == 0:
                lvl = 0
            elif count <= 2:
                lvl = 1
            elif count <= 5:
                lvl = 2
            elif count <= 9:
                lvl = 3
            else:
                lvl = 4
            ty = round(118 + d_idx * 9.5, 1)
            tiles.append(f'<rect x="{x}" y="{ty}" width="9" height="6" rx="1.2" fill="{t["levels"][lvl]}"/>')

    right_label = (
        f"{total:,} CONTRIBUTIONS · 52-WEEK CADENCE"
        if is_live and total is not None
        else f"{total:,} CONTRIBUTIONS (2026) · SYNC VIA ACTIONS"
    )
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 222" width="100%" height="222">
  <defs>
    <clipPath id="cadenceClip">
      <rect x="36" y="56" width="808" height="132"/>
    </clipPath>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .scan {{ animation: sweepX 7.5s ease-in-out infinite; }}
      @keyframes sweepX {{
        0% {{ transform: translateX(0px); opacity: 0; }}
        10% {{ opacity: 0.7; }}
        90% {{ opacity: 0.7; }}
        100% {{ transform: translateX(804px); opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="879" height="221" rx="8" fill="{t["bg"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="36" y="32" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.4" class="mono">CADENCE</text>
  <text x="844" y="32" text-anchor="end" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.5" class="mono">{right_label}</text>
  <line x1="36" y1="45" x2="844" y2="45" stroke="{t["line"]}" stroke-width="1"/>

  <!-- Seismograph baseline -->
  <line x1="36" y1="109" x2="844" y2="109" stroke="{t["line"]}" stroke-width="1"/>

  <!-- Weekly vertical bars + 7-day tile strip -->
  {"".join(bars)}
  {"".join(tiles)}

  <!-- Subtle animated vermilion scanner hairline -->
  <g clip-path="url(#cadenceClip)">
    <line x1="38" y1="58" x2="38" y2="186" stroke="{t["accent"]}" stroke-width="1.2" class="scan"/>
  </g>

  <text x="36" y="206" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.2" class="mono">UPDATED {updated} UTC</text>
  <g transform="translate(724, 200)">
    <text x="-10" y="5" text-anchor="end" fill="{t["muted"]}" font-size="9.5" letter-spacing="1" class="mono">QUIET</text>
    <rect x="0" y="-1" width="10" height="6" rx="1.2" fill="{t["levels"][0]}"/>
    <rect x="15" y="-1" width="10" height="6" rx="1.2" fill="{t["levels"][1]}"/>
    <rect x="30" y="-1" width="10" height="6" rx="1.2" fill="{t["levels"][2]}"/>
    <rect x="45" y="-1" width="10" height="6" rx="1.2" fill="{t["levels"][3]}"/>
    <rect x="60" y="-1" width="10" height="6" rx="1.2" fill="{t["levels"][4]}"/>
    <text x="80" y="5" fill="{t["muted"]}" font-size="9.5" letter-spacing="1" class="mono">PEAK</text>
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
      .stroke-run {{ stroke-dasharray: 84 796; animation: glide 6s linear infinite; }}
      @keyframes glide {{ from {{ stroke-dashoffset: 880; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <line x1="0" y1="14" x2="880" y2="14" stroke="{t["line"]}" stroke-width="1"/>
  <line x1="0" y1="14" x2="880" y2="14" stroke="{t["accent"]}" stroke-width="1.5" class="stroke-run"/>
  <text x="440" y="48" text-anchor="middle" fill="{t["muted"]}" font-size="10.5" letter-spacing="2.6" class="mono">VERIFY BEFORE TRUST  ·  WRITE FROM SCRATCH  ·  PATNA, INDIA</text>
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
        write_svg(f"oss-{mode}.svg", section_svg(t, "OPEN SOURCE", "貢献 // UPSTREAM"))
        write_svg(f"work-{mode}.svg", section_svg(t, "SELECTED SYSTEMS", "構築 // WORK"))
        write_svg(f"links-{mode}.svg", section_svg(t, "ELSEWHERE", "所在 // LINKS"))
        write_svg(f"footer-{mode}.svg", footer_svg(t))

    status = "live GitHub GraphQL" if is_live else "local preview"
    print(f"Generated 14 Sumi-e SVGs in {ASSETS_DIR}/ ({status}).")


if __name__ == "__main__":
    main()