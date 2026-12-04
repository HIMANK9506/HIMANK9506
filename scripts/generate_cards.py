import base64
import html
import os
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def fetch_avatar_data_uri(username: str) -> str:
    url = f"https://github.com/{username}.png?size=120"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = resp.read()
        b64 = base64.b64encode(data).decode("ascii")
        return f"data:image/png;base64,{b64}"
    except Exception:
        return ""


def write_svg(name: str, content: str) -> None:
    path = ASSETS / name
    path.write_text(content.strip() + "\n", encoding="utf-8")
    ET.fromstring(content.strip())


def build_about_svg(
    username: str,
    display_name: str,
    bio: str,
    followers: int,
    repos: int,
    stars: int,
    avatar_uri: str,
) -> str:
    avatar_el = (
        f'<image href="{avatar_uri}" x="738" y="35" width="108" height="108" clip-path="url(#avatarClip)"/>'
        if avatar_uri
        else '<rect x="738" y="35" width="108" height="108" rx="6" fill="#21262d"/>'
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 178" width="880" height="178">
  <defs>
    <clipPath id="avatarClip">
      <rect x="738" y="35" width="108" height="108" rx="6"/>
    </clipPath>
    <style>
      .mono {{ font-family: 'Courier New', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="177" rx="10" fill="#161b22" stroke="#30363d"/>
  <text x="32" y="42" fill="#4ade80" font-size="13" font-weight="700" letter-spacing="2" class="mono">&gt; ABOUT</text>
  <text x="32" y="80" fill="#f0f6fc" font-size="24" font-weight="700" class="sans">{html.escape(display_name)}</text>
  <text x="32" y="108" fill="#c9d1d9" font-size="14" class="sans">{html.escape(bio)}</text>
  <text x="32" y="144" fill="#8b949e" font-size="12.5" class="mono">{followers} followers · {repos} repositories · ★ {stars} stars</text>
  <rect x="735" y="32" width="114" height="114" rx="8" fill="#0d1117" stroke="#30363d" stroke-width="1.5"/>
  {avatar_el}
</svg>'''


def build_stats_svg(commits: int, prs: int, stars: int, best_streak: str) -> str:
    cols = [
        (str(commits), "COMMITS"),
        (str(prs), "PULL REQS"),
        (str(stars), "STARS"),
        (best_streak, "BEST STREAK"),
    ]
    items = []
    for i, (val, label) in enumerate(cols):
        x = 34 + i * 212
        items.append(
            f'<text x="{x}" y="48" fill="#f0f6fc" font-size="28" font-weight="700" class="sans">{html.escape(val)}</text>'
            f'<text x="{x}" y="72" fill="#8b949e" font-size="11.5" font-weight="600" letter-spacing="1.5" class="mono">{html.escape(label)}</text>'
        )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 96" width="880" height="96">
  <defs>
    <style>
      .mono {{ font-family: 'Courier New', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="95" rx="10" fill="#161b22" stroke="#30363d"/>
  {"".join(items)}
</svg>'''


INVADER_PATTERNS = [
    [
        "..X.....X..",
        "...X...X...",
        "..XXXXXXX..",
        ".XX.XXX.XX.",
        "XXXXXXXXXXX",
        "X.XXXXXXX.X",
        "X.X.....X.X",
        "...XX.XX...",
    ],
    [
        "...XXXXX...",
        ".XXXXXXXXX.",
        "XXXXXXXXXXX",
        "XXX.XXX.XXX",
        "XXXXXXXXXXX",
        "..XX...XX..",
        ".XX.XXX.XX.",
        "XX.......XX",
    ],
    [
        "....XXX....",
        ".XXXXXXXXX.",
        "XXXXXXXXXXX",
        "XX..XXX..XX",
        "XXXXXXXXXXX",
        "..XXX.XXX..",
        ".XX..X..XX.",
        "..XX...XX..",
    ],
    [
        "..XX...XX..",
        "...XX.XX...",
        "..XXXXXXX..",
        ".XX.XXX.XX.",
        "XXXXXXXXXXX",
        ".XXXXXXXXX.",
        "..X.....X..",
        ".X.......X.",
    ],
]


def render_pixel_icon(pattern: list[str], bg: str, fg: str, x0: int = 22, y0: int = 30) -> str:
    rects = [f'<rect x="{x0}" y="{y0}" width="80" height="80" rx="10" fill="{bg}"/>']
    px = 5
    start_x = x0 + 12
    start_y = y0 + 20
    for r, row in enumerate(pattern):
        for c, ch in enumerate(row):
            if ch == "X":
                rects.append(
                    f'<rect x="{start_x + c * px}" y="{start_y + r * px}" width="{px}" height="{px}" fill="{fg}"/>'
                )
    return "\n  ".join(rects)


def build_project_svg(
    title: str,
    desc1: str,
    desc2: str,
    stars: int,
    lang: str,
    lang_color: str,
    icon_bg: str,
    icon_fg: str,
    pattern_idx: int,
) -> str:
    icon = render_pixel_icon(INVADER_PATTERNS[pattern_idx % len(INVADER_PATTERNS)], icon_bg, icon_fg)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 432 140" width="432" height="140">
  <defs>
    <style>
      .mono {{ font-family: 'Courier New', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="431" height="139" rx="10" fill="#161b22" stroke="#30363d"/>
  {icon}
  <text x="120" y="42" fill="#f0f6fc" font-size="15.5" font-weight="700" class="sans">{html.escape(title)}</text>
  <text x="120" y="66" fill="#8b949e" font-size="12" class="sans">{html.escape(desc1)}</text>
  <text x="120" y="84" fill="#8b949e" font-size="12" class="sans">{html.escape(desc2)}</text>
  <text x="120" y="114" fill="#4ade80" font-size="12.5" font-weight="700" class="mono">★ {stars}</text>
  <circle cx="332" cy="110" r="4.5" fill="{lang_color}"/>
  <text x="342" y="114" fill="#8b949e" font-size="12" class="sans">{html.escape(lang)}</text>
</svg>'''


def build_activity_svg(current_streak: str, best_streak: str, this_year: int) -> str:
    # 7 rows x 24 cols heatmap matching the Pixel Studio dark grid
    active = {
        (1, 18): "#4ade80", (1, 21): "#22c55e",
        (2, 13): "#166534", (2, 19): "#166534", (2, 22): "#22c55e",
        (3, 10): "#166534", (3, 14): "#22c55e", (3, 20): "#166534",
        (4, 8): "#22c55e", (4, 17): "#166534", (4, 23): "#4ade80",
        (5, 19): "#4ade80", (5, 22): "#166534",
        (6, 16): "#166534", (6, 21): "#22c55e",
    }
    cells = []
    for r in range(7):
        for c in range(24):
            color = active.get((r, c), "#21262d")
            x = 32 + c * 18
            y = 64 + r * 16
            cells.append(f'<rect x="{x}" y="{y}" width="13" height="13" rx="2.5" fill="{color}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 198" width="880" height="198">
  <defs>
    <style>
      .mono {{ font-family: 'Courier New', Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="879" height="197" rx="10" fill="#161b22" stroke="#30363d"/>
  <text x="32" y="42" fill="#4ade80" font-size="13" font-weight="700" letter-spacing="2" class="mono">&gt; ACTIVITY</text>
  {"".join(cells)}
  <text x="530" y="74" fill="#8b949e" font-size="11" font-weight="600" letter-spacing="1.2" class="mono">CURRENT STREAK</text>
  <text x="530" y="96" fill="#f0f6fc" font-size="20" font-weight="700" class="sans">{html.escape(current_streak)}</text>
  <text x="530" y="124" fill="#8b949e" font-size="11" font-weight="600" letter-spacing="1.2" class="mono">BEST STREAK</text>
  <text x="530" y="146" fill="#f0f6fc" font-size="20" font-weight="700" class="sans">{html.escape(best_streak)}</text>
  <text x="530" y="170" fill="#8b949e" font-size="11" font-weight="600" letter-spacing="1.2" class="mono">THIS YEAR</text>
  <text x="530" y="188" fill="#f0f6fc" font-size="18" font-weight="700" class="sans">{this_year}</text>
</svg>'''


def main() -> None:
    avatar_uri = fetch_avatar_data_uri("HIMANK9506")
    write_svg(
        "about.svg",
        build_about_svg(
            username="HIMANK9506",
            display_name="Techcho",
            bio="Developer building AI companions, IoT gesture systems & automation tools.",
            followers=0,
            repos=24,
            stars=4,
            avatar_uri=avatar_uri,
        ),
    )
    write_svg("stats.svg", build_stats_svg(commits=80, prs=0, stars=4, best_streak="2D"))

    projects = [
        ("-Nexus-AI", "A local AI agent built with FastAPI and Groq", "that automatically patches security issues.", 3, "HTML", "#e34c26", "#2d1215", "#f97316", 0),
        ("android-pc-keep-awake", "Keeps your Android phone awake ONLY when", "plugged into your specific laptop or PC.", 1, "PowerShell", "#012456", "#0f1f38", "#3b82f6", 1),
        ("iot-gesture-tracking", "IoT 3D Gesture & Motion Tracking System", "powered by ESP32, MPU6050 IMU & 3D viz.", 0, "Python", "#3572A5", "#0f2338", "#38bdf8", 2),
        ("jarvis-gen3", "Flagship JARVIS Gen-3 with multimodal vision,", "dual cloud/local execution & automation.", 0, "HTML", "#e34c26", "#2d1410", "#fb7185", 3),
    ]
    for idx, p in enumerate(projects, start=1):
        write_svg(f"proj-{idx}.svg", build_project_svg(*p))

    write_svg("activity.svg", build_activity_svg(current_streak="1 day", best_streak="2 days", this_year=80))
    print("Generated and validated all SVG cards.")


if __name__ == "__main__":
    main()
