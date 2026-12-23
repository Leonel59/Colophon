#!/usr/bin/env python3
"""Colophon — Historical Snapshot Archiver & Delta Comparator.

Zero external dependencies (Python 3.10+ stdlib only).
Archives dated snapshots into data/snapshots/history/YYYY-MM-DD_<region>.json
and generates data/snapshots/history/index.json with objective score deltas
between consecutive real audit dates.
"""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATUS_RANK: dict[str, int] = {"bad": 0, "warn": 1, "ok": 2}
CHECK_KEYS: tuple[str, ...] = ("ssl", "oai", "doi", "orcid", "license", "preservation")


def _snapshot_date(snap: dict[str, Any], fallback_name: str = "") -> str:
    gen = str(snap.get("generated_at") or "").strip()
    if len(gen) >= 10 and gen[4] == "-" and gen[7] == "-":
        return gen[:10]
    if len(fallback_name) >= 10 and fallback_name[4] == "-" and fallback_name[7] == "-":
        return fallback_name[:10]
    return "unknown"


def compute_history_index(snapshots: list[tuple[str, dict[str, Any]]]) -> dict[str, Any]:
    """Compute a deterministic chronological history index and per-journal deltas.

    Parameters
    ----------
    snapshots:
        List of ``(filename, snapshot_dict)`` pairs.
    """
    ordered = sorted(
        snapshots,
        key=lambda item: (_snapshot_date(item[1], item[0]), str(item[1].get("generated_at") or ""), item[0]),
    )
    timeline: list[dict[str, Any]] = []
    for fname, snap in ordered:
        s_date = _snapshot_date(snap, fname)
        summary = snap.get("summary") or {}
        timeline.append(
            {
                "date": s_date,
                "file": fname,
                "generated_at": snap.get("generated_at"),
                "journals_audited": summary.get("journals_audited", len(snap.get("journals") or [])),
                "average_score": summary.get("average_score", 0.0),
            }
        )

    latest_deltas: dict[str, dict[str, Any]] = {}
    previous_date: str | None = None
    delta_avg: float | None = None

    if len(ordered) >= 2:
        prev_fname, prev_snap = ordered[-2]
        curr_fname, curr_snap = ordered[-1]
        previous_date = _snapshot_date(prev_snap, prev_fname)
        prev_avg = float((prev_snap.get("summary") or {}).get("average_score") or 0.0)
        curr_avg = float((curr_snap.get("summary") or {}).get("average_score") or 0.0)
        delta_avg = round(curr_avg - prev_avg, 1)

        prev_by_slug = {
            str(j.get("slug")): j for j in (prev_snap.get("journals") or []) if j.get("slug")
        }
        for j in curr_snap.get("journals") or []:
            slug = str(j.get("slug") or "")
            if not slug:
                continue
            prev_j = prev_by_slug.get(slug)
            if not prev_j:
                continue
            curr_score = int(j.get("score") or 0)
            prev_score = int(prev_j.get("score") or 0)
            curr_checks = j.get("checks") or {}
            prev_checks = prev_j.get("checks") or {}
            improved = [
                k for k in CHECK_KEYS
                if STATUS_RANK.get(str(curr_checks.get(k, "bad")), 0)
                > STATUS_RANK.get(str(prev_checks.get(k, "bad")), 0)
            ]
            regressed = [
                k for k in CHECK_KEYS
                if STATUS_RANK.get(str(curr_checks.get(k, "bad")), 0)
                < STATUS_RANK.get(str(prev_checks.get(k, "bad")), 0)
            ]
            latest_deltas[slug] = {
                "prev_date": previous_date,
                "prev_score": prev_score,
                "score": curr_score,
                "delta": curr_score - prev_score,
                "improved_checks": improved,
                "regressed_checks": regressed,
            }

    return {
        "schema_version": "0.1.0",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "snapshots_count": len(timeline),
        "latest_date": timeline[-1]["date"] if timeline else None,
        "previous_date": previous_date,
        "delta_average_score": delta_avg,
        "timeline": timeline,
        "deltas_by_slug": latest_deltas,
    }


def archive_snapshot(source_path: Path, history_dir: Path, region_tag: str = "hn") -> Path:
    """Copy a live snapshot JSON into ``history_dir/YYYY-MM-DD_<region>.json`` and update ``index.json``."""
    snap = json.loads(source_path.read_text(encoding="utf-8"))
    s_date = _snapshot_date(snap, source_path.name)
    history_dir.mkdir(parents=True, exist_ok=True)
    target = history_dir / f"{s_date}_{region_tag}.json"
    shutil.copyfile(source_path, target)

    loaded: list[tuple[str, dict[str, Any]]] = []
    for p in sorted(history_dir.glob(f"*_{region_tag}.json")):
        loaded.append((p.name, json.loads(p.read_text(encoding="utf-8"))))

    index_data = compute_history_index(loaded)
    index_path = history_dir / "index.json"
    index_path.write_text(json.dumps(index_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return index_path


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Archive a Colophon snapshot and build history/index.json")
    parser.add_argument(
        "--source",
        type=Path,
        default=root / "data" / "snapshots" / "journals_hn.json",
        help="Path to the current live snapshot JSON",
    )
    parser.add_argument(
        "--history-dir",
        type=Path,
        default=root / "data" / "snapshots" / "history",
        help="Directory where dated snapshots and index.json are stored",
    )
    parser.add_argument("--region", default="hn", help="Region suffix for archived snapshots (default: hn)")
    args = parser.parse_args()

    index_path = archive_snapshot(args.source, args.history_dir, region_tag=args.region)
    print(f"Updated {index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
