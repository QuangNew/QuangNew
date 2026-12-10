<p align="center">
  <samp>
    <a href="./README.md">English (README.md)</a> ·
    <strong>日本語</strong> ·
    <a href="https://quangnew.github.io/portfolio">ポートフォリオ</a> ·
    <a href="mailto:nbxchiquang@gmail.com">メール</a>
  </samp>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/rirekisho-header-ja-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/rirekisho-header-ja-light.svg" />
    <img alt="ゴ・フウ・チ・クアン — エンジニア職務経歴書" src="./assets/rirekisho-header-ja-light.svg" width="100%" />
  </picture>
</p>

### 01 · プロフィール概要

ベトナム・[ダナン工科大学（DUT）](https://dut.udn.vn/) 情報技術学部 日本語ITコース（`24T_Nhat1`・**2028年8月卒業見込み**）に在学中です。**フルスタックWeb（.NET / React / TypeScript）**、**デスクトップ・AIシステム（Rust / Tauri / Python）**、**エッジIoT**まで一貫した開発に取り組んでいます。**JLPT N3**・**日本語会話試験 Japrise A2**・**英語リーディング 7.0** を活かし、日本の高い品質基準のもとでチームに貢献できるエンジニアを目指しています。

---

### 02 · 稼働・開発状況（自動同期）

<!-- RIREKISHO-METRICS:START -->
| プロジェクト | 状態 | 最終更新 (UTC) | リンク |
| :--- | :---: | :---: | :--- |
| [**ReliefConnect（災害支援マップ）**](https://github.com/QuangNew/Website-to-support-people-in-need) | `稼働中` | `2026-12-10` | [本番環境](https://hotrocuutro.site/) · [デモ動画](https://github.com/QuangNew/Website-to-support-people-in-need#demo) |
| [**Kakehashi · かけはし（日越字幕AI）**](https://github.com/QuangNew/Kakehashi) | `開発中` | `2026-11-05` | [リポジトリ](https://github.com/QuangNew/Kakehashi) |
| [**VietHandOCR（手書きOCRシステム）**](https://github.com/QuangNew/VietOCR_Handwriting) | `開発中` | `2026-12-10` | [デモ動画](https://github.com/QuangNew/VietOCR_Handwriting#demo-video) · [評価結果](https://github.com/QuangNew/VietOCR_Handwriting#kết-quả-đánh-giá-đã-kiểm-chứng) |
| [**スマートキッチン安全IoT**](https://github.com/QuangNew/nhabepthongminh-iot) | `CI検証済` | `2026-12-06` | [構成図](https://github.com/QuangNew/nhabepthongminh-iot#kiến-trúc-hệ-thống) · [CI](https://github.com/QuangNew/nhabepthongminh-iot/actions/workflows/ci.yml) |

<sub>GitHub Actions により自動同期 · 最終確認日: `2026-12-11 (JST)`</sub>
<!-- RIREKISHO-METRICS:END -->

---

### 03 · 主な開発実績

#### 1. ReliefConnect — 災害支援リアルタイムマップ（`稼働中`）
> **課題：** 災害時のSOS発信や支援物資の情報がSNSや電話に分散し、迅速な連携が困難。また商用マップAPIは学生開発ではコスト負担が大きい。
- **構成：** `ASP.NET Core 10` · `React 19` · `TypeScript` · `PostgreSQL / PostGIS` · `Leaflet + OpenStreetMap`（GeoJSONによる地名表示制御） · `Azure` · `PayOS` · AIアシスタント統合。
- **役割・成果：** **4名チームのリーダー兼バックエンド担当**。統合時に発生したDB構造の不整合に対し、自ら技術ミーティングを主導して共通PostgreSQL/Supabase環境へ統一し、開発期間を**約20％短縮**。[hotrocuutro.site](https://hotrocuutro.site/) にて公開し、PBL3で**9.3/10点（評価A）**を取得しました。

#### 2. Kakehashi · かけはし — 日越リアルタイム字幕＆AI会議コパイロット（`開発中`）
> **課題：** 日越間のオンライン会議・技術面接ではリアルタイムの言語障壁が大きく、クラウド依存のみではセキュリティやコスト面の制約がある。
- **構成：** `Tauri` · `Rust` · `React / TypeScript` · ローカルGPU `Whisper Large v3 Turbo`（Vulkan対応） · 複数翻訳エンジン（`Hy-MT2 7B` / Gemini / Groq） · ローカルRAG · Windows資格情報マネージャー連携。
- **狙い：** 日本とベトナムのエンジニアをつなぐ「かけはし」として、会議・面接・講義で低遅延かつ安全に使えるバイリンガル支援ツールを設計・開発しています。

#### 3. VietHandOCR — マルチプラットフォーム手書き文字認識システム（`開発中`）
> **課題：** ベトナム語手書き文字の声調・記号を高精度に認識しつつ、複数端末からの撮像と限られたGPU VRAMでの推論を両立する必要がある。
- **構成：** `Flutter`（Android）＋ `Tauri 2 / Rust`（Windows）→ `Raspberry Pi 4B ゲートウェイ`（Rust/Tokio/Axum）→ `ASP.NET Core 10` ＋ `Next.js` 管理画面 ＋ `Python` AIワーカー（`ML_s44`＋`Bartpho_v2_fp16`＋Edit Guard v3）＋ `Supabase`（OAuth/RLS）。
- **検証済み評価結果：** `UIT-HWDB test`（4-gramリーク率 0.00%）にて、**CER `4.94% → 4.38%`（`-11.3%`）**、**WER `13.31% → 10.61%`（`-20.3%`）**、**完全一致率 `+13.93 pp`** を達成。6GB VRAM環境で追加遅延はわずか `+695 ms/枚` に抑えました。

#### 4. スマートキッチン安全IoT — 3層分散・耐障害監視システム（`CI検証済`）
> **課題：** 家庭用キッチン安全装置では、ポンプ駆動時のEMIノイズによるマイコン再起動やWi-Fi切断時の監視停止が課題となる。
- **構成：** `ESP32 DevKit V1` ＋ 電源絶縁 `Arduino Uno` 5Vリレー駆動（`WDTO_2S` ウォッチドッグ／150msチャタリング除去）⇄ `Raspberry Pi 4B` エッジWebcam AI（TCP `8888`）⇄ `Android v2.3`。オフライン自律安全動作および GitHub Actions CI を整備しました。

---

### 04 · 学業の成長曲線・公開コード構成

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/growth-curve-ja-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/growth-curve-ja-light.svg" />
    <img alt="学業の成長曲線と公開オリジナル実装の言語構成" src="./assets/growth-curve-ja-light.svg" width="100%" />
  </picture>
</p>

---

### 05 · 技術スキルシート

| 分野 | 実務・開発プロジェクトで使用した主な技術 |
| :--- | :--- |
| **言語** | `TypeScript` · `Rust` · `C#` · `Python` · `Java` · `C++` · `Dart` |
| **フレームワーク・UI** | `ASP.NET Core 10` · `React 19` · `Next.js` · `Tauri 2` · `Flutter` · `Tailwind CSS` |
| **DB・クラウド** | `PostgreSQL / PostGIS` · `Supabase` · `SQL Server` · `MySQL` · `Redis` · `Azure` · `Docker` |
| **AI・エッジ・品質管理** | `ローカルLLM / RAG` · `OCR / Whisper` · `Playwright` · `GitHub Actions CI/CD` · `ESP32 / Raspberry Pi` |
| **現在探求中の技術** | **Web 3D**（`Three.js` / `React Three Fiber`）— 歴史的文化財の3Dアーカイブ事例に感銘を受け独学中 |

---

### 06 · 学歴・アルバイト・資格・表彰歴

| 時期 | 内容 |
| :--- | :--- |
| `2024.09 – 2028.08` | **ダナン工科大学 情報技術学部 日本語ITコース**（卒業見込み）· 学期GPA `2.53 → 2.70 → 3.02 → 3.32` · PBL 1〜3 **全てA（4.0）** · IT日本語 1〜4 **全てA/A+** |
| `2025.03 – 2026.06` | **中学生向けプログラミング講師**（アルバイト）— Python・Scratchの基礎および論理的思考力を指導 |
| `2026.07 · 2026.06` | **日本語能力試験（JLPT）N3 合格** · **日本語会話試験 Japrise A2** · **日本語スピーチコンテスト 2026 敢闘賞** |
| `2025.07` | **Code League 2025（ダナン工科大学）** — 銀メダル受賞 |
| `2024.05 · 2023.04` | **ダナン市ヤングITコンテスト** — 第2位（2024年）· 第3位（2023年） |
| `2024.04 · 2025.12` | **IELTS 5.5**（**リーディング 7.0**・英語技術資料の読解可能）· **Gemini 大学学生証明書** |

---

### 07 · エンジニアとしての姿勢・将来の目標

| 項目 | 考え方・目標 |
| :--- | :--- |
| **自分を言語に例えるなら：`Python`** | 多様な分野に柔軟に適応できるPythonのように、既知の技術にとらわれず課題を小さな単位に分解し、新しい知見を自律的に取り入れて解決へ導きます。 |
| **チーム開発の姿勢** | 内気な性格を克服するためクラス委員長や4名開発のリーダーに挑戦しました。問題発生時は自ら技術ミーティングを開き、メンバーの意見を丁寧に整理して合意形成を図ります。 |
| **キャリア目標（3年後→5年後）** | **入社3年目：** フロントエンド・バックエンド・DB・クラウドまで一貫して担えるフルスタックエンジニアへ。**入社5年目：** 小規模チームを支え、機能やプロジェクトを牽引できるリーダーを目指します。 |

---

<details>
<summary><strong>08 · 課外活動・その他</strong> <em>（クリックして開く）</em></summary>

- **日越交流・学内活動：** 「ニッポンオイ・フェスティバル」「ベトナム・日本フェスティバル 2026」参加、`24T_Nhat1` クラス委員長。
- **デジタルメディア運営：** 日本のサブカルチャーをテーマとしたYouTubeチャンネル（登録者 `51K+`）・コミュニティ（`32K+`名）を企画運営し、継続的な発信力と受け手視点の設計力を培いました。
- **強み（VIA診断）：** 社会的知性（Social Intelligence）· 判断力（Judgment）· 謙虚さ（Humility）· 誠実さ（Honesty）· リーダーシップ（Leadership）。

</details>

<p align="center">
  <br />
  <samp>ダナン（ベトナム）⇄ 日本 · <a href="mailto:nbxchiquang@gmail.com">nbxchiquang@gmail.com</a> · <a href="./README.md">English Version</a></samp>
</p>
