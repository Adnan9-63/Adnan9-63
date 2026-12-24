import json
import math
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GH_USER", "Adnan9-63")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS_DIR = "assets"

# Strictly ZERO blue, cyan, teal, or purple tones.
# Pure OLED black / archival paper, chalk white, neutral ash, warm bone, and crimson.
THEMES = {
    "dark": {
        "plate": "#050505",
        "border": "#1B1B1A",
        "ink": "#F4F4F2",
        "sub": "#9B9B95",
        "muted": "#5E5E58",
        "hairline": "#1D1D1B",
        "accent": "#E11D2E",
        "accent_dim": "#5A0D15",
        "accent_deep": "#2A060A",
        "bone": "#E8D8BE",
        "contour_lo": "#232321",
        "contour_mid": "#4A4A45",
        "contour_hi": "#8C8C84",
        "levels": ["#131312", "#2D2D2A", "#666660", "#D4D4CE", "#E11D2E"],
        "scan_bg": "#000000",
    },
    "light": {
        "plate": "#FBFBF9",
        "border": "#E5E4DF",
        "ink": "#0A0A09",
        "sub": "#555550",
        "muted": "#8F8F88",
        "hairline": "#E8E7E2",
        "accent": "#C81E2B",
        "accent_dim": "#DFA5AA",
        "accent_deep": "#F2DCDE",
        "bone": "#7A6A53",
        "contour_lo": "#DFDED9",
        "contour_mid": "#B4B4AD",
        "contour_hi": "#5A5A54",
        "levels": ["#F0EFEA", "#D4D3CD", "#96968E", "#2E2E2B", "#C81E2B"],
        "scan_bg": "#FFFFFF",
    },
}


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
                "User-Agent": "adnan-hardware-svg-gen",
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

    # Calibrated preview matching your real 2026 Oct-Dec surge until Actions syncs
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
    """Spacious editorial grotesque left + Animated CRT Phosphor Impact-Eye Medallion right."""
    dots = []
    cx_center, cy_center = 696.0, 140.0
    cols, rows = 33, 27
    pitch = 6.2
    half_w = (cols - 1) * pitch / 2.0
    half_h = (rows - 1) * pitch / 2.0

    # Tilt eye -13 deg for sharp manga impact silhouette
    theta = math.radians(-13.0)
    cos_t, sin_t = math.cos(theta), math.sin(theta)

    for r_i in range(rows):
        for c_i in range(cols):
            dx = c_i * pitch - half_w
            dy = r_i * pitch - half_h
            nx = dx / 100.0
            ny = dy / 86.0
            rad = math.hypot(nx, ny)
            if rad > 1.0:
                continue

            # Rotated coordinates for the anime impact eye
            ex = nx * cos_t - ny * sin_t
            ey = nx * sin_t + ny * cos_t

            # Almond eye curves (wider, dramatic upper lash arc)
            if abs(ex) <= 0.80:
                arch = max(0.0, 1.0 - (ex / 0.80) ** 2)
                y_top = -0.37 * (arch ** 0.85) - 0.02
                y_bot = 0.27 * (arch ** 1.05) + 0.04
            else:
                y_top, y_bot = 1.0, -1.0

            in_eye = (abs(ex) <= 0.78) and (y_top <= ey <= y_bot)
            # Thick top manga lash gap
            in_lash = (abs(ex) <= 0.82) and (y_top - 0.11 <= ey < y_top)

            # Iris & pupil (slightly shifted for intense lock-on gaze)
            ix, iy = ex - 0.07, ey - 0.01
            r_iris = math.hypot(ix, iy)

            # 4-point Asta headband star rays in outer crimson field
            star_ray = (abs(nx) * abs(ny) < 0.028) and (rad > 0.56) and (rad < 0.96)

            px = round(cx_center + dx, 1)
            py = round(cy_center + dy, 1)

            # Determine phosphor dot color, radius, and animation wave group
            wave_idx = (c_i + r_i) % 4
            cls = f"w{wave_idx}"

            if in_lash:
                continue  # Negative space ink lash outline
            elif in_eye:
                if 0.145 <= r_iris <= 0.245:
                    continue  # Stark black iris ring (impact frame contrast)
                elif r_iris < 0.145:
                    # Glowing crimson pupil + 1 white specular catchlight
                    if ix < -0.02 and iy < -0.02 and r_iris > 0.05:
                        color, radius, cls = t["ink"], 2.3, "eye-core"
                    else:
                        color, radius, cls = t["accent"], 2.4, "eye-core"
                else:
                    # Bright chalk-white sclera phosphor dots
                    color, radius = t["ink"], 2.15
            else:
                if star_ray:
                    color, radius = t["accent"], 2.2
                elif rad > 0.86:
                    color, radius = t["accent_deep"], 1.5
                elif rad > 0.64:
                    color, radius = t["accent_dim"], 1.85
                else:
                    color, radius = t["accent"], 1.95

            dots.append(f'<circle cx="{px}" cy="{py}" r="{radius}" fill="{color}" class="{cls}"/>')

    # Subtle CRT horizontal scanline mask over the medallion
    scanlines = []
    for y_s in range(38, 244, 4):
        scanlines.append(
            f'<line x1="582" y1="{y_s}" x2="810" y2="{y_s}" stroke="{t["scan_bg"]}" stroke-width="1" opacity="0.28"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 280" width="100%" height="280">
  <defs>
    <clipPath id="heroClip">
      <rect x="0.5" y="0.5" width="879" height="279" rx="16"/>
    </clipPath>
    <radialGradient id="crtGlow" cx="79%" cy="50%" r="28%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.16"/>
      <stop offset="65%" stop-color="{t["accent"]}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{t["plate"]}" stop-opacity="0"/>
    </radialGradient>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .blink {{ animation: pulseDot 2.2s ease-in-out infinite; }}
      .w0 {{ animation: crtWave 3.2s ease-in-out infinite 0.0s; }}
      .w1 {{ animation: crtWave 3.2s ease-in-out infinite 0.8s; }}
      .w2 {{ animation: crtWave 3.2s ease-in-out infinite 1.6s; }}
      .w3 {{ animation: crtWave 3.2s ease-in-out infinite 2.4s; }}
      .eye-core {{ animation: coreLock 2.4s ease-in-out infinite; }}
      .crt-beam {{ animation: beamY 4.6s linear infinite; }}
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes crtWave {{ 0%, 100% {{ opacity: 0.96; }} 50% {{ opacity: 0.42; }} }}
      @keyframes coreLock {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.65; }} }}
      @keyframes beamY {{ 0% {{ transform: translateY(-20px); opacity: 0; }} 15% {{ opacity: 0.22; }} 85% {{ opacity: 0.22; }} 100% {{ transform: translateY(230px); opacity: 0; }} }}
    </style>
  </defs>

  <g clip-path="url(#heroClip)">
    <rect width="880" height="280" fill="{t["plate"]}"/>
    <rect width="880" height="280" fill="url(#crtGlow)"/>

    <!-- Top micro status bar -->
    <text x="40" y="40" fill="{t["muted"]}" font-size="10.5" letter-spacing="2" class="mono">ADNAN9-63  /  IIT PATNA</text>
    <rect x="40" y="54" width="6" height="6" rx="1" fill="{t["accent"]}" class="blink"/>
    <text x="54" y="60.5" fill="{t["sub"]}" font-size="10.5" letter-spacing="1.4" class="mono">WINTER INTERN · FOSSEE OSDAG (IIT BOMBAY)</text>

    <!-- Crisp neo-grotesque display title -->
    <text x="38" y="148" fill="{t["ink"]}" font-size="62" font-weight="600" letter-spacing="-2.4" class="sans">Md Adnan</text>
    <text x="41" y="182" fill="{t["sub"]}" font-size="15" font-weight="400" letter-spacing="-0.1" class="sans">AI systems, formal verification &amp; calibrated security.</text>

    <!-- Bottom hardware index strip -->
    <line x1="40" y1="222" x2="520" y2="222" stroke="{t["hairline"]}" stroke-width="1"/>
    <text x="40" y="246" fill="{t["muted"]}" font-size="10.5" letter-spacing="1.5" class="mono">911 CONTRIBS (2026)  ·  37 MERGED PRs  ·  DAY 295 / 300</text>

    <!-- Right CRT Phosphor Medallion -->
    {"".join(dots)}
    {"".join(scanlines)}
    <rect x="580" y="34" width="232" height="14" fill="{t["ink"]}" opacity="0.08" class="crt-beam"/>
    <text x="696" y="258" text-anchor="middle" fill="{t["muted"]}" font-size="9.5" letter-spacing="2" class="mono">CRT // IMPACT_FRAME.01</text>
  </g>

  <rect x="0.5" y="0.5" width="879" height="279" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def instruments_svg(t, total):
    """Side-by-side recent.design hardware cards: 3D Topographic Ascent + Checkerboard Pixel Thinking Sphere."""
    # --- LEFT CARD: 3D TOPOGRAPHIC MOUNTAIN (x: 0..536, y: 0..316) ---
    cx, base_y = 268.0, 214.0
    compass_ticks = []
    for i in range(36):
        ang = math.radians(i * 10)
        is_maj = i % 9 == 0
        r1 = 152 if is_maj else 158
        r2 = 166
        # Perspective ellipse scale (ry/rx = 0.31)
        x1, y1 = cx + r1 * math.cos(ang), base_y + r1 * 0.31 * math.sin(ang)
        x2, y2 = cx + r2 * math.cos(ang), base_y + r2 * 0.31 * math.sin(ang)
        col = t["sub"] if is_maj else t["contour_lo"]
        w = "1.3" if is_maj else "0.9"
        compass_ticks.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"/>'
        )

    contours = []
    num_layers = 21
    for layer in range(num_layers):
        frac = layer / (num_layers - 1)  # 0 at base -> 1 at peak
        # Bell/ridge profile curve
        radius = 146.0 * ((1.0 - frac * 0.94) ** 0.88)
        y_off = base_y - (frac ** 0.92) * 116.0
        x_shift = math.sin(frac * math.pi) * 6.0

        pts = []
        steps = 48
        for s in range(steps):
            ang = (2.0 * math.pi * s) / steps
            # Organic mountain ridge ridges (stronger mid-elevation, smooth at summit)
            ridge = 1.0 + (1.0 - frac * 0.65) * (
                0.13 * math.cos(2.0 * ang - 0.5)
                + 0.08 * math.sin(3.0 * ang + 0.9)
                + 0.04 * math.cos(5.0 * ang)
            )
            px = cx + x_shift + radius * ridge * math.cos(ang)
            py = y_off + radius * ridge * 0.31 * math.sin(ang)
            pts.append(f"{px:.1f},{py:.1f}")

        if layer % 5 == 0 or layer == num_layers - 1:
            stroke = t["contour_hi"]
            sw = "1.1"
        elif frac > 0.5:
            stroke = t["contour_mid"]
            sw = "0.85"
        else:
            stroke = t["contour_lo"]
            sw = "0.8"

        contours.append(
            f'<polygon points="{" ".join(pts)}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'
        )

    # --- RIGHT CARD: INCEPTION CHECKERBOARD PIXEL SPHERE (x: 552..880, y: 0..316) ---
    scx, scy = 716.0, 148.0
    cell = 11.0
    grid_n = 10
    start_gx = scx - (grid_n * cell) / 2.0
    start_gy = scy - (grid_n * cell) / 2.0

    checker_cells = []
    for gy in range(grid_n):
        for gx in range(grid_n):
            px = start_gx + gx * cell
            py = start_gy + gy * cell
            # Checkerboard phase groups so the sphere morphs cleanly between states
            parity = (gx + gy) % 2
            ring = int(math.hypot(gx - 4.5, gy - 4.5))
            if gx == 4 and gy == 4:
                # Subtle single crimson pulse pixel at core
                checker_cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{t["accent"]}" class="core-pix"/>'
                )
            elif parity == 0:
                cls = "ch-a" if ring % 2 == 0 else "ch-b"
                checker_cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{t["ink"]}" class="{cls}"/>'
                )
            else:
                cls = "ch-c" if ring % 2 == 0 else "ch-d"
                checker_cells.append(
                    f'<rect x="{px:.1f}" y="{py:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{t["ink"]}" class="{cls}"/>'
                )

    total_str = f"{total:,}" if total is not None else "911"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 316" width="100%" height="316">
  <defs>
    <clipPath id="sphereClip">
      <circle cx="{scx:.1f}" cy="{scy:.1f}" r="50"/>
    </clipPath>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}

      /* Topographic ascent animations */
      .route-climb {{ stroke-dasharray: 5 5; animation: march 1.8s linear infinite; }}
      .summit-ping {{ transform-origin: 0px 0px; animation: ping 2.6s cubic-bezier(0, 0, 0.2, 1) infinite; }}
      .scrubber {{ animation: scrub 7s ease-in-out infinite; }}

      /* Inception checkerboard sphere state morphs (8s cycle) */
      .sphere-drift {{ transform-origin: 0px 0px; animation: subtleRot 16s linear infinite; }}
      .ch-a {{ animation: morphA 8s ease-in-out infinite; }}
      .ch-b {{ animation: morphB 8s ease-in-out infinite; }}
      .ch-c {{ animation: morphC 8s ease-in-out infinite; }}
      .ch-d {{ animation: morphD 8s ease-in-out infinite; }}
      .core-pix {{ animation: coreFlash 8s ease-in-out infinite; }}

      /* Cycling monochrome thinking labels (4 states x 2s = 8s) */
      .st1 {{ opacity: 0; animation: stateCycle 8s ease-in-out infinite 0s; }}
      .st2 {{ opacity: 0; animation: stateCycle 8s ease-in-out infinite 2s; }}
      .st3 {{ opacity: 0; animation: stateCycle 8s ease-in-out infinite 4s; }}
      .st4 {{ opacity: 0; animation: stateCycle 8s ease-in-out infinite 6s; }}

      @keyframes march {{ from {{ stroke-dashoffset: 20; }} to {{ stroke-dashoffset: 0; }} }}
      @keyframes ping {{ 0% {{ transform: scale(1); opacity: 0.85; }} 100% {{ transform: scale(3.2); opacity: 0; }} }}
      @keyframes scrub {{ 0% {{ transform: translateX(0px); }} 50% {{ transform: translateX(355px); }} 100% {{ transform: translateX(0px); }} }}
      @keyframes subtleRot {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}

      @keyframes morphA {{ 0%, 100% {{ opacity: 0.95; }} 25% {{ opacity: 0.12; }} 50% {{ opacity: 0.85; }} 75% {{ opacity: 0.25; }} }}
      @keyframes morphB {{ 0%, 100% {{ opacity: 0.85; }} 25% {{ opacity: 0.95; }} 50% {{ opacity: 0.10; }} 75% {{ opacity: 0.90; }} }}
      @keyframes morphC {{ 0%, 100% {{ opacity: 0.08; }} 25% {{ opacity: 0.92; }} 50% {{ opacity: 0.15; }} 75% {{ opacity: 0.88; }} }}
      @keyframes morphD {{ 0%, 100% {{ opacity: 0.10; }} 25% {{ opacity: 0.20; }} 50% {{ opacity: 0.95; }} 75% {{ opacity: 0.12; }} }}
      @keyframes coreFlash {{ 0%, 20% {{ opacity: 1; }} 30%, 90% {{ opacity: 0.15; }} 100% {{ opacity: 1; }} }}

      @keyframes stateCycle {{
        0% {{ opacity: 0; transform: translateY(3px); }}
        6%, 20% {{ opacity: 1; transform: translateY(0px); }}
        25%, 100% {{ opacity: 0; transform: translateY(-3px); }}
      }}
    </style>
  </defs>

  <!-- ==================== LEFT CARD: 3D TOPOGRAPHIC ASCENT ==================== -->
  <rect x="0.5" y="0.5" width="536" height="315" rx="16" fill="{t["plate"]}" stroke="{t["border"]}" stroke-width="1"/>

  <!-- Card Header (Route Mont Blanc style) -->
  <text x="26" y="34" fill="{t["ink"]}" font-size="14" font-weight="600" class="sans">Route</text>
  <text x="72" y="34" fill="{t["muted"]}" font-size="14" font-weight="400" class="sans">2026 Ascent</text>
  <circle cx="484" cy="29" r="10.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <text x="484" y="32.5" text-anchor="middle" fill="{t["muted"]}" font-size="10" class="mono">&lt;</text>
  <circle cx="510" cy="29" r="10.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <text x="510" y="32.5" text-anchor="middle" fill="{t["muted"]}" font-size="10" class="mono">&gt;</text>

  <!-- Compass Base & 3D Contour Stack -->
  <ellipse cx="{cx:.1f}" cy="{base_y:.1f}" rx="158" ry="49" fill="none" stroke="{t["hairline"]}" stroke-width="1"/>
  {"".join(compass_ticks)}
  <text x="{cx:.1f}" y="{base_y + 62:.1f}" text-anchor="middle" fill="{t["muted"]}" font-size="8.5" class="mono">S</text>
  <text x="{cx + 174:.1f}" y="{base_y + 3:.1f}" text-anchor="start" fill="{t["muted"]}" font-size="8.5" class="mono">E</text>
  <text x="{cx - 174:.1f}" y="{base_y + 3:.1f}" text-anchor="end" fill="{t["muted"]}" font-size="8.5" class="mono">W</text>

  {"".join(contours)}

  <!-- Animated Ascent Path up the Ridge -->
  <path d="M 244 242 Q 214 214 196 184 Q 248 164 318 152 Q 294 124 268 98"
        fill="none" stroke="{t["ink"]}" stroke-width="1.5" stroke-opacity="0.85" class="route-climb"/>

  <!-- Waypoint 1: Start (IITP) -->
  <circle cx="244" cy="242" r="7" fill="{t["ink"]}"/>
  <text x="244" y="245.5" text-anchor="middle" fill="{t["plate"]}" font-size="9" font-weight="700" class="mono">S</text>
  <text x="230" y="245" text-anchor="end" fill="{t["sub"]}" font-size="9.5" letter-spacing="1" class="mono">IIT PATNA</text>

  <!-- Waypoint 2: RookieCTF #1 -->
  <circle cx="196" cy="184" r="4.5" fill="{t["bone"]}" stroke="{t["plate"]}" stroke-width="1.5"/>
  <text x="184" y="187" text-anchor="end" fill="{t["sub"]}" font-size="9.5" letter-spacing="1" class="mono">ROOKIECTF #1</text>

  <!-- Waypoint 3: 37 Merged PRs -->
  <circle cx="318" cy="152" r="4.5" fill="{t["ink"]}" stroke="{t["plate"]}" stroke-width="1.5"/>
  <text x="330" y="155" text-anchor="start" fill="{t["sub"]}" font-size="9.5" letter-spacing="1" class="mono">37 MERGED PRs</text>

  <!-- Waypoint 4: Summit Beacon (FOSSEE IITB) -->
  <g transform="translate(268, 98)">
    <circle cx="0" cy="0" r="5" fill="none" stroke="{t["accent"]}" stroke-width="1.2" class="summit-ping"/>
    <circle cx="0" cy="0" r="5" fill="{t["accent"]}" stroke="{t["plate"]}" stroke-width="1.5"/>
  </g>
  <text x="282" y="95" text-anchor="start" fill="{t["ink"]}" font-size="10" font-weight="600" letter-spacing="1" class="mono">FOSSEE IITB</text>

  <!-- Bottom Playback Scrubber Bar -->
  <circle cx="32" cy="288" r="9.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>
  <polygon points="30,284.5 36,288 30,291.5" fill="{t["ink"]}"/>
  <line x1="54" y1="288" x2="420" y2="288" stroke="{t["hairline"]}" stroke-width="1.6" stroke-linecap="round"/>
  <circle cx="58" cy="288" r="3" fill="{t["ink"]}" class="scrubber"/>
  <text x="512" y="291.5" text-anchor="end" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.2" class="mono">{total_str} CONTRIBS</text>

  <!-- ==================== RIGHT CARD: INCEPTION THINKING SPHERE ==================== -->
  <rect x="552.5" y="0.5" width="327" height="315" rx="16" fill="{t["plate"]}" stroke="{t["border"]}" stroke-width="1"/>

  <text x="576" y="34" fill="{t["muted"]}" font-size="10" letter-spacing="2" class="mono">CORE STATE</text>
  <text x="856" y="34" text-anchor="end" fill="{t["accent"]}" font-size="10" font-weight="600" letter-spacing="1.4" class="mono">Z3 // MCP</text>

  <!-- Shifting Monochrome Checkerboard Sphere -->
  <g clip-path="url(#sphereClip)">
    <g transform="translate({scx:.1f}, {scy:.1f})">
      <g class="sphere-drift">
        <g transform="translate({-scx:.1f}, {-scy:.1f})">
          {"".join(checker_cells)}
        </g>
      </g>
    </g>
  </g>
  <circle cx="{scx:.1f}" cy="{scy:.1f}" r="50.5" fill="none" stroke="{t["border"]}" stroke-width="0.8"/>

  <!-- Cycling Thinking-State Label -->
  <g text-anchor="middle" font-size="14" font-weight="500" letter-spacing="0.3" class="sans" fill="{t["sub"]}">
    <text x="{scx:.1f}" y="238" class="st1">Verifying</text>
    <text x="{scx:.1f}" y="238" class="st2">Calibrating</text>
    <text x="{scx:.1f}" y="238" class="st3">Auditing</text>
    <text x="{scx:.1f}" y="238" class="st4">Shipping</text>
  </g>

  <line x1="576" y1="268" x2="856" y2="268" stroke="{t["hairline"]}" stroke-width="1"/>
  <text x="{scx:.1f}" y="291" text-anchor="middle" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.6" class="mono">PROOFS OVER GUESSES</text>
