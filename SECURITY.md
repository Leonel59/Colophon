# Política de Seguridad — Colophon

**Colophon** es un portal estático y un auditor CLI de código abierto sin backend, sin base de datos de usuarios, sin cookies de seguimiento y sin dependencias externas en tiempo de ejecución.

## Superficie de ataque y controles activos

- **Portal web (`web/index.html` e `index.html`):**
  - `Content-Security-Policy` restrictiva (`default-src 'self'`, `connect-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'none'`, `img-src` limitado a `'self'` y a los dominios oficiales auditados).
  - `referrer` configurado en `no-referrer`.
  - Todos los enlaces externos con `target="_blank"` usan `rel="noopener noreferrer"`.
  - Todos los datos renderizados desde JSON pasan por `esc()` (escape HTML) y todas las URLs dinámicas pasan por `safeUrl()` (solo `https:`).
  - Sin claves, tokens, formularios, sesiones ni scripts de terceros.
- **Pipeline de auditoría (`pipeline/audit_ojs.py`):**
  - Solo librería estándar de Python 3.10+.
  - Validación de URLs y redirecciones (`_validate_public_url` y `_SafeRedirectHandler`) para bloquear esquemas peligrosos (`file://`, `javascript:`) y direcciones privadas/loopback/link-local (protección SSRF).
  - Rechazo preventivo de declaraciones `<!DOCTYPE` y `<!ENTITY` antes de parsear XML OAI-PMH.
  - Límite de lectura de respuesta (`2 MB`) y timeouts explícitos.

## Cómo reportar una vulnerabilidad

Si detectas un problema de seguridad en el código, la configuración o los datos publicados:

- Envía un correo directo a **luisleonel596@gmail.com** con el asunto `[Colophon Security]`.
- Incluye pasos para reproducir o la ruta afectada.
- No publiques detalles explotables en un *issue* público antes de recibir respuesta.

## Alcance

Este repositorio no aloja PDFs de terceros ni credenciales; solo publica metadatos abiertos verificables y enlaces oficiales a las revistas.
