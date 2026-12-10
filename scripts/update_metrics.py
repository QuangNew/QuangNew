#!/usr/bin/env python3
"""
Visual Live Engineering Rirekisho (履歴書.md) Generator & Auto-Updater.

Zero external dependencies (Python standard library only).
Generates Dark/Light adaptive SVGs for both English (README.md) and Japanese (README.ja.md):
  - Header (Engineering Rirekisho + Vermilion Hanko seal 光)
  - 4 Clickable Flagship Project Cards (with live synced push dates)
  - Academic Growth Curve + Original Public Codebase Bar Chart (live synced)
  - 6-Axis Engineering Profile Radar + Visual Tech Stack Pill Matrix
  - Horizontal Milestone Timeline + 3Y -> 5Y Japan Career Roadmap & Pillars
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
        "bg_sub": "#F2EFE8",
        "pill_bg": "#EFECE4",
        "border": "#D8D4CA",
        "divider": "#E5E2D9",
        "text": "#1C1B18",
        "text_sub": "#57534E",
        "text_muted": "#78716C",
        "hanko": "#C23B2B",
        "hanko_bg": "#FDECE9",
        "hanko_border": "#F5C2B8",
        "accent": "#2B4C7E",
        "accent_soft": "#2B4C7E",
        "accent_bg": "#E8EEF7",
        "teal": "#0F766E",
        "green": "#15803D",
        "green_bg": "#DCFCE7",
        "green_border": "#BBF7D0",
        "amber": "#B45309",
        "amber_bg": "#FEF3C7",
        "amber_border": "#FDE68A",
        "track": "#E7E4DC",
        "dot_center": "#FAF9F5",
        "grid": "#DDD8CE",
    },
    "dark": {
        "bg": "#12161D",
        "bg_sub": "#181E27",
        "pill_bg": "#1D2430",
        "border": "#2A3240",
        "divider": "#232B38",
        "text": "#F3F1EC",
        "text_sub": "#A8B2C1",
        "text_muted": "#7C8798",
        "hanko": "#E05242",
        "hanko_bg": "#2C1817",
        "hanko_border": "#5A2824",
        "accent": "#60A5FA",
        "accent_soft": "#3B82F6",
        "accent_bg": "#16243A",
        "teal": "#2DD4BF",
        "green": "#34D399",
        "green_bg": "#0D2B22",
        "green_border": "#16533F",
        "amber": "#FBBF24",
        "amber_bg": "#2B2110",
        "amber_border": "#574018",
        "track": "#222A36",
        "dot_center": "#12161D",
        "grid": "#252E3C",
    },
}

FONT_SANS = "'Segoe UI', 'Hiragino Kaku Gothic ProN', 'Yu Gothic UI', 'Meiryo', -apple-system, BlinkMacSystemFont, sans-serif"
FONT_MONO = "'Cascadia Code', 'SFMono-Regular', 'Consolas', 'Liberation Mono', monospace"
FONT_SERIF = "'Yu Mincho', 'Hiragino Mincho ProN', 'MS PMincho', Georgia, serif"

PROJECT_CARDS = [
    {
        "slug": "reliefconnect",
        "repo": "Website-to-support-people-in-need",
        "accent_key": "accent",
        "status_kind": "green",
        "icon": "map",
        "title_en": "ReliefConnect",
        "title_ja": "ReliefConnect",
        "status_en": "LIVE",
        "status_ja": "稼働中",
        "sub_en": "Real-time disaster SOS & relief map platform",
        "sub_ja": "災害時のSOS・支援物資を地図にリアルタイム集約",
        "metric_en": "Team Lead (4) · -20% integration · PBL3 9.3/10 (A)",
        "metric_ja": "リーダー兼BE · 開発期間-20% · PBL3 9.3/10 (A)",
        "tags": [".NET 10", "React 19", "PostGIS", "Azure"],
    },
    {
        "slug": "kakehashi",
        "repo": "Kakehashi",
        "accent_key": "hanko",
        "status_kind": "amber",
        "icon": "bridge",
        "title_en": "Kakehashi · かけはし",
        "title_ja": "Kakehashi · かけはし",
        "status_en": "ACTIVE",
        "status_ja": "開発中",
        "sub_en": "JP ⇄ VN live subtitles & local AI meeting copilot",
        "sub_ja": "日越リアルタイム字幕＆ローカルAI会議コパイロット",
        "metric_en": "Vulkan GPU Whisper · Hy-MT2 / Gemini · Local RAG",
        "metric_ja": "GPU Whisper (Vulkan) · Hy-MT2/Gemini · RAG内蔵",
        "tags": ["Rust", "Tauri", "React", "AI"],
    },
    {
        "slug": "viethandocr",
        "repo": "VietOCR_Handwriting",
        "accent_key": "teal",
        "status_kind": "amber",
        "icon": "ocr",
        "title_en": "VietHandOCR",
        "title_ja": "VietHandOCR",
        "status_en": "ACTIVE",
        "status_ja": "開発中",
        "sub_en": "Multi-platform Vietnamese handwriting OCR suite",
        "sub_ja": "マルチプラットフォーム手書き文字認識システム",
        "metric_en": "CER -11.3% · WER -20.3% · +13.9pp EM (0% leak)",
        "metric_ja": "CER -11.3% · WER -20.3% · 完全一致 +13.9pp",
        "tags": ["Flutter", "Rust", ".NET 10", "Python"],
    },
    {
        "slug": "iot",
        "repo": "nhabepthongminh-iot",
        "accent_key": "green",
        "status_kind": "green",
        "icon": "chip",
        "title_en": "Smart Kitchen IoT",
        "title_ja": "スマートキッチン安全IoT",
        "status_en": "CI PASS",
        "status_ja": "CI検証済",
        "sub_en": "Fault-tolerant 3-tier kitchen safety monitoring",
        "sub_ja": "3層分散・電源絶縁・オフライン自律安全監視",
        "metric_en": "ESP32 + Isolated Relay (WDTO_2S) + RPi Webcam AI",
        "metric_ja": "ESP32 + 絶縁リレー(WDTO_2S) + RPiエッジAI",
        "tags": ["ESP32", "RPi 4B", "Android", "CI"],
    },
]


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
        "User-Agent": "QuangNew-Rirekisho-Updater",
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

    core_items = [(k, v) for k, v in lang_bytes.items() if k not in NON_CORE_LANGS and v > 0]
    core_items.sort(key=lambda x: -x[1])
    total_core = sum(v for _, v in core_items) or 1

    top_langs = [
        {"name": name, "bytes": val, "pct": round(val / total_core * 100, 1)}
        for name, val in core_items[:5]
    ]

    repo_dates = {}
    repo_stars = {}
    for card in PROJECT_CARDS:
        meta = repo_map.get(card["repo"], {})
        pushed = meta.get("pushed_at", "")
        repo_dates[card["repo"]] = pushed[:10] if pushed else "—"
        repo_stars[card["repo"]] = int(meta.get("stargazers_count", 0))

    return {
        "updated_jst": datetime.now(JST).strftime("%Y-%m-%d"),
        "original_repo_count": len(original_repos),
        "total_stars": total_stars,
        "top_langs": top_langs,
        "repo_dates": repo_dates,
        "repo_stars": repo_stars,
    }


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

  <rect x="1" y="1" width="838" height="212" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <path d="M 1 9 A 8 8 0 0 1 9 1 L 831 1 A 8 8 0 0 1 839 9 L 839 39 L 1 39 Z" fill="{t['bg_sub']}"/>
  <line x1="1" y1="39" x2="839" y2="39" stroke="{t['divider']}" stroke-width="1"/>

  <path d="M 14 16.5 L 14 22.5 M 11 19.5 L 17 19.5" stroke="{t['hanko']}" stroke-width="1.1" opacity="0.75"/>
  <text x="26" y="23.5" class="mono" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{t['text_sub']}">{doc_label}</text>

  <rect x="{pill_x}" y="9" width="{pill_w}" height="21" rx="10.5" fill="{t['green_bg']}" stroke="{t['green_border']}" stroke-width="1"/>
  <circle cx="{dot_cx}" cy="19.5" r="3.5" fill="{t['green']}" class="live-dot"/>
  <text x="{status_x}" y="23.5" class="mono" font-size="10" font-weight="600" fill="{t['green']}">{status_text}</text>

  <text x="24" y="65" class="sans" font-size="11.5" letter-spacing="1.6" fill="{t['text_muted']}">ゴ・フウ・チ・クアン</text>
  <text x="24" y="100" class="sans" font-size="29" font-weight="700" fill="{t['text']}">Ngô Hữu Chí Quang</text>
  <text x="24" y="127" class="sans" font-size="13" fill="{t['text_sub']}">{affiliation}</text>

  <g transform="rotate(-4 756 91)">
    <circle cx="756" cy="91" r="33" fill="none" stroke="{t['hanko']}" stroke-width="2.2"/>
    <circle cx="756" cy="91" r="28.5" fill="none" stroke="{t['hanko']}" stroke-width="0.9" opacity="0.75"/>
    <text x="756" y="103" text-anchor="middle" class="serif" font-size="33" font-weight="700" fill="{t['hanko']}">光</text>
  </g>
  <text x="756" y="139" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="1.2" fill="{t['text_muted']}">@QuangNew</text>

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


def project_icon_svg(icon: str, color: str) -> str:
    if icon == "map":
        return (
            f'<g transform="translate(17,15)" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M9 17s6-5.2 6-10a6 6 0 1 0-12 0c0 4.8 6 10 6 10Z"/>'
            f'<circle cx="9" cy="7" r="2.2" fill="{color}"/>'
            f'</g>'
        )
    if icon == "bridge":
        return (
            f'<g transform="translate(17,15)" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M2 13h14"/>'
            f'<path d="M3 13a6 6 0 0 1 12 0"/>'
            f'<path d="M6 13v-4M9 13v-6M12 13v-4"/>'
            f'<path d="M2 16c2.5-1 4.5 1 7 0s4.5-1 7 0" opacity="0.65"/>'
            f'</g>'
        )
    if icon == "ocr":
        return (
            f'<g transform="translate(17,15)" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M3 6V3h3M15 6V3h-3M3 12v3h3M15 12v3h-3"/>'
            f'<path d="M6 8h6M6 11h4"/>'
            f'</g>'
        )
    return (
        f'<g transform="translate(17,15)" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
        f'<rect x="5" y="5" width="8" height="8" rx="1.5"/>'
        f'<path d="M7.5 2v3M10.5 2v3M7.5 13v3M10.5 13v3M2 7.5h3M2 10.5h3M13 7.5h3M13 10.5h3"/>'
        f'</g>'
    )


def render_project_card_svg(
    card: dict[str, Any], lang: str, theme_name: str, metrics: dict[str, Any]
) -> str:
    t = THEMES[theme_name]
    accent = t[card["accent_key"]]
    if card["status_kind"] == "green":
        st_fg, st_bg, st_bd = t["green"], t["green_bg"], t["green_border"]
    else:
        st_fg, st_bg, st_bd = t["amber"], t["amber_bg"], t["amber_border"]

    title = card[f"title_{lang}"]
    sub = card[f"sub_{lang}"]
    metric = card[f"metric_{lang}"]
    status = card[f"status_{lang}"]
    pushed = metrics["repo_dates"].get(card["repo"], "—")
    stars = metrics["repo_stars"].get(card["repo"], 0)

    st_text_w = sum(10.5 if ord(c) > 255 else 6.4 for c in status)
    st_w = max(56, round(st_text_w + 26))
    if lang == "ja":
        updated_str = f"★{stars} · {pushed}" if stars > 0 else f"更新 {pushed}"
    else:
        updated_str = f"★{stars} · {pushed}" if stars > 0 else pushed

    st_x = 396 - st_w

    # Tech pills along bottom left
    pills_svg = []
    px = 18
    for tag in card["tags"]:
        pw = max(36, len(tag) * 6.6 + 16)
        pills_svg.append(
            f'  <rect x="{px:.1f}" y="102" width="{pw:.1f}" height="21" rx="4.5" fill="{t["pill_bg"]}" stroke="{t["divider"]}" stroke-width="0.9"/>\n'
            f'  <text x="{px + pw/2:.1f}" y="116" text-anchor="middle" class="mono" font-size="9.8" font-weight="600" fill="{t["text_sub"]}">{esc(tag)}</text>'
        )
        px += pw + 6

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 412 138" width="412" height="138" role="img" aria-label="{esc(title)}">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>

  <rect x="1" y="1" width="410" height="136" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="1" y="14" width="3.5" height="22" rx="1.75" fill="{accent}"/>

  {project_icon_svg(card['icon'], accent)}
  <text x="42" y="29" class="sans" font-size="14.5" font-weight="700" fill="{t['text']}">{esc(title)}</text>

  <!-- Status Badge -->
  <rect x="{st_x}" y="14" width="{st_w}" height="20" rx="10" fill="{st_bg}" stroke="{st_bd}" stroke-width="1"/>
  <circle cx="{st_x + 11}" cy="24" r="2.8" fill="{st_fg}"/>
  <text x="{st_x + 19}" y="27.5" class="mono" font-size="9.5" font-weight="700" fill="{st_fg}">{esc(status)}</text>

  <!-- One-line summary -->
  <text x="18" y="53" class="sans" font-size="11.5" fill="{t['text_sub']}">{esc(sub)}</text>

  <!-- Key engineering impact strip -->
  <rect x="18" y="65" width="376" height="26" rx="5" fill="{t['bg_sub']}" stroke="{t['divider']}" stroke-width="0.9"/>
  <text x="27" y="81.5" class="mono" font-size="10.2" font-weight="600" fill="{t['text']}">{esc(metric)}</text>

  <!-- Tech chips + live date -->
{chr(10).join(pills_svg)}
  <text x="394" y="116" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">{esc(updated_str)}</text>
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

    gpas = [2.53, 2.70, 3.02, 3.32]
    xs = [86, 184, 282, 380]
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

    bars_svg = []
    bar_x = 472
    bar_w = 344
    start_y = 58
    row_step = 26

    for idx, item in enumerate(metrics["top_langs"][:5]):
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

  <rect x="1" y="1" width="838" height="234" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <path d="M 1 209 L 839 209 L 839 227 A 8 8 0 0 1 831 235 L 9 235 A 8 8 0 0 1 1 227 Z" fill="{t['bg_sub']}"/>
  <line x1="1" y1="209" x2="839" y2="209" stroke="{t['divider']}" stroke-width="1"/>
  <line x1="448" y1="18" x2="448" y2="196" stroke="{t['divider']}" stroke-width="1"/>

  <text x="24" y="31" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(left_title)}</text>
  <text x="424" y="31" text-anchor="end" class="mono" font-size="11" font-weight="700" fill="{t['green']}">+0.79 ↑</text>

  <line x1="56" y1="58" x2="416" y2="58" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="56" y1="106" x2="416" y2="106" stroke="{t['grid']}" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="56" y1="154" x2="416" y2="154" stroke="{t['grid']}" stroke-width="1"/>

  <text x="48" y="61" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">4.0</text>
  <text x="48" y="109" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">3.0</text>
  <text x="48" y="157" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">2.0</text>

  <polygon points="{area_pts}" fill="url(#{grad_id})"/>
  <polyline points="{poly_pts}" fill="none" stroke="{t['accent']}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
{chr(10).join(point_nodes)}

  <text x="24" y="196" class="sans" font-size="10.5" fill="{t['text_sub']}">{esc(left_note)}</text>

  <text x="472" y="31" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(right_title)}</text>
{chr(10).join(bars_svg)}

  <text x="472" y="196" class="sans" font-size="10.5" fill="{t['text_sub']}">{esc(right_note)}</text>

  <text x="24" y="226" class="mono" font-size="9.5" fill="{t['text_muted']}">{esc(footer_left)}</text>
  <text x="816" y="226" text-anchor="end" class="mono" font-size="9.5" fill="{t['text_muted']}">{esc(footer_right)}</text>
</svg>
'''


def render_skills_radar_svg(lang: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    if lang == "ja":
        left_title = "エンジニア適性レーダー"
        right_title = "技術スタック一覧"
        axes = [
            ("Backend / .NET", 0.88),
            ("Frontend / TS", 0.85),
            ("Systems / Rust", 0.78),
            ("AI / OCR / RAG", 0.82),
            ("DB・クラウド", 0.82),
            ("日越ブリッジ", 0.90),
        ]
        rows = [
            ("言語", ["TypeScript", "Rust", "C#", "Python", "Java", "C++", "Dart"], False),
            ("FW・UI", ["ASP.NET 10", "React 19", "Next.js", "Tauri 2", "Flutter"], False),
            ("DB・基盤", ["PostgreSQL", "PostGIS", "Supabase", "Azure", "Docker"], False),
            ("AI・組込", ["Local LLM", "RAG·OCR", "Playwright", "CI/CD", "ESP32·RPi"], False),
            ("探求中", ["Web 3D (Three.js / R3F)", "歴史文化財3Dアーカイブに触発"], True),
        ]
    else:
        left_title = "ENGINEERING PROFILE RADAR"
        right_title = "TECHNICAL STACK MATRIX"
        axes = [
            ("Backend / .NET", 0.88),
            ("Frontend / TS", 0.85),
            ("Systems / Rust", 0.78),
            ("AI / OCR / RAG", 0.82),
            ("DB & Cloud", 0.82),
            ("JP ⇄ VN Bridge", 0.90),
        ]
        rows = [
            ("LANGUAGES", ["TypeScript", "Rust", "C#", "Python", "Java", "C++", "Dart"], False),
            ("APP & UI", ["ASP.NET 10", "React 19", "Next.js", "Tauri 2", "Flutter"], False),
            ("DATA/CLOUD", ["PostgreSQL", "PostGIS", "Supabase", "Azure", "Docker"], False),
            ("AI & EDGE", ["Local LLM", "RAG·OCR", "Playwright", "CI/CD", "ESP32·RPi"], False),
            ("EXPLORING", ["Web 3D (Three.js / R3F)", "3D Digital Heritage"], True),
        ]

    cx, cy, max_r = 180.0, 134.0, 64.0
    angles = [-math.pi / 2 + i * (math.pi / 3) for i in range(6)]

    # Hex rings & spokes
    rings_svg = []
    for scale in (0.25, 0.5, 0.75, 1.0):
        pts = " ".join(
            f"{cx + max_r * scale * math.cos(a):.1f},{cy + max_r * scale * math.sin(a):.1f}"
            for a in angles
        )
        stroke_dash = ' stroke-dasharray="2.5 2.5"' if scale < 1.0 else ""
        rings_svg.append(
            f'  <polygon points="{pts}" fill="none" stroke="{t["grid"]}" stroke-width="1"{stroke_dash}/>'
        )
    for a in angles:
        rings_svg.append(
            f'  <line x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx + max_r * math.cos(a):.1f}" y2="{cy + max_r * math.sin(a):.1f}" stroke="{t["grid"]}" stroke-width="0.9"/>'
        )

    # Data polygon + dots + labels
    data_pts = []
    dots_svg = []
    labels_svg = []
    for idx, ((label, val), a) in enumerate(zip(axes, angles)):
        dx = cx + max_r * val * math.cos(a)
        dy = cy + max_r * val * math.sin(a)
        data_pts.append(f"{dx:.1f},{dy:.1f}")
        dots_svg.append(
            f'  <circle cx="{dx:.1f}" cy="{dy:.1f}" r="3.6" fill="{t["accent"]}" stroke="{t["dot_center"]}" stroke-width="1.6"/>'
        )

        if idx == 0:
            lx, ly, anchor = cx, cy - max_r - 12, "middle"
        elif idx == 3:
            lx, ly, anchor = cx, cy + max_r + 18, "middle"
        elif idx in (1, 2):
            lx = cx + (max_r + 11) * math.cos(a)
            ly = cy + (max_r + 11) * math.sin(a) + 3
            anchor = "start"
        else:
            lx = cx + (max_r + 11) * math.cos(a)
            ly = cy + (max_r + 11) * math.sin(a) + 3
            anchor = "end"
        labels_svg.append(
            f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="sans" font-size="10.2" font-weight="600" fill="{t["text_sub"]}">{esc(label)}</text>'
        )

    # Right panel tech pills
    pills_rows_svg = []
    start_y = 56
    row_h = 37
    for r_idx, (cat, items, is_highlight) in enumerate(rows):
        ry = start_y + r_idx * row_h
        cat_color = t["hanko"] if is_highlight else t["text_muted"]
        pills_rows_svg.append(
            f'  <text x="380" y="{ry + 14}" class="mono" font-size="9.5" font-weight="700" letter-spacing="0.6" fill="{cat_color}">{esc(cat)}</text>'
        )
        px = 452.0
        for item in items:
            # Estimate pill width cleanly (wider for CJK chars)
            est = sum(10.8 if ord(ch) > 255 else 6.2 for ch in item)
            pw = max(34.0, est + 14.0)
            p_bg = t["hanko_bg"] if is_highlight else t["pill_bg"]
            p_bd = t["hanko_border"] if is_highlight else t["divider"]
            p_fg = t["hanko"] if is_highlight else t["text"]
            pills_rows_svg.append(
                f'  <rect x="{px:.1f}" y="{ry}" width="{pw:.1f}" height="22" rx="5" fill="{p_bg}" stroke="{p_bd}" stroke-width="0.9"/>\n'
                f'  <text x="{px + pw/2:.1f}" y="{ry + 14.5}" text-anchor="middle" class="sans" font-size="10.4" font-weight="600" fill="{p_fg}">{esc(item)}</text>'
            )
            px += pw + 5.8

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 248" width="840" height="248" role="img" aria-label="Engineering Profile Radar and Technical Stack">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>

  <rect x="1" y="1" width="838" height="246" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <line x1="358" y1="18" x2="358" y2="230" stroke="{t['divider']}" stroke-width="1"/>

  <text x="24" y="31" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(left_title)}</text>
{chr(10).join(rings_svg)}
  <polygon points="{' '.join(data_pts)}" fill="{t['accent']}" fill-opacity="0.18" stroke="{t['accent']}" stroke-width="2.2" stroke-linejoin="round"/>
{chr(10).join(dots_svg)}
{chr(10).join(labels_svg)}

  <text x="380" y="31" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(right_title)}</text>
{chr(10).join(pills_rows_svg)}
</svg>
'''


def render_journey_roadmap_svg(lang: str, theme_name: str) -> str:
    t = THEMES[theme_name]
    if lang == "ja":
        title = "経歴タイムライン · 日本でのキャリア目標"
        nodes = [
            ("2023–24", "ダナン工科大学入学", "ヤングIT 2位/3位 · IELTS R7.0", False),
            ("2025", "Code League 銀賞", "Python講師 · PBL 4.0達成", False),
            ("2026", "JLPT N3 · Japrise A2", "ReliefConnect公開 · 9.3点", False),
            ("入社3年目", "フルスタックエンジニア", "Web・DB・クラウド一貫開発", True),
            ("入社5年目", "チームリーダー", "機能牽引・メンバー育成", True),
        ]
        pillars = [
            ("Python 的アプローチ", "課題を小さく分解し柔軟に新技術を習得", t["accent"]),
            ("チーム主導・合意形成", "委員長・4名リーダーで技術課題を解決", t["teal"]),
            ("日本品質 × 成長力", "GPA4期連続上昇 · 誠実で丁寧な開発", t["hanko"]),
        ]
    else:
        title = "MILESTONE TIMELINE  ·  JAPAN CAREER ROADMAP"
        nodes = [
            ("2023–24", "Entered DUT (JP-IT)", "Young IT 2nd/3rd · IELTS R7.0", False),
            ("2025", "Code League Silver", "Python Tutor · PBL 4.0", False),
            ("2026", "JLPT N3 · Japrise A2", "ReliefConnect Live · 9.3/10", False),
            ("YEAR 3 · JP", "Full-Stack Engineer", "End-to-End Web, DB & Cloud", True),
            ("YEAR 5 · JP", "Tech / Team Lead", "Own Features & Support Team", True),
        ]
        pillars = [
            ("Python Mindset", "Decompose problems & adapt across stacks", t["accent"]),
            ("Team Ownership", "Class Monitor · 4-Dev Lead · Tech Syncs", t["teal"]),
            ("Kaizen & Japan Fit", "4-term GPA ↑ · JLPT N3 · Quality-first", t["hanko"]),
        ]

    xs = [96, 258, 420, 582, 744]
    axis_y = 78

    nodes_svg = []
    for x, (yr, head, sub, is_future) in zip(xs, nodes):
        color = t["hanko"] if is_future else t["accent"]
        pill_bg = t["hanko_bg"] if is_future else t["accent_bg"]
        pill_bd = t["hanko_border"] if is_future else t["divider"]
        pw = max(62, sum(10.5 if ord(c) > 255 else 6.4 for c in yr) + 16)
        nodes_svg.append(
            f'  <rect x="{x - pw/2:.1f}" y="44" width="{pw:.1f}" height="19" rx="9.5" fill="{pill_bg}" stroke="{pill_bd}" stroke-width="0.9"/>\n'
            f'  <text x="{x}" y="57" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{color}">{esc(yr)}</text>\n'
            f'  <circle cx="{x}" cy="{axis_y}" r="5.5" fill="{t["dot_center"] if is_future else color}" stroke="{color}" stroke-width="2.4"/>\n'
            f'  <text x="{x}" y="102" text-anchor="middle" class="sans" font-size="11.5" font-weight="700" fill="{t["text"]}">{esc(head)}</text>\n'
            f'  <text x="{x}" y="118" text-anchor="middle" class="sans" font-size="9.8" fill="{t["text_sub"]}">{esc(sub)}</text>'
        )

    pillars_svg = []
    card_w = 252
    for idx, (pt, ps, pc) in enumerate(pillars):
        px = 24 + idx * (card_w + 18)
        pillars_svg.append(
            f'  <rect x="{px}" y="150" width="{card_w}" height="64" rx="6" fill="{t["bg_sub"]}" stroke="{t["divider"]}" stroke-width="1"/>\n'
            f'  <rect x="{px}" y="160" width="3" height="44" rx="1.5" fill="{pc}"/>\n'
            f'  <text x="{px + 14}" y="175" class="sans" font-size="12" font-weight="700" fill="{t["text"]}">{esc(pt)}</text>\n'
            f'  <text x="{px + 14}" y="196" class="sans" font-size="10.2" fill="{t["text_sub"]}">{esc(ps)}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 232" width="840" height="232" role="img" aria-label="Milestone Timeline and Japan Career Roadmap">
  <style>
    .sans {{ font-family: {FONT_SANS}; }}
    .mono {{ font-family: {FONT_MONO}; }}
  </style>

  <rect x="1" y="1" width="838" height="230" rx="8" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>
  <text x="24" y="30" class="mono" font-size="10.5" font-weight="700" letter-spacing="0.8" fill="{t['text_sub']}">{esc(title)}</text>

  <!-- Timeline Track: Solid (Past/Present) + Dashed (Japan Future) -->
  <line x1="{xs[0]}" y1="{axis_y}" x2="{xs[2]}" y2="{axis_y}" stroke="{t['accent']}" stroke-width="2.4"/>
  <line x1="{xs[2]}" y1="{axis_y}" x2="{xs[4]}" y2="{axis_y}" stroke="{t['hanko']}" stroke-width="2.2" stroke-dasharray="5 4"/>
  <polygon points="{xs[4] + 20},{axis_y} {xs[4] + 12},{axis_y - 4.5} {xs[4] + 12},{axis_y + 4.5}" fill="{t['hanko']}"/>
  <line x1="{xs[4]}" y1="{axis_y}" x2="{xs[4] + 14}" y2="{axis_y}" stroke="{t['hanko']}" stroke-width="2.2"/>

{chr(10).join(nodes_svg)}

  <line x1="24" y1="136" x2="816" y2="136" stroke="{t['divider']}" stroke-width="1"/>

{chr(10).join(pillars_svg)}
</svg>
'''


def main() -> int:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    metrics = fetch_github_metrics()

    for lang in ("en", "ja"):
        for theme in ("light", "dark"):
            (ASSETS_DIR / f"rirekisho-header-{lang}-{theme}.svg").write_text(
                render_header_svg(lang, theme), encoding="utf-8", newline="\n"
            )
            (ASSETS_DIR / f"growth-curve-{lang}-{theme}.svg").write_text(
                render_growth_svg(lang, theme, metrics), encoding="utf-8", newline="\n"
            )
            (ASSETS_DIR / f"skills-radar-{lang}-{theme}.svg").write_text(
                render_skills_radar_svg(lang, theme), encoding="utf-8", newline="\n"
            )
            (ASSETS_DIR / f"journey-roadmap-{lang}-{theme}.svg").write_text(
                render_journey_roadmap_svg(lang, theme), encoding="utf-8", newline="\n"
            )
            for card in PROJECT_CARDS:
                (ASSETS_DIR / f"card-{card['slug']}-{lang}-{theme}.svg").write_text(
                    render_project_card_svg(card, lang, theme, metrics),
                    encoding="utf-8",
                    newline="\n",
                )

    print(
        f"Generated visual Rirekisho SVGs for {USERNAME} "
        f"({metrics['original_repo_count']} original repos, ★{metrics['total_stars']}, {metrics['updated_jst']} JST)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
