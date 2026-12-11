#!/usr/bin/env python3
"""
Modular SVG Parts + Unified Profile Sheet Generator for QuangNew.

Zero external dependencies (Python standard library only).
1. Fetches live public original repository language stats via GitHub REST API.
2. Writes standalone modular SVG parts into `assets/parts/`:
     - 01-header-{en|ja}-{light|dark}.svg
     - 02-radar-codebase-{en|ja}-{light|dark}.svg
     - 03-stack-{en|ja}-{light|dark}.svg
     - 04-timeline-{en|ja}-{light|dark}.svg
3. Composes all 4 parts seamlessly into ONE unified sheet for deployment:
     - assets/profile-{en|ja}-{light|dark}.svg
"""

from __future__ import annotations

import json
import math
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GH_USERNAME", "QuangNew")
REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
PARTS_DIR = ASSETS_DIR / "parts"

WIDTH = 840
JST = timezone(timedelta(hours=9))

NON_CORE_LANGS = {
    "HTML", "CSS", "SCSS", "PowerShell", "Batchfile", "NSIS", "Shell", "Makefile"
}

LANG_COLORS = {
    "TypeScript": ("#2B6CB0", "#60A5FA"),
    "Rust": ("#C2410C", "#FB923C"),
    "C#": ("#6D28D9", "#A78BFA"),
    "Python": ("#0F766E", "#2DD4BF"),
    "Dart": ("#0284C7", "#38BDF8"),
    "Java": ("#B45309", "#FBBF24"),
    "C++": ("#1D4ED8", "#93C5FD"),
    "JavaScript": ("#A16207", "#FACC15"),
    "PLpgSQL": ("#334155", "#94A3B8"),
    "Vue": ("#15803D", "#4ADE80"),
    "Other": ("#64748B", "#94A3B8"),
}

THEMES = {
    "light": {
        "bg": "#FAF9F5",
        "border": "#D8D4CA",
        "divider": "#E5E2D9",
        "text": "#1C1B18",
        "text_sub": "#57534E",
        "text_muted": "#78716C",
        "hanko": "#C23B2B",
        "hanko_bg": "#FDECE9",
        "hanko_border": "#F5C2B8",
        "accent": "#2B4C7E",
        "accent_bg": "#E8EEF7",
        "track": "#E7E4DC",
        "dot_center": "#FAF9F5",
        "grid": "#DDD8CE",
    },
    "dark": {
        "bg": "#12161D",
        "border": "#2A3240",
        "divider": "#232B38",
        "text": "#F3F1EC",
        "text_sub": "#A8B2C1",
        "text_muted": "#7C8798",
        "hanko": "#E05242",
        "hanko_bg": "#2C1817",
        "hanko_border": "#5A2824",
        "accent": "#60A5FA",
        "accent_bg": "#16243A",
        "track": "#222A36",
        "dot_center": "#12161D",
        "grid": "#252E3C",
    },
}

FONT_SANS = "'Segoe UI', 'Hiragino Kaku Gothic ProN', 'Yu Gothic UI', 'Meiryo', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "'Cascadia Code', 'SFMono-Regular', 'Consolas', 'Liberation Mono', monospace"
FONT_SERIF = "'Yu Mincho', 'Hiragino Mincho ProN', 'MS PMincho', Georgia, serif"


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def gh_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "QuangNew-Profile-Updater",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_metrics() -> dict[str, Any]:
    repos = gh_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed"
    )
    original_repos = [
        r for r in repos
        if not r.get("fork") and not r.get("private") and r.get("name") != USERNAME
    ]
    lang_bytes: dict[str, int] = {}

    for r in original_repos:
        langs_url = r.get("languages_url")
        if not langs_url:
            continue
        try:
            langs = gh_get(langs_url)
            for k, v in langs.items():
                lang_bytes[k] = lang_bytes.get(k, 0) + int(v)
        except urllib.error.URLError:
            pass

    core_items = [(k, v) for k, v in lang_bytes.items() if k not in NON_CORE_LANGS and v > 0]
    core_items.sort(key=lambda x: -x[1])
    total_core = sum(v for _, v in core_items) or 1

    top_langs = [
        {"name": name, "bytes": val, "pct": round(val / total_core * 100, 1)}
        for name, val in core_items[:5]
    ]

    return {
        "updated_jst": datetime.now(JST).strftime("%Y-%m-%d"),
        "top_langs": top_langs,
    }


