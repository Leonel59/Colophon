#!/usr/bin/env python3
"""Colophon — Static Public JSON API, SHA-256 Manifest, and Verifiable SVG Badge Builder.

Zero external dependencies (Python 3.10+ stdlib only).
Reads verified live snapshots (data/snapshots/journals_<code>.json) and generates:
  - api/v1/index.json                   (catalog + totals + SHA-256 manifest)
  - api/v1/country/<code>.json          (country summary, 6-axis percentages, journals, SHA-256)
  - api/v1/journal/<issn>.json          (per-ISSN evidence record, SHA-256)
  - api/v1/badges/country-<code>.svg    (Swiss-style country badge)
  - api/v1/badges/<slug>.svg            (Swiss-style journal badge)
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0.0"
CHECK_KEYS: tuple[str, ...] = ("ssl", "oai", "doi", "orcid", "license", "preservation")
ISSN_CLEAN_RE = re.compile(r"^\d{4}-\d{3}[\dX]$", re.I)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json_bytes(obj: dict[str, Any]) -> bytes:
    return (json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=False) + "\n").encode("utf-8")


def badge_color(score: float | int) -> str:
    if score >= 85:
        return "#1f7a53"  # Emerald Alta
    if score >= 65:
        return "#a65712"  # Colophon Sienna Media
    return "#9e2a2b"      # Crimson Baja


def render_svg_badge(label: str, value: str, *, accent: str) -> str:
    """Render a crisp, flat Swiss-monograph SVG badge (zero external fonts/assets)."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    lw = max(72, int(len(label) * 6.8 + 20))
    vw = max(58, int(len(value) * 6.8 + 20))
    total = lw + vw
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}" height="24" role="img" '
        f'aria-label="{safe_label}: {safe_value}">'
        f'<title>{safe_label}: {safe_value}</title>'
        f'<rect width="{total}" height="24" rx="4" fill="#0f1012"/>'
        f'<rect x="{lw}" width="{vw}" height="24" rx="4" fill="{accent}"/>'
        f'<rect x="{lw}" width="6" height="24" fill="{accent}"/>'
        f'<g font-family="Helvetica Neue, Arial, sans-serif" font-size="11" font-weight="600" '
        f'fill="#f2ede2" text-anchor="middle">'
        f'<text x="{lw / 2:.1f}" y="15.5">{safe_label}</text>'
        f'<text x="{lw + vw / 2:.1f}" y="15.5" font-weight="700">{safe_value}</text>'
        f'</g></svg>\n'
    )


def compute_country_metrics(snap: dict[str, Any]) -> dict[str, Any]:
    s = snap.get("summary") or {}
    n = int(s.get("journals_audited") or len(snap.get("journals") or []))
    axes = {}
    for k in CHECK_KEYS:
        ok_cnt = int(s.get(f"{k}_ok") or 0)
        axes[k] = {
            "ok": ok_cnt,
            "total": n,
            "pct": round((ok_cnt / n) * 100, 1) if n else 0.0,
        }
    return {
        "journals_audited": n,
        "average_score": float(s.get("average_score") or 0.0),
        "axes": axes,
    }


