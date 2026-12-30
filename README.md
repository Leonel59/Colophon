<p align="center">
  <img src="assets/colophon-logo.svg" alt="Colophon Logo — Twin Spines + Slash" width="76" />
</p>

<h1 align="center">Colophon</h1>

<p align="center">
  <strong>Open Journal Health Index &amp; Unified Regional Observatory for Central American OJS Journals</strong><br />
  <em>Observatorio abierto, verificable y reproducible de salud técnica de revistas científicas OJS en <strong>Centroamérica (6/6 países · 203 revistas en vivo · 1,925 artículos · 203/203 portadas oficiales)</strong></em>
</p>

<p align="center">
  <a href="https://doi.org/10.5281/zenodo.25779774"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25779774.svg" alt="DOI 10.5281/zenodo.25779774" /></a>
  <img src="https://img.shields.io/badge/Central%20America-6%2F6%20Countries-0d7a55?style=flat-square" alt="Central America 6/6 Countries" />
  <img src="https://img.shields.io/badge/Live%20Journals-203%20(100%25%20Covers)-a65712?style=flat-square" alt="203 Live Journals" />
  <img src="https://img.shields.io/badge/Live%20Articles-1%2C925%20(OAI--PMH)-1f2937?style=flat-square" alt="1,925 Live Articles" />
  <img src="https://img.shields.io/badge/Static%20API-v1%20%C2%B7%20397%20SHA--256-374151?style=flat-square" alt="Static API v1" />
  <img src="https://img.shields.io/badge/Unit%20Tests-32%2F32%20Passing-0d7a55?style=flat-square" alt="32/32 Tests Passing" />
  <img src="https://img.shields.io/badge/Dependencies-Zero%20(Stdlib)-374151?style=flat-square" alt="Zero Dependencies" />
  <img src="https://img.shields.io/badge/License-MIT-a65712?style=flat-square" alt="MIT License" />
</p>

<p align="center">
  <a href="https://colofon.me">Live Site (colofon.me)</a> ·
  <a href="https://colofon.me/api/v1/index.json">Static API v1</a> ·
  <a href="#central-america-benchmark-66-countries">6/6 Benchmark</a> ·
  <a href="#forensic-findings-regional-evidence">Forensic Findings</a> ·
  <a href="#exclusions-outages--waf-transparency">Exclusions &amp; Outages</a> ·
  <a href="#visual-showcase">Showcase</a> ·
  <a href="#static-public-api-apiv1">API v1</a> ·
  <a href="#quick-start">Quick Start</a>
</p>

---

<p align="center">
  <img src="docs/screenshots/hero.jpg" alt="Colophon Hero — Owl of Minerva Engraving & Regional Index" width="100%" />
</p>

**Colophon** is a zero-dependency, open, and reproducible observatory covering **all 6 Central American countries** (`Costa Rica`, `Honduras`, `Nicaragua`, `Guatemala`, `Panamá`, `El Salvador`) built on top of public **Open Journal Systems (OJS)** installations:

1. **Unified Regional Portal (`colofon.me`):** Browse **203/203 official journal covers** (local optimized WebP) and **1,925 live articles** harvested via OAI-PMH across 6 national chapters (`?country=cr|gt|sv|ni|pa`, default `HN`), with **`Ctrl + K` search**, expandable abstracts, **`APA 7` · `IEEE` · `BibTeX` citations**, **R2 remediation command center**, **16:9 PNG share cards**, and verifiable **SVG badges**.
2. **Forensic Technical Auditor:** Objectively evaluates six reproducible infrastructure signals (`HTTPS/SSL`, `OAI-PMH`, `Crossref DOIs`, `ORCID`, `Creative Commons License`, and `Digital Preservation`) on a frozen **0–100 rubric** — plus a separate **`aggregated_api`** mode (`Crossref` + `DOAJ` + `OpenAlex`) for WAF-gated portals without ever bypassing bot protection.
3. **Static Public API (`api/v1/`):** Zero-cost JSON endpoints on GitHub Pages with **188 ISSN records**, **209 flat SVG badges**, and **397 SHA-256 checksums**.

---

## Why Colophon Exists

Checking the technical health of OJS scientific journals across Central America has traditionally been manual, slow, and scattered: visiting portal after portal to verify whether TLS certificates are still valid, whether OAI-PMH responds cleanly, whether DOIs actually resolve in Crossref, whether author ORCIDs are exposed, whether a Creative Commons license is declared, and whether digital preservation is active.