</svg>
"""


def activity_svg(t, total, weeks, is_live):
    """Live 52-week monochrome + crimson square pixel matrix synced by GitHub Actions."""
    pixels = []
    start_x = 40.0
    start_y = 56.0
    step_x = 15.45
    step_y = 11.2

    for w_idx, col in enumerate(weeks):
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
            px = round(start_x + w_idx * step_x, 1)
            py = round(start_y + d_idx * step_y, 1)
            pixels.append(f'<rect x="{px}" y="{py}" width="9.5" height="7.5" rx="1.2" fill="{t["levels"][lvl]}"/>')

    right_label = (
        f"{total:,} CONTRIBUTIONS · LIVE 52-WEEK PIXEL MATRIX"
        if is_live and total is not None
        else f"{total:,} CONTRIBUTIONS (2026) · SYNC VIA ACTIONS"
    )
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 166" width="100%" height="166">
  <defs>
    <clipPath id="actClip">
      <rect x="38" y="54" width="804" height="82"/>
    </clipPath>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .scan {{ animation: scanAcross 8s linear infinite; }}
      @keyframes scanAcross {{ 0% {{ transform: translateX(0px); opacity: 0; }} 8% {{ opacity: 0.7; }} 92% {{ opacity: 0.7; }} 100% {{ transform: translateX(802px); opacity: 0; }} }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="879" height="165" rx="16" fill="{t["plate"]}" stroke="{t["border"]}" stroke-width="1"/>
  <text x="40" y="34" fill="{t["muted"]}" font-size="10" letter-spacing="2.2" class="mono">SIGNAL</text>
  <text x="840" y="34" text-anchor="end" fill="{t["muted"]}" font-size="10" letter-spacing="1.4" class="mono">{right_label}</text>

  {"".join(pixels)}

  <g clip-path="url(#actClip)">
    <line x1="40" y1="54" x2="40" y2="136" stroke="{t["accent"]}" stroke-width="1.2" class="scan"/>
  </g>

  <text x="40" y="151" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.2" class="mono">UPDATED {updated} UTC</text>
  <g transform="translate(724, 145)">
    <text x="-10" y="5" text-anchor="end" fill="{t["muted"]}" font-size="9.5" letter-spacing="1" class="mono">LESS</text>
    <rect x="0" y="-1" width="9.5" height="6.5" rx="1" fill="{t["levels"][0]}"/>
    <rect x="14" y="-1" width="9.5" height="6.5" rx="1" fill="{t["levels"][1]}"/>
    <rect x="28" y="-1" width="9.5" height="6.5" rx="1" fill="{t["levels"][2]}"/>
    <rect x="42" y="-1" width="9.5" height="6.5" rx="1" fill="{t["levels"][3]}"/>
    <rect x="56" y="-1" width="9.5" height="6.5" rx="1" fill="{t["levels"][4]}"/>
    <text x="74" y="5" fill="{t["muted"]}" font-size="9.5" letter-spacing="1" class="mono">PEAK</text>
  </g>
</svg>
"""


