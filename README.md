<p align="center">
  <img src="assets/colophon-logo.svg" alt="Colophon Logo — Twin Spines + Slash" width="76" />
</p>

<h1 align="center">Colophon</h1>

<p align="center">
  <strong>Open Journal Health Index &amp; Unified Portal for Honduran Scientific Journals</strong><br />
  <em>Portal unificado y auditoría técnica abierta de las 25 revistas científicas OJS de Honduras en CAMJOL</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Journals%20Audited-25%20%2F%2025%20(CAMJOL%20HN)-0d7a55?style=flat-square" alt="25/25 Honduran Journals" />
  <img src="https://img.shields.io/badge/Average%20Health-81.4%20%2F%20100-a65712?style=flat-square" alt="Average Health 81.4/100" />
  <img src="https://img.shields.io/badge/Live%20Articles-231%20(OAI--PMH)-1f2937?style=flat-square" alt="231 Real Articles" />
  <img src="https://img.shields.io/badge/Unit%20Tests-14%2F14%20Passing-0d7a55?style=flat-square" alt="14/14 Tests Passing" />
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-374151?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/License-MIT-a65712?style=flat-square" alt="MIT License" />
</p>

<p align="center">
  <a href="#visual-showcase">Showcase</a> ·
  <a href="#key-scientific-finding-the-3-layer-orcid-gap">3-Layer ORCID Finding</a> ·
  <a href="#snapshot-summary-25-verified-journals">All 25 Journals</a> ·
  <a href="#scoring-rubric-0100">Rubric</a> ·
  <a href="#quick-start">Quick Start</a>
</p>

---

<p align="center">
  <img src="docs/screenshots/hero.jpg" alt="Colophon Hero — Owl of Minerva Engraving & National Index 81.4" width="100%" />
</p>

**Colophon** is a zero-dependency, open, and reproducible observatory that serves **two purposes in one place**:

1. **Unified Journal Portal:** Browse real journal covers, metadata, and **231 live articles** harvested via OAI-PMH across **100% of verified Honduran OJS journals on CAMJOL (`25/25`)** — with instant **`Ctrl + K` global search**, expandable abstracts, and direct links to official articles and DOIs.
2. **Forensic Technical Auditor:** Objectively measures six reproducible open-science infrastructure criteria (`HTTPS/SSL`, `OAI-PMH`, `Crossref DOIs`, `3-Layer ORCID`, `Creative Commons License`, and `Digital Preservation`) on a frozen **0–100 rubric**.

---

## Visual Showcase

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

Scanning all **86 live slugs** on `camjol.info` (`2026-12-23`) identified **25 verified Honduran journals**. Auditing only OAI-PMH `oai_dc` XML yields a **100% false negative** for ORCID presence because CAMJOL's `oai_dc` serializer strips ORCID identifiers.

Colophon resolves this by cross-checking **three independent layers**:

| Verification Layer | Journals Exposing ORCID | Insight |
|---|---:|---|
| **1. Live Article HTML** | **20 / 25** (`80%`) | Most editorial teams actively collect author ORCIDs |
| **2. Crossref API Deposits** | **13 / 25** (`52%`) | Deposits ≥60% verified across sampled DOIs |
| **3. OAI-PMH `oai_dc` XML** | **0 / 25** (`0%`) | Platform-level serialization omission (`false negative`) |

Notable real gaps surfaced by the 3-layer audit:
- **Deposit gap:** Journals such as `LRD` and `rl` display ORCIDs on **3/3 live article HTML pages** while depositing **0/5 to Crossref**.
- **Top performers (`100 / 100`):** `CEIBA`, `PDAC`, `RU`, and `ReLaPaC` pass all six checks cleanly.

---

## Snapshot Summary (25 Verified Journals)

Generated `2026-12-23 UTC` — average national health score: **`81.4 / 100`**.

| Metric | Result | Coverage |
|---|---:|---:|
| **Verified Honduran CAMJOL Journals** | **25** | 100% of scanned `camjol.info` HN slugs |
| **HTTPS / SSL Valid** | **25 / 25** | 100% |
| **OAI-PMH XML Endpoint Active** | **24 / 25** | 96% |
| **Crossref DOI Resolution (Sample OK)** | **21 / 25** | 84% |
| **ORCID Crossref Deposit (≥60%)** | **13 / 25** | 52% |
| **Live Articles Indexed (OAI-PMH)** | **231** | Latest per journal |

<details>
<summary><strong>View highlights across all 25 audited journals</strong></summary>

| Score | Grade | Journals (Slug) |
|---:|---|---|
| **100** | Alta | `CEIBA`, `PDAC`, `RU`, `ReLaPaC` |
| **92** | Alta | `CE`, `EyA`, `RHP`, `PARADIGMA`, `RCFH` |
| **90** | Alta | `RC` |
| **85** | Alta | `PC`, `RCEUCS`, `LRD`, `fisica` |
| **82** | Media | `RPDD`, `UNAHSOCIEDAD`, `TATASCAN`, `UMH-S` |
| **78** | Media | `RCT` |
| **75** | Media | `RMH` |
| **68** | Media | `INNOVARE` |
| **58** | Baja | `rl` |
| **52** | Baja | `PEDIATRICA` |
| **50** | Baja | `rcs` |
| **35** | Baja | `UNAHINNOV` |

</details>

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
- **Global Command Palette (`Ctrl + K` / `⌘K`)** searching both the **25 journals** and all **231 live articles** simultaneously.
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
├── config/journals_hn.json     # 25 verified Honduran CAMJOL journals
├── data/snapshots/
│   ├── journals_hn.json        # Live audited snapshot (25 journals, avg 81.4)
│   └── articles_hn.json        # 231 real latest articles via OAI-PMH
├── tests/test_audit_ojs.py     # 14 unit & snapshot-integrity tests
├── assets/                     # Twin Spines + Slash SVG logo & owl engravings
└── docs/screenshots/           # Real UI screenshots for documentation
```

---

## Quick Start

No build step. No `node_modules`. No external Python packages required.

```powershell
git clone https://github.com/Leonel59/Colophon.git
cd Colophon

# 1. Run all 14 unit & snapshot integrity tests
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
- **Journal covers, article metadata, and PDFs:** remain the property of their respective journals and institutions hosted on [CAMJOL](https://camjol.info).
