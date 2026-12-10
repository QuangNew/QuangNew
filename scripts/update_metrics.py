#!/usr/bin/env python3
"""
Live Engineering Rirekisho (履歴書.md) Updater & Self-Hosted SVG Generator.

Zero external dependencies (Python standard library only).
- Fetches live metadata from public original repositories of QuangNew via GitHub REST API.
- Generates Dark/Light adaptive SVGs for both English (README.md) and Japanese (README.ja.md).
- Updates the auto-synced metrics block inside README.md and README.ja.md.
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

USERNAME = os.environ.get("GH_USERNAME", "QuangNew")
REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"

JST = timezone(timedelta(hours=9))

# Flagship repositories tracked in the live Rirekisho status strip
FLAGSHIP_REPOS = [
    {
        "repo": "Website-to-support-people-in-need",
        "name_en": "ReliefConnect",
        "name_ja": "ReliefConnect（災害支援マップ）",
        "status_en": "LIVE",
        "status_ja": "稼働中",
        "url": "https://github.com/QuangNew/Website-to-support-people-in-need",
        "extra_en": "[Live Site](https://hotrocuutro.site/) · [Demo](https://github.com/QuangNew/Website-to-support-people-in-need#demo)",
        "extra_ja": "[本番環境](https://hotrocuutro.site/) · [デモ動画](https://github.com/QuangNew/Website-to-support-people-in-need#demo)",
    },
    {
        "repo": "Kakehashi",
        "name_en": "Kakehashi · かけはし",
        "name_ja": "Kakehashi · かけはし（日越字幕AI）",
        "status_en": "ACTIVE",
        "status_ja": "開発中",
        "url": "https://github.com/QuangNew/Kakehashi",
        "extra_en": "[Repository](https://github.com/QuangNew/Kakehashi)",
        "extra_ja": "[リポジトリ](https://github.com/QuangNew/Kakehashi)",
    },
    {
        "repo": "VietOCR_Handwriting",
        "name_en": "VietHandOCR",
        "name_ja": "VietHandOCR（手書きOCRシステム）",
        "status_en": "ACTIVE",
        "status_ja": "開発中",
        "url": "https://github.com/QuangNew/VietOCR_Handwriting",
        "extra_en": "[Demo](https://github.com/QuangNew/VietOCR_Handwriting#demo-video) · [Benchmarks](https://github.com/QuangNew/VietOCR_Handwriting#kết-quả-đánh-giá-đã-kiểm-chứng)",
        "extra_ja": "[デモ動画](https://github.com/QuangNew/VietOCR_Handwriting#demo-video) · [評価結果](https://github.com/QuangNew/VietOCR_Handwriting#kết-quả-đánh-giá-đã-kiểm-chứng)",
    },
    {
        "repo": "nhabepthongminh-iot",
        "name_en": "Smart Kitchen IoT",
        "name_ja": "スマートキッチン安全IoT",
        "status_en": "CI PASS",
        "status_ja": "CI検証済",
        "url": "https://github.com/QuangNew/nhabepthongminh-iot",
        "extra_en": "[Architecture](https://github.com/QuangNew/nhabepthongminh-iot#kiến-trúc-hệ-thống) · [CI](https://github.com/QuangNew/nhabepthongminh-iot/actions/workflows/ci.yml)",
        "extra_ja": "[構成図](https://github.com/QuangNew/nhabepthongminh-iot#kiến-trúc-hệ-thống) · [CI](https://github.com/QuangNew/nhabepthongminh-iot/actions/workflows/ci.yml)",
    },
]

# Excluded helper/non-code languages when aggregating top code share
NON_CORE_LANGS = {"HTML", "CSS", "SCSS", "PowerShell", "Batchfile", "NSIS", "Shell", "Makefile"}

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
        "bg_sub": "#F3F1EA",
        "border": "#D8D4CA",
        "divider": "#E5E2D9",
        "text": "#1C1B18",
        "text_sub": "#57534E",
        "text_muted": "#78716C",
        "hanko": "#C23B2B",
        "accent": "#2B4C7E",
        "accent_soft": "#2B4C7E",
        "green": "#15803D",
        "green_bg": "#DCFCE7",
        "green_border": "#BBF7D0",
        "track": "#E7E4DC",
        "dot_center": "#FAF9F5",
        "grid": "#DDD8CE",
    },
    "dark": {
        "bg": "#12161D",
        "bg_sub": "#181E27",
        "border": "#2A3240",
        "divider": "#232B38",
        "text": "#F3F1EC",
        "text_sub": "#A8B2C1",
        "text_muted": "#7C8798",
        "hanko": "#E05242",
        "accent": "#60A5FA",
        "accent_soft": "#3B82F6",
        "green": "#34D399",
        "green_bg": "#0D2B22",
        "green_border": "#16533F",
        "track": "#222A36",
        "dot_center": "#12161D",
        "grid": "#252E3C",
    },
}

FONT_SANS = "'Segoe UI', 'Hiragino Kaku Gothic ProN', 'Yu Gothic UI', 'Meiryo', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "'Cascadia Code', 'SFMono-Regular', 'Consolas', 'Liberation Mono', monospace"
FONT_SERIF = "'Yu Mincho', 'Hiragino Mincho ProN', 'MS PMincho', Georgia, serif"


def gh_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "QuangNew-Rirekisho-Updater",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_metrics() -> dict[str, Any]:
    """Collect real metrics from public non-fork repositories."""
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=pushed")

    original_repos = [
        r for r in repos
        if not r.get("fork") and not r.get("private") and r.get("name") != USERNAME
    ]

    repo_map = {r["name"]: r for r in repos}
    lang_bytes: dict[str, int] = {}
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in original_repos)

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

    # Aggregate core programming languages into top 5 + Other
    core_items = [(k, v) for k, v in lang_bytes.items() if k not in NON_CORE_LANGS and v > 0]
    core_items.sort(key=lambda x: -x[1])
    total_core = sum(v for _, v in core_items) or 1

    top_langs = []
    other_bytes = 0
    for idx, (name, val) in enumerate(core_items):
        if idx < 5:
            top_langs.append({"name": name, "bytes": val, "pct": round(val / total_core * 100, 1)})
        else:
            other_bytes += val
    if other_bytes > 0:
        top_langs.append({"name": "Other", "bytes": other_bytes, "pct": round(other_bytes / total_core * 100, 1)})

    flagship_info = []
    for item in FLAGSHIP_REPOS:
        meta = repo_map.get(item["repo"], {})
        pushed_raw = meta.get("pushed_at", "")
        pushed_date = pushed_raw[:10] if pushed_raw else "—"
        flagship_info.append({
            **item,
            "pushed": pushed_date,
            "stars": int(meta.get("stargazers_count", 0)),
        })

    now_jst = datetime.now(JST).strftime("%Y-%m-%d")
    return {
        "updated_jst": now_jst,
        "original_repo_count": len(original_repos),
        "total_stars": total_stars,
        "top_langs": top_langs,
        "flagships": flagship_info,
    }


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_header_svg(lang: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    if lang == "ja":
        doc_label = "エンジニア職務経歴書  //  ENGINEERING RIREKISHO"
        status_text = "2028年卒 · 日本企業インターン／新卒"
        affiliation = "ダナン工科大学 情報技術学部 日本語ITコース（24T_Nhat1・3年）"
        col1_k, col1_v = "専門領域", "フルスタック · AI · 日越ブリッジ"
        col2_k, col2_v = "語学力", "越(母語) · 日(JLPT N3) · 英(読解 7.0)"
        col3_k, col3_v = "拠点・時差", "ベトナム・ダナン (JST -2h)"
        pill_x, pill_w = 584, 232
    else:
        doc_label = "ENGINEERING RIREKISHO  //  職務経歴書"
        status_text = "2028 GRAD · OPEN TO JAPAN ROLES"
        affiliation = "IT &amp; Japanese Language (24T_Nhat1) · Da Nang University of Technology"
        col1_k, col1_v = "FOCUS", "Full-Stack · AI Systems · VN ⇄ JP"
        col2_k, col2_v = "LANGUAGES", "VI · JA (JLPT N3) · EN (Reading 7.0)"
        col3_k, col3_v = "BASE / TIMEZONE", "Da Nang (UTC+7 ⇄ JST)"
        pill_x, pill_w = 588, 228

    dot_cx = pill_x + 15
    status_x = pill_x + 27

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 214" width="840" height="214" role="img" aria-label="Ngô Hữu Chí Quang — Engineering Rirekisho">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
    .serif {{ font-family: {FONT_SERIF}; }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .live-dot {{ animation: pulse 2.6s ease-in-out infinite; }}
  </style>

  <!-- Washi / Sumi Sheet Background -->
  <rect x="1" y="1" width="838" height="212" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <path d="M 1 9 A 8 8 0 0 1 9 1 L 831 1 A 8 8 0 0 1 839 9 L 839 39 L 1 39 Z" fill="{t['bg_sub']}"/>
  <line x1="1" y1="39" x2="839" y2="39" stroke="{t['divider']}" stroke-width="1"/>

  <!-- Subtle JIS Registration Crosshair (optically aligned with header strip) -->
  <path d="M 14 16.5 L 14 22.5 M 11 19.5 L 17 19.5" stroke="{t['hanko']}" stroke-width="1.1" opacity="0.75"/>

  <!-- Top Header Strip -->
  <text x="26" y="23.5" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{t['text_sub']}">{doc_label}</text>

  <!-- Status Pill -->
  <rect x="{pill_x}" y="9" width="{pill_w}" height="21" rx="10.5" fill="{t['green_bg']}" stroke="{t['green_border']}" stroke-width="1"/>
  <circle cx="{dot_cx}" cy="19.5" r="3.5" fill="{t['green']}" class="live-dot"/>
  <text x="{status_x}" y="23.5" class="mono" font-size="10" font-weight="600" fill="{t['green']}">{status_text}</text>

  <!-- Identity Section -->
  <text x="24" y="65" class="sans" font-size="11.5" letter-spacing="1.6" fill="{t['text_muted']}">ゴ・フウ・チ・クアン</text>
  <text x="24" y="100" class="sans" font-size="29" font-weight="700" fill="{t['text']}">Ngô Hữu Chí Quang</text>
  <text x="24" y="127" class="sans" font-size="13" fill="{t['text_sub']}">{affiliation}</text>

  <!-- Traditional Japanese Hanko Seal (光 = Quang / Light) -->
  <g transform="rotate(-4 756 91)">
    <circle cx="756" cy="91" r="33" fill="none" stroke="{t['hanko']}" stroke-width="2.2"/>
    <circle cx="756" cy="91" r="28.5" fill="none" stroke="{t['hanko']}" stroke-width="0.9" opacity="0.75"/>
    <text x="756" y="103" text-anchor="middle" class="serif" font-size="33" font-weight="700" fill="{t['hanko']}">光</text>
  </g>
  <text x="756" y="139" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t['text_muted']}">@QuangNew</text>

  <!-- Bottom 3-Column Metadata Grid -->
  <line x1="24" y1="152" x2="816" y2="152" stroke="{t['divider']}" stroke-width="1"/>
  <line x1="296" y1="163" x2="296" y2="200" stroke="{t['divider']}" stroke-width="1"/>
  <line x1="588" y1="163" x2="588" y2="200" stroke="{t['divider']}" stroke-width="1"/>

  <text x="24" y="173" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.1" fill="{t['text_muted']}">{col1_k}</text>
  <text x="24" y="194" class="sans" font-size="12.5" font-weight="600" fill="{t['text']}">{esc(col1_v)}</text>

  <text x="314" y="173" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.1" fill="{t['text_muted']}">{col2_k}</text>
  <text x="314" y="194" class="sans" font-size="12.5" font-weight="600" fill="{t['text']}">{esc(col2_v)}</text>

  <text x="606" y="173" class="mono" font-size="9.5" font-weight="600" letter-spacing="1.1" fill="{t['text_muted']}">{col3_k}</text>
  <text x="606" y="194" class="sans" font-size="12.5" font-weight="600" fill="{t['text']}">{esc(col3_v)}</text>
</svg>
'''


def render_growth_svg(lang: str, theme_name: str, metrics: dict[str, Any]) -> str:
    t = THEMES[theme_name]
    color_idx = 0 if theme_name == "light" else 1

    if lang == "ja":
        left_title = "学業の成長曲線（学期GPA / 4.0）"
        left_note = "PBL 1〜3: 全てA (4.0)  ·  IT日本語 1〜4: A/A+  ·  NW: 9.7"
        right_title = "公開オリジナル実装の言語構成"
        right_note = f"上位5言語 · 公開オリジナル {metrics['original_repo_count']}件 · 合計 ★{metrics['total_stars']}"
        footer_left = "リポジトリ内生成SVG · 外部API非依存"
        footer_right = f"GitHub Actions 自動更新 · {metrics['updated_jst']} JST"
        sem_labels = ["24前期", "24後期", "25前期", "25後期"]
    else:
        left_title = "ACADEMIC GROWTH CURVE (SEMESTER GPA / 4.0)"
        left_note = "PBL 1–3: 4.0 (A) × 3  ·  Japanese 1–4: A/A+  ·  Networks: 9.7"
        right_title = "ORIGINAL CODEBASE (PUBLIC REPOS)"
        right_note = f"Top 5 languages · {metrics['original_repo_count']} original repos · ★{metrics['total_stars']} total"
        footer_left = "Self-hosted adaptive SVG · Zero third-party card servers"
        footer_right = f"Auto-synced via GitHub Actions · {metrics['updated_jst']} JST"
        sem_labels = ["24-1", "24-2", "25-1", "25-2"]

    # Verified DUT Transcript GPA data
    gpas = [2.53, 2.70, 3.02, 3.32]
    xs = [86, 184, 282, 380]
    # y scale: 4.0 -> 58, 2.0 -> 154 (height 96)
    ys = [round(154 - (g - 2.0) / 2.0 * 96, 1) for g in gpas]

    poly_pts = " ".join(f"{x},{y}" for x, y in zip(xs, ys))
    area_pts = f"{xs[0]},154 " + poly_pts + f" {xs[-1]},154"

    point_nodes = []
    for x, y, g, lbl in zip(xs, ys, gpas, sem_labels):
        point_nodes.append(
            f'  <circle cx="{x}" cy="{y}" r="4.5" fill="{t["accent"]}" stroke="{t["dot_center"]}" stroke-width="2"/>\n'
            f'  <text x="{x}" y="{y - 10:.1f}" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="{t["text"]}">{g:.2f}</text>\n'
            f'  <text x="{x}" y="172" text-anchor="middle" class="mono" font-size="10" fill="{t["text_muted"]}">{lbl}</text>'
        )

    # Language bars (max 5 rows for crisp spacing)
    bars_svg = []
    top_langs = metrics["top_langs"][:5]
    bar_x = 472
    bar_w = 344
    start_y = 58
    row_step = 26

    for idx, item in enumerate(top_langs):
        y = start_y + idx * row_step
        lname = item["name"]
        pct = item["pct"]
        lcolor = LANG_COLORS.get(lname, LANG_COLORS["Other"])[color_idx]
        fill_w = max(4.0, round(bar_w * min(pct, 100.0) / 100.0, 1))
        bars_svg.append(
            f'  <circle cx="{bar_x + 4}" cy="{y - 3.5}" r="3.5" fill="{lcolor}"/>\n'
            f'  <text x="{bar_x + 14}" y="{y}" class="sans" font-size="11.5" font-weight="600" fill="{t["text"]}">{esc(lname)}</text>\n'
            f'  <text x="{bar_x + bar_w}" y="{y}" text-anchor="end" class="mono" font-size="11" fill="{t["text_sub"]}">{pct:.1f}%</text>\n'
            f'  <rect x="{bar_x}" y="{y + 6}" width="{bar_w}" height="6" rx="3" fill="{t["track"]}"/>\n'
            f'  <rect x="{bar_x}" y="{y + 6}" width="{fill_w}" height="6" rx="3" fill="{lcolor}"/>'
        )

    grad_id = f"gpaGrad_{lang}_{theme_name}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 236" width="840" height="236" role="img" aria-label="Academic Growth and Original Codebase Distribution">
  <defs>
    <linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['accent_soft']}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t['accent_soft']}" stop-opacity="0.01"/>
    </linearGradient>
  </defs>
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>

  <!-- Container -->
  <rect x="1" y="1" width="838" height="234" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <path d="M 1 209 L 839 209 L 839 227 A 8 8 0 0 1 831 235 L 9 235 A 8 8 0 0 1 1 227 Z" fill="{t['bg_sub']}"/>
  <line x1="1" y1="209" x2="839" y2="209" stroke="{t['divider']}" stroke-width="1"/>
  <line x1="448" y1="18" x2="448" y2="196" stroke="{t['divider']}" stroke-width="1"/>

  <!-- Left Panel: GPA Kaizen Curve -->
  <text x="24" y="31" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(left_title)}</text>
  <text x="424" y="31" text-anchor="end" class="mono" font-size="11" font-weight="700" fill="{t['green']}">+0.79 ↑</text>

  <!-- Horizontal Gridlines -->
  <line x1="56" y1="58" x2="416" y2="58" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="56" y1="106" x2="416" y2="106" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="56" y1="154" x2="416" y2="154" stroke="{t['grid']}" stroke-width="1"/>

  <text x="48" y="61" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">4.0</text>
  <text x="48" y="109" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">3.0</text>
  <text x="48" y="157" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">2.0</text>

  <!-- Area & Line -->
  <polygon points="{area_pts}" fill="url(#{grad_id})"/>
  <polyline points="{poly_pts}" fill="none" stroke="{t['accent']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
{chr(10).join(point_nodes)}

  <text x="24" y="196" class="sans" font-size="10.5" fill="{t['text_sub']}">{esc(left_note)}</text>

  <!-- Right Panel: Original Public Language Share -->
  <text x="472" y="31" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(right_title)}</text>
{chr(10).join(bars_svg)}

  <text x="472" y="196" class="sans" font-size="10.5" fill="{t['text_sub']}">{esc(right_note)}</text>

  <!-- Footer -->
  <text x="24" y="226" class="mono" font-size="9.5" fill="{t['text_muted']}">{esc(footer_left)}</text>
  <text x="816" y="226" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">{esc(footer_right)}</text>
</svg>
'''


def build_live_status_block(lang: str, metrics: dict[str, Any]) -> str:
    if lang == "ja":
        header = (
            "| プロジェクト | 状態 | 最終更新 (UTC) | リンク |\n"
            "| :--- | :---: | :---: | :--- |\n"
        )
        rows = [
            f"| [**{f['name_ja']}**]({f['url']}) | `{f['status_ja']}` | `{f['pushed']}` | {f['extra_ja']} |"
            for f in metrics["flagships"]
        ]
        footer = f"\n\n<sub>GitHub Actions により自動同期 · 最終確認日: `{metrics['updated_jst']} (JST)`</sub>"
    else:
        header = (
            "| System | Status | Last Push (UTC) | Proof of Work |\n"
            "| :--- | :---: | :---: | :--- |\n"
        )
        rows = [
            f"| [**{f['name_en']}**]({f['url']}) | `{f['status_en']}` | `{f['pushed']}` | {f['extra_en']} |"
            for f in metrics["flagships"]
        ]
        footer = f"\n\n<sub>Auto-synced via GitHub Actions · Last verified: `{metrics['updated_jst']} (JST)`</sub>"
    return header + "\n".join(rows) + footer


def replace_marker_block(path: Path, new_content: str) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(<!-- RIREKISHO-METRICS:START -->).*?(<!-- RIREKISHO-METRICS:END -->)",
        re.DOTALL,
    )
    if not pattern.search(text):
        return False
    updated = pattern.sub(rf"\1\n{new_content}\n\2", text)
    if updated != text:
        path.write_text(updated, encoding="utf-8", newline="\n")
        return True
    return False


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    metrics = fetch_github_metrics()

    # Generate all adaptive SVGs (Light/Dark x EN/JA)
    for lang in ("en", "ja"):
        for theme in ("light", "dark"):
            (ASSETS_DIR / f"rirekisho-header-{lang}-{theme}.svg").write_text(
                render_header_svg(lang, theme), encoding="utf-8", newline="\n"
            )
            (ASSETS_DIR / f"growth-curve-{lang}-{theme}.svg").write_text(
                render_growth_svg(lang, theme, metrics), encoding="utf-8", newline="\n"
            )

    # Update live marker blocks in README.md and README.ja.md if present
    replace_marker_block(REPO_ROOT / "README.md", build_live_status_block("en", metrics))
    replace_marker_block(REPO_ROOT / "README.ja.md", build_live_status_block("ja", metrics))

    print(
        f"Updated Rirekisho SVGs & live tables for {USERNAME} "
        f"({metrics['original_repo_count']} original repos, ★{metrics['total_stars']}, {metrics['updated_jst']} JST)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