def part_header(lang: str, theme_name: str) -> tuple[str, int]:
    t = THEMES[theme_name]
    height = 172

    if lang == "ja":
        school = "ダナン工科大学 情報技術学部 日本語ITコース"
        col1_k, col1_v = "拠点", "ベトナム・ダナン"
        col2_k, col2_v = "語学", "ベトナム語 · 日本語 (N3) · 英語 (IELTS 5.5)"
        col3_k, col3_v = "領域", "フルスタック · AI開発"
    else:
        school = "IT & Japanese Language · Da Nang University of Technology"
        col1_k, col1_v = "LOCATION", "Da Nang, Vietnam"
        col2_k, col2_v = "LANGUAGES", "Vietnamese · Japanese (N3) · English (IELTS 5.5)"
        col3_k, col3_v = "FOCUS", "Full-Stack · AI Systems"

    body = f'''  <text x="28" y="42" class="sans" font-size="11" letter-spacing="1.6" fill="{t['text_muted']}">ゴ・フウ・チ・クアン</text>
  <text x="28" y="76" class="sans" font-size="28" font-weight="700" fill="{t['text']}">Ngô Hữu Chí Quang</text>
  <text x="28" y="100" class="sans" font-size="12.8" fill="{t['text_sub']}">{esc(school)}</text>

  <!-- Hanko Seal (光 = Quang) -->
  <g transform="rotate(-4 776 66)">
    <circle cx="776" cy="66" r="30" fill="none" stroke="{t['hanko']}" stroke-width="2.1"/>
    <circle cx="776" cy="66" r="25.5" fill="none" stroke="{t['hanko']}" stroke-width="0.85" opacity="0.75"/>
    <text x="776" y="77" text-anchor="middle" class="serif" font-size="30" font-weight="700" fill="{t['hanko']}">光</text>
  </g>

  <line x1="28" y1="118" x2="812" y2="118" stroke="{t['divider']}" stroke-width="1"/>

  <text x="28" y="137" class="mono" font-size="9.5" font-weight="600" letter-spacing="1" fill="{t['text_muted']}">{esc(col1_k)}</text>
  <text x="28" y="156" class="sans" font-size="12.2" font-weight="600" fill="{t['text']}">{esc(col1_v)}</text>

  <text x="236" y="137" class="mono" font-size="9.5" font-weight="600" letter-spacing="1" fill="{t['text_muted']}">{esc(col2_k)}</text>
  <text x="236" y="156" class="sans" font-size="12.2" font-weight="600" fill="{t['text']}">{esc(col2_v)}</text>

  <text x="634" y="137" class="mono" font-size="9.5" font-weight="600" letter-spacing="1" fill="{t['text_muted']}">{esc(col3_k)}</text>
  <text x="634" y="156" class="sans" font-size="12.2" font-weight="600" fill="{t['text']}">{esc(col3_v)}</text>'''

    return body, height


