<p align="center">
  <img src="assets/colophon-logo.svg" alt="Colophon Logo — Twin Spines + Slash" width="76" />
</p>

<h1 align="center">Colophon</h1>

<p align="center">
  <strong>Open Journal Health Index &amp; Unified Portal for Honduran Scientific Journals</strong><br />
  <em>Portal unificado y auditoría técnica abierta de 29 revistas científicas OJS de Honduras (25 CAMJOL + 4 portales independientes)</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Journals%20Audited-29%20(25%20CAMJOL%20%2B%204%20Indep.)-0d7a55?style=flat-square" alt="29 Honduran Journals" />
  <img src="https://img.shields.io/badge/Average%20Health-80.9%20%2F%20100-a65712?style=flat-square" alt="Average Health 80.9/100" />
  <img src="https://img.shields.io/badge/Live%20Articles-271%20(OAI--PMH)-1f2937?style=flat-square" alt="271 Real Articles" />
  <img src="https://img.shields.io/badge/Unit%20Tests-21%2F21%20Passing-0d7a55?style=flat-square" alt="21/21 Tests Passing" />
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-374151?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/License-MIT-a65712?style=flat-square" alt="MIT License" />
</p>

<p align="center">
  <a href="#visual-showcase">Showcase</a> ·
  <a href="#key-scientific-finding-the-3-layer-orcid-gap">3-Layer ORCID Finding</a> ·
  <a href="#snapshot-summary-29-verified-journals">All 29 Journals</a> ·
  <a href="#end-to-end-process-architecture">Process Flow</a> ·
  <a href="#scoring-rubric-0100">Rubric</a> ·
  <a href="#quick-start">Quick Start</a>
</p>

---

<p align="center">
  <img src="docs/screenshots/hero.jpg" alt="Colophon Hero — Owl of Minerva Engraving & National Index" width="100%" />
</p>

**Colophon** is a zero-dependency, open, and reproducible observatory that serves **two purposes in one place**:

1. **Unified Journal Portal:** Browse real journal covers, metadata, and **271 live articles** harvested via OAI-PMH across **29 verified Honduran OJS journals** — **25 on CAMJOL** plus **4 independent portals** (`UNITEC`, `UNICAH`, and `PlusIDSA`) — with instant **`Ctrl + K` global search**, expandable abstracts, **`CAMJOL` / `Independientes` filters**, citations (`APA 7` · `IEEE` · `BibTeX`), and shareable PNG cards.
2. **Forensic Technical Auditor:** Objectively measures six reproducible open-science infrastructure criteria (`HTTPS/SSL`, `OAI-PMH`, `Crossref DOIs`, `3-Layer ORCID`, `Creative Commons License`, and `Digital Preservation`) on a frozen **0–100 rubric**.

---

## Visual Showcase

### Split Opening Curtain (`E1.4 · Portadas`) — Dark & Light Modes
First-time visitors enter through a split archival curtain featuring the **Owl of Minerva** engraving (with natural un-inverted eyes in dark mode), live standards ticker, and fanned top-scoring journal covers (`CEIBA`, `PDAC`, `RU`).

<p align="center">
  <img src="docs/screenshots/intro-dark.jpg" alt="Colophon Opening Curtain — Dark Mode with Owl of Minerva & Fanned Covers" width="49%" />
  <img src="docs/screenshots/intro-light.jpg" alt="Colophon Opening Curtain — Light Archival Mode" width="49%" />
</p>

### 3D Cover Lightbox & Shareable 16:9 Card (`Compartir`)
Click any cover inside a journal modal to inspect it in full-resolution **3D orbit mode** (`Plana HD` toggle included), or export a ready-to-share **16:9 PNG card** with ambient blurred aura, owl watermark, and live compliance checks.

<p align="center">
  <img src="docs/screenshots/lightbox-3d-salus.jpg" alt="Salus et Vita — Full-Screen 3D Cover Lightbox" width="49%" />
  <img src="docs/screenshots/share-card-salus.jpg" alt="Salus et Vita — Shareable 16:9 Card & Remediation CTA" width="49%" />
</p>

