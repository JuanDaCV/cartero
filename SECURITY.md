# Seguridad

## Qué no se debe subir nunca

- `credenciales/credenciales.json` (ID y secreto del cliente de OAuth)
- `credenciales/token.json` (acceso a tu Gmail)
- `datos/` con correos reales, `registro/` y `logs/`

El `.gitignore` ya los excluye. Antes de cada `git push`, revisa con `git status`.

## Si se filtró algo

1. En Google Cloud: Google Auth Platform → Clientes → elimina o restablece el secreto del cliente.
2. En tu cuenta de Google: Seguridad → Acceso de terceros → quita el acceso de la app.
3. Borra `credenciales/token.json` y vuelve a autorizar.

## Reportar un problema de seguridad

Abre un aviso privado en la pestaña **Security** del repositorio (Report a vulnerability). Por favor no lo publiques como issue.