def part_radar_codebase(lang: str, theme_name: str, metrics: dict[str, Any]) -> tuple[str, int]:
    t = THEMES[theme_name]
    color_idx = 0 if theme_name == "light" else 1
    height = 220

    if lang == "ja":
        left_title = "エンジニア適性"
        right_title = "言語構成（公開オリジナル）"
        axes = [
            ("Backend / .NET", 0.88),
            ("Frontend / TS", 0.85),
            ("Systems / Rust", 0.78),
            ("AI / OCR", 0.82),
            ("DB・クラウド", 0.82),
            ("日越ブリッジ", 0.90),
        ]
    else:
        left_title = "ENGINEERING PROFILE"
        right_title = "ORIGINAL CODEBASE"
        axes = [
            ("Backend / .NET", 0.88),
            ("Frontend / TS", 0.85),
            ("Systems / Rust", 0.78),
            ("AI / OCR", 0.82),
            ("DB & Cloud", 0.82),
            ("JP ⇄ VN", 0.90),
        ]

    cx, cy, max_r = 184.0, 126.0, 58.0
    angles = [-math.pi / 2 + i * (math.pi / 3) for i in range(6)]

    rings = []
    for scale in (0.25, 0.5, 0.75, 1.0):
        pts = " ".join(
            f"{cx + max_r * scale * math.cos(a):.1f},{cy + max_r * scale * math.sin(a):.1f}"
            for a in angles
        )
        dash = ' stroke-dasharray="2.5 2.5"' if scale < 1.0 else ""
        rings.append(
            f'  <polygon points="{pts}" fill="none" stroke="{t["grid"]}" stroke-width="1"{dash}/>'
        )
    for a in angles:
        rings.append(
            f'  <line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + max_r * math.cos(a):.1f}" y2="{cy + max_r * math.sin(a):.1f}" stroke="{t["grid"]}" stroke-width="0.9"/>'
        )

    data_pts, dots, labels = [], [], []
    for idx, ((lbl, val), a) in enumerate(zip(axes, angles)):
        dx = cx + max_r * val * math.cos(a)
        dy = cy + max_r * val * math.sin(a)
        data_pts.append(f"{dx:.1f},{dy:.1f}")
        dots.append(
            f'  <circle cx="{dx:.1f}" cy="{dy:.1f}" r="3.4" fill="{t["accent"]}" stroke="{t["dot_center"]}" stroke-width="1.5"/>'
        )
        if idx == 0:
            lx, ly, anchor = cx, cy - max_r - 11, "middle"
        elif idx == 3:
            lx, ly, anchor = cx, cy + max_r + 17, "middle"
        elif idx in (1, 2):
            lx = cx + (max_r + 10) * math.cos(a)
            ly = cy + (max_r + 10) * math.sin(a) + 3
            anchor = "start"
        else:
            lx = cx + (max_r + 10) * math.cos(a)
            ly = cy + (max_r + 10) * math.sin(a) + 3
            anchor = "end"
        labels.append(
            f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="sans" font-size="10.2" font-weight="600" fill="{t["text_sub"]}">{esc(lbl)}</text>'
        )

    bars = []
    bar_x, bar_w = 396, 416
    start_y, row_step = 58, 30
    for idx, item in enumerate(metrics["top_langs"][:5]):
        y = start_y + idx * row_step
        lname = item["name"]
        pct = item["pct"]
        lcolor = LANG_COLORS.get(lname, LANG_COLORS["Other"])[color_idx]
        fill_w = max(4.0, round(bar_w * min(pct, 100.0) / 100.0, 1))
        bars.append(
            f'  <circle cx="{bar_x + 4}" cy="{y - 3.5}" r="3.4" fill="{lcolor}"/>\n'
            f'  <text x="{bar_x + 14}" y="{y}" class="sans" font-size="11.5" font-weight="600" fill="{t["text"]}">{esc(lname)}</text>\n'
            f'  <text x="{bar_x + bar_w}" y="{y}" text-anchor="end" class="mono" font-size="10.8" fill="{t["text_sub"]}">{pct:.1f}%</text>\n'
            f'  <rect x="{bar_x}" y="{y + 7}" width="{bar_w}" height="6" rx="3" fill="{t["track"]}"/>\n'
            f'  <rect x="{bar_x}" y="{y + 7}" width="{fill_w}" height="6" rx="3" fill="{lcolor}"/>'
        )

    body = f'''  <line x1="364" y1="20" x2="364" y2="200" stroke="{t['divider']}" stroke-width="1"/>

  <text x="28" y="32" class="mono" font-size="10" font-weight="700" letter-spacing="0.9" fill="{t['text_muted']}">{esc(left_title)}</text>
{chr(10).join(rings)}
  <polygon points="{' '.join(data_pts)}" fill="{t['accent']}" fill-opacity="0.17" stroke="{t['accent']}" stroke-width="2.1" stroke-linejoin="round"/>
{chr(10).join(dots)}
{chr(10).join(labels)}

  <text x="{bar_x}" y="32" class="mono" font-size="10" font-weight="700" letter-spacing="0.9" fill="{t['text_muted']}">{esc(right_title)}</text>
  <text x="812" y="32" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">{esc(metrics['updated_jst'])}</text>
{chr(10).join(bars)}'''

    return body, height