### Ambient Blurred Covers & Interactive 3D Journal Stack
Each journal's real cover generates its own ambient blurred aura paired with an animated **3D floating book cover** that tilts smoothly with cursor depth and specular glare, plus the **Open Air Ghost** compliance HUD.

<p align="center">
  <img src="docs/screenshots/card-pdac.jpg" alt="PDAC — Ambient Blurred Cover + 3D Book (100/100)" width="49%" />
  <img src="docs/screenshots/card-ru.jpg" alt="Revista de la Universidad — Ambient Blurred Cover + 3D Book (100/100)" width="49%" />
</p>

### Built-In Reader Modal (`Ver Revista`) & Live Forensic Matrix (`TB2`)
Because `camjol.info` sends `X-Frame-Options: SAMEORIGIN`, Colophon renders a fast, clean **in-modal reader** powered by real OAI-PMH metadata (title, authors, date, expandable abstract, DOI, and official CAMJOL/PDF link) — never cloning third-party PDFs.

<p align="center">
  <img src="docs/screenshots/modal-articles.jpg" alt="In-Modal Reader — Live PDAC Articles from OAI-PMH" width="49%" />
  <img src="docs/screenshots/table-matrix.jpg" alt="Forensic Compliance Matrix — Paginated Cover Thumbnails & Health Bars" width="49%" />
</p>

---

## Key Scientific Finding: The 3-Layer ORCID Gap

Auditing **29 verified Honduran OJS journals** (`25 CAMJOL` + `4 independent portals`, `2026-12-23`) reveals that checking only OAI-PMH `oai_dc` XML yields a **100% false negative** for ORCID presence across both CAMJOL and independent installations.

Colophon resolves this by cross-checking **three independent layers**:

| Verification Layer | Journals Exposing ORCID | Insight |
|---|---:|---|
| **1. Live Article HTML** | **24 / 29** (`82.8%`) | Most editorial teams actively collect author ORCIDs |
| **2. Crossref API Deposits** | **15 / 29** (`51.7%`) | Deposits ≥60% verified across sampled DOIs (includes `SALUS` & `SAPIENTIA` at `5/5`) |
| **3. OAI-PMH `oai_dc` XML** | **0 / 29** (`0%`) | Platform-level serialization omission (`false negative`) |

Notable real gaps surfaced by the multi-portal audit:
- **Preservation gap on independent portals:** **0 / 4** independent Honduran journals (`SALUS`, `SAPIENTIA`, `TEKNE`, `RVI`) declare digital preservation signals (`PKP PN`, `LOCKSS`, or `CLOCKSS`).
- **Deposit gap:** Journals such as `LRD`, `rl`, and `TEKNE` display ORCIDs on **3/3 live article HTML pages** while depositing **0/5 to Crossref**.
- **Top performers (`100 / 100`):** `CEIBA`, `PDAC`, `RU`, and `ReLaPaC` pass all six checks cleanly.

---

## Snapshot Summary (29 Verified Journals)

Generated `2026-12-23 UTC` — average national health score: **`80.9 / 100`**.

| Metric | Result | Coverage |
|---|---:|---:|
| **Verified Honduran OJS Journals** | **29** | `25 CAMJOL` + `4 Independientes` |
| **HTTPS / SSL Valid** | **29 / 29** | 100% |
| **OAI-PMH XML Endpoint Active** | **28 / 29** | 96.6% |
| **Crossref DOI Resolution (Sample OK)** | **24 / 29** | 82.8% |
| **ORCID Crossref Deposit (≥60%)** | **15 / 29** | 51.7% |
| **Open License Detected** | **13 / 29** | 44.8% |
| **Digital Preservation Declared** | **16 / 29** | 55.2% (`0/4` independent) |
| **Live Articles Indexed (OAI-PMH)** | **271** | Latest per journal |

<details>
<summary><strong>View highlights across all 29 audited journals</strong></summary>

