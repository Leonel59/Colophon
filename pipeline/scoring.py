"""Deterministic scoring rubric (0-100) for Colophon OJS technical health audits."""

from __future__ import annotations

from typing import Mapping

WEIGHTS: dict[str, int] = {
    "ssl": 15,
    "oai": 20,
    "doi": 25,
    "orcid": 15,
    "license": 15,
    "preservation": 10,
}

STATUS_FACTOR: dict[str, float] = {
    "ok": 1.0,
    "warn": 0.5,
    "bad": 0.0,
}

CHECK_LABELS: dict[str, str] = {
    "ssl": "HTTPS / SSL válido",
    "oai": "Endpoint OAI-PMH (XML válido)",
    "doi": "Resolución DOI en Crossref",
    "orcid": "Metadatos ORCID",
    "license": "Licencia abierta explícita (CC)",
    "preservation": "Preservación digital (PKP PN / LOCKSS / CLOCKSS)",
}


def compute_score(checks: Mapping[str, str]) -> int:
    """Compute a deterministic 0-100 integer score from the 6 objective check statuses.

    Each check status must be one of: ``"ok"``, ``"warn"``, or ``"bad"``.
    Unknown check keys are ignored; missing keys contribute 0 points.
    """
    total = 0.0
    for key, weight in WEIGHTS.items():
        status = str(checks.get(key, "bad")).strip().lower()
        factor = STATUS_FACTOR.get(status, 0.0)
        total += weight * factor
    return int(round(total))


def grade_from_score(score: int) -> str:
    """Return a concise editorial health tier for display."""
    if score >= 85:
        return "Alta"
    if score >= 65:
        return "Media"
    return "Baja"


def classify_ratio(numerator: int, denominator: int, ok_threshold: float, warn_threshold: float = 0.0) -> str:
    """Classify a fraction into ``ok`` / ``warn`` / ``bad`` safely."""
    if denominator <= 0:
        return "bad"
    ratio = numerator / denominator
    if ratio >= ok_threshold:
        return "ok"
    if ratio > warn_threshold:
        return "warn"
    return "bad"
