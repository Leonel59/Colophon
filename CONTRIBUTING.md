# Contributing to Colophon

Thank you for your interest in improving **Colophon** (*Open Journal Health Index*).
Contributions that expand verified OJS coverage, improve audit accuracy, or enhance accessibility are welcome.

## Guiding Principles

1. **Objective, reproducible data only:** Never invent scores, ISSNs, URLs, counts, or historical deltas.
2. **Clean-link ethics:** Do not commit third-party PDFs or copyrighted cover images without attribution.
3. **Zero external runtime dependencies:** Keep `pipeline/` strictly Python 3.10+ standard library only.
4. **Clean, framework-free frontend:** Keep `web/` in plain HTML, CSS, and JavaScript, supporting both light and dark themes and bilingual ES/EN labels.

## Proposing a New OJS Journal

Open a Pull Request or Issue with:
- Official journal name and institution
- Verified `https://` OJS base URL
- Working OAI-PMH endpoint (`/oai?verb=Identify`)
- Country code (e.g., `HN`, `GT`, `CR`, `SV`, `NI`, `PA`)
- ISSN (if assigned)

## Local Verification Checklist

Before opening a Pull Request, run:

```powershell
# 1. Validate Python syntax
py -m py_compile pipeline/audit_ojs.py pipeline/scoring.py pipeline/history.py

# 2. Run the full offline unit test suite
py -m unittest discover -s tests -v

# 3. Validate inline JavaScript in web/index.html
node --check <extracted-inline-script.js>
```

*(On Linux/macOS, replace `py` with `python3`.)*

## Pull Request Notes

- Use clear Conventional Commit titles (e.g., `feat(web): ...`, `fix(pipeline): ...`, `docs: ...`).
- Keep changes focused and describe how you verified them.
- Disclose generative AI assistance transparently when applicable.
