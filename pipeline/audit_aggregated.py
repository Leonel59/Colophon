#!/usr/bin/env python3
"""Colophon — Aggregated Open-API Auditor (for WAF-gated OJS portals).

Zero external dependencies (Python 3.10+ stdlib only).
NEVER contacts WAF-protected journal servers directly. Instead, queries open,
sanctioned scholarly APIs by verified ISSN:
  - Crossref REST API (DOI registration, ORCID coverage, license URLs)
  - DOAJ public API (open-access listing, CC license, preservation services)
  - OpenAlex API (indexing status, works count, OA status)

Outputs carry explicit ``audit_mode: "aggregated_api"`` so they are NEVER
conflated with direct live OJS/HTML/SSL/OAI-PMH audits.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "0.1.0"
DEFAULT_UA = f"Colophon-AggregatedAudit/{SCHEMA_VERSION} (https://colofon.me)"


def _get_json(url: str, *, mailto: str | None = None, timeout: int = 18) -> dict[str, Any] | None:
    ua = f"Colophon-AggregatedAudit/{SCHEMA_VERSION} (mailto:{mailto})" if mailto else DEFAULT_UA
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            return json.loads(resp.read(2_000_000).decode("utf-8", errors="replace"))
    except urllib.error.HTTPError:
        return None
    except Exception:  # noqa: BLE001
        return None


def parse_crossref_works(payload: dict[str, Any] | None) -> dict[str, Any]:
    """Summarize Crossref journal works payload (DOIs, ORCIDs, licenses)."""
    items = ((payload or {}).get("message") or {}).get("items") or []
    if not items:
        return {
            "works_sampled": 0,
            "dois_sample": [],
            "works_with_orcid": 0,
            "works_with_license": 0,
            "license_urls": [],
        }
    dois: list[str] = []
    orcid_works = 0
    lic_works = 0
    lic_urls: set[str] = set()
    for it in items:
        doi = str(it.get("DOI") or "").strip().lower()
        if doi and len(dois) < 5:
            dois.append(doi)
        authors = it.get("author") or []
        if any(str(a.get("ORCID") or "").strip() for a in authors if isinstance(a, dict)):
            orcid_works += 1
        lics = it.get("license") or []
        if lics:
            lic_works += 1
            for lc in lics:
                u = str((lc or {}).get("URL") or "").strip()
                if u:
                    lic_urls.add(u)
    return {
        "works_sampled": len(items),
        "dois_sample": dois,
        "works_with_orcid": orcid_works,
        "works_with_license": lic_works,
        "license_urls": sorted(lic_urls)[:5],
    }


def parse_doaj_response(payload: dict[str, Any] | None) -> dict[str, Any]:
    """Summarize DOAJ search response for a single ISSN."""
    results = (payload or {}).get("results") or []
    if not results:
        return {
            "indexed": False,
            "title": None,
            "licenses": [],
            "preservation_services": [],
            "publisher": None,
        }
    bib = (results[0] or {}).get("bibjson") or {}
    licenses = [
        str(lc.get("type") or "").strip()
        for lc in (bib.get("license") or [])
        if isinstance(lc, dict) and lc.get("type")
    ]
    pres_obj = bib.get("preservation") or {}
    pres_raw = pres_obj.get("service") or []
    if isinstance(pres_raw, str):
        pres_services = [pres_raw]
    else:
        pres_services = [str(s).strip() for s in pres_raw if str(s).strip()]
    pub = ((bib.get("publisher") or {}).get("name") or "").strip() or None
    return {
        "indexed": True,
        "title": (bib.get("title") or "").strip() or None,
        "licenses": sorted(set(licenses)),
        "preservation_services": sorted(set(pres_services)),
        "publisher": pub,
    }


def parse_openalex_source(payload: dict[str, Any] | None) -> dict[str, Any]:
    """Summarize OpenAlex source object for a single ISSN."""
    if not payload or not payload.get("id"):
        return {
            "indexed": False,
            "openalex_id": None,
            "works_count": None,
            "is_oa": None,
            "is_in_doaj": None,
            "homepage_url": None,
        }
    return {
        "indexed": True,
        "openalex_id": payload.get("id"),
        "works_count": payload.get("works_count"),
        "is_oa": payload.get("is_oa"),
        "is_in_doaj": payload.get("is_in_doaj"),
        "homepage_url": payload.get("homepage_url"),
    }


def audit_journal_aggregated(
    entry: dict[str, Any],
    *,
    mailto: str | None = None,
    delay_sec: float = 0.25,
) -> dict[str, Any]:
    """Audit one journal exclusively via open APIs (Crossref, DOAJ, OpenAlex)."""
    issn = str(entry["issn"]).strip().upper()
    issn_q = urllib.parse.quote(issn, safe="-")

    cr_url = f"https://api.crossref.org/journals/{issn_q}/works?rows=20&sort=published&order=desc"
    if mailto:
        cr_url += f"&mailto={urllib.parse.quote(mailto, safe='@.')}"
    cr = parse_crossref_works(_get_json(cr_url, mailto=mailto))
    time.sleep(delay_sec)

    doaj_url = f"https://doaj.org/api/search/journals/issn:{issn_q}"
    doaj = parse_doaj_response(_get_json(doaj_url, mailto=mailto))
    time.sleep(delay_sec)

    oa_url = f"https://api.openalex.org/sources/issn:{issn_q}"
    if mailto:
        oa_url += f"?mailto={urllib.parse.quote(mailto, safe='@.')}"
    openalex = parse_openalex_source(_get_json(oa_url, mailto=mailto))
    time.sleep(delay_sec)

    # Objective signal states ONLY for signals verifiable via open APIs.
    # SSL & OAI-PMH are explicitly "unverified" (never probed directly through WAF).
    doi_st = "ok" if cr["works_sampled"] > 0 else "bad"
    orcid_st = (
        "ok" if cr["works_with_orcid"] >= 3
        else ("warn" if cr["works_with_orcid"] > 0 else "bad")
    )
    lic_st = (
        "ok" if (doaj["licenses"] or any("creativecommons" in u.lower() for u in cr["license_urls"]))
        else ("warn" if cr["works_with_license"] > 0 else "bad")
    )
    pres_st = "ok" if doaj["preservation_services"] else "unverified"

    return {
        "slug": entry["slug"],
        "name": entry["name"],
        "institution": entry.get("institution", ""),
        "country_code": entry.get("country_code", "CR"),
        "host_type": entry.get("host_type"),
        "issn": issn,
        "audit_mode": "aggregated_api",
        "waf_status": entry.get("waf_status"),
        "checks_aggregated": {
            "ssl": "unverified",
            "oai": "unverified",
            "doi": doi_st,
            "orcid": orcid_st,
            "license": lic_st,
            "preservation": pres_st,
        },
        "sources": {
            "crossref": cr,
            "doaj": doaj,
            "openalex": openalex,
        },
    }


def build_aggregated_snapshot(results: list[dict[str, Any]], *, region: str) -> dict[str, Any]:
    n = len(results)
    return {
        "schema_version": SCHEMA_VERSION,
        "audit_mode": "aggregated_api",
        "note": "Metadata gathered exclusively via Crossref, DOAJ, and OpenAlex APIs. Direct SSL/HTML/OAI-PMH checks were NOT run to respect portal WAF policies.",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "region": region,
        "summary": {
            "journals_queried": n,
            "crossref_doi_found": sum(1 for r in results if r["checks_aggregated"]["doi"] == "ok"),
            "crossref_orcid_ok": sum(1 for r in results if r["checks_aggregated"]["orcid"] == "ok"),
            "doaj_indexed": sum(1 for r in results if r["sources"]["doaj"]["indexed"]),
            "license_ok": sum(1 for r in results if r["checks_aggregated"]["license"] == "ok"),
            "preservation_declared_doaj": sum(1 for r in results if r["checks_aggregated"]["preservation"] == "ok"),
            "openalex_indexed": sum(1 for r in results if r["sources"]["openalex"]["indexed"]),
        },
        "journals": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit WAF-gated journals via open APIs (Crossref, DOAJ, OpenAlex).")
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--delay", type=float, default=0.25)
    parser.add_argument("--mailto", default=None)
    args = parser.parse_args(argv)

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    entries = catalog.get("journals", [])
    results: list[dict[str, Any]] = []
    for idx, entry in enumerate(entries, 1):
        print(f"[{idx}/{len(entries)}] Aggregated API check: {entry['slug']} (ISSN {entry['issn']})...", flush=True)
        res = audit_journal_aggregated(entry, mailto=args.mailto, delay_sec=args.delay)
        results.append(res)
        ca = res["checks_aggregated"]
        print(
            f"  -> CR_works:{res['sources']['crossref']['works_sampled']} "
            f"ORCID:{ca['orcid']}({res['sources']['crossref']['works_with_orcid']}) "
            f"DOAJ:{res['sources']['doaj']['indexed']} LIC:{ca['license']} "
            f"PRES:{ca['preservation']} OpenAlex:{res['sources']['openalex']['indexed']}",
            flush=True,
        )

    snap = build_aggregated_snapshot(results, region=catalog.get("region", "Costa Rica (WAF-gated)"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved aggregated snapshot to {args.output} ({len(results)} journals).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
