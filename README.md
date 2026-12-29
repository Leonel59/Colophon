<p align="center">
  <img src="assets/colophon-logo.svg" alt="Colophon Logo — Twin Spines + Slash" width="76" />
</p>

<h1 align="center">Colophon</h1>

<p align="center">
  <strong>Open Journal Health Index &amp; Unified Regional Observatory for Central American OJS Journals</strong><br />
  <em>Observatorio abierto y reproducible de salud técnica de revistas científicas OJS en Centroamérica (<strong>Honduras + Costa Rica: 91 revistas en vivo</strong> + piloto vía APIs abiertas)</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Live%20Audited-91%20(29%20HN%20%2B%2062%20CR)-0d7a55?style=flat-square" alt="91 Live Audited Journals" />
  <img src="https://img.shields.io/badge/HN%20Avg-80.9%20%2F%20100-a65712?style=flat-square" alt="Honduras Average 80.9/100" />
  <img src="https://img.shields.io/badge/CR%20Avg-83.0%20%2F%20100-1f7a53?style=flat-square" alt="Costa Rica Average 83.0/100" />
  <img src="https://img.shields.io/badge/Live%20Articles-886%20(OAI--PMH)-1f2937?style=flat-square" alt="886 Real Articles" />
  <img src="https://img.shields.io/badge/Static%20API-v1%20%C2%B7%20181%20SHA--256-374151?style=flat-square" alt="Static API v1" />
  <img src="https://img.shields.io/badge/Unit%20Tests-28%2F28%20Passing-0d7a55?style=flat-square" alt="28/28 Tests Passing" />
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-374151?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/License-MIT-a65712?style=flat-square" alt="MIT License" />
</p>

<p align="center">
  <a href="https://colofon.me">Live Site (colofon.me)</a> ·
  <a href="https://colofon.me/api/v1/index.json">Static API v1</a> ·
  <a href="#regional-comparison--honduras-vs-costa-rica">HN vs CR</a> ·
  <a href="#visual-showcase">Showcase</a> ·
  <a href="#key-scientific-finding-the-oai_dc-orcid-gap">ORCID Finding</a> ·
  <a href="#scoring-rubric-0100">Rubric</a> ·
  <a href="#quick-start">Quick Start</a>
</p>

---

<p align="center">
  <img src="docs/screenshots/hero.jpg" alt="Colophon Hero — Owl of Minerva Engraving & National Index" width="100%" />
</p>

**Colophon** is a zero-dependency, open, and reproducible observatory that serves **three purposes in one place**:

1. **Unified Journal Portal (`HN` + `CR`):** Browse **91/91 official journal covers** (local optimized WebP) and **886 live articles** harvested via OAI-PMH (`271 HN` + `615 CR`), with instant **`Ctrl + K` search**, expandable abstracts, **`APA 7` · `IEEE` · `BibTeX` citations**, shareable **16:9 PNG cards**, and verifiable **SVG badges**.
2. **Forensic Technical Auditor:** Objectively measures six reproducible open-science infrastructure criteria (`HTTPS/SSL`, `OAI-PMH`, `Crossref DOIs`, `ORCID`, `Creative Commons License`, and `Digital Preservation`) on a frozen **0–100 rubric** — plus a separate **`aggregated_api`** mode (`Crossref` + `DOAJ` + `OpenAlex`) for WAF-gated portals (**UNA** and **UNED**) without ever bypassing bot protection.
3. **Static Public API (`api/v1/`):** Zero-cost JSON endpoints on GitHub Pages with **87 ISSN records**, **93 verifiable flat SVG badges**, and **181 SHA-256 checksums**.

---

## Regional Comparison — Honduras vs Costa Rica

All figures come strictly from live reproducible snapshots (`HN`: `2026-12-23 UTC` · `CR`: `2026-12-24 UTC`).

| Signal | Honduras (`n=29`) | Costa Rica (`n=62`) | `Δ (CR − HN)` |
|---|---:|---:|---:|
| **Average Health Score** | **80.9 / 100** | **83.0 / 100** | **+2.1** |
| **HTTPS / SSL Valid** | 29/29 (`100.0%`) | 62/62 (`100.0%`) | `0.0%` |
| **OAI-PMH 2.0 Active** | 28/29 (`96.6%`) | 62/62 (`100.0%`) | `+3.4%` |
| **Crossref DOI Resolution** | 24/29 (`82.8%`) | 47/62 (`75.8%`) | `−7.0%` |
| **ORCID Coverage** | 15/29 (`51.7%` CR) | 46/62 (`74.2%` `marcxml`) | **`+22.5%`** |
| **Open License (CC)** | 13/29 (`44.8%`) | 35/62 (`56.5%`) | `+11.7%` |
| **Digital Preservation** | 16/29 (`55.2%`) | 31/62 (`50.0%`) | `−5.2%` |
| **Official WebP Covers** | **29 / 29** (`100%`) | **62 / 62** (`100%`) | `—` |
| **Live Articles Indexed** | **271** | **615** | `—` |