def nightdive_svg(t):
    """Night Dive pixel animation strip: 8-bit crimson-cloaked diver streaking through a dark pixel tunnel."""
    # Parallax pixel tunnel dots (repeated across 0..1760 so seamless infinite scroll works)
    far_dots = []
    near_dots = []
    for i in range(44):
        x = (i * 41 + 17) % 880
        y = 18 + ((i * 29 + 11) % 86)
        fill = t["hairline"] if i % 3 else t["muted"]
        op = "0.55" if i % 3 else "0.35"
        for shift in (0, 880):
            far_dots.append(f'<rect x="{x + shift}" y="{y}" width="3" height="3" fill="{fill}" opacity="{op}"/>')

    for i in range(28):
        x = (i * 63 + 23) % 880
        y = 22 + ((i * 37 + 7) % 78)
        fill = t["bone"] if i % 5 == 0 else t["muted"]
        op = "0.6" if i % 5 == 0 else "0.28"
        for shift in (0, 880):
            near_dots.append(f'<rect x="{x + shift}" y="{y}" width="4" height="4" fill="{fill}" opacity="{op}"/>')

    # Crisp 4px pixel-art diving figure (centered near x=512, y=56)
    # Grid key: W = chalk white, R = crimson cape/accent, D = charcoal suit, B = warm bone spark
    sprite_rows = [
        "............WW..",
        "..........WWWW..",
        "........RRRRWW..",
        "....RRRRRRRRDD..",
        "..RRRRDDDDDDDDW.",
        "....RRDDDDDD....",
        "......DD..DD....",
    ]
    palette = {"W": t["ink"], "R": t["accent"], "D": t["sub"], "B": t["bone"]}
    px_size = 4
    ox, oy = 472, 46
    sprite = []
    for r_i, row in enumerate(sprite_rows):
        for c_i, ch in enumerate(row):
            if ch in palette:
                sprite.append(
                    f'<rect x="{ox + c_i * px_size}" y="{oy + r_i * px_size}" '
                    f'width="{px_size}" height="{px_size}" fill="{palette[ch]}"/>'
                )

    # Pixel spark jet trail streaming diagonally down-left behind diver
    trail_pts = [
        (464, 62, t["bone"], "t1"), (456, 65, t["ink"], "t2"), (448, 67, t["accent"], "t1"),
        (440, 70, t["bone"], "t3"), (430, 72, t["bone"], "t2"), (418, 75, t["ink"], "t1"),
        (404, 78, t["accent"], "t3"), (390, 81, t["bone"], "t2"), (374, 84, t["bone"], "t1"),
        (356, 87, t["sub"], "t3"), (338, 90, t["bone"], "t2"), (316, 93, t["sub"], "t1"),
        # Secondary lower ember stream
        (460, 70, t["bone"], "t2"), (448, 75, t["accent"], "t3"), (436, 79, t["bone"], "t1"),
        (422, 84, t["sub"], "t2"), (406, 89, t["bone"], "t3"), (388, 94, t["sub"], "t1"),
        # Upper stray sparks
        (452, 56, t["accent"], "t3"), (436, 54, t["bone"], "t2"), (416, 58, t["sub"], "t1"),
    ]
    trails = [
        f'<rect x="{tx}" y="{ty}" width="4" height="4" fill="{col}" class="{cls}"/>'
        for tx, ty, col, cls in trail_pts
    ]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 140" width="100%" height="140">
  <defs>
    <clipPath id="diveClip">
      <rect x="0.5" y="0.5" width="879" height="139" rx="16"/>
    </clipPath>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
      .scroll-far {{ animation: driftLeft 18s linear infinite; }}
      .scroll-near {{ animation: driftLeft 9s linear infinite; }}
      .diver-bob {{ animation: bob 2.4s ease-in-out infinite; }}
      .t1 {{ animation: flicker 1.2s steps(2) infinite 0.0s; }}
      .t2 {{ animation: flicker 1.5s steps(2) infinite 0.4s; }}
      .t3 {{ animation: flicker 1.1s steps(2) infinite 0.8s; }}
      @keyframes driftLeft {{ from {{ transform: translateX(0px); }} to {{ transform: translateX(-880px); }} }}
      @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes flicker {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.25; }} }}
    </style>
  </defs>

  <g clip-path="url(#diveClip)">
    <rect width="880" height="140" fill="{t["plate"]}"/>

    <!-- Two-layer scrolling pixel tunnel -->
    <g class="scroll-far">{"".join(far_dots)}</g>
    <g class="scroll-near">{"".join(near_dots)}</g>

    <!-- Diver + flickering pixel spark trail -->
    <g class="diver-bob">
      {"".join(trails)}
      {"".join(sprite)}
    </g>

    <!-- Bottom minimal caption strip -->
    <text x="36" y="124" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.8" class="mono">NIGHT DIVE // DAY 295 OF 300</text>
    <text x="844" y="124" text-anchor="end" fill="{t["muted"]}" font-size="9.5" letter-spacing="1.8" class="mono">VERIFY BEFORE TRUST  ·  PATNA, INDIA</text>
  </g>

  <rect x="0.5" y="0.5" width="879" height="139" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>