**Colophon was built to automate and make that entire audit reproducible.** With a single command — and an automated monthly cut on GitHub Actions — it audits **203 OJS journals across all 6 Central American countries**, publishes verifiable evidence with **SHA-256** checksums, and turns technical gaps into an actionable remediation guide for every editorial team.

---

## Central America Benchmark (6/6 Countries)

All figures come strictly from live, timestamped, reproducible snapshots (`data/snapshots/journals_*.json`). No scores, ISSNs, URLs, or counts are invented.

| Country | Journals | WebP Covers | Articles | Avg / 100 | SSL | OAI-PMH | DOI CR | ORCID | CC Lic. | Preservation | Snapshot (UTC) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| **Costa Rica (`CR`)** | **62** | 62/62 (`100%`) | 615 | **83.0** | 62/62 | 62/62 | 47/62 | 46/62 | 35/62 | 31/62 (`50.0%`) | `2026-12-24` |
| **Honduras (`HN`)** | **29** | 29/29 (`100%`) | 271 | **80.9** | 29/29 | 28/29 | 24/29 | 15/29 | 13/29 | 16/29 (`55.2%`) | `2026-12-23` |
| **Nicaragua (`NI`)** | **19** | 19/19 (`100%`) | 175 | **78.7** | 19/19 | 19/19 | 17/19 | 10/19 | 13/19 | **1/19 (`5.3%`)** | `2026-12-29` |
| **Guatemala (`GT`)** | **7** | 7/7 (`100%`) | 70 | **76.4** | 7/7 | 7/7 | 6/7 | 2/7 | 5/7 | 2/7 (`28.6%`) | `2026-12-29` |
| **Panamá (`PA`)** | **54** | 54/54 (`100%`) | 497 | **74.6** | 54/54 | 51/54 | 34/54 | 34/54 | 48/54 | **2/54 (`3.7%`)** | `2026-12-30` |
| **El Salvador (`SV`)** | **32** | 32/32 (`100%`) | 297 | **65.4** | 32/32 | 29/32 | 15/32 | 13/32 | 21/32 | **1/32 (`3.1%`)** | `2026-12-29` |
| **REGIONAL TOTAL (`6/6`)** | **`203`** | **`203/203` (`100%`)** | **`1,925`** | — | **203/203 (`100.0%`)** | **196/203 (`96.6%`)** | **143/203 (`70.4%`)** | **120/203 (`59.1%`)** | **135/203 (`66.5%`)** | **`53/203` (`26.1%`)** | — |

### Institutional Coverage
- **Costa Rica (`62`):** `49` UCR (`revistas.ucr.ac.cr`, avg **`88.4/100`**, `15` at `100/100`) + `13` TEC (`revistas.tec.ac.cr`, avg **`62.3/100`**, `0/13` ORCID, `0/13` preservation). Plus **`6`** UNA/UNED flagship journals audited separately via `aggregated_api`.
- **Honduras (`29`):** `25` CAMJOL + `4` independent portals (`UNITEC`, `UNICAH`, `PlusIDSA`). Top `100/100`: `CEIBA`, `PDAC`, `RU`, `ReLaPaC`.
- **Nicaragua (`19`):** `7` CAMJOL + `6` UNAN-Managua + `4` URACCAN + `2` BICU. Top `90/100`: `ni-unan-raices`, `ni-unan-reice`, `ni-bicu-wani`.
- **Guatemala (`7`):** USAC (`rcientifica`, `cunsurori`), UFM (`OJS 3.4.0.9`), UDV, Corte de Constitucionalidad (`Opus Magna`, `92/100`), Colegio de Médicos, Colegio de Psicólogos.
- **Panamá (`54`):** `48` Universidad de Panamá (`UP`, `18` journals at **`90/100`**) + `4` UDELAS + `2` independent (`USMA`, *Revista Médica de Panamá*).
- **El Salvador (`32`):** `17` UES + `8` UCA + `1` CAMJOL + `6` independent (`UDB`, `UNAB`, `USAM`, `USO`, `Mónica Herrera`, `UPED`). Top `90/100`: `ues-cti-fia`, `sv-udb-dl`, `sv-unab-panorama`.

---

## Forensic Findings (Regional Evidence)

