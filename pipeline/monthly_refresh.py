#!/usr/bin/env python3
"""Colophon — Safe Monthly Snapshot Refresh Runner.

Zero external dependencies (Python 3.10+ stdlib only).
Runs ``audit_ojs.py`` for selected Central American countries, preserves verified
metadata that live OAI/HTML audits alone do not regenerate (``cover_url``,
``host_type``, enriched HTML/Crossref ORCID fields on HN), archives dated
snapshots into ``data/snapshots/history/``, and rebuilds ``api/v1/``.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import audit_ojs as ao  # noqa: E402
from pipeline import build_api  # noqa: E402
from pipeline import history  # noqa: E402

ALL_COUNTRIES: tuple[str, ...] = ("hn", "cr", "gt", "sv", "ni", "pa")
PRESERVE_EV_KEYS: tuple[str, ...] = (
    "orcids_article_html_hits",
    "orcids_crossref_hits",
    "orcids_crossref_tested",
)


def merge_preserving_metadata(fresh: dict[str, Any], previous: dict[str, Any] | None) -> dict[str, Any]:
    """Preserve verified cover_url, host_type, and enriched evidence fields across monthly re-audits."""
    if not previous:
        return fresh
    prev_by_slug = {
        str(j.get("slug")): j for j in (previous.get("journals") or []) if j.get("slug")
    }
    for j in fresh.get("journals") or []:
        slug = str(j.get("slug") or "")
        prev_j = prev_by_slug.get(slug)
        if not prev_j:
            continue
        if not j.get("cover_url") and prev_j.get("cover_url"):
            j["cover_url"] = prev_j["cover_url"]
        if not j.get("host_type") and prev_j.get("host_type"):
            j["host_type"] = prev_j["host_type"]
        if not j.get("issn") and prev_j.get("issn"):
            j["issn"] = prev_j["issn"]
        if not j.get("institution") and prev_j.get("institution"):
            j["institution"] = prev_j["institution"]
        prev_ev = prev_j.get("evidence") or {}
        ev = j.setdefault("evidence", {})
        for k in PRESERVE_EV_KEYS:
            if k not in ev and k in prev_ev:
                ev[k] = prev_ev[k]

    # Maintain HN host_type summary counts expected by integrity tests
    summary = fresh.setdefault("summary", {})
    camjol_cnt = sum(1 for j in (fresh.get("journals") or []) if j.get("host_type") == "camjol")
    indep_cnt = sum(1 for j in (fresh.get("journals") or []) if j.get("host_type") == "independent")
    if "camjol_count" in (previous.get("summary") or {}):
        summary["camjol_count"] = camjol_cnt
    if "independent_count" in (previous.get("summary") or {}):
        summary["independent_count"] = indep_cnt
    return fresh


def refresh_country(code: str, *, delay: float = 0.25, doi_sample: int = 5, mailto: str | None = None) -> None:
    cfg_path = ROOT / "config" / f"journals_{code}.json"
    snap_path = ROOT / "data" / "snapshots" / f"journals_{code}.json"
    history_dir = ROOT / "data" / "snapshots" / "history"
    if not cfg_path.exists():
        print(f"[SKIP] Missing catalog {cfg_path}")
        return

    previous = json.loads(snap_path.read_text(encoding="utf-8")) if snap_path.exists() else None
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = Path(tmp.name)

    try:
        args = [
            "--catalog", str(cfg_path),
            "--output", str(tmp_path),
            "--doi-sample", str(doi_sample),
            "--delay", str(delay),
        ]
        if mailto:
            args.extend(["--mailto", mailto])
        rc = ao.main(args)
        if rc != 0:
            raise RuntimeError(f"audit_ojs failed for {code} with exit code {rc}")
        fresh = json.loads(tmp_path.read_text(encoding="utf-8"))
        merged = merge_preserving_metadata(fresh, previous)
        snap_path.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        history.archive_snapshot(snap_path, history_dir, region_tag=code)
        print(f"[OK] Refreshed and archived {code.upper()} -> {snap_path}")
    finally:
        tmp_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Monthly refresh runner for Colophon snapshots and api/v1.")
    parser.add_argument("--country", default="all", help="Country code (hn, cr, gt, sv, ni, pa) or 'all'")
    parser.add_argument("--delay", type=float, default=0.25)
    parser.add_argument("--doi-sample", type=int, default=5)
    parser.add_argument("--mailto", default=None)
    args = parser.parse_args(argv)

    targets = ALL_COUNTRIES if args.country.lower() == "all" else (args.country.lower(),)
    for code in targets:
        if code not in ALL_COUNTRIES:
            print(f"Unsupported country code: {code}", file=sys.stderr)
            return 2
        refresh_country(code, delay=args.delay, doi_sample=args.doi_sample, mailto=args.mailto)

    idx = build_api.build_api(ROOT)
    print(
        f"[OK] Rebuilt api/v1/: {idx['countries_count']} countries, "
        f"{idx['journals_total']} journals, {len(idx['checksums_sha256'])} SHA-256 checksums."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
