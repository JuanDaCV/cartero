<p align="center">
  <img src="assets/logo.png" width="220" alt="Logo de Cartero: un sobre pixelado con gorra de cartero y una cuadrícula de hoja de cálculo">
</p>

<h1 align="center">Cartero</h1>

<p align="center">
  <b>Simula primero. Envía después.</b><br>
  Correos personalizados desde una tabla, con Gmail.
</p>

<p align="center">
  <a href="https://github.com/JuanDaCV/cartero/actions/workflows/pruebas.yml"><img src="https://github.com/JuanDaCV/cartero/actions/workflows/pruebas.yml/badge.svg" alt="Pruebas"></a>
  <img src="https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12 o más nuevo">
  <img src="https://img.shields.io/badge/Gmail%20API-EA4335?logo=gmail&logoColor=white" alt="Gmail API">
  <a href="LICENSE.txt"><img src="https://img.shields.io/badge/licencia-Apache%202.0-22D3EE" alt="Licencia Apache 2.0"></a>
</p>

---

## Qué hace

Tienes una tabla (CSV, Excel o un Google Sheet) con una fila por persona. Cartero toma cada fila, rellena una plantilla de correo con sus datos y la envía por Gmail.

```
 tabla.csv  +  plantilla.html  ──►  un correo distinto por cada fila
 ─────────────────────────────         ─────────────────────────────
 Correo,Nombre,Servicio                Asunto: Cotización - Mantenimiento de bombas
 ana@mail.com,Ana,Bombas               Hola Ana, les escribimos para pedir ...
```

Por defecto **solo simula**: te muestra qué correos saldrían y no manda nada. Para enviar de verdad hay que pedirlo con `--enviar`.

## Por qué Cartero

- **No manda nada por accidente.** Sin `--enviar` es una simulación.
- **No repite correos.** Guarda lo enviado y se salta a quien ya recibió ese mismo asunto.
- **Avisa antes de fallar.** Revisa que existan las columnas que usa la plantilla y que cada correo tenga formato válido.
- **Una fila con problema no frena las demás.** El error queda en el log y sigue con la siguiente.
- **Plantillas en HTML normal.** Se editan con cualquier editor, sin tocar el código.
- **Permisos mínimos.** Pide solo crear y enviar correos en Gmail y leer archivos de Drive. No lee tu bandeja.

## Instalación

Necesitas Python 3.12 o más nuevo.

```bash
git clone https://github.com/JuanDaCV/cartero.git
cd cartero
python -m venv .venv
.venv\Scripts\activate        # en Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
```

## Conectar Gmail (una sola vez)

1. Entra a [Google Cloud Console](https://console.cloud.google.com/) y crea un proyecto (o usa uno que ya tengas).
2. Activa **Gmail API** (y **Google Drive API** si vas a bajar tablas de Drive).
3. En **Google Auth Platform → Público**, elige "Externo" y agrega tu correo en **Usuarios de prueba**.
4. En **Clientes**, crea un ID de cliente de tipo **App de escritorio**. Descarga el JSON y guárdalo como `credenciales/credenciales.json`.
5. La primera vez que envíes, se abre el navegador para dar permiso. Si Google dice "app no verificada", es normal: el proyecto es tuyo. Pulsa *Configuración avanzada* y luego *Ir a Cartero*.

El permiso queda guardado en `credenciales/token.json` y se renueva solo.

## Uso

**1. Simula** (no envía nada):

```bash
python enviar.py --datos datos/ejemplo_cotizacion.csv --plantilla plantillas/cotizacion.html --asunto "Cotización: {servicio}"
```

**2. Prueba con una sola fila**, enviada de verdad:

```bash
python enviar.py --datos datos/ejemplo_cotizacion.csv --plantilla plantillas/cotizacion.html --asunto "Cotización: {servicio}" --limite 1 --enviar
```

**3. Envía todo:**

```bash
python enviar.py --datos mis_datos.xlsx --hoja Hoja1 --plantilla plantillas/cotizacion.html --asunto "Cotización: {servicio}" --enviar
```

Antes de enviar a personas reales, haz el paso 2 hacia tu propio correo.

### Opciones

| Opción | Para qué |
|---|---|
| `--datos` / `--drive` | Archivo local `.csv` o `.xlsx`, o el nombre de un archivo en Google Drive |
| `--hoja` | Hoja del Excel |
| `--plantilla` | Archivo `.html` con marcadores `{columna}` |
| `--asunto` | Asunto; también admite `{columna}` |
| `--columna-correo` | Columna con el destinatario (por defecto `correo`) |
| `--columna-copia` | Columna con un correo en copia (CC) |
| `--columna-adjunto` | Columna con la ruta de un archivo para adjuntar |
| `--limite N` | Procesa solo las primeras N filas |
| `--pausa S` | Segundos entre correos (por defecto 2) |
| `--enviar` | Envía de verdad. Sin esto solo simula |
| `--borrador` | Con `--enviar`, deja los correos como borrador en Gmail |
| `--repetir` | Envía aunque ya se haya enviado antes |

## Plantillas

Una plantilla es un HTML con marcadores entre llaves. Cada `{columna}` se cambia por el valor de esa columna en la fila:

```html
<p>Hola <b>{contacto}</b>,</p>
<p>Les pedimos una cotización de <b>{servicio}</b> antes del {fecha_limite}.</p>
```

Los nombres de columna se pasan a minúsculas y los espacios a `_`. La columna "Fecha Limite" se usa como `{fecha_limite}`. Los valores se escapan, así que un `&` o un `<` en los datos no rompe el correo.

Hay dos de ejemplo en `plantillas/`: `ejemplo.html` y `cotizacion.html`.

## Estructura

```
cartero/
├── enviar.py              # el programa: se corre desde aquí
├── correo/
│   ├── autenticacion.py   # inicio de sesión en Google
│   ├── datos.py           # lee CSV, Excel o Drive
│   ├── plantillas.py      # rellena los marcadores
│   ├── mensaje.py         # arma y envía el correo
│   └── registro.py        # registro de envíos y log
├── plantillas/            # tus correos en HTML
├── datos/                 # tus tablas (solo los ejemplos se suben a Git)
├── credenciales/          # JSON y token de Google (nunca se suben)
├── registro/              # qué ya se envió (no se sube)
├── logs/                  # historial de ejecuciones (no se sube)
└── tests/                 # pruebas automáticas
```

## Seguridad

`credenciales/`, `registro/`, `logs/` y los datos reales están en el `.gitignore`. No los subas. Si algo se filtra, [SECURITY.md](SECURITY.md) explica qué hacer.

## Pruebas

```bash
python -m unittest discover -s tests -t .
```

Corren en GitHub Actions con Windows y Linux, en Python 3.12, 3.13 y 3.14.

## Ideas para después

- Programar envíos para una fecha y hora.
- Enviar a varias hojas de un mismo Excel en una sola corrida.
- Versión para Outlook.

¿Tienes otra idea? Abre un [issue](../../issues/new/choose).

## Créditos y licencia

Cartero parte de [py-correo-automatizado](https://github.com/paupradel/py-correo-automatizado) de Paulina Pradel. Los cambios están descritos en [NOTICE](NOTICE) y [CHANGELOG.md](CHANGELOG.md).

Licencia [Apache 2.0](LICENSE.txt). Logo creado con ChatGPT.