Every finding below is backed by raw snapshot evidence stored in `data/snapshots/`:

### 1. The Digital Preservation Crisis (`53 / 203` = `26.1%`)
**Nearly 3 out of 4 Central American OJS journals (`150 / 203`, `73.9%`) do not declare any digital preservation network** (`PKP PN`, `LOCKSS`, `CLOCKSS`, or `Portico`):
- **El Salvador (`SV`):** **`1 / 32` (`3.1%`)** — only `sv-uso-integracion`.
- **Panamá (`PA`):** **`2 / 54` (`3.7%`)** — only `pa-up-robm` and `pa-up-oppinara` (while `18` UP journals already score **`90/100`**, missing *only* preservation to reach `100/100`).
- **Nicaragua (`NI`):** **`1 / 19` (`5.3%`)** — only `ni-camjol-nexo`.
- **Honduras (`HN`) independent portals:** **`0 / 4` (`0%`)**.
- **Costa Rica (`CR`) TEC portal:** **`0 / 13` (`0%`)**.

### 2. The `oai_dc` ORCID False-Negative Gap
Inspecting only the default OAI-PMH **`oai_dc` XML** format produces systemic false negatives across the region:
- **Honduras (`29`):** **`0/29` (`0%`)** in `oai_dc` vs **`24/29` (`82.8%`)** in live article HTML and **`15/29` (`51.7%`)** in Crossref API deposits.
- **Costa Rica (`62`):** **`0/62` (`0%`)** in `oai_dc` vs **`46/49` (`93.9%`)** UCR journals exposing real ORCIDs via **`marcxml`** (detected automatically by `pipeline/audit_ojs.py`).

### 3. WAF False-Negative Proof (`UNA` Costa Rica)
On `www.revistas.una.ac.cr`, HTML requests return **`HTTP 200`** with a 72 KB **F5 BIG-IP `/TSPD/`** JavaScript challenge instead of the journal page — making automated scrapers falsely report missing licenses, ISSNs, and DOIs (`42/100` on `una-economia`). Cross-checking via sanctioned open APIs (`pipeline/audit_aggregated.py`: `Crossref` + `DOAJ` + `OpenAlex`) revealed the real picture for **`una-economia` (`ISSN 2215-3403`)**: **`20` recent Crossref DOIs, `16/20` with ORCID, DOAJ-indexed, open CC license, and OpenAlex-indexed**.

### 4. Central OAI-PMH `oai_set` & Mirror Deduplication
- **Central `OAI-PMH` with `set`:** `pipeline/audit_ojs.py` supports optional `oai_set` (`build_oai_list_records_url`) for multi-journal portals whose per-journal `/oai` route returns HTML instead of XML.
- **Mirror deduplication (zero inflated counts):**
  - **El Salvador:** removed `sv-camjol-reuca` (mirror of canonical `uca-reuca`, *Realidad Empresarial*).
  - **Nicaragua:** removed **`6` CAMJOL mirrors** (`reice`, `raices`, `hcs`, `recsp`, `wani`, `ruc`) keeping canonical university portals (`UNAN`, `URACCAN`, `BICU`). Notably, `ni-unan-reice` scores **`90/100`** vs its outdated CAMJOL mirror at **`60/100`**.
- **Empty OJS containers removed:** `gt-eudv` (0 OAI-PMH records) and `uca-conia` (0 articles, no cover).

### 5. Forensic Cover Recovery (`203 / 203` = `100.0%`)
Every live journal has a **verified official cover** converted locally to optimized WebP (`assets/covers/*.webp`, max height `560px`). Missing covers were recovered via a multi-stage forensic pass checking:
1. Final redirected homepage URL (`<a class="cover">`, `<div class="cover">`, `og:image`).
2. `/issue/current` and `/issue/archive` (recovering ultra-high-res `cover_issue_*` files, e.g., `pa-up-encuentros_educativos` `3237×4189` PNG).
3. University portal directory thumbnails (`journalThumbnail_*` on `revistas.ucr.ac.cr` and `revistas.tec.ac.cr`).
4. Word-boundary badge filtering (fixed regex collision where `logo` previously matched inside `psicologos` on `gt-psicologos`).

---

## Exclusions, Outages & WAF Transparency

Every excluded or unreachable portal is documented explicitly in `config/journals_*.json` (`notes.excluded_portals`) — **no bot challenge or WAF is ever bypassed**.

