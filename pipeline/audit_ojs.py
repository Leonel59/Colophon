#!/usr/bin/env python3
"""Colophon — Automated Technical Health Auditor for Open Journal Systems (OJS).

Zero external dependencies (Python 3.10+ stdlib only).
Performs 6 objective, reproducible checks on each public OJS journal catalog entry:
  1. HTTPS / SSL certificate validity (TLS handshake + expiry check)
  2. OAI-PMH endpoint validity (/oai?verb=Identify returns valid XML <Identify>)
  3. DOI resolution via Crossref REST API (sample of DOIs from OAI-PMH ListRecords)
  4. ORCID presence in OAI-PMH metadata and/or public journal HTML
  5. Explicit open license (Creative Commons URL/text)
  6. Digital preservation signal (PKP PN, LOCKSS, or CLOCKSS)
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scoring import WEIGHTS, classify_ratio, compute_score, grade_from_score  # noqa: E402

SCHEMA_VERSION = "0.1.0"
OAI_NS = {
    "oai": "http://www.openarchives.org/OAI/2.0/",
    "dc": "http://purl.org/dc/elements/1.1/",
}
DOI_RE = re.compile(r"(?:https?://(?:dx\.)?doi\.org/|doi:\s*|(?<![A-Za-z0-9/]))(10\.\d{4,9}/[^\s\"'<>;\]]+)", re.I)
ORCID_RE = re.compile(r"\b\d{4}-\d{4}-\d{4}-\d{3}[\dX]\b", re.I)
CC_RE = re.compile(r"creativecommons\.org/licenses/(by[a-z\-]*)(?:/(\d\.\d))?|creative commons|cc[- ]by", re.I)
PRES_RE = re.compile(r"\b(pkp\s*pn|pkp\s*preservation|lockss|clockss|portico)\b", re.I)
ISSN_RE = re.compile(r"\b(\d{4}-\d{3}[\dX])\b", re.I)


def clean_doi(raw: str) -> str:
    return raw.strip().rstrip(".,;:)").lower()


def extract_dois(text: str, limit: int = 10) -> list[str]:
    """Extract unique normalized DOIs from XML/HTML text."""
    seen: list[str] = []
    seen_set: set[str] = set()
    for match in DOI_RE.findall(text or ""):
        doi = clean_doi(match)
        if doi and doi not in seen_set:
            seen_set.add(doi)
            seen.append(doi)
            if len(seen) >= limit:
                break
    return seen


def detect_license(text: str) -> tuple[str, str | None]:
    """Detect explicit open license string and return (status, label)."""
    m = CC_RE.search(text or "")
    if not m:
        return "bad", None
    variant = (m.group(1) or "").upper()
    ver = m.group(2) or ""
    if variant:
        label = f"CC-{variant} {ver}".strip()
        return "ok", label
    return "warn", "Creative Commons (genérico)"


def detect_preservation(text: str) -> tuple[str, list[str]]:
    """Detect digital preservation networks mentioned in public metadata/HTML."""
    found = sorted({re.sub(r"\s+", " ", m.group(1).upper()) for m in PRES_RE.finditer(text or "")})
    if not found:
        return "bad", []
    # Normalize common phrasing
    norm: list[str] = []
    for item in found:
        if "PKP" in item and "PKP PN" not in norm:
            norm.append("PKP PN")
        elif item == "CLOCKSS" and "CLOCKSS" not in norm:
            norm.append("CLOCKSS")
        elif item == "LOCKSS" and "LOCKSS" not in norm:
            norm.append("LOCKSS")
        elif item == "PORTICO" and "PORTICO" not in norm:
            norm.append("PORTICO")
    return "ok", norm


def _has_unsafe_xml_dtd(xml_text: str) -> bool:
    """Reject XML documents carrying DTD or ENTITY declarations (defense-in-depth)."""
    head = (xml_text or "")[:16384].upper()
    return "<!DOCTYPE" in head or "<!ENTITY" in head


def _validate_public_url(url: str) -> urllib.parse.ParseResult:
    """Allow only public http(s) URLs and block loopback/private/link-local hosts (SSRF guard)."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() not in ("https", "http") or not parsed.hostname:
        raise ValueError(f"unsupported_url_scheme:{parsed.scheme}")
    host = parsed.hostname.strip().lower()
    if host == "localhost" or host.endswith(".localhost") or host.endswith(".local"):
        raise ValueError("blocked_private_host")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None and (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved):
        raise ValueError("blocked_private_ip")
    return parsed


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        _validate_public_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def parse_oai_identify(xml_text: str) -> dict[str, Any]:
    """Parse OAI-PMH Identify XML response without throwing on malformed input."""
    if _has_unsafe_xml_dtd(xml_text):
        return {"valid": False, "error": "unsafe_xml_dtd"}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {"valid": False, "error": "xml_parse_error"}

    ident = root.find(".//oai:Identify", OAI_NS)
    if ident is None:
        return {"valid": False, "error": "missing_identify_element"}

    return {
        "valid": True,
        "repository_name": (ident.findtext("oai:repositoryName", default="", namespaces=OAI_NS)).strip(),
        "base_url": (ident.findtext("oai:baseURL", default="", namespaces=OAI_NS)).strip(),
        "protocol_version": (ident.findtext("oai:protocolVersion", default="", namespaces=OAI_NS)).strip(),
        "earliest_datestamp": (ident.findtext("oai:earliestDatestamp", default="", namespaces=OAI_NS)).strip(),
    }


