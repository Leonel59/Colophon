#!/usr/bin/env python3
"""Colophon — Consolidated Open Dataset Exporter (Zenodo / CSV / JSON + SHA256SUMS).

Zero external dependencies (Python 3.10+ stdlib only).
Reads all 6 live Central American snapshots (HN, CR, GT, SV, NI, PA) and writes:
  - data/exports/colophon_ca_journals_v1.0.0.csv
  - data/exports/colophon_ca_journals_v1.0.0.json
  - data/exports/SHA256SUMS.txt
"""

from __future__ import annotations

import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATASET_VERSION = "1.0.0"
COUNTRIES: tuple[tuple[str, str], ...] = (
    ("CR", "cr"),
    ("HN", "hn"),
    ("NI", "ni"),
    ("GT", "gt"),
    ("PA", "pa"),
    ("SV", "sv"),
)
CSV_FIELDS: tuple[str, ...] = (
    "country_code",
    "slug",
    "name",
    "institution",
    "host_type",
    "issn",
    "url",
    "oai_url",
    "score",
    "grade",
    "ssl",
    "oai",
    "doi",
    "orcid",
    "license",
    "preservation",
    "dois_tested",
    "dois_resolved_crossref",
    "orcids_detected_oai",
    "orcids_detected_oai_alt",
    "oai_alt_format_with_orcid",
    "orcids_detected_html",
    "license_label",
    "preservation_signals",
    "cover_url",
    "snapshot_date_utc",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def flatten_journal(j: dict[str, Any], *, country_code: str, snap_date: str) -> dict[str, Any]:
    checks = j.get("checks") or {}
    ev = j.get("evidence") or {}
    pres_sigs = ev.get("preservation_signals") or []
    return {
        "country_code": j.get("country_code") or country_code,
        "slug": j.get("slug") or "",
        "name": j.get("name") or "",
        "institution": j.get("institution") or "",
        "host_type": j.get("host_type") or "",
        "issn": j.get("issn") or "",
        "url": j.get("url") or "",
        "oai_url": j.get("oai_url") or "",
        "score": j.get("score", 0),
        "grade": j.get("grade") or "",
        "ssl": checks.get("ssl") or "",
        "oai": checks.get("oai") or "",
        "doi": checks.get("doi") or "",
        "orcid": checks.get("orcid") or "",
        "license": checks.get("license") or "",
        "preservation": checks.get("preservation") or "",
        "dois_tested": ev.get("dois_tested", ""),
        "dois_resolved_crossref": ev.get("dois_resolved_crossref", ""),
        "orcids_detected_oai": ev.get("orcids_detected_oai", ""),
        "orcids_detected_oai_alt": ev.get("orcids_detected_oai_alt", ""),
        "oai_alt_format_with_orcid": ev.get("oai_alt_format_with_orcid") or "",
        "orcids_detected_html": ev.get("orcids_detected_html", ev.get("orcids_article_html_hits", "")),
        "license_label": ev.get("license_label") or "",
        "preservation_signals": ";".join(str(x) for x in pres_sigs),
        "cover_url": j.get("cover_url") or "",
        "snapshot_date_utc": snap_date,
    }


def export_dataset(root: Path, out_dir: Path | None = None) -> dict[str, Any]:
    export_dir = out_dir or (root / "data" / "exports")
    export_dir.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    countries_summary: list[dict[str, Any]] = []
    rubric_weights: dict[str, int] | None = None

    for upper, lower in COUNTRIES:
        snap_path = root / "data" / "snapshots" / f"journals_{lower}.json"
        if not snap_path.exists():
            continue
        snap = json.loads(snap_path.read_text(encoding="utf-8"))
        if rubric_weights is None:
            rubric_weights = snap.get("rubric_weights")
        snap_date = str(snap.get("generated_at") or "")[:10]
        journals = snap.get("journals") or []
        countries_summary.append({
            "country_code": upper,
            "generated_at": snap.get("generated_at"),
            **(snap.get("summary") or {}),
        })
        for j in journals:
            rows.append(flatten_journal(j, country_code=upper, snap_date=snap_date))

    csv_name = f"colophon_ca_journals_v{DATASET_VERSION}.csv"
    json_name = f"colophon_ca_journals_v{DATASET_VERSION}.json"
    csv_path = export_dir / csv_name
    json_path = export_dir / json_name

    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    payload: dict[str, Any] = {
        "schema_version": "1.0.0",
        "dataset_version": DATASET_VERSION,
        "exported_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "license": "MIT",
        "rubric_weights": rubric_weights,
        "countries_count": len(countries_summary),
        "journals_total": len(rows),
        "countries": countries_summary,
        "journals": rows,
    }
    json_bytes = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    json_path.write_bytes(json_bytes)

    sums_lines = [
        f"{sha256_bytes(csv_path.read_bytes())}  {csv_name}",
        f"{sha256_bytes(json_bytes)}  {json_name}",
    ]
    sums_path = export_dir / "SHA256SUMS.txt"
    sums_path.write_bytes(("\n".join(sums_lines) + "\n").encode("utf-8"))
    return payload


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    payload = export_dataset(root)
    print(
        f"Exported data/exports/: {payload['countries_count']} countries, "
        f"{payload['journals_total']} journals (CSV + JSON + SHA256SUMS.txt)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
