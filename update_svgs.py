#!/usr/bin/env python3
"""Regenerate Kaushal Some's Blueprint CAD profile SVGs with live GitHub data.

Stdlib only (zero pip installs required). Writes all light/dark SVGs directly
into the repository root to match README.md.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
from pathlib import Path
import urllib.error
import urllib.request

USERNAME = "kaushalsome7"
FEATURED_REPOS = [
    ("DWG-01", "Personal-About-Page", "card-about"),
    ("DWG-02", "Variable-File-Compressor", "card-compressor"),
    ("DWG-03", "File-Format-Converter", "card-converter"),
    ("DWG-04", "Projects-Portfolio", "card-portfolio"),
]

FALLBACK_DESC = {
    "Personal-About-Page": "Code-editor inspired page (>_ kaushal.some()) with about.py, Journey.java, os_lab.c, and connect.sh.",
    "Variable-File-Compressor": "Client-side compressor for PDF, DOCX, PNG, JPG/JPEG and WebP with a 10%–90% slider and ZIP download.",
    "File-Format-Converter": "Client-side 3-step file converter supporting 13 routes across images, TXT/MD, and PDF with zero uploads.",
    "Projects-Portfolio": "Standalone showcase page for projects with live category filters, search, and light/dark theme toggle.",
}

THEMES = {
    "light": {
        "bg": "#faf5ec",
        "card": "#ffffff",
        "grid_minor": "#e8dfd0",
        "grid_major": "#d6cab6",
        "border": "#1f2937",
        "border_soft": "#9ca3af",
        "text": "#111827",
        "muted": "#4b5563",
        "accent": "#ea580c",
        "accent_soft": "#fff1e6",
        "tag_bg": "#f3ece0",
        "tag_text": "#1f2937",
        "blueprint_blue": "#1e3a5f",
    },
    "dark": {
        "bg": "#12100e",
        "card": "#1b1815",
        "grid_minor": "#211d19",
        "grid_major": "#2f2923",
        "border": "#e5e0d8",
        "border_soft": "#6b635a",
        "text": "#f5f0e8",
        "muted": "#b8afa2",
        "accent": "#f97316",
        "accent_soft": "#2d1a0e",
        "tag_bg": "#24201c",
        "tag_text": "#e5e0d8",
        "blueprint_blue": "#60a5fa",
    },
}

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


def esc(s: str) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fetch_json(url: str) -> dict | list:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "kaushalsome7-profile-updater",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wrap_two_lines(text: str, max_len: int = 50) -> tuple[str, str]:
    text = " ".join((text or "").split())
    if len(text) <= max_len:
        return text, ""
    split = text.rfind(" ", 0, max_len)
    if split == -1:
        split = max_len
    line1 = text[:split].strip()
    rest = text[split:].strip()
    if len(rest) > max_len:
        rest = rest[: max_len - 1].rstrip() + "…"
    return line1, rest


def corner_ticks(w: int, h: int, pad: int, size: int, color: str) -> str:
    x1, y1, x2, y2 = pad, pad, w - pad, h - pad
    return f"""
  <g stroke="{color}" stroke-width="1.5" fill="none">
    <path d="M{x1},{y1+size} V{y1} H{x1+size}"/>
    <path d="M{x2-size},{y1} H{x2} V{y1+size}"/>
    <path d="M{x1},{y2-size} V{y2} H{x1+size}"/>
    <path d="M{x2-size},{y2} H{x2} V{y2-size}"/>
  </g>"""


def make_hero(mode: str, public_repos: int, followers: int, total_stars: int, updated_utc: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="236" viewBox="0 0 1000 236">
  <defs>
    <pattern id="minor-{mode}" width="20" height="20" patternUnits="userSpaceOnUse">
      <path d="M 20 0 L 0 0 0 20" fill="none" stroke="{t['grid_minor']}" stroke-width="0.7"/>
    </pattern>
    <pattern id="major-{mode}" width="100" height="100" patternUnits="userSpaceOnUse">
      <rect width="100" height="100" fill="url(#minor-{mode})"/>
      <path d="M 100 0 L 0 0 0 100" fill="none" stroke="{t['grid_major']}" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1000" height="236" fill="{t['bg']}" rx="8"/>
  <rect width="1000" height="236" fill="url(#major-{mode})" rx="8"/>
  <rect x="12" y="12" width="976" height="212" fill="none" stroke="{t['border_soft']}" stroke-width="1" stroke-dasharray="4 3" rx="4"/>
  {corner_ticks(1000, 236, 12, 14, t['accent'])}

  <text x="36" y="38" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}" letter-spacing="1.2">PROFILE.SPEC // SYNC {esc(updated_utc)}</text>
  <rect x="812" y="23" width="150" height="22" rx="3" fill="{t['accent_soft']}" stroke="{t['accent']}" stroke-width="1"/>
  <text x="887" y="38" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['accent']}" text-anchor="middle" letter-spacing="1">LIVE STATS</text>

  <text x="36" y="74" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t['accent']}">&gt;_ kaushal.some()</text>
  <text x="36" y="124" font-family="{FONT_SANS}" font-size="48" font-weight="800" fill="{t['text']}" letter-spacing="-1">Kaushal Some</text>
  <text x="36" y="156" font-family="{FONT_SANS}" font-size="16" font-weight="600" fill="{t['muted']}">Full-Stack Developer  ·  Software Development  ·  CS/IT Teaching  ·  OS &amp; Networking</text>

  <line x1="36" y1="178" x2="964" y2="178" stroke="{t['grid_major']}" stroke-width="1"/>
  <text x="36" y="202" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}">LOC: Siliguri, Paschim Banga, India</text>
  <text x="370" y="202" font-family="{FONT_MONO}" font-size="11.5" fill="{t['muted']}">EDU: BCA (2023–2026) · MCA (2026–2028) — SIT</text>
  <text x="964" y="202" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['text']}" text-anchor="end">@{USERNAME}</text>

  <g transform="translate(808, 62)">
    <rect x="0" y="0" width="154" height="104" rx="5" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
    <line x1="0" y1="24" x2="154" y2="24" stroke="{t['grid_major']}" stroke-width="1"/>
    <text x="12" y="16" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['accent']}">LIVE METRICS</text>
    <text x="142" y="16" font-family="{FONT_MONO}" font-size="9" fill="{t['muted']}" text-anchor="end">API</text>
    <text x="12" y="47" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">REPOS</text>
    <text x="142" y="47" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t['text']}" text-anchor="end">{public_repos}</text>
    <text x="12" y="69" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">STARS</text>
    <text x="142" y="69" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t['text']}" text-anchor="end">{total_stars}</text>
    <text x="12" y="91" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">FOLLOWERS</text>
    <text x="142" y="91" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t['text']}" text-anchor="end">{followers}</text>
  </g>
</svg>'''


def make_link_pill(mode: str, label: str, tag: str, width: int = 190) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="38" viewBox="0 0 {width} 38">
  <rect x="1" y="1" width="{width-2}" height="36" rx="5" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="1" y="1" width="44" height="36" rx="5" fill="{t['accent']}"/>
  <rect x="38" y="1" width="7" height="36" fill="{t['accent']}"/>
  <text x="23" y="23" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="#ffffff" text-anchor="middle">{esc(tag)}</text>
  <text x="{45 + (width - 45)//2}" y="23" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['text']}" text-anchor="middle">{esc(label)}</text>
</svg>'''


def make_section_head(mode: str, num: str, title: str, right_label: str) -> str:
    t = THEMES[mode]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="44" viewBox="0 0 1000 44">
  <rect width="1000" height="44" fill="{t['bg']}" rx="4"/>
  <rect x="1" y="1" width="998" height="42" fill="none" stroke="{t['grid_major']}" stroke-width="1" rx="4"/>
  <rect x="1" y="1" width="6" height="42" fill="{t['accent']}" rx="2"/>
  <text x="24" y="27" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t['accent']}">{esc(num)}</text>
  <line x1="60" y1="12" x2="60" y2="32" stroke="{t['grid_major']}" stroke-width="1"/>
  <text x="76" y="27" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t['text']}" letter-spacing="1.2">{esc(title)}</text>
  <text x="976" y="27" font-family="{FONT_MONO}" font-size="11" font-weight="600" fill="{t['muted']}" text-anchor="end" letter-spacing="0.8">{esc(right_label)}</text>
</svg>'''


def make_repo_card(mode: str, dwg: str, title: str, desc: str, lang: str, stars: int, forks: int, pushed_date: str) -> str:
    t = THEMES[mode]
    line1, line2 = wrap_two_lines(desc, 50)
    tags = [lang or "Web", f"★ {stars}", f"⑂ {forks}"]
    tag_svg = []
    tx = 22
    for tg in tags:
        tw = max(56, len(tg) * 7.8 + 18)
        tag_svg.append(
            f'<rect x="{tx}" y="114" width="{tw:.0f}" height="22" rx="3" fill="{t["tag_bg"]}" stroke="{t["grid_major"]}" stroke-width="1"/>'
            f'<text x="{tx + tw/2:.1f}" y="129" font-family="{FONT_MONO}" font-size="10.2" font-weight="600" fill="{t["tag_text"]}" text-anchor="middle">{esc(tg)}</text>'
        )
        tx += tw + 8

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="490" height="164" viewBox="0 0 490 164">
  <defs>
    <pattern id="cgrid-{mode}-{dwg}" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="{t['grid_minor']}" stroke-width="0.6"/>
    </pattern>
  </defs>
  <rect x="1" y="1" width="488" height="162" rx="7" fill="{t['card']}" stroke="{t['border']}" stroke-width="1.2"/>
  <rect x="2" y="2" width="486" height="160" rx="6" fill="url(#cgrid-{mode}-{dwg})" opacity="0.7"/>
  {corner_ticks(490, 164, 8, 9, t['accent'])}

  <text x="22" y="28" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['accent']}" letter-spacing="0.8">{esc(dwg)}</text>
  <rect x="352" y="14" width="116" height="20" rx="3" fill="{t['accent_soft']}" stroke="{t['accent']}" stroke-width="0.9"/>
  <text x="410" y="28" font-family="{FONT_MONO}" font-size="9.5" font-weight="700" fill="{t['accent']}" text-anchor="middle">UPD {esc(pushed_date)}</text>

  <text x="22" y="57" font-family="{FONT_SANS}" font-size="18.5" font-weight="800" fill="{t['text']}">{esc(title)}</text>
  <text x="22" y="80" font-family="{FONT_SANS}" font-size="12.5" fill="{t['muted']}">{esc(line1)}</text>
  <text x="22" y="98" font-family="{FONT_SANS}" font-size="12.5" fill="{t['muted']}">{esc(line2)}</text>

  {''.join(tag_svg)}
  <text x="462" y="149" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" fill="{t['blueprint_blue']}" text-anchor="end">VIEW REPO →</text>
</svg>'''


def make_stack_grid(mode: str) -> str:
    t = THEMES[mode]
    cols = [
        ("LANGUAGES & CORE", ["C / C++", "Python", "JavaSE", "DSA · OS · Networking"]),
        ("BACKEND & WEB", ["JavaEE", "PHP · Laravel", "HTML · Tailwind CSS", "JavaScript"]),
        ("DATABASES", ["DBMS", "SQL", "MySQL", "NoSQL"]),
        ("BROWSER & HOSTING", ["Canvas API", "pdf.js · jsPDF", "JSZip", "GitHub Pages"]),
    ]
    blocks = []
    cw = 235
    gap = 12
    x = 12
    for idx, (hdr, items) in enumerate(cols):
        li = []
        y = 58
        for it in items:
            li.append(f'<circle cx="{x+18}" cy="{y-4}" r="2.6" fill="{t["accent"]}"/>')
            li.append(f'<text x="{x+28}" y="{y}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["text"]}">{esc(it)}</text>')
            y += 23
        blocks.append(f'''
  <rect x="{x}" y="12" width="{cw}" height="134" rx="5" fill="{t['card']}" stroke="{t['border_soft']}" stroke-width="1"/>
  <line x1="{x}" y1="38" x2="{x+cw}" y2="38" stroke="{t['grid_major']}" stroke-width="1"/>
  <text x="{x+14}" y="29" font-family="{FONT_MONO}" font-size="10" font-weight="700" fill="{t['accent']}" letter-spacing="0.7">0{idx+1} · {esc(hdr)}</text>
  {''.join(li)}''')
        x += cw + gap

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="158" viewBox="0 0 1000 158">
  <rect width="1000" height="158" fill="{t['bg']}" rx="6"/>
  {''.join(blocks)}
</svg>'''


def fetch_contrib_calendar(username: str, year: int) -> tuple[int, list[list[dict]]]:
    """Fetch exact calendar-year contribution grid via GitHub GraphQL API."""
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return 0, []
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                weekday
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({
        "query": query,
        "variables": {
            "login": username,
            "from": f"{year}-01-01T00:00:00Z",
            "to": f"{year}-12-31T23:59:59Z",
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "kaushalsome7-profile-updater",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        total = int(cal.get("totalContributions", 0))
        weeks = [w["contributionDays"] for w in cal.get("weeks", [])]
        return total, weeks
    except Exception:
        return 0, []


def make_contrib_svg(mode: str, year: int, total: int, weeks: list[list[dict]]) -> str:
    t = THEMES[mode]
    if mode == "light":
        levels = ["#ede4d5", "#fed7aa", "#fb923c", "#ea580c", "#9a3412"]
    else:
        levels = ["#211d19", "#5c2b10", "#9a3412", "#ea580c", "#fb923c"]

    def level_color(count: int) -> str:
        if count <= 0:
            return levels[0]
        if count <= 2:
            return levels[1]
        if count <= 5:
            return levels[2]
        if count <= 9:
            return levels[3]
        return levels[4]

    cell = 13
    gap = 4
    step = cell + gap
    start_x = 58
    start_y = 54
    months_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    rects = []
    month_labels = []
    seen_months = set()

    for wi, week in enumerate(weeks[:53]):
        x = start_x + wi * step
        for day in week:
            wd = int(day.get("weekday", 0))
            cnt = int(day.get("contributionCount", 0))
            date_str = day.get("date", "")
            y = start_y + wd * step
            rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{level_color(cnt)}"><title>{date_str}: {cnt}</title></rect>')
            if date_str and len(date_str) >= 7:
                m_idx = int(date_str[5:7]) - 1
                if m_idx not in seen_months and int(date_str[8:10]) <= 7:
                    seen_months.add(m_idx)
                    month_labels.append(f'<text x="{x}" y="42" font-family="{FONT_MONO}" font-size="10.5" fill="{t["muted"]}">{months_names[m_idx]}</text>')

    day_labels = (
        f'<text x="48" y="{start_y + 1*step + 10}" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}" text-anchor="end">Mon</text>'
        f'<text x="48" y="{start_y + 3*step + 10}" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}" text-anchor="end">Wed</text>'
        f'<text x="48" y="{start_y + 5*step + 10}" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}" text-anchor="end">Fri</text>'
    )

    legend_x = 815
    legend = [f'<text x="{legend_x - 8}" y="200" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}" text-anchor="end">Less</text>']
    for i, c in enumerate(levels):
        legend.append(f'<rect x="{legend_x + i*16}" y="190" width="12" height="12" rx="2" fill="{c}"/>')
    legend.append(f'<text x="{legend_x + 5*16 + 4}" y="200" font-family="{FONT_MONO}" font-size="10" fill="{t["muted"]}">More</text>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="216" viewBox="0 0 1000 216">
  <rect width="1000" height="216" fill="{t['bg']}" rx="8"/>
  <rect x="1" y="1" width="998" height="214" fill="none" stroke="{t['grid_major']}" stroke-width="1" rx="8"/>
  {corner_ticks(1000, 216, 10, 10, t['accent'])}
  <text x="26" y="24" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{t['text']}">{total} contributions in {year}</text>
  <text x="974" y="24" font-family="{FONT_MONO}" font-size="10" fill="{t['muted']}" text-anchor="end">MATCHED TO GITHUB {year}</text>
  {''.join(month_labels)}
  {day_labels}
  {''.join(rects)}
  {''.join(legend)}
</svg>"""


