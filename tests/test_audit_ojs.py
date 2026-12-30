"""Offline unit tests for Colophon scoring and OJS/OAI-PMH auditing pipeline."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pipeline import audit_aggregated as aa  # noqa: E402
from pipeline import audit_ojs as ao  # noqa: E402
from pipeline import build_api  # noqa: E402
from pipeline import export_dataset  # noqa: E402
from pipeline import history  # noqa: E402
from pipeline import monthly_refresh  # noqa: E402
from pipeline import scoring  # noqa: E402


class TestScoring(unittest.TestCase):
    def test_weights_sum_to_100(self) -> None:
        self.assertEqual(sum(scoring.WEIGHTS.values()), 100)

    def test_all_ok_scores_100(self) -> None:
        checks = {k: "ok" for k in scoring.WEIGHTS}
        self.assertEqual(scoring.compute_score(checks), 100)
        self.assertEqual(scoring.grade_from_score(100), "Alta")

    def test_all_bad_scores_0(self) -> None:
        checks = {k: "bad" for k in scoring.WEIGHTS}
        self.assertEqual(scoring.compute_score(checks), 0)
        self.assertEqual(scoring.grade_from_score(0), "Baja")

    def test_mixed_checks_deterministic(self) -> None:
        checks = {"ssl": "ok", "oai": "ok", "doi": "warn", "orcid": "warn", "license": "ok", "preservation": "bad"}
        # 15 + 20 + 12.5 + 7.5 + 15 + 0 = 70
        self.assertEqual(scoring.compute_score(checks), 70)
        self.assertEqual(scoring.grade_from_score(70), "Media")

    def test_classify_ratio_zero_denominator_safe(self) -> None:
        self.assertEqual(scoring.classify_ratio(0, 0, ok_threshold=0.8), "bad")
        self.assertEqual(scoring.classify_ratio(4, 5, ok_threshold=0.8), "ok")
        self.assertEqual(scoring.classify_ratio(1, 5, ok_threshold=0.8), "warn")


class TestParsers(unittest.TestCase):
    def test_extract_dois_deduplicates_and_strips_punctuation(self) -> None:
        sample = """
        See https://doi.org/10.5377/rct.v1i1.12345. Also http://dx.doi.org/10.5377/RCT.V1I1.12345,
        <dc:identifier>10.5377/innovare.v12i1.15951</dc:identifier>
        and doi: 10.5377/inn.v2i3.99999;
        """
        self.assertEqual(
            ao.extract_dois(sample),
            ["10.5377/rct.v1i1.12345", "10.5377/innovare.v12i1.15951", "10.5377/inn.v2i3.99999"],
        )

    def test_detect_license_cc_variant(self) -> None:
        st, label = ao.detect_license('<a href="https://creativecommons.org/licenses/by-nc/4.0/">CC</a>')
        self.assertEqual(st, "ok")
        self.assertEqual(label, "CC-BY-NC 4.0")

    def test_detect_license_missing(self) -> None:
        st, label = ao.detect_license("<html><body>All rights reserved</body></html>")
        self.assertEqual(st, "bad")
        self.assertIsNone(label)

    def test_detect_preservation_networks(self) -> None:
        st, nets = ao.detect_preservation("Archived in PKP PN and CLOCKSS for long-term access.")
        self.assertEqual(st, "ok")
        self.assertEqual(nets, ["CLOCKSS", "PKP PN"])

    def test_parse_oai_identify_valid_and_invalid(self) -> None:
        valid_xml = """<?xml version="1.0" encoding="UTF-8"?>
        <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">
          <Identify>
            <repositoryName>Revista Ciencia y Tecnología</repositoryName>
            <baseURL>https://camjol.info/index.php/RCT/oai</baseURL>
            <protocolVersion>2.0</protocolVersion>
            <earliestDatestamp>2010-01-01T00:00:00Z</earliestDatestamp>
          </Identify>
        </OAI-PMH>"""
        parsed = ao.parse_oai_identify(valid_xml)
        self.assertTrue(parsed["valid"])
        self.assertEqual(parsed["repository_name"], "Revista Ciencia y Tecnología")
        self.assertFalse(ao.parse_oai_identify("<broken xml")["valid"])

    def test_parse_oai_metadata_formats(self) -> None:
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">
          <ListMetadataFormats>
            <metadataFormat><metadataPrefix>oai_dc</metadataPrefix></metadataFormat>
            <metadataFormat><metadataPrefix>JATS</metadataPrefix></metadataFormat>
            <metadataFormat><metadataPrefix>marcxml</metadataPrefix></metadataFormat>
            <metadataFormat><metadataPrefix>oai_dc</metadataPrefix></metadataFormat>
          </ListMetadataFormats>
        </OAI-PMH>"""
        self.assertEqual(ao.parse_oai_metadata_formats(xml), ["jats", "marcxml", "oai_dc"])
        self.assertEqual(ao.parse_oai_metadata_formats("<!DOCTYPE x><OAI-PMH/>"), [])
        self.assertEqual(ao.parse_oai_metadata_formats("<broken xml"), [])

    def test_build_oai_list_records_url_with_set(self) -> None:
        self.assertEqual(
            ao.build_oai_list_records_url("https://example.org/oai", "oai_dc"),
            "https://example.org/oai?verb=ListRecords&metadataPrefix=oai_dc",
        )
        self.assertEqual(
            ao.build_oai_list_records_url(
                "https://www.revistas.una.ac.cr/index.php/index/oai",
                "marcxml",
                oai_set="economia",
                from_date="2023-01-01",
            ),
            "https://www.revistas.una.ac.cr/index.php/index/oai?verb=ListRecords&metadataPrefix=marcxml&set=economia&from=2023-01-01",
        )

    def test_parse_oai_sample_records(self) -> None:
        xml = """<?xml version="1.0" encoding="UTF-8"?>
        <OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/">
          <ListRecords>
            <record><metadata>
              <dc xmlns:dc="http://purl.org/dc/elements/1.1/">
                <dc:identifier>https://doi.org/10.5377/rct.v1i1.100</dc:identifier>
                <dc:creator>Doe, J. (https://orcid.org/0000-0002-4199-7460)</dc:creator>
                <dc:rights>https://creativecommons.org/licenses/by/4.0/</dc:rights>
              </dc>
            </metadata></record>
          </ListRecords>
        </OAI-PMH>"""
        res = ao.parse_oai_sample_records(xml)
        self.assertEqual(res["records"], 1)
        self.assertEqual(res["dois"], ["10.5377/rct.v1i1.100"])
        self.assertEqual(res["orcids_found"], 1)
        self.assertEqual(res["license_hits"], 1)

    def test_build_snapshot_orders_descending(self) -> None:
        snap = ao.build_snapshot([
            {"slug": "b", "name": "B", "score": 60, "checks": {k: "bad" for k in scoring.WEIGHTS}},
            {"slug": "a", "name": "A", "score": 90, "checks": {k: "ok" for k in scoring.WEIGHTS}},
        ])
        self.assertEqual([j["slug"] for j in snap["journals"]], ["a", "b"])
        self.assertEqual(snap["summary"]["average_score"], 75.0)
        self.assertEqual(snap["summary"]["ssl_ok"], 1)