def part_stack(lang: str, theme_name: str) -> tuple[str, int]:
    t = THEMES[theme_name]
    height = 136

    if lang == "ja":
        title = "技術スタック"
        items = [
            ("言語", "TypeScript · Rust · C# · Python · Java · C++ · Dart", 28, 56),
            ("フレームワーク", "ASP.NET Core 10 · React 19 · Next.js · Tauri 2 · Flutter", 436, 56),
            ("DB・クラウド", "PostgreSQL / PostGIS · Supabase · SQL Server · Azure · Docker", 28, 102),
            ("AI・組込・探求中", "Local LLM / RAG · OCR · Playwright · ESP32 / RPi · Three.js", 436, 102),
        ]
    else:
        title = "TECHNICAL STACK"
        items = [
            ("LANGUAGES", "TypeScript · Rust · C# · Python · Java · C++ · Dart", 28, 56),
            ("FRAMEWORKS", "ASP.NET Core 10 · React 19 · Next.js · Tauri 2 · Flutter", 436, 56),
            ("DATA & CLOUD", "PostgreSQL / PostGIS · Supabase · SQL Server · Azure · Docker", 28, 102),
            ("AI, EDGE & EXPLORING", "Local LLM / RAG · OCR · Playwright · ESP32 / RPi · Three.js", 436, 102),
        ]

    cells = []
    for k, v, x, y in items:
        cells.append(
            f'  <text x="{x}" y="{y}" class="mono" font-size="9.5" font-weight="600" letter-spacing="0.9" fill="{t["text_muted"]}">{esc(k)}</text>\n'
            f'  <text x="{x}" y="{y + 18}" class="sans" font-size="11.8" font-weight="600" fill="{t["text"]}">{esc(v)}</text>'
        )

    body = f'''  <text x="28" y="30" class="mono" font-size="10" font-weight="700" letter-spacing="0.9" fill="{t['text_muted']}">{esc(title)}</text>
{chr(10).join(cells)}'''

    return body, height


def part_timeline(lang: str, theme_name: str) -> tuple[str, int]:
    t = THEMES[theme_name]
    height = 148

    if lang == "ja":
        title = "経歴・キャリア目標"
        note = "入社年数は就職後の目標"
        nodes = [
            ("2023–24", "ダナン工科大", "ヤングIT · IELTS 5.5", False),
            ("2025", "Code League 銀", "Python講師", False),
            ("2026", "JLPT N3 · A2", "ReliefConnect · OCR", False),
            ("2028", "卒業見込み", "ダナン工科大学", True),
            ("入社3年目", "フルスタック", "Web・DB・クラウド", True),
            ("入社5年目", "チームリーダー", "機能牽引・支援", True),
        ]
    else:
        title = "TIMELINE & ROADMAP"
        note = "Career Y3 / Y5: years after joining company"
        nodes = [
            ("2023–24", "Entered DUT", "Young IT · IELTS 5.5", False),
            ("2025", "Code League", "Silver · Python Tutor", False),
            ("2026", "JLPT N3 · A2", "ReliefConnect · OCR", False),
            ("2028", "Graduation", "DUT (Expected)", True),
            ("CAREER Y3", "Full-Stack", "Web · DB · Cloud", True),
            ("CAREER Y5", "Team Lead", "Features & Mentoring", True),
        ]

    xs = [78, 214, 350, 486, 622, 758]
    axis_y = 82

    nodes_svg = []
    for x, (yr, head, sub, is_future) in zip(xs, nodes):
        color = t["hanko"] if is_future else t["accent"]
        pill_bg = t["hanko_bg"] if is_future else t["accent_bg"]
        pill_bd = t["hanko_border"] if is_future else t["divider"]
        pw = max(54, sum(10.5 if ord(c) > 255 else 6.3 for c in yr) + 16)
        nodes_svg.append(
            f'  <rect x="{x - pw/2:.1f}" y="47" width="{pw:.1f}" height="19" rx="9.5" fill="{pill_bg}" stroke="{pill_bd}" stroke-width="0.9"/>\n'
            f'  <text x="{x}" y="60" text-anchor="middle" class="mono" font-size="9.3" font-weight="700" fill="{color}">{esc(yr)}</text>\n'
            f'  <circle cx="{x}" cy="{axis_y}" r="5.2" fill="{t["dot_center"] if is_future else color}" stroke="{color}" stroke-width="2.3"/>\n'
            f'  <text x="{x}" y="106" text-anchor="middle" class="sans" font-size="11.2" font-weight="700" fill="{t["text"]}">{esc(head)}</text>\n'
            f'  <text x="{x}" y="122" text-anchor="middle" class="sans" font-size="9.5" fill="{t["text_sub"]}">{esc(sub)}</text>'
        )

    body = f'''  <text x="28" y="30" class="mono" font-size="10" font-weight="700" letter-spacing="0.9" fill="{t['text_muted']}">{esc(title)}</text>
  <text x="812" y="30" text-anchor="end" class="mono" font-size="9.2" fill="{t['text_muted']}">{esc(note)}</text>

  <line x1="{xs[0]}" y1="{axis_y}" x2="{xs[2]}" y2="{axis_y}" stroke="{t['accent']}" stroke-width="2.2"/>
  <line x1="{xs[2]}" y1="{axis_y}" x2="{xs[5]}" y2="{axis_y}" stroke="{t['hanko']}" stroke-width="2" stroke-dasharray="5 4"/>
  <line x1="{xs[5]}" y1="{axis_y}" x2="{xs[5] + 15}" y2="{axis_y}" stroke="{t['hanko']}" stroke-width="2"/>
  <polygon points="{xs[5] + 21},{axis_y} {xs[5] + 13},{axis_y - 4.2} {xs[5] + 13},{axis_y + 4.2}" fill="{t['hanko']}"/>

{chr(10).join(nodes_svg)}'''

    return body, height