| Score | Grade | Journals (Slug) |
|---:|---|---|
| **100** | Alta | `CEIBA`, `PDAC`, `RU`, `ReLaPaC` |
| **92** | Alta | `CE`, `EyA`, `RHP`, `PARADIGMA`, `RCFH` |
| **90** | Alta | `RC`, `SALUS`*, `SAPIENTIA`* |
| **85** | Alta | `LRD`, `PC`, `RCEUCS`, `fisica` |
| **82** | Media | `RPDD`, `UNAHSOCIEDAD`, `TATASCAN`, `UMH-S` |
| **78** | Media | `RCT` |
| **75** | Media | `RMH`, `TEKNE`* |
| **68** | Media | `INNOVARE` |
| **58** | Baja | `rl`, `RVI`* |
| **52** | Baja | `PEDIATRICA` |
| **50** | Baja | `rcs` |
| **35** | Baja | `UNAHINNOV` |

*\* Independent Honduran OJS portal outside CAMJOL.*

</details>

---

## End-to-End Process Architecture

Full industrial-style process flow from raw source discovery to the verified, hardened public portal:

```mermaid
flowchart TB
    subgraph S1["1. Discovery & Catalog Deduplication"]
        A1["CAMJOL Portal (camjol.info)"]
        A2["OpenAlex API (country_code:HN)"]
        A3["DOAJ API (publisher.country:HN)"]
        A4["Independent OJS (.edu.hn / Self-Hosted)"]
        A5["Deduplicate by Slug, ISSN & Name"]
        A6["config/journals_hn.json (29 Verified Journals)"]
        A1 --> A5
        A2 --> A5
        A3 --> A5
        A4 --> A5
        A5 --> A6
    end

    subgraph S2["2. Security Gate & Live Forensic Audit (audit_ojs.py)"]
        G1["SSRF & URL Guard (Public HTTPS Only + Safe Redirects)"]
        G2["XML Safety Gate (Reject DOCTYPE / ENTITY + 2 MB Cap)"]
        C1["HTTPS / SSL Cert Validity (15 pts)"]
        C2["OAI-PMH Identify & ListRecords (20 pts)"]
        C3["Crossref DOI Resolution (25 pts)"]
        C4["3-Layer ORCID Cross-Check: Crossref + HTML + XML (15 pts)"]
        C5["Creative Commons License Detection (15 pts)"]
        C6["Digital Preservation: PKP PN / LOCKSS / CLOCKSS (10 pts)"]
        A6 --> G1
        G1 --> C1
        G1 --> G2
        G2 --> C2
        C2 --> C3
        C2 --> C4
        G1 --> C5
        G1 --> C6
    end

    subgraph S3["3. Scoring, Enrichment & Caching"]
        SC["Frozen Rubric (pipeline/scoring.py, 0-100)"]
        J1["data/snapshots/journals_hn.json (29 Journals, Avg 80.9)"]
        J2["data/snapshots/articles_hn.json (271 Live Articles)"]
        J3["assets/covers/*.webp (29 Local WebP Covers)"]
        C1 --> SC
        C2 --> SC
        C3 --> SC
        C4 --> SC
        C5 --> SC
        C6 --> SC
        SC --> J1
        C2 --> J2
        G1 --> J3
    end

    subgraph S4["4. Verification Gate (unittest)"]
        T1["TestScoring (Deterministic Rubric)"]
        T2["TestParsers (DOI, License, OAI XML)"]
        T3["TestSnapshotIntegrity (host_type, Math, Alignment)"]
        T4["TestSecurityHardening (CSP, HTTPS, SSRF, DTD)"]
        T5["TestWebIntegrity (Responsive, Assets, Zero Tracking)"]
        J1 --> T1
        J1 --> T3
        J2 --> T3
        J3 --> T5
        T1 --> T2
        T3 --> T4
    end

    subgraph S5["5. Public Portal Delivery (web/index.html)"]
        P0["GitHub Pages (CSP + no-referrer + safeUrl)"]
        P1["Unified 3D Stack & Filters (CAMJOL / Independent)"]
        P2["Ctrl+K Global Search (29 Journals + 271 Articles)"]
        P3["Ver Revista Modal (Abstracts + APA/IEEE/BibTeX)"]
        P4["EV2 Timeline + Paginated Matrix (TB2)"]
        P5["Shareable Card (16:9 PNG + #SLUG Deep Links)"]
        T4 --> P0
        T5 --> P0
        P0 --> P1
        P0 --> P2
        P0 --> P3
        P0 --> P4
        P0 --> P5
    end
```

