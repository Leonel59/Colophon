# AGENTS.md — Colophon

Reglas e identidad oficial del proyecto **Colophon** (*Open Journal Health Index*).
Aplicar siempre antes de editar o agregar código.

## 1. Propósito

**Colophon** es un observatorio abierto y reproducible de salud técnica de revistas científicas **OJS (Open Journal Systems)** en Honduras y Centroamérica. Hermano de [`Astrolabe`](https://github.com/Leonel59/Astrolabe).

- **No reemplaza a OJS** (gestión editorial). Es la **capa de auditoría técnica, catálogo visual y monitoreo** encima de portales OJS públicos.
- Todas las métricas son **100% objetivas, automatizadas, verificables y reproducibles** — nunca opiniones ni datos inventados.

## 2. Identidad Visual Oficial (Estándar Aprobado)

- **Logo oficial:** **`Twin Spines + Slash`** (`assets/colophon-logo.svg`).
  - Dos lomos verticales de revista + una barra oblicua ámbar (`14°`).
  - Debe usarse como favicon, en la barra flotante de vidrio y en el lockup principal.
- **Estilo base:** **Swiss Stack Monograph** (referencia aprobada: `prototipos/swiss-04-stack-monograph.html`).
  - Navegación en **cápsula flotante de vidrio esmerilado** (`backdrop-filter: blur(18px)`).
  - Tarjetas de revista apilables con `position: sticky` y bordes superiores redondeados (`20px 20px 0 0`).
  - **Doble tema obligatorio** persistido en `localStorage` (`colophon_theme`):
    - **Claro (default):** fondo `#f4f2ec`, tinta `#0f1012`, acento siena `#a65712`, muted `#5a574f`.
    - **Oscuro:** fondo `#08090c`, tinta `#f2ede2`, acento ámbar `#e8983e`, muted `#9a9589`.
  - Tipografía: neo-grotesk (`Helvetica Neue`, `Arial`) para titulares monumentales, `Georgia` para fichas/títulos editoriales, monospace para ISSNs, códigos y métricas.
  - **Cero emojis** en la interfaz y README; usar símbolos tipográficos sobrios (`✓`, `!`, `✕`, `→`, `·`).

## 3. Reglas de Datos e Integridad Científica

- **Prohibido inventar puntajes, ISSNs, URLs o conteos.** Cualquier dato de ejemplo en UI debe etiquetarse explícitamente como `Mockup UI`.
- **Respeto a derechos de autor:** en el dataset público solo se guardan metadatos técnicos, URLs y hashes; las portadas reales se enlazan o referencian con atribución (sin redistribuir imágenes protegidas).
- **Snapshots reproducibles:** toda corrida en vivo debe guardar `generated_at` en formato UTC ISO-8601 y `schema_version`.
- **Polite polling:** incluir `User-Agent` descriptivo con correo de contacto y pausa (`delay >= 0.2s`) entre peticiones a portales OJS y Crossref.
- **Divulgación de IA:** cualquier manuscrito o release debe mantener declaración transparente de asistencia de IA generativa.

## 4. Las 6 Señales Técnicas Objetivas (Rúbrica `0–100`)

1. **HTTPS / SSL** — Certificado TLS válido y no vencido.
2. **OAI-PMH** — Endpoint público `/oai?verb=Identify` responde XML válido (`<Identify>`).
3. **DOI Crossref** — Muestra de artículos tiene DOI y resuelve en `api.crossref.org/works/{doi}`.
4. **ORCID** — Presencia de identificadores ORCID en metadatos de autores.
5. **Licencia Abierta** — Declaración explícita de licencia abierta (p. ej., `CC-BY`, `CC-BY-NC`).
6. **Preservación Digital** — Señal de archivo activo (`PKP PN`, `LOCKSS`, `CLOCKSS`).

*(Definir y congelar los pesos exactos en `pipeline/scoring.py` antes de publicar cualquier ranking.)*

## 5. Arquitectura Recomendada

```text
Colophon/
├── AGENTS.md                  # Este archivo (reglas e identidad oficial)
├── README.md                  # Documentación pública bilingüe ES/EN
├── assets/
│   └── colophon-logo.svg      # Logo oficial Twin Spines + Slash
├── config/
│   └── journals_hn.yaml       # Catálogo inicial de revistas OJS públicas (Honduras -> CA)
├── pipeline/
│   ├── audit_ojs.py           # Auditor CLI (Python 3.10+ stdlib only)
│   └── scoring.py             # Rúbrica determinista 0–100
├── data/
│   └── snapshots/             # Resultados JSON fechados en UTC
├── tests/
│   └── test_audit_ojs.py      # Tests unitarios (unittest, cero red en CI)
├── web/                       # App pública basada en swiss-04-stack-monograph.html
└── prototipos/                # Archivo histórico de prototipos visuales
```

## 6. Reglas Técnicas

- **Python 3.10+ solo stdlib** en `pipeline/` (sin dependencias obligatorias para ejecutar el auditor).
- **HTML/CSS/JS limpio y sin frameworks pesados** en `web/`.
- Validar siempre JS inline con `node --check` y tests con `python -m unittest discover -s tests`.
- No subir credenciales, cachés temporales ni archivos `_tmp_*`.