| Country | Portal | Status Observed |
|---|---|---|
| **CR** | `UNA` (`www.revistas.una.ac.cr`) | OAI-PMH open (`28` sets), HTML gated by **F5 BIG-IP `/TSPD/`**. 3 flagship journals audited via `aggregated_api`. |
| **CR** | `UNED` (`revistas.uned.ac.cr`) | Gated by **Radware Bot Manager**. 3 flagship journals audited via `aggregated_api`. |
| **GT** | `USAC-DIGI` (`revistas.usac.edu.gt`) | `HTTP 500 Internal Server Error` (`2026-12-29`). |
| **GT** | `Portal Guatemala` (`revistasguatemala.usac.edu.gt`) | Read `TimeoutError` (`2026-12-29`). |
| **GT** | `USAC-SEP` (`sep.usac.edu.gt`) | **Expired TLS certificate** (`CERTIFICATE_VERIFY_FAILED`, `2026-12-29`). |
| **GT** | `revista.feylibertad.org` | Read `TimeoutError` (`2026-12-29`). |
| **SV** | `redicces.org.sv`, `revistas.uees.edu.sv`, `revistas.ufg.edu.sv` | Connection refused / DNS failure / incomplete TLS chain (`2026-12-29`). |
| **NI** | `unanleon.edu.ni`, `uni.edu.ni`, `una.edu.ni`, `lacalera.una.edu.ni` | DNS failure / timeout / `URLError` (*La Calera* audited via CAMJOL mirror). |
| **PA** | `UTP` (`revistas.utp.ac.pa`) | Read `TimeoutError` (`2026-12-29`). |
| **PA** | `UNACHI` (`revistas.unachi.ac.pa`) | `HTTP 500 Internal Server Error` (`2026-12-29`). |
| **PA** | `UMIP` (`revistas.umip.ac.pa`) | HTML redirects to `/challenge` (bot protection); OAI-PMH open (`RCIDIM`). |
| **PA** | `UIP` (`revistas.uip.ac.pa`), `revistacienciaagropecuaria.ac.pa` | DNS failure / connection refused (`2026-12-29`). |

*(Note: A single timestamped probe proves availability at that specific UTC date, not chronic downtime. Longitudinal monitoring will track persistence across future monthly cuts.)*

---

## Visual Showcase

### Split Opening Curtain (`E1.4 · Portadas`) — Dark & Light Modes
Minimalist national-color typography across all 6 Central American chapters (`HN`, `CR`, `GT`, `SV`, `NI`, `PA`), dynamic live standards ticker, un-inverted Owl of Minerva eyes in dark mode, and country-specific fanned **Top-3** official covers.

<p align="center">
  <img src="docs/screenshots/intro-dark.jpg" alt="Colophon Opening Curtain — Dark Mode" width="49%" />
  <img src="docs/screenshots/intro-light.jpg" alt="Colophon Opening Curtain — Light Mode" width="49%" />
</p>

### 3D Cover Lightbox & Shareable 16:9 Card (`Compartir`)
Full-resolution 3D orbit lightbox and ready-to-share **16:9 PNG card** with ambient blurred cover aura, feathered owl watermark (zero bounding-box seam), dynamic country label, and copyable **verifiable SVG badge** Markdown.

<p align="center">
  <img src="docs/screenshots/lightbox-3d-salus.jpg" alt="3D Cover Lightbox" width="49%" />
  <img src="docs/screenshots/share-card-salus.jpg" alt="Shareable 16:9 Card & Remediation CTA" width="49%" />
</p>

### Ambient Blurred Covers & Paginated 3D Stack (`12` Cards / Page)
Stack cards are paginated to **`12` DOM nodes per page** with strict GPU containment (`overflow: clip; contain: layout paint;`) so scrolling remains smooth even on 60+ journal countries.

<p align="center">
  <img src="docs/screenshots/card-pdac.jpg" alt="PDAC — Ambient Blurred Cover + 3D Book (100/100)" width="49%" />
  <img src="docs/screenshots/card-ru.jpg" alt="Revista de la Universidad — Ambient Blurred Cover + 3D Book (100/100)" width="49%" />
</p>