---

## Scoring Rubric (0–100)

| Check | Weight | Criterion |
|---|---:|---|
| **DOI Crossref** | **25 pts** | Sampled DOIs resolve via Crossref REST API |
| **OAI-PMH** | **20 pts** | Valid XML `Identify` + active `ListRecords` window |
| **HTTPS / SSL** | **15 pts** | Valid TLS certificate and expiration window |
| **ORCID (3-Layer)** | **15 pts** | Crossref deposit (≥60%) / article HTML / OAI-PMH |
| **Open License** | **15 pts** | Explicit Creative Commons declaration |
| **Preservation** | **10 pts** | Declared PKP PN, LOCKSS, CLOCKSS, or Portico signal |

`Alta ≥ 85` · `Media 65–84` · `Baja < 65` · Full rubric frozen in [`pipeline/scoring.py`](pipeline/scoring.py).

---

## Features

- **Bilingual UI (`ES / EN`)** with persistent `localStorage` toggle across every view, modal, and filter.
- **Light & Dark Themes** — archival parchment (`#f4f2ec`) with sepia copperplate engravings in Light mode, inverted to golden chalk on obsidian (`#08090c`) in Dark mode.
- **Global Command Palette (`Ctrl + K` / `⌘K`)** searching both the **29 journals** and all **271 live articles** simultaneously.
- **Visual Verification Timeline (`EV2`)** translating raw SSL/OAI-PMH/Crossref/ORCID checks into a clear 5-step story (with raw JSON & XML tucked behind an optional developer toggle).
- **Paginated Forensic Matrix (`TB2`)** with real cover thumbnails, compact statuses, and colored health bars (`8` rows per page).
- **Zero Scrollbars + Live Amber Progress Rails (`SC5`)** across the main page and modals.
- **Clean-Link Ethics:** Colophon never clones or re-hosts third-party PDFs; covers and articles are attributed and linked directly to their official portals.

---

## Architecture & Repository Layout

```text
Colophon/
├── index.html                  # Root redirect to web/
├── web/index.html              # Single-file interactive portal (zero external deps)
├── pipeline/
│   ├── audit_ojs.py            # Stdlib-only OJS / OAI-PMH / SSL / Crossref auditor
│   └── scoring.py              # Frozen 0–100 deterministic scoring rubric
├── config/journals_hn.json     # 29 verified Honduran journals (CAMJOL + independent)
├── data/snapshots/
│   ├── journals_hn.json        # Live audited snapshot (29 journals, avg 80.9)
│   └── articles_hn.json        # 271 real latest articles via OAI-PMH
├── tests/test_audit_ojs.py     # 18 unit, integrity & security tests
├── assets/                     # Twin Spines + Slash SVG logo & owl engravings
└── docs/screenshots/           # Real UI screenshots for documentation
```

---

## Quick Start

No build step. No `node_modules`. No external Python packages required.

```powershell
git clone https://github.com/Leonel59/Colophon.git
cd Colophon

# 1. Run all 18 unit, integrity & security tests
python -m unittest discover -s tests -v

# 2. Launch the local portal
python -m http.server 8090
```

Then open **`http://localhost:8090/web/`**.

---

## Citation & Authorship

**Luis Leonel Mejía Romero** — Tegucigalpa, Honduras  
ORCID: [`0009-0002-4199-7460`](https://orcid.org/0009-0002-4199-7460) · GitHub: [`@Leonel59`](https://github.com/Leonel59)

```bibtex
@software{mejia_romero_2026_colophon,
  author  = {Mejía Romero, Luis Leonel},
  title   = {Colophon: Open Journal Health Index and Unified Portal for Honduran OJS Journals},
  year    = {2026},
  url     = {https://github.com/Leonel59/Colophon},
  license = {MIT}
}
```

## License

- **Code & original audit snapshots:** [MIT License](LICENSE).
- **Journal covers, article metadata, and PDFs:** remain the property of their respective journals and institutions across [CAMJOL](https://camjol.info) and independent institutional portals (`.edu.hn` and self-hosted OJS).