def build_api(root: Path, out_dir: Path | None = None) -> dict[str, Any]:
    """Build all static API JSONs, SHA-256 checksums, and verifiable SVG badges."""
    api_root = out_dir or (root / "api" / "v1")
    country_dir = api_root / "country"
    journal_dir = api_root / "journal"
    badge_dir = api_root / "badges"
    for d in (country_dir, journal_dir, badge_dir):
        d.mkdir(parents=True, exist_ok=True)

    sources = [
        ("hn", "Honduras", root / "data" / "snapshots" / "journals_hn.json"),
        ("cr", "Costa Rica", root / "data" / "snapshots" / "journals_cr.json"),
        ("gt", "Guatemala", root / "data" / "snapshots" / "journals_gt.json"),
        ("sv", "El Salvador", root / "data" / "snapshots" / "journals_sv.json"),
        ("ni", "Nicaragua", root / "data" / "snapshots" / "journals_ni.json"),
        ("pa", "Panamá", root / "data" / "snapshots" / "journals_pa.json"),
    ]

    countries_meta: list[dict[str, Any]] = []
    files_manifest: dict[str, str] = {}
    total_journals = 0
    issn_written = 0

    for code, name, snap_path in sources:
        if not snap_path.exists():
            continue
        raw_snap = snap_path.read_bytes()
        snap_sha = sha256_bytes(raw_snap)
        snap = json.loads(raw_snap.decode("utf-8"))
        metrics = compute_country_metrics(snap)
        total_journals += metrics["journals_audited"]

        country_payload: dict[str, Any] = {
            "schema_version": SCHEMA_VERSION,
            "country_code": code.upper(),
            "country_name": name,
            "region": snap.get("region"),
            "generated_at": snap.get("generated_at"),
            "source_snapshot_sha256": snap_sha,
            "rubric_weights": snap.get("rubric_weights"),
            "metrics": metrics,
            "journals": snap.get("journals") or [],
        }
        c_bytes = canonical_json_bytes(country_payload)
        c_sha = sha256_bytes(c_bytes)
        (country_dir / f"{code}.json").write_bytes(c_bytes)
        files_manifest[f"country/{code}.json"] = c_sha

        c_badge = render_svg_badge(
            f"Colophon {code.upper()}",
            f"{metrics['average_score']:.1f}/100",
            accent=badge_color(metrics["average_score"]),
        )
        cb_bytes = c_badge.encode("utf-8")
        (badge_dir / f"country-{code}.svg").write_bytes(cb_bytes)
        files_manifest[f"badges/country-{code}.svg"] = sha256_bytes(cb_bytes)

        countries_meta.append({
            "code": code.upper(),
            "name": name,
            "endpoint": f"country/{code}.json",
            "badge": f"badges/country-{code}.svg",
            "generated_at": snap.get("generated_at"),
            "source_snapshot_sha256": snap_sha,
            "sha256": c_sha,
            **metrics,
        })

        for j in snap.get("journals") or []:
            slug = str(j.get("slug") or "").strip()
            score = int(j.get("score") or 0)
            if slug:
                j_badge = render_svg_badge(
                    f"Colophon {slug}",
                    f"{score}/100",
                    accent=badge_color(score),
                )
                jb_bytes = j_badge.encode("utf-8")
                (badge_dir / f"{slug}.svg").write_bytes(jb_bytes)
                files_manifest[f"badges/{slug}.svg"] = sha256_bytes(jb_bytes)

            issn = str(j.get("issn") or "").strip().upper()
            if ISSN_CLEAN_RE.match(issn):
                j_payload = {
                    "schema_version": SCHEMA_VERSION,
                    "generated_at": snap.get("generated_at"),
                    "source_snapshot_sha256": snap_sha,
                    "country_code": code.upper(),
                    "badge_svg": f"badges/{slug}.svg" if slug else None,
                    "journal": j,
                }
                jb = canonical_json_bytes(j_payload)
                (journal_dir / f"{issn}.json").write_bytes(jb)
                files_manifest[f"journal/{issn}.json"] = sha256_bytes(jb)
                issn_written += 1

    index_payload: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "built_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": "https://colofon.me/api/v1/",
        "hash_algorithm": "sha256",
        "countries_count": len(countries_meta),
        "journals_total": total_journals,
        "issn_endpoints_count": issn_written,
        "countries": countries_meta,
        "checksums_sha256": files_manifest,
    }
    (api_root / "index.json").write_bytes(canonical_json_bytes(index_payload))
    return index_payload


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    idx = build_api(root)
    print(
        f"Built api/v1/: {idx['countries_count']} countries, "
        f"{idx['journals_total']} journals, {idx['issn_endpoints_count']} ISSN endpoints, "
        f"{len(idx['checksums_sha256'])} SHA-256 checksums."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