### Built-In Reader Modal (`Ver Revista`) & Forensic Compliance Matrix
<p align="center">
  <img src="docs/screenshots/modal-articles.jpg" alt="In-Modal Reader — Live Articles from OAI-PMH" width="49%" />
  <img src="docs/screenshots/table-matrix.jpg" alt="Forensic Compliance Matrix — Paginated Cover Thumbnails & Health Bars" width="49%" />
</p>

---

## Static Public API (`api/v1/`)

Generated deterministically by [`pipeline/build_api.py`](pipeline/build_api.py) (`$0/mo` on GitHub Pages) with **SHA-256** verification:

```text
https://colofon.me/api/v1/index.json              # Full manifest (6 countries, 203 journals, 397 SHA-256)
https://colofon.me/api/v1/country/{code}.json     # hn | cr | gt | sv | ni | pa (metrics, 6-axis %, journals)
https://colofon.me/api/v1/journal/{issn}.json     # 188 individual ISSN evidence records
https://colofon.me/api/v1/badges/country-{c}.svg  # 6 flat Swiss-style country SVG badges
https://colofon.me/api/v1/badges/{slug}.svg       # 203 flat Swiss-style journal SVG badges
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

`Alta >= 85` · `Media 65-84` · `Baja < 65` · Frozen in [`pipeline/scoring.py`](pipeline/scoring.py).

---

## Repository Layout

```text
Colophon/
├── index.html                        # Root redirect to web/
├── web/index.html                    # Multi-country portal (6/6 CA, 6-axis radar, R2 remediation, PNG export)
├── api/v1/                           # Static JSON API, 188 ISSN endpoints, 209 SVG badges & 397 SHA-256
├── pipeline/
│   ├── audit_ojs.py                  # Stdlib OJS / OAI-PMH (oai_set + marcxml) / SSL / Crossref auditor
│   ├── audit_aggregated.py           # Open-API auditor for WAF-gated portals (Crossref + DOAJ + OpenAlex)
│   ├── build_api.py                  # Static API v1 + SHA-256 + SVG badge generator
│   ├── history.py                    # Historical snapshot archiver & delta comparator
│   └── scoring.py                    # Frozen 0-100 deterministic scoring rubric
├── config/
│   ├── journals_{hn,cr,gt,sv,ni,pa}.json   # 6 verified national catalogs (203 unique journals)
│   └── journals_cr_aggregated.json         # 6 WAF-gated CR pilot journals (UNA + UNED)
├── data/snapshots/
│   ├── journals_{hn,cr,gt,sv,ni,pa}.json   # Live timestamped UTC snapshots
│   ├── articles_{hn,cr,gt,sv,ni,pa}.json   # 1,925 real OAI-PMH articles
│   ├── journals_cr_aggregated.json         # Separate UNA + UNED aggregated_api snapshot
│   └── history/                            # Chronological baseline archive
├── tests/test_audit_ojs.py           # 32 unit, integrity, API SHA-256 & security tests
├── assets/                           # Twin Spines + Slash logo, owl engravings & 203 WebP covers
└── docs/screenshots/                 # Real UI screenshots
```

---

## Quick Start

No build step. No `node_modules`. No external Python packages required.

```powershell
git clone https://github.com/Leonel59/Colophon.git
cd Colophon

# 1. Run all 32 unit, integrity, SHA-256 & security tests
python -m unittest discover -s tests -v

# 2. Rebuild static API v1 + SVG badges (optional)
python pipeline/build_api.py

# 3. Launch the local portal
python -m http.server 8090
```

Open **`http://localhost:8090/web/`** (`HN`) or append **`?country=cr`**, **`?country=gt`**, **`?country=sv`**, **`?country=ni`**, or **`?country=pa`**.

---

## Citation & Authorship

**Luis Leonel Mejía Romero** — Tegucigalpa, Honduras  
ORCID: [`0009-0002-4199-7460`](https://orcid.org/0009-0002-4199-7460) · GitHub: [`@Leonel59`](https://github.com/Leonel59) · DOI: [`10.5281/zenodo.25779774`](https://doi.org/10.5281/zenodo.25779774)

```bibtex
@dataset{mejia_romero_2026_colophon,
  author    = {Mejía Romero, Luis Leonel},
  title     = {Colophon: Open Journal Health Index Dataset for Central American OJS Journals (v1.0.0)},
  year      = {2026},
  version   = {v1.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25779774},
  url       = {https://doi.org/10.5281/zenodo.25779774}
}
```