def parse_oai_metadata_formats(xml_text: str) -> list[str]:
    """Parse OAI-PMH ListMetadataFormats XML and return unique lowercase metadataPrefix values."""
    if _has_unsafe_xml_dtd(xml_text):
        return []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []
    prefixes: set[str] = set()
    for elem in root.findall(".//oai:metadataFormat/oai:metadataPrefix", OAI_NS):
        val = (elem.text or "").strip().lower()
        if val:
            prefixes.add(val)
    return sorted(prefixes)


ALT_ORCID_PREFIXES: tuple[str, ...] = ("jats", "oai_jats", "nlm", "marcxml", "oai_marc")


def parse_oai_sample_records(xml_text: str, max_records: int = 25) -> dict[str, Any]:
    """Inspect OAI-PMH ListRecords (oai_dc) XML for DOIs, ORCIDs, licenses, and record count."""
    if _has_unsafe_xml_dtd(xml_text):
        return {"records": 0, "dois": [], "orcids_found": 0, "license_hits": 0}
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return {"records": 0, "dois": [], "orcids_found": 0, "license_hits": 0}

    records = root.findall(".//oai:record", OAI_NS)[:max_records]
    all_text_parts: list[str] = []
    orcids: set[str] = set()
    license_hits = 0

    for rec in records:
        chunk = ET.tostring(rec, encoding="unicode")
        all_text_parts.append(chunk)
        for o in ORCID_RE.findall(chunk):
            orcids.add(o.upper())
        if CC_RE.search(chunk):
            license_hits += 1

    dois = extract_dois("\n".join(all_text_parts), limit=10)
    return {
        "records": len(records),
        "dois": dois,
        "orcids_found": len(orcids),
        "license_hits": license_hits,
    }