### Institutional Breakdown
- **Honduras (`29`):** `25 CAMJOL` + `4 Independent` (`UNITEC`, `UNICAH`, `PlusIDSA`). Preservation gap on independent portals: **`0/4`**.
- **Costa Rica (`62`):**
  - **UCR** (`revistas.ucr.ac.cr`): **`49` journals**, average **`88.4/100`** (`15` perfect `100/100`), `46/49` ORCID via `marcxml`, `31/49` preservation.
  - **TEC** (`revistas.tec.ac.cr`): **`13` journals**, average **`62.3/100`**, `0/13` ORCID, `0/13` preservation.
- **WAF-Gated Portals (Transparently Separated — `audit_mode: aggregated_api`):**
  - **UNA** (`www.revistas.una.ac.cr`): Central OAI-PMH is open (`28` sets), but HTML returns **F5 BIG-IP `/TSPD/`** JS challenge.
  - **UNED** (`revistas.uned.ac.cr`): Protected by **Radware Bot Manager**.
  - **6 flagship journals** (`3 UNA + 3 UNED`) were audited exclusively via **Crossref + DOAJ + OpenAlex** in [`data/snapshots/journals_cr_aggregated.json`](data/snapshots/journals_cr_aggregated.json) (never mixed into live scores).

---

## Key Scientific Finding: The `oai_dc` ORCID Gap

Across **91 live-audited Central American OJS journals** (`29 HN + 62 CR`), inspecting only the default OAI-PMH **`oai_dc` XML** format returns **`0 / 91` (`0%`)** ORCIDs — a **100% false negative** at the regional level.

- In **Honduras (`29`):** **24/29** (`82.8%`) expose ORCIDs in live article HTML and **15/29** (`51.7%`) in Crossref API deposits, while `oai_dc` exposes **`0/29`**.
- In **Costa Rica (`62`):** **`46/49` (`93.9%`) UCR journals** expose real ORCIDs via **`marcxml`** (probed automatically by `pipeline/audit_ojs.py`), while `oai_dc` exposes **`0/62`**.

---

## Visual Showcase

### Split Opening Curtain (`E1.4 · Portadas`) — Dark & Light Modes
First-time visitors enter through a split archival curtain featuring the **Owl of Minerva** engraving (with natural un-inverted eyes in dark mode), minimalist national-color typography (`HN`, `CR`, and reserved chapters `GT`, `SV`, `NI`, `PA`), dynamic live standards ticker, and fanned **Top `100/100`** covers (`CEIBA · PDAC · RU` for Honduras; `DIÁLOGOS · INGENIERÍA · MATERIALES` for Costa Rica).

<p align="center">
  <img src="docs/screenshots/intro-dark.jpg" alt="Colophon Opening Curtain — Dark Mode with Owl of Minerva & Fanned Covers" width="49%" />
  <img src="docs/screenshots/intro-light.jpg" alt="Colophon Opening Curtain — Light Archival Mode" width="49%" />
</p>

### 3D Cover Lightbox & Shareable 16:9 Card (`Compartir`)
Click any cover inside a journal modal to inspect it in full-resolution **3D orbit mode**, or export a ready-to-share **16:9 PNG card** with ambient blurred aura, seamlessly feathered owl watermark, live compliance checks, and copyable **verifiable SVG badge** Markdown.

<p align="center">
  <img src="docs/screenshots/lightbox-3d-salus.jpg" alt="Salus et Vita — Full-Screen 3D Cover Lightbox" width="49%" />
  <img src="docs/screenshots/share-card-salus.jpg" alt="Salus et Vita — Shareable 16:9 Card & Remediation CTA" width="49%" />
</p>

### Ambient Blurred Covers & Interactive 3D Journal Stack
Each journal's real cover generates its own ambient blurred aura paired with an animated **3D floating book cover**. Stack cards are **paginated (`12` per page)** with strict GPU layer containment (`overflow: clip; contain: layout paint;`) so scrolling stays smooth even for countries with 60+ journals.

<p align="center">
  <img src="docs/screenshots/card-pdac.jpg" alt="PDAC — Ambient Blurred Cover + 3D Book (100/100)" width="49%" />
  <img src="docs/screenshots/card-ru.jpg" alt="Revista de la Universidad — Ambient Blurred Cover + 3D Book (100/100)" width="49%" />
</p>

### Built-In Reader Modal (`Ver Revista`) & Live Forensic Matrix (`TB2`)
<p align="center">
  <img src="docs/screenshots/modal-articles.jpg" alt="In-Modal Reader — Live PDAC Articles from OAI-PMH" width="49%" />
  <img src="docs/screenshots/table-matrix.jpg" alt="Forensic Compliance Matrix — Paginated Cover Thumbnails & Health Bars" width="49%" />