def wrap_standalone_svg(inner: str, height: int, theme_name: str, aria_label: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img" aria-label="{esc(aria_label)}">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .serif {{ font-family: {FONT_SERIF}; }}
  </style>
  <rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
{inner}
</svg>
'''


def compose_unified_svg(
    sections: list[tuple[str, int]], theme_name: str, aria_label: str
) -> str:
    t = THEMES[theme_name]
    total_h = sum(h for _, h in sections)
    chunks = []
    y = 0
    for idx, (inner, h) in enumerate(sections):
        if idx > 0:
            chunks.append(
                f'  <line x1="28" y1="{y}" x2="{WIDTH - 28}" y2="{y}" stroke="{t["divider"]}" stroke-width="1"/>'
            )
        chunks.append(f'  <g transform="translate(0, {y})">\n{inner}\n  </g>')
        y += h

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {total_h}" width="{WIDTH}" height="{total_h}" role="img" aria-label="{esc(aria_label)}">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .serif {{ font-family: {FONT_SERIF}; }}
  </style>
  <rect x="1" y="1" width="{WIDTH - 2}" height="{total_h - 2}" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
{chr(10).join(chunks)}
</svg>
'''


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    metrics = fetch_github_metrics()

    for lang in ("en", "ja"):
        for theme in ("light", "dark"):
            p1 = part_header(lang, theme)
            p2 = part_radar_codebase(lang, theme, metrics)
            p3 = part_stack(lang, theme)
            p4 = part_timeline(lang, theme)

            # 1) Save individual modular SVG parts for maintenance & reuse
            part_specs = [
                ("01-header", p1, "Profile Header"),
                ("02-radar-codebase", p2, "Engineering Profile & Codebase"),
                ("03-stack", p3, "Technical Stack"),
                ("04-timeline", p4, "Timeline & Roadmap"),
            ]
            for name, (inner, h), label in part_specs:
                (PARTS_DIR / f"{name}-{lang}-{theme}.svg").write_text(
                    wrap_standalone_svg(inner, h, theme, label),
                    encoding="utf-8",
                    newline="\n",
                )

            # 2) Compose all parts into ONE unified deployable SVG block
            unified = compose_unified_svg(
                [p1, p2, p3, p4],
                theme,
                "Ngô Hữu Chí Quang — Profile",
            )
            (ASSETS_DIR / f"profile-{lang}-{theme}.svg").write_text(
                unified, encoding="utf-8", newline="\n"
            )

    print(
        f"Generated modular parts in assets/parts/ and composed unified profile-*.svg "
        f"for {USERNAME} ({metrics['updated_jst']} JST)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