def check_ssl_cert(url: str, timeout: int = 10) -> dict[str, Any]:
    """Verify HTTPS TLS certificate validity and days remaining."""
    try:
        parsed = _validate_public_url(url)
    except ValueError as exc:
        return {"status": "bad", "days_remaining": None, "error": str(exc)}
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        return {"status": "bad", "days_remaining": None, "error": "not_https"}

    ctx = ssl.create_default_context()
    port = parsed.port or 443
    try:
        with socket.create_connection((parsed.hostname, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=parsed.hostname) as ssock:
                cert = ssock.getpeercert()
        not_after = cert.get("notAfter") if cert else None
        if not not_after:
            return {"status": "warn", "days_remaining": None, "error": "missing_not_after"}
        expiry = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        days_left = (expiry - datetime.now(timezone.utc)).days
        status = "ok" if days_left > 14 else ("warn" if days_left >= 0 else "bad")
        return {"status": status, "days_remaining": days_left, "expires_at": expiry.strftime("%Y-%m-%d")}
    except Exception as exc:  # noqa: BLE001
        return {"status": "bad", "days_remaining": None, "error": type(exc).__name__}


def _http_get_text(url: str, mailto: str | None = None, timeout: int = 18) -> tuple[int, str]:
    _validate_public_url(url)
    ua = f"Colophon-Audit/{SCHEMA_VERSION} (mailto:{mailto})" if mailto else f"Colophon-Audit/{SCHEMA_VERSION}"
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,application/xml,application/json"})
    opener = urllib.request.build_opener(_SafeRedirectHandler())
    with opener.open(req, timeout=timeout) as resp:
        raw = resp.read(2_000_000)  # Cap read at 2 MB per page
        return resp.status, raw.decode("utf-8", errors="replace")


def check_crossref_doi(doi: str, mailto: str | None = None, timeout: int = 12) -> bool:
    """Return True if a DOI resolves with HTTP 200 in Crossref REST API."""
    url = f"https://api.crossref.org/works/{urllib.parse.quote(doi, safe='')}"
    try:
        status, _ = _http_get_text(url, mailto=mailto, timeout=timeout)
        return status == 200
    except urllib.error.HTTPError:
        return False
    except Exception:  # noqa: BLE001
        return False


def build_oai_list_records_url(
    oai_url: str,
    metadata_prefix: str = "oai_dc",
    *,
    oai_set: str | None = None,
    from_date: str | None = None,
) -> str:
    """Build an OAI-PMH 2.0 ListRecords URL with optional set and from date."""
    params = f"verb=ListRecords&metadataPrefix={urllib.parse.quote(metadata_prefix, safe='')}"
    if oai_set:
        params += f"&set={urllib.parse.quote(oai_set, safe=':')}"
    if from_date:
        params += f"&from={urllib.parse.quote(from_date, safe='-')}"
    sep = "&" if "?" in oai_url else "?"
    return f"{oai_url}{sep}{params}"


def audit_journal_live(
    entry: dict[str, Any],
    *,
    mailto: str | None = None,
    doi_sample_size: int = 5,
    delay_sec: float = 0.25,
) -> dict[str, Any]:
    """Run all 6 live technical checks on one journal catalog entry."""
    url = entry["url"].rstrip("/")
    oai_url = entry.get("oai_url") or f"{url}/oai"
    oai_set = (entry.get("oai_set") or "").strip() or None
    ssl_info = check_ssl_cert(url)

    # Homepage HTML + /about HTML (OJS places CC license and LOCKSS/PKP PN statements on /about!)
    home_html = ""
    about_html = ""
    home_status = None
    try:
        home_status, home_html = _http_get_text(url, mailto=mailto)
    except Exception:  # noqa: BLE001
        home_status = None
    time.sleep(delay_sec)

    try:
        _, about_html = _http_get_text(f"{url}/about", mailto=mailto)
    except Exception:  # noqa: BLE001
        about_html = ""
    time.sleep(delay_sec)

    combined_html = f"{home_html}\n{about_html}"

    # OAI-PMH Identify
    identify_info: dict[str, Any] = {"valid": False}
    try:
        _, ident_xml = _http_get_text(f"{oai_url}?verb=Identify", mailto=mailto)
        identify_info = parse_oai_identify(ident_xml)
    except Exception as exc:  # noqa: BLE001
        identify_info = {"valid": False, "error": type(exc).__name__}
    time.sleep(delay_sec)

    # OAI-PMH ListRecords sample — prefer recent records (from=2023-01-01), fallback to full feed
    sample_info = {"records": 0, "dois": [], "orcids_found": 0, "license_hits": 0}
    sample_window = "none"
    if identify_info.get("valid"):
        for window_label, from_date in [("from=2023-01-01", "2023-01-01"), ("unfiltered", None)]:
            try:
                list_url = build_oai_list_records_url(
                    oai_url, "oai_dc", oai_set=oai_set, from_date=from_date
                )
                _, rec_xml = _http_get_text(list_url, mailto=mailto)
                cand = parse_oai_sample_records(rec_xml, max_records=50)
                if cand["records"] > 0:
                    sample_info = cand
                    sample_window = window_label
                    break
            except Exception:  # noqa: BLE001
                continue
            time.sleep(delay_sec)
        time.sleep(delay_sec)

    # Also check `unfiltered` if the recent window had fewer DOIs than desired
    if identify_info.get("valid") and len(sample_info["dois"]) < doi_sample_size and sample_window != "unfiltered":
        try:
            list_url_all = build_oai_list_records_url(oai_url, "oai_dc", oai_set=oai_set)
            _, rec_xml_all = _http_get_text(list_url_all, mailto=mailto)
            older = parse_oai_sample_records(rec_xml_all, max_records=50)
            for d in older["dois"]:
                if d not in sample_info["dois"]:
                    sample_info["dois"].append(d)
            sample_info["orcids_found"] = max(sample_info["orcids_found"], older["orcids_found"])
            sample_info["license_hits"] = max(sample_info["license_hits"], older["license_hits"])
        except Exception:  # noqa: BLE001
            pass
        time.sleep(delay_sec)

    # OAI-PMH ListMetadataFormats (discover richer formats such as jats/marcxml beyond oai_dc)
    oai_formats: list[str] = []
    orcids_oai_alt = 0
    oai_alt_format_with_orcid: str | None = None
    if identify_info.get("valid"):
        try:
            _, fmt_xml = _http_get_text(f"{oai_url}?verb=ListMetadataFormats", mailto=mailto)
            oai_formats = parse_oai_metadata_formats(fmt_xml)
        except Exception:  # noqa: BLE001
            oai_formats = []
        time.sleep(delay_sec)

    # Probe up to 2 advertised alternative formats for ORCIDs if oai_dc yielded 0
    if identify_info.get("valid") and sample_info["orcids_found"] == 0 and oai_formats:
        alt_candidates = [p for p in ALT_ORCID_PREFIXES if p in oai_formats][:2]
        for alt_prefix in alt_candidates:
            try:
                alt_url = build_oai_list_records_url(oai_url, alt_prefix, oai_set=oai_set)
                _, alt_xml = _http_get_text(alt_url, mailto=mailto)
                alt_sample = parse_oai_sample_records(alt_xml, max_records=25)
                if alt_sample["orcids_found"] > 0:
                    orcids_oai_alt = alt_sample["orcids_found"]
                    oai_alt_format_with_orcid = alt_prefix
                    sample_info["orcids_found"] = max(sample_info["orcids_found"], orcids_oai_alt)
                    break
            except Exception:  # noqa: BLE001
                continue
            time.sleep(delay_sec)

    # DOI extraction (prefer OAI-PMH sample, fallback combined HTML)
    dois_pool = list(sample_info["dois"])
    if len(dois_pool) < doi_sample_size and combined_html:
        for d in extract_dois(combined_html, limit=doi_sample_size):
            if d not in dois_pool:
                dois_pool.append(d)
    dois_tested = dois_pool[:doi_sample_size]
    dois_resolved = 0
    for d in dois_tested:
        if check_crossref_doi(d, mailto=mailto):
            dois_resolved += 1
        time.sleep(delay_sec)

    # Signal classification
    ssl_st = ssl_info["status"]
    oai_st = "ok" if identify_info.get("valid") and sample_info["records"] > 0 else ("warn" if identify_info.get("valid") else "bad")
    doi_st = classify_ratio(dois_resolved, len(dois_tested), ok_threshold=0.8, warn_threshold=0.0) if dois_tested else "bad"

    html_orcids = len(set(ORCID_RE.findall(combined_html)))
    total_orcids = max(sample_info["orcids_found"], html_orcids)
    if sample_info["orcids_found"] >= 3:
        orcid_st = "ok"
    elif total_orcids > 0:
        orcid_st = "warn"
    else:
        orcid_st = "bad"

    lic_st, lic_label = detect_license(combined_html)
    if lic_st == "bad" and sample_info["license_hits"] > 0:
        lic_st, lic_label = "ok", "Creative Commons (vía OAI-PMH)"

    pres_st, pres_list = detect_preservation(combined_html)

    # ISSN detection fallback
    issn = entry.get("issn")
    if not issn and combined_html:
        m_issn = ISSN_RE.search(combined_html)
        if m_issn:
            issn = m_issn.group(1)

    checks = {
        "ssl": ssl_st,
        "oai": oai_st,
        "doi": doi_st,
        "orcid": orcid_st,
        "license": lic_st,
        "preservation": pres_st,
    }
    score = compute_score(checks)

    result: dict[str, Any] = {
        "slug": entry["slug"],
        "name": entry.get("name") or identify_info.get("repository_name") or entry["slug"],
        "repository_name_oai": identify_info.get("repository_name") or None,
        "institution": entry.get("institution", ""),
        "country_code": entry.get("country_code", "HN"),
        "issn": issn,
        "url": url,
        "oai_url": oai_url,
        "http_status": home_status,
        "score": score,
        "grade": grade_from_score(score),
        "checks": checks,
        "evidence": {
            "ssl": ssl_info,
            "oai_valid": bool(identify_info.get("valid")),
            "oai_set": oai_set,
            "oai_earliest_datestamp": identify_info.get("earliest_datestamp") or None,
            "oai_sample_window": sample_window,
            "oai_records_sampled": sample_info["records"],
            "oai_metadata_formats": oai_formats,
            "dois_tested": len(dois_tested),
            "dois_resolved_crossref": dois_resolved,
            "dois_sample": dois_tested,
            "orcids_detected_oai": sample_info["orcids_found"],
            "orcids_detected_oai_alt": orcids_oai_alt,
            "oai_alt_format_with_orcid": oai_alt_format_with_orcid,
            "orcids_detected_html": html_orcids,
            "license_label": lic_label,
            "preservation_signals": pres_list,
        },
    }
    if entry.get("host_type"):
        result["host_type"] = entry["host_type"]
    return result


def build_snapshot(results: list[dict[str, Any]], *, region: str = "Honduras") -> dict[str, Any]:
    ordered = sorted(results, key=lambda r: (-r["score"], r["name"].lower()))
    n = len(ordered)
    avg_score = round(sum(r["score"] for r in ordered) / n, 1) if n else 0.0
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "region": region,
        "rubric_weights": WEIGHTS,
        "summary": {
            "journals_audited": n,
            "average_score": avg_score,
            "ssl_ok": sum(1 for r in ordered if r["checks"]["ssl"] == "ok"),
            "oai_ok": sum(1 for r in ordered if r["checks"]["oai"] == "ok"),
            "doi_ok": sum(1 for r in ordered if r["checks"]["doi"] == "ok"),
            "orcid_ok": sum(1 for r in ordered if r["checks"]["orcid"] == "ok"),
            "license_ok": sum(1 for r in ordered if r["checks"]["license"] == "ok"),
            "preservation_ok": sum(1 for r in ordered if r["checks"]["preservation"] == "ok"),
        },
        "journals": ordered,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit OJS journals for Colophon Open Journal Health Index.")
    parser.add_argument("--catalog", type=Path, default=Path("config/journals_hn.json"))
    parser.add_argument("--output", type=Path, default=Path("data/snapshots/journals_hn.json"))
    parser.add_argument("--doi-sample", type=int, default=5)
    parser.add_argument("--delay", type=float, default=0.25)
    parser.add_argument("--mailto", default=None)
    args = parser.parse_args(argv)

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    entries = catalog.get("journals", [])
    results: list[dict[str, Any]] = []

    for idx, entry in enumerate(entries, 1):
        print(f"[{idx}/{len(entries)}] Auditing {entry['slug']} ({entry['url']})...", flush=True)
        res = audit_journal_live(
            entry, mailto=args.mailto, doi_sample_size=args.doi_sample, delay_sec=args.delay
        )
        results.append(res)
        print(
            f"  -> {res['score']:3d}/100 ({res['grade']}) | "
            f"SSL:{res['checks']['ssl']} OAI:{res['checks']['oai']} DOI:{res['checks']['doi']} "
            f"({res['evidence']['dois_resolved_crossref']}/{res['evidence']['dois_tested']}) "
            f"ORCID:{res['checks']['orcid']} LIC:{res['checks']['license']} PRES:{res['checks']['preservation']}",
            flush=True,
        )

    snap = build_snapshot(results, region=catalog.get("region", "Honduras"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSaved snapshot to {args.output} ({len(results)} journals, avg={snap['summary']['average_score']}/100).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