class TestSnapshotIntegrity(unittest.TestCase):
    """Surgical integrity checks against live catalog, snapshot, and articles JSON."""

    def test_live_snapshot_matches_config_and_scoring(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_hn.json").read_text(encoding="utf-8"))
        snap = json.loads((root / "data" / "snapshots" / "journals_hn.json").read_text(encoding="utf-8"))
        journals = snap["journals"]

        # Exact unique slug coverage
        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        snap_slugs = [j["slug"] for j in journals]
        self.assertEqual(len(snap_slugs), len(set(snap_slugs)), "Duplicate slugs in snapshot")
        self.assertEqual(set(snap_slugs), cfg_slugs, "Snapshot slugs differ from config")
        self.assertGreaterEqual(len(journals), 29, "Expected 25 CAMJOL + verified independent HN journals (>=29)")

        # Host-type breakdown matches live URLs (non-CAMJOL portals included!)
        camjol_cnt = sum(1 for j in journals if j.get("host_type") == "camjol")
        indep_cnt = sum(1 for j in journals if j.get("host_type") == "independent")
        self.assertEqual(camjol_cnt + indep_cnt, len(journals), "Every journal must declare host_type")
        self.assertGreaterEqual(camjol_cnt, 25)
        self.assertGreaterEqual(indep_cnt, 4)
        self.assertEqual(snap["summary"]["camjol_count"], camjol_cnt)
        self.assertEqual(snap["summary"]["independent_count"], indep_cnt)
        for j in journals:
            if j["host_type"] == "camjol":
                self.assertIn("camjol.info", j["url"])
            else:
                self.assertNotIn("camjol.info", j["url"], f"Independent journal must not point to camjol.info: {j['slug']}")

        # Every journal satisfies rubric math, URL validity, and check enum
        valid_states = {"ok", "warn", "bad"}
        scores = []
        for j in journals:
            self.assertTrue(j["name"].strip(), f"Empty name for {j['slug']}")
            self.assertTrue(j["url"].startswith("https://"), f"Non-HTTPS URL for {j['slug']}")
            self.assertTrue(j["oai_url"].startswith("https://"), f"Non-HTTPS OAI URL for {j['slug']}")
            self.assertEqual(set(j["checks"].keys()), set(scoring.WEIGHTS.keys()))
            for k, v in j["checks"].items():
                self.assertIn(v, valid_states, f"Invalid check state {k}={v} on {j['slug']}")
            expected_score = scoring.compute_score(j["checks"])
            self.assertEqual(j["score"], expected_score, f"Score mismatch for {j['slug']}")
            self.assertEqual(j["grade"], scoring.grade_from_score(expected_score))
            scores.append(j["score"])

        # Summary consistency & descending sort
        self.assertEqual(scores, sorted(scores, reverse=True), "Journals must be sorted descending by score")
        self.assertEqual(snap["summary"]["journals_audited"], len(journals))
        self.assertAlmostEqual(snap["summary"]["average_score"], round(sum(scores) / len(scores), 1), places=1)
        self.assertEqual(snap["summary"]["ssl_ok"], sum(1 for j in journals if j["checks"]["ssl"] == "ok"))
        self.assertEqual(snap["summary"]["oai_ok"], sum(1 for j in journals if j["checks"]["oai"] == "ok"))
        self.assertEqual(snap["summary"]["doi_ok"], sum(1 for j in journals if j["checks"]["doi"] == "ok"))
        self.assertEqual(snap["summary"]["orcid_ok"], sum(1 for j in journals if j["checks"]["orcid"] == "ok"))

    def test_articles_snapshot_alignment(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_hn.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_hn.json").read_text(encoding="utf-8"))
        by_slug = arts["by_slug"]
        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        self.assertEqual(set(by_slug.keys()), cfg_slugs, "Articles JSON slugs differ from config")
        counted = 0
        for slug, bucket in by_slug.items():
            for a in bucket.get("articles", []):
                self.assertTrue(a.get("title", "").strip(), f"Blank article title in {slug}")
                counted += 1
        self.assertEqual(arts["articles_saved"], counted)


class TestWebIntegrity(unittest.TestCase):
    """Surgical checks on production web/index.html, responsive rules, and local assets."""

    def test_web_responsive_and_assets_complete(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        html = (root / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn('name="viewport"', html)
        self.assertIn("@media (max-width: 680px)", html)
        self.assertIn("92dvh", html, "Mobile modal should use dynamic viewport height")
        self.assertIn("touch-action: none", html, "3D lightbox should handle touch drag cleanly")
        self.assertIn("prefers-reduced-motion: reduce", html)
        self.assertIn('data-f="camjol"', html)
        self.assertIn('data-f="independent"', html)
        self.assertNotIn("®", html, "Unregistered trademark symbol must stay removed")
        self.assertNotIn("Astrolabe", html, "Colophon UI must remain standalone")

        # Root redirect preserves #SLUG hash
        root_idx = (root / "index.html").read_text(encoding="utf-8")
        self.assertIn("window.location.hash", root_idx)

        # Required engravings and all 25 local WebP covers exist
        self.assertTrue((root / "assets" / "engraving-owl.jpg").exists())
        self.assertTrue((root / "assets" / "engraving-owl-flight.jpg").exists())
        snap = json.loads((root / "data" / "snapshots" / "journals_hn.json").read_text(encoding="utf-8"))
        for j in snap["journals"]:
            cov = root / "assets" / "covers" / f"{j['slug']}.webp"
            self.assertTrue(cov.exists() and cov.stat().st_size > 1024, f"Missing cover WebP for {j['slug']}")


class TestSecurityHardening(unittest.TestCase):
    """Static-portal and pipeline cybersecurity regression tests."""

    def test_html_security_headers_and_sinks(self) -> None:
        import re

        root = Path(__file__).resolve().parent.parent
        for rel in ("index.html", "web/index.html"):
            html = (root / rel).read_text(encoding="utf-8")
            self.assertIn('http-equiv="Content-Security-Policy"', html, f"Missing CSP in {rel}")
            self.assertIn("object-src 'none'", html, f"Missing object-src 'none' in {rel}")
            self.assertIn("base-uri 'self'", html, f"Missing base-uri 'self' in {rel}")
            self.assertIn("form-action 'none'", html, f"Missing form-action 'none' in {rel}")
            self.assertIn('name="referrer" content="no-referrer"', html, f"Missing referrer policy in {rel}")

        web = (root / "web" / "index.html").read_text(encoding="utf-8")
        self.assertIn("const safeUrl =", web)
        self.assertIn("connect-src 'self'", web)
        self.assertNotIn("document.write(", web)
        self.assertNotIn("eval(", web)
        self.assertNotIn("new Function(", web)

        # Every target="_blank" tag must declare rel="noopener noreferrer"
        blank_tags = re.findall(r'<a\b[^>]*target="_blank"[^>]*>', web)
        self.assertGreater(len(blank_tags), 5)
        for tag in blank_tags:
            self.assertIn('rel="noopener noreferrer"', tag, f"Missing noopener noreferrer on: {tag}")

    def test_snapshot_urls_are_strictly_https(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        snap = json.loads((root / "data" / "snapshots" / "journals_hn.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_hn.json").read_text(encoding="utf-8"))
        for j in snap["journals"]:
            for key in ("url", "oai_url", "cover_url"):
                val = j.get(key)
                if val:
                    self.assertTrue(val.startswith("https://"), f"Unsafe URL {j['slug']}.{key}={val}")
        for slug, bucket in arts["by_slug"].items():
            for a in bucket.get("articles", []):
                for key in ("url", "pdf_url"):
                    val = a.get(key)
                    if val:
                        self.assertTrue(val.startswith("https://"), f"Unsafe article URL {slug}.{key}={val}")

    def test_pipeline_ssrf_and_xml_dtd_guards(self) -> None:
        for bad_url in (
            "file:///etc/passwd",
            "javascript:alert(1)",
            "http://127.0.0.1:8080/oai",
            "http://localhost/admin",
            "http://169.254.169.254/latest/meta-data/",
            "http://10.0.0.1/internal",
            "http://192.168.1.1/router",
        ):
            with self.assertRaises(ValueError, msg=f"Should block {bad_url}"):
                ao._validate_public_url(bad_url)
        ao._validate_public_url("https://camjol.info/index.php/PDAC/oai")

        dtd_xml = '<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><OAI-PMH/>'
        self.assertEqual(ao.parse_oai_identify(dtd_xml), {"valid": False, "error": "unsafe_xml_dtd"})
        self.assertEqual(ao.parse_oai_sample_records(dtd_xml)["records"], 0)


class TestHistory(unittest.TestCase):
    def test_single_snapshot_baseline_has_no_deltas(self) -> None:
        snap = {
            "generated_at": "2026-12-23T20:20:19Z",
            "summary": {"journals_audited": 1, "average_score": 90.0},
            "journals": [{"slug": "SALUS", "score": 90, "checks": {"ssl": "ok", "preservation": "bad"}}],
        }
        idx = history.compute_history_index([("2026-12-23_hn.json", snap)])
        self.assertEqual(idx["snapshots_count"], 1)
        self.assertEqual(idx["latest_date"], "2026-12-23")
        self.assertIsNone(idx["previous_date"])
        self.assertEqual(idx["deltas_by_slug"], {})

    def test_two_snapshots_compute_deltas_and_improved_checks(self) -> None:
        s1 = {
            "generated_at": "2026-12-23T20:20:19Z",
            "summary": {"journals_audited": 1, "average_score": 90.0},
            "journals": [{"slug": "SALUS", "score": 90, "checks": {"ssl": "ok", "preservation": "bad"}}],
        }
        s2 = {
            "generated_at": "2027-01-23T20:20:19Z",
            "summary": {"journals_audited": 1, "average_score": 100.0},
            "journals": [{"slug": "SALUS", "score": 100, "checks": {"ssl": "ok", "preservation": "ok"}}],
        }
        idx = history.compute_history_index([("2026-12-23_hn.json", s1), ("2027-01-23_hn.json", s2)])
        self.assertEqual(idx["snapshots_count"], 2)
        self.assertEqual(idx["previous_date"], "2026-12-23")
        self.assertEqual(idx["latest_date"], "2027-01-23")
        self.assertEqual(idx["delta_average_score"], 10.0)
        salus = idx["deltas_by_slug"]["SALUS"]
        self.assertEqual(salus["prev_score"], 90)
        self.assertEqual(salus["score"], 100)
        self.assertEqual(salus["delta"], 10)
        self.assertEqual(salus["improved_checks"], ["preservation"])
        self.assertEqual(salus["regressed_checks"], [])


class TestCostaRicaSnapshotIntegrity(unittest.TestCase):
    """Integrity, rubric math, HTTPS, and WAF-exclusion checks for Costa Rica (UCR + TEC)."""

    def test_cr_snapshot_matches_config_and_scoring(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_cr.json").read_text(encoding="utf-8"))
        snap = json.loads((root / "data" / "snapshots" / "journals_cr.json").read_text(encoding="utf-8"))
        journals = snap["journals"]

        # Exact unique slug coverage
        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        snap_slugs = [j["slug"] for j in journals]
        self.assertEqual(len(snap_slugs), len(set(snap_slugs)), "Duplicate slugs in CR snapshot")
        self.assertEqual(set(snap_slugs), cfg_slugs, "CR snapshot slugs differ from config")
        self.assertEqual(len(journals), 62)

        # Host-type breakdown (49 UCR + 13 TEC)
        ucr_cnt = sum(1 for j in journals if j.get("host_type") == "ucr")
        tec_cnt = sum(1 for j in journals if j.get("host_type") == "tec")
        self.assertEqual(ucr_cnt, 49)
        self.assertEqual(tec_cnt, 13)

        # Transparent WAF exclusions documented
        excluded = [e["portal"] for e in (cfg.get("notes", {}).get("excluded_portals") or [])]
        self.assertTrue(any("UNA" in p for p in excluded))
        self.assertTrue(any("UNED" in p for p in excluded))

        # Rubric math, strictly HTTPS, valid check enums, descending sort
        valid_states = {"ok", "warn", "bad"}
        scores = []
        for j in journals:
            self.assertEqual(j.get("country_code"), "CR")
            self.assertTrue(j["url"].startswith("https://"), f"Non-HTTPS URL: {j['slug']}")
            self.assertTrue(j["oai_url"].startswith("https://"), f"Non-HTTPS OAI URL: {j['slug']}")
            self.assertEqual(set(j["checks"].keys()), set(scoring.WEIGHTS.keys()))
            for k, v in j["checks"].items():
                self.assertIn(v, valid_states, f"Invalid state {k}={v} on {j['slug']}")
            exp_score = scoring.compute_score(j["checks"])
            self.assertEqual(j["score"], exp_score, f"Score mismatch on {j['slug']}")
            self.assertEqual(j["grade"], scoring.grade_from_score(exp_score))
            scores.append(j["score"])

        self.assertEqual(scores, sorted(scores, reverse=True))
        s = snap["summary"]
        self.assertEqual(s["journals_audited"], len(journals))
        self.assertAlmostEqual(s["average_score"], round(sum(scores) / len(scores), 1), places=1)
        for key in ("ssl", "oai", "doi", "orcid", "license", "preservation"):
            self.assertEqual(s[f"{key}_ok"], sum(1 for j in journals if j["checks"][key] == "ok"))

        # Verify every CR journal has a real HTTPS cover_url and local WebP asset (62/62)
        for j in journals:
            self.assertTrue(j.get("cover_url"), f"Missing cover_url on CR journal: {j['slug']}")
            self.assertTrue(j["cover_url"].startswith("https://"), f"Non-HTTPS cover_url: {j['slug']}")
            cov = root / "assets" / "covers" / f"{j['slug']}.webp"
            self.assertTrue(cov.exists() and cov.stat().st_size > 1024, f"Missing CR WebP cover: {j['slug']}")

    def test_cr_articles_alignment(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_cr.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_cr.json").read_text(encoding="utf-8"))
        by_slug = arts["by_slug"]
        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        self.assertEqual(set(by_slug.keys()), cfg_slugs)
        counted = 0
        for slug, bucket in by_slug.items():
            for a in bucket.get("articles", []):
                self.assertTrue(a.get("title", "").strip(), f"Blank article title in {slug}")
                for key in ("url", "pdf_url"):
                    val = a.get(key)
                    if val:
                        self.assertTrue(val.startswith("https://"), f"Non-HTTPS article URL {slug}.{key}={val}")
                counted += 1
        self.assertEqual(arts["articles_saved"], counted)
        self.assertGreaterEqual(counted, 500)


class TestAggregatedAuditor(unittest.TestCase):
    """Offline unit tests for open-API aggregated auditing (Crossref, DOAJ, OpenAlex)."""

    def test_parse_crossref_works(self) -> None:
        payload = {
            "message": {
                "items": [
                    {
                        "DOI": "10.22458/urj.v16i1.1234",
                        "author": [{"ORCID": "https://orcid.org/0000-0002-1825-0097"}],
                        "license": [{"URL": "https://creativecommons.org/licenses/by/4.0/"}],
                    },
                    {"DOI": "10.22458/urj.v16i1.1235", "author": [{"given": "Ana"}]},
                ]
            }
        }
        parsed = aa.parse_crossref_works(payload)
        self.assertEqual(parsed["works_sampled"], 2)
        self.assertEqual(parsed["works_with_orcid"], 1)
        self.assertEqual(parsed["works_with_license"], 1)
        self.assertEqual(parsed["license_urls"], ["https://creativecommons.org/licenses/by/4.0/"])

    def test_parse_doaj_response(self) -> None:
        payload = {
            "results": [
                {
                    "bibjson": {
                        "title": "Cuadernos de Investigación UNED",
                        "license": [{"type": "CC BY"}],
                        "preservation": {"service": ["LOCKSS", "PKP PN"]},
                        "publisher": {"name": "UNED"},
                    }
                }
            ]
        }
        parsed = aa.parse_doaj_response(payload)
        self.assertTrue(parsed["indexed"])
        self.assertEqual(parsed["licenses"], ["CC BY"])
        self.assertEqual(parsed["preservation_services"], ["LOCKSS", "PKP PN"])
        self.assertFalse(aa.parse_doaj_response({"results": []})["indexed"])

    def test_parse_openalex_source(self) -> None:
        parsed = aa.parse_openalex_source(
            {"id": "https://openalex.org/S123", "works_count": 500, "is_oa": True, "is_in_doaj": True}
        )
        self.assertTrue(parsed["indexed"])
        self.assertEqual(parsed["works_count"], 500)
        self.assertFalse(aa.parse_openalex_source({})["indexed"])


class TestStaticApiIntegrity(unittest.TestCase):
    """Verify static api/v1/ manifest, SHA-256 checksums, and SVG badges."""

    def test_api_manifest_checksums_and_svg_badges(self) -> None:
        import json
        import xml.etree.ElementTree as ET

        root = Path(__file__).resolve().parent.parent
        api_root = root / "api" / "v1"
        idx = json.loads((api_root / "index.json").read_text(encoding="utf-8"))
        self.assertEqual(idx["countries_count"], 6)
        self.assertEqual(idx["journals_total"], 203)
        self.assertGreaterEqual(idx["issn_endpoints_count"], 180)
        self.assertEqual(idx["hash_algorithm"], "sha256")

        checksums = idx["checksums_sha256"]
        for code in ("hn", "cr", "gt", "sv", "ni", "pa"):
            self.assertIn(f"country/{code}.json", checksums)
            self.assertIn(f"badges/country-{code}.svg", checksums)

        for rel, expected_sha in checksums.items():
            fpath = api_root / rel
            self.assertTrue(fpath.exists(), f"Missing API file: {rel}")
            actual_sha = build_api.sha256_bytes(fpath.read_bytes())
            self.assertEqual(actual_sha, expected_sha, f"SHA-256 mismatch on {rel}")
            if rel.endswith(".svg"):
                ET.fromstring(fpath.read_text(encoding="utf-8"))


class TestGuatemalaSnapshotIntegrity(unittest.TestCase):
    """Integrity, rubric math, HTTPS, 7/7 WebP covers, and article checks for Guatemala."""

    def test_gt_snapshot_covers_and_articles(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_gt.json").read_text(encoding="utf-8"))
        snap = json.loads((root / "data" / "snapshots" / "journals_gt.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_gt.json").read_text(encoding="utf-8"))
        journals = snap["journals"]

        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        snap_slugs = [j["slug"] for j in journals]
        self.assertEqual(len(snap_slugs), len(set(snap_slugs)))
        self.assertEqual(set(snap_slugs), cfg_slugs)
        self.assertEqual(len(journals), 7)

        # Excluded portals transparently documented
        excluded = [e["portal"] for e in (cfg.get("notes", {}).get("excluded_portals") or [])]
        self.assertGreaterEqual(len(excluded), 4)

        scores = []
        for j in journals:
            self.assertEqual(j.get("country_code"), "GT")
            self.assertTrue(j["url"].startswith("https://"))
            self.assertTrue(j["oai_url"].startswith("https://"))
            self.assertTrue(j.get("cover_url", "").startswith("https://"), f"Missing cover_url: {j['slug']}")
            cov = root / "assets" / "covers" / f"{j['slug']}.webp"
            self.assertTrue(cov.exists() and cov.stat().st_size > 1024, f"Missing GT WebP: {j['slug']}")
            exp_score = scoring.compute_score(j["checks"])
            self.assertEqual(j["score"], exp_score)
            self.assertEqual(j["grade"], scoring.grade_from_score(exp_score))
            scores.append(j["score"])

        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(set(arts["by_slug"].keys()), cfg_slugs)
        counted = sum(len(b.get("articles", [])) for b in arts["by_slug"].values())
        self.assertEqual(arts["articles_saved"], counted)
        self.assertEqual(counted, 70)


class TestElSalvadorSnapshotIntegrity(unittest.TestCase):
    """Integrity, rubric math, HTTPS, 32/32 WebP covers, and article checks for El Salvador."""

    def test_sv_snapshot_covers_and_articles(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_sv.json").read_text(encoding="utf-8"))
        snap = json.loads((root / "data" / "snapshots" / "journals_sv.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_sv.json").read_text(encoding="utf-8"))
        journals = snap["journals"]

        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        snap_slugs = [j["slug"] for j in journals]
        self.assertEqual(len(snap_slugs), len(set(snap_slugs)))
        self.assertEqual(set(snap_slugs), cfg_slugs)
        self.assertEqual(len(journals), 32)

        scores = []
        for j in journals:
            self.assertEqual(j.get("country_code"), "SV")
            self.assertTrue(j["url"].startswith("https://"))
            self.assertTrue(j["oai_url"].startswith("https://"))
            self.assertTrue(j.get("cover_url", "").startswith("https://"), f"Missing cover_url: {j['slug']}")
            cov = root / "assets" / "covers" / f"{j['slug']}.webp"
            self.assertTrue(cov.exists() and cov.stat().st_size > 1024, f"Missing SV WebP: {j['slug']}")
            exp_score = scoring.compute_score(j["checks"])
            self.assertEqual(j["score"], exp_score)
            self.assertEqual(j["grade"], scoring.grade_from_score(exp_score))
            scores.append(j["score"])

        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(set(arts["by_slug"].keys()), cfg_slugs)
        counted = sum(len(b.get("articles", [])) for b in arts["by_slug"].values())
        self.assertEqual(arts["articles_saved"], counted)
        self.assertEqual(counted, 297)


class TestNicaraguaSnapshotIntegrity(unittest.TestCase):
    """Integrity, rubric math, HTTPS, 19/19 WebP covers, and article checks for Nicaragua."""

    def test_ni_snapshot_covers_and_articles(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_ni.json").read_text(encoding="utf-8"))
        snap = json.loads((root / "data" / "snapshots" / "journals_ni.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_ni.json").read_text(encoding="utf-8"))
        journals = snap["journals"]

        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        snap_slugs = [j["slug"] for j in journals]
        self.assertEqual(len(snap_slugs), len(set(snap_slugs)))
        self.assertEqual(set(snap_slugs), cfg_slugs)
        self.assertEqual(len(journals), 19)

        scores = []
        for j in journals:
            self.assertEqual(j.get("country_code"), "NI")
            self.assertTrue(j["url"].startswith("https://"))
            self.assertTrue(j["oai_url"].startswith("https://"))
            self.assertTrue(j.get("cover_url", "").startswith("https://"), f"Missing cover_url: {j['slug']}")
            cov = root / "assets" / "covers" / f"{j['slug']}.webp"
            self.assertTrue(cov.exists() and cov.stat().st_size > 1024, f"Missing NI WebP: {j['slug']}")
            exp_score = scoring.compute_score(j["checks"])
            self.assertEqual(j["score"], exp_score)
            self.assertEqual(j["grade"], scoring.grade_from_score(exp_score))
            scores.append(j["score"])

        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(set(arts["by_slug"].keys()), cfg_slugs)
        counted = sum(len(b.get("articles", [])) for b in arts["by_slug"].values())
        self.assertEqual(arts["articles_saved"], counted)
        self.assertEqual(counted, 175)


class TestPanamaSnapshotIntegrity(unittest.TestCase):
    """Integrity, rubric math, HTTPS, WebP covers, and article checks for Panama."""

    def test_pa_snapshot_covers_and_articles(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        cfg = json.loads((root / "config" / "journals_pa.json").read_text(encoding="utf-8"))
        snap = json.loads((root / "data" / "snapshots" / "journals_pa.json").read_text(encoding="utf-8"))
        arts = json.loads((root / "data" / "snapshots" / "articles_pa.json").read_text(encoding="utf-8"))
        journals = snap["journals"]

        cfg_slugs = {j["slug"] for j in cfg["journals"]}
        snap_slugs = [j["slug"] for j in journals]
        self.assertEqual(len(snap_slugs), len(set(snap_slugs)))
        self.assertEqual(set(snap_slugs), cfg_slugs)
        self.assertEqual(len(journals), 54)

        scores = []
        for j in journals:
            self.assertEqual(j.get("country_code"), "PA")
            self.assertTrue(j["url"].startswith("https://"))
            self.assertTrue(j["oai_url"].startswith("https://"))
            if j.get("cover_url"):
                self.assertTrue(j["cover_url"].startswith("https://"))
                cov = root / "assets" / "covers" / f"{j['slug']}.webp"
                self.assertTrue(cov.exists() and cov.stat().st_size > 1024, f"Missing PA WebP: {j['slug']}")
            exp_score = scoring.compute_score(j["checks"])
            self.assertEqual(j["score"], exp_score)
            self.assertEqual(j["grade"], scoring.grade_from_score(exp_score))
            scores.append(j["score"])

        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(set(arts["by_slug"].keys()), cfg_slugs)
        counted = sum(len(b.get("articles", [])) for b in arts["by_slug"].values())
        self.assertEqual(arts["articles_saved"], counted)
        self.assertEqual(counted, 497)


class TestMonthlyRefresh(unittest.TestCase):
    def test_merge_preserving_metadata_keeps_covers_and_counts(self) -> None:
        previous = {
            "summary": {"camjol_count": 1, "independent_count": 0},
            "journals": [
                {
                    "slug": "CEIBA",
                    "issn": "0008-8692",
                    "institution": "Zamorano",
                    "cover_url": "https://camjol.info/cover.jpg",
                    "host_type": "camjol",
                    "evidence": {"orcids_article_html_hits": 3},
                }
            ],
        }
        fresh = {
            "summary": {"journals_audited": 1},
            "journals": [{"slug": "CEIBA", "issn": None, "evidence": {}}],
        }
        merged = monthly_refresh.merge_preserving_metadata(fresh, previous)
        j = merged["journals"][0]
        self.assertEqual(j["issn"], "0008-8692")
        self.assertEqual(j["institution"], "Zamorano")
        self.assertEqual(j["cover_url"], "https://camjol.info/cover.jpg")
        self.assertEqual(j["host_type"], "camjol")
        self.assertEqual(j["evidence"]["orcids_article_html_hits"], 3)
        self.assertEqual(merged["summary"]["camjol_count"], 1)
        self.assertEqual(merged["summary"]["independent_count"], 0)


class TestDatasetExport(unittest.TestCase):
    def test_consolidated_zenodo_export_and_checksums(self) -> None:
        import json

        root = Path(__file__).resolve().parent.parent
        export_dir = root / "data" / "exports"
        csv_path = export_dir / "colophon_ca_journals_v1.0.0.csv"
        json_path = export_dir / "colophon_ca_journals_v1.0.0.json"
        sums_path = export_dir / "SHA256SUMS.txt"

        self.assertTrue(csv_path.exists())
        self.assertTrue(json_path.exists())
        self.assertTrue(sums_path.exists())

        doc = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(doc["countries_count"], 6)
        self.assertEqual(doc["journals_total"], 203)
        self.assertEqual(len(doc["journals"]), 203)

        # Verify SHA256SUMS matches actual files
        for line in sums_path.read_text(encoding="utf-8").strip().splitlines():
            expected_sha, fname = line.split("  ", 1)
            actual_sha = export_dataset.sha256_bytes((export_dir / fname).read_bytes())
            self.assertEqual(actual_sha, expected_sha)

        # Validate .zenodo.json parses cleanly
        z = json.loads((root / ".zenodo.json").read_text(encoding="utf-8"))
        self.assertEqual(z["upload_type"], "dataset")
        self.assertEqual(z["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