</p>

---

## Static Public API (`api/v1/`)

Generated deterministically by [`pipeline/build_api.py`](pipeline/build_api.py) with **SHA-256** checksums:

```text
https://colofon.me/api/v1/index.json              # Full manifest + 181 SHA-256 checksums
https://colofon.me/api/v1/country/hn.json         # Honduras (29 journals, 6-axis %)
https://colofon.me/api/v1/country/cr.json         # Costa Rica (62 journals, 6-axis %)
https://colofon.me/api/v1/journal/{issn}.json     # 87 individual ISSN evidence records
https://colofon.me/api/v1/badges/country-hn.svg   # Swiss-style country SVG badge
https://colofon.me/api/v1/badges/country-cr.svg   # Swiss-style country SVG badge
https://colofon.me/api/v1/badges/{slug}.svg       # 91 individual journal SVG badges
```

---

## Scoring Rubric (0–100)

| Check | Weight | Criterion |
|---|---:|---|
| **DOI Crossref** | **25 pts** | Sampled DOIs resolve via Crossref REST API |
| **OAI-PMH** | **20 pts** | Valid XML `Identify` + active `ListRecords` window |
| **HTTPS / SSL** | **15 pts** | Valid TLS certificate and expiration window |
| **ORCID** | **15 pts** | Crossref deposit / article HTML / OAI-PMH (`oai_dc`, `marcxml`, `jats`) |
| **Open License** | **15 pts** | Explicit Creative Commons declaration |
| **Preservation** | **10 pts** | Declared PKP PN, LOCKSS, CLOCKSS, or Portico signal |

`Alta ≥ 85` · `Media 65–84` · `Baja < 65` · Frozen in [`pipeline/scoring.py`](pipeline/scoring.py).

---

## Repository Layout

```text
Colophon/
├── index.html                        # Root redirect to web/
├── web/index.html                    # Multi-country interactive portal (HN + CR, 6-axis radar)
├── api/v1/                           # Static JSON API, 181 SHA-256 checksums & 93 SVG badges
├── pipeline/
│   ├── audit_ojs.py                  # Stdlib OJS / OAI-PMH (oai_set + marcxml) / SSL / Crossref auditor
│   ├── audit_aggregated.py           # Open-API auditor for WAF-gated portals (Crossref + DOAJ + OpenAlex)
│   ├── build_api.py                  # Static API v1 + SHA-256 + SVG badge generator
│   ├── history.py                    # Historical snapshot archiver & delta comparator
│   └── scoring.py                    # Frozen 0–100 deterministic scoring rubric
├── config/
│   ├── journals_hn.json              # 29 verified Honduran journals
│   ├── journals_cr.json              # 62 verified Costa Rican journals (UCR + TEC)
│   └── journals_cr_aggregated.json   # 6 WAF-gated CR pilot journals (UNA + UNED)
├── data/snapshots/
│   ├── journals_hn.json              # Live HN snapshot (avg 80.9)
│   ├── articles_hn.json              # 271 real HN articles
│   ├── journals_cr.json              # Live CR snapshot (avg 83.0)
│   ├── articles_cr.json              # 615 real CR articles
│   ├── journals_cr_aggregated.json   # Separate UNA + UNED aggregated_api snapshot
│   └── history/                      # Chronological baseline archive
├── tests/test_audit_ojs.py           # 28 unit, integrity, API SHA-256 & security tests
├── assets/                           # Twin Spines + Slash SVG logo, engravings & 91 WebP covers
└── docs/screenshots/                 # Real UI screenshots for documentation
```

---

## Quick Start

No build step. No `node_modules`. No external Python packages required.

```powershell
git clone https://github.com/Leonel59/Colophon.git
cd Colophon

# 1. Run all 28 unit, integrity, SHA-256 & security tests
python -m unittest discover -s tests -v

# 2. Rebuild static API v1 + SVG badges (optional)
python pipeline/build_api.py

# 3. Launch the local portal
python -m http.server 8090
```

Then open **`http://localhost:8090/web/`** (Honduras) or **`http://localhost:8090/web/?country=cr`** (Costa Rica).

---

## Citation & Authorship

**Luis Leonel Mejía Romero** — Tegucigalpa, Honduras  
ORCID: [`0009-0002-4199-7460`](https://orcid.org/0009-0002-4199-7460) · GitHub: [`@Leonel59`](https://github.com/Leonel59)

```bibtex
@software{mejia_romero_2026_colophon,
  author  = {Mejía Romero, Luis Leonel},
  title   = {Colophon: Open Journal Health Index and Unified Observatory for Central American OJS Journals},
  year    = {2026},
  url     = {https://colofon.me}
}
```
