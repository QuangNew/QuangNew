<p align="center">
  <samp>
    <strong>English</strong> ·
    <a href="./README.ja.md">日本語版 (README.ja.md)</a> ·
    <a href="https://quangnew.github.io/portfolio">Portfolio</a> ·
    <a href="mailto:nbxchiquang@gmail.com">Email</a>
  </samp>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/rirekisho-header-en-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/rirekisho-header-en-light.svg" />
    <img alt="Ngô Hữu Chí Quang — Engineering Rirekisho" src="./assets/rirekisho-header-en-light.svg" width="100%" />
  </picture>
</p>

### 01 · Profile Summary

Third-year **IT & Japanese Language** undergraduate at [Da Nang University of Technology (DUT)](https://dut.udn.vn/) (`24T_Nhat1`, expected graduation **August 2028**). I design and ship end-to-end systems across **Full-Stack Web (.NET / React / TypeScript)**, **Desktop & AI Engineering (Rust / Tauri / Python)**, and **Edge IoT**, aiming to contribute as a bridge-capable software engineer under Japanese engineering quality standards (**JLPT N3** · **Japrise A2** · **IELTS Reading 7.0**).

---

### 02 · Live System Registry

<!-- RIREKISHO-METRICS:START -->
| System | Status | Last Push (UTC) | Proof of Work |
| :--- | :---: | :---: | :--- |
| [**ReliefConnect**](https://github.com/QuangNew/Website-to-support-people-in-need) | `LIVE` | `2026-12-10` | [Live Site](https://hotrocuutro.site/) · [Demo](https://github.com/QuangNew/Website-to-support-people-in-need#demo) |
| [**Kakehashi · かけはし**](https://github.com/QuangNew/Kakehashi) | `ACTIVE` | `2026-11-05` | [Repository](https://github.com/QuangNew/Kakehashi) |
| [**VietHandOCR**](https://github.com/QuangNew/VietOCR_Handwriting) | `ACTIVE` | `2026-12-10` | [Demo](https://github.com/QuangNew/VietOCR_Handwriting#demo-video) · [Benchmarks](https://github.com/QuangNew/VietOCR_Handwriting#kết-quả-đánh-giá-đã-kiểm-chứng) |
| [**Smart Kitchen IoT**](https://github.com/QuangNew/nhabepthongminh-iot) | `CI PASS` | `2026-12-06` | [Architecture](https://github.com/QuangNew/nhabepthongminh-iot#kiến-trúc-hệ-thống) · [CI](https://github.com/QuangNew/nhabepthongminh-iot/actions/workflows/ci.yml) |

<sub>Auto-synced via GitHub Actions · Last verified: `2026-12-11 (JST)`</sub>
<!-- RIREKISHO-METRICS:END -->

---

### 03 · Selected Engineering Case Studies

#### 1. ReliefConnect — Disaster-Relief Map Platform (`LIVE`)
> **Problem:** During regional disasters, SOS calls and volunteer resources scatter across social media and phone lines, while commercial map APIs are cost-prohibitive for civic platforms.
- **Architecture:** `ASP.NET Core 10` · `React 19` · `TypeScript` · `PostgreSQL / PostGIS` · `Leaflet + OpenStreetMap` (custom GeoJSON overlays) · `Azure` · `PayOS` · integrated AI assistant.
- **Role & Impact:** **Team Lead (4 members) & Backend Engineer** — resolved schema divergence during integration by organizing technical syncs and migrating the team to a shared PostgreSQL/Supabase setup, cutting integration time by **~20%**. Deployed live at [hotrocuutro.site](https://hotrocuutro.site/) and awarded **9.3/10 (A)** in PBL3.

#### 2. Kakehashi · かけはし — Real-Time JP ⇄ VN Subtitles & AI Meeting Copilot (`ACTIVE`)
> **Problem:** Vietnamese–Japanese technical meetings and interviews suffer from live translation friction and privacy constraints when relying purely on cloud services.
- **Architecture:** `Tauri` · `Rust` · `React / TypeScript` · local GPU `Whisper Large v3 Turbo` (Vulkan) · multi-provider translation (`Hy-MT2 7B`, Gemini, Groq) · local RAG · Windows Credential Manager API pool.
- **Focus:** Built literally as a *kakehashi* (bridge) to make bilingual meetings, technical interviews, and lectures seamless with reusable local model weights and low-latency overlays.

#### 3. VietHandOCR — Multi-Platform Vietnamese Handwriting OCR (`ACTIVE`)
> **Problem:** Digitizing handwritten Vietnamese requires multi-device capture, reliable line segmentation, and diacritic-aware correction that still fits inside consumer GPU VRAM.
- **Architecture:** `Flutter` (Android) + `Tauri 2 / Rust` (Windows) → `Raspberry Pi 4B Gateway` (Rust/Tokio/Axum) → `ASP.NET Core 10` + `Next.js` Admin + `Python` AI Worker (`ML_s44` + optional `Bartpho_v2_fp16` + Edit Guard v3) + `Supabase` (OAuth/RLS).
- **Verified Benchmarks:** Evaluated on `UIT-HWDB test` with **0.00% 4-gram leakage** — improved **CER `4.94% → 4.38%` (`-11.3%`)**, **WER `13.31% → 10.61%` (`-20.3%`)**, and **Exact Match `+13.93 pp`** while adding only `+695 ms/image` on a 6 GB VRAM laptop GPU.

#### 4. Smart Kitchen IoT — Fault-Tolerant 3-Tier Safety System (`CI PASS`)
> **Problem:** Naive single-board kitchen prototypes brown out or crash from pump EMI spikes and drop protection when home Wi-Fi disconnects.
- **Architecture:** `ESP32 DevKit V1` + electrically isolated `Arduino Uno` 5V Relay Driver (`WDTO_2S` watchdog, 150 ms debounce) ⇄ `Raspberry Pi 4B` Edge Webcam AI (TCP `8888`) ⇄ `Android v2.3` client, supporting autonomous offline failsafe mode and GitHub Actions CI.

---

### 04 · Continuous Growth & Verified Codebase

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/growth-curve-en-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/growth-curve-en-light.svg" />
    <img alt="Academic Growth Curve and Original Public Codebase" src="./assets/growth-curve-en-light.svg" width="100%" />
  </picture>
</p>

---

### 05 · Technical Skill Sheet

| Category | Core Stack (Used in Shipped / Verified Projects) |
| :--- | :--- |
| **Languages** | `TypeScript` · `Rust` · `C#` · `Python` · `Java` · `C++` · `Dart` |
| **Frameworks & UI** | `ASP.NET Core 10` · `React 19` · `Next.js` · `Tauri 2` · `Flutter` · `Tailwind CSS` |
| **Data & Cloud** | `PostgreSQL / PostGIS` · `Supabase` · `SQL Server` · `MySQL` · `Redis` · `Azure` · `Docker` |
| **AI, Edge & QA** | `Local LLM / RAG` · `OCR / Whisper` · `Playwright` · `GitHub Actions CI/CD` · `ESP32 / Raspberry Pi` |
| **Currently Exploring** | **Web 3D** (`Three.js`, `React Three Fiber`) — inspired by digital 3D preservation of historical heritage |

---

### 06 · Education, Experience & Credentials

| Period | Record |
| :--- | :--- |
| `2024.09 – 2028.08` | **Da Nang University of Technology** — B.Eng. in IT & Japanese Language (`24T_Nhat1`, expected) · Term GPA `2.53 → 2.70 → 3.02 → 3.32` · All PBLs (1–3) **A (4.0)** · Japanese 1–4 **A/A+** |
| `2025.03 – 2026.06` | **Programming Tutor** *(Part-time)* — Taught Python, Scratch, and structured problem-solving to middle-school students |
| `2026.07 · 2026.06` | **JLPT N3** (Passed) · **Japrise Japanese Conversation A2** · **Japanese Speech Contest 2026** (Consolation Prize) |
| `2025.07` | **Code League 2025** — Silver Medal @ DUT |
| `2024.05 · 2023.04` | **Da Nang Young IT Contest** — 2nd Prize (2024) · 3rd Prize (2023) |
| `2024.04 · 2025.12` | **IELTS 5.5** *(Reading **7.0** — English technical docs)* · **Gemini University Student Certificate** |

---

### 07 · Engineering Mindset & Career Roadmap

| Aspect | Perspective |
| :--- | :--- |
| **Language Metaphor (`Python`)** | Like Python's adaptability across domains, I stay tool-agnostic, decompose unfamiliar design bottlenecks into small testable modules, and learn systematically on the job. |
| **Teamwork & Ownership** | Overcame introversion by volunteering as Class Monitor and leading a 4-person web team; I initiate technical syncs early so architecture choices and teammate blockers are resolved together. |
| **3-Year → 5-Year Goal** | **Years 1–3:** Build end-to-end depth across frontend, backend, database, and cloud as a Full-Stack Engineer in Japan. **Year 5:** Grow into a Tech/Team Lead supporting members and owning core features. |

---

<details>
<summary><strong>08 · Beyond Code & Cultural Activities</strong> <em>(Click to expand)</em></summary>

- **Japan–Vietnam Exchange:** Active participant in *Nippon Oi Festival* and *Vietnam–Japan Festival 2026*; Class Monitor of `24T_Nhat1`.
- **Digital Community:** Built and managed a Japanese pop-culture YouTube channel (`51K+` subscribers) and a `32K+` member community — strengthening audience empathy, consistent execution, and Japanese cultural literacy.
- **Character Strengths (VIA):** Social Intelligence · Judgment · Humility · Honesty · Leadership.

</details>

<p align="center">
  <br />
  <samp>Da Nang, Vietnam ⇄ Japan · <a href="mailto:nbxchiquang@gmail.com">nbxchiquang@gmail.com</a> · <a href="./README.ja.md">日本語版はこちら</a></samp>
</p>