def main() -> None:
    out_dir = Path(".")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos_list = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
    repos_by_name = {r["name"]: r for r in repos_list if isinstance(r, dict) and "name" in r}

    current_year = datetime.now(timezone.utc).year
    contrib_total, contrib_weeks = fetch_contrib_calendar(USERNAME, current_year)
    public_repos = int(user.get("public_repos", len(repos_list)))
    followers = int(user.get("followers", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos_by_name.values())

    for mode in ("light", "dark"):
        (out_dir / f"hero-{mode}.svg").write_text(
            make_hero(mode, public_repos, followers, total_stars, now_utc), encoding="utf-8"
        )
        (out_dir / f"link-about-{mode}.svg").write_text(make_link_pill(mode, "About Page", "WEB", 180), encoding="utf-8")
        (out_dir / f"link-portfolio-{mode}.svg").write_text(make_link_pill(mode, "Portfolio", "PRJ", 172), encoding="utf-8")
        (out_dir / f"link-github-{mode}.svg").write_text(make_link_pill(mode, f"@{USERNAME}", "GIT", 198), encoding="utf-8")
        (out_dir / f"link-linkedin-{mode}.svg").write_text(make_link_pill(mode, "kaushalsome", "IN", 184), encoding="utf-8")
        (out_dir / f"link-repos-{mode}.svg").write_text(make_link_pill(mode, "Repositories", "DIR", 190), encoding="utf-8")

        (out_dir / f"head-repos-{mode}.svg").write_text(
            make_section_head(mode, "01", "SELECTED REPOSITORIES", f"{public_repos} PUBLIC REPOS LIVE"), encoding="utf-8"
        )
        (out_dir / f"head-stack-{mode}.svg").write_text(
            make_section_head(mode, "02", "TECHNICAL STACK", "SYSTEMS · WEB · DATA"), encoding="utf-8"
        )
        (out_dir / f"head-activity-{mode}.svg").write_text(
            make_section_head(mode, "03", "CONTRIBUTION ACTIVITY", "LIVE GITHUB GRAPH"), encoding="utf-8"
        )

        for dwg, repo_name, stem in FEATURED_REPOS:
            r = repos_by_name.get(repo_name, {})
            desc = r.get("description") or FALLBACK_DESC[repo_name]
            lang = r.get("language") or "HTML"
            stars = int(r.get("stargazers_count", 0))
            forks = int(r.get("forks_count", 0))
            pushed = (r.get("pushed_at") or now_utc)[:10]
            (out_dir / f"{stem}-{mode}.svg").write_text(
                make_repo_card(mode, dwg, repo_name, desc, lang, stars, forks, pushed), encoding="utf-8"
            )

        (out_dir / f"stack-grid-{mode}.svg").write_text(make_stack_grid(mode), encoding="utf-8")
        if contrib_weeks:
            (out_dir / f"contrib-{mode}.svg").write_text(
                make_contrib_svg(mode, current_year, contrib_total, contrib_weeks), encoding="utf-8"
            )

    readme_path = out_dir / "README.md"
    if readme_path.exists():
        year = datetime.now(timezone.utc).year
        readme = readme_path.read_text(encoding="utf-8")
        updated = re.sub(r"© \d{4} Kaushal Some", f"© {year} Kaushal Some", readme)
        if updated != readme:
            readme_path.write_text(updated, encoding="utf-8")

    print(f"Updated SVGs at {now_utc}: repos={public_repos}, stars={total_stars}, followers={followers}")


if __name__ == "__main__":
    main()