"""


def section_svg(t, label, tag):
    """Borderless transparent hairline section rule so Markdown floats cleanly."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 34" width="100%" height="34">
  <defs>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    </style>
  </defs>
  <rect x="0" y="9" width="5" height="5" rx="1" fill="{t["accent"]}"/>
  <text x="14" y="15" fill="{t["ink"]}" font-size="10.5" font-weight="600" letter-spacing="2.4" class="mono">{label}</text>
  <text x="880" y="15" text-anchor="end" fill="{t["muted"]}" font-size="10" letter-spacing="1.6" class="mono">{tag}</text>
  <line x1="0" y1="26" x2="880" y2="26" stroke="{t["hairline"]}" stroke-width="1"/>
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
        write_svg(f"instruments-{mode}.svg", instruments_svg(t, total))
        write_svg(f"activity-{mode}.svg", activity_svg(t, total, weeks, is_live))
        write_svg(f"nightdive-{mode}.svg", nightdive_svg(t))
        write_svg(f"oss-{mode}.svg", section_svg(t, "OPEN SOURCE", "01 // UPSTREAM"))
        write_svg(f"work-{mode}.svg", section_svg(t, "SELECTED SYSTEMS", "02 // WORK"))
        write_svg(f"links-{mode}.svg", section_svg(t, "ELSEWHERE", "03 // LINKS"))

    status = "live GitHub GraphQL" if is_live else "local preview"
    print(f"Generated 14 hardware-pixel SVGs in {ASSETS_DIR}/ ({status}).")


if __name__ == "__main__":
    main()