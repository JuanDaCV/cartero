# Cambios

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [1.0.0] - 2026-11-29

Primera versión propia, a partir de py-correo-automatizado.

### Agregado
- Modo simulación por defecto; `--enviar` para enviar de verdad.
- Plantillas HTML externas con marcadores `{columna}`, también en el asunto.
- Registro de envíos (`registro/enviados.csv`) para no repetir correos.
- Log en `logs/envios.log`.
- Validación de columnas y de formato de correo antes de enviar.
- Copia (CC), adjuntos, borradores, `--limite` y pausa entre envíos.
- Reintentos cuando Gmail responde con error temporal.
- Pruebas automáticas y CI en GitHub Actions (Windows y Linux).

### Cambiado
- Autenticación con `google-auth-oauthlib` en vez de `oauth2client` (descontinuada).
- Los nombres de columna se pasan a minúsculas y los espacios a `_`.
