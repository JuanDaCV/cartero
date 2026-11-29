"""Inicio de sesión en Google (Gmail y Drive).

La primera vez abre el navegador para pedir permiso. Después guarda un token
en credenciales/token.json y lo renueva solo.
"""

from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

CARPETA = Path("credenciales")
ARCHIVO_CLIENTE = CARPETA / "credenciales.json"  # el que se baja de Google Cloud
ARCHIVO_TOKEN = CARPETA / "token.json"           # lo crea este programa

# gmail.compose permite enviar y crear borradores.
# drive.readonly solo se usa si se pide un archivo con --drive.
PERMISOS = [
    "https://www.googleapis.com/auth/gmail.compose",
    "https://www.googleapis.com/auth/drive.readonly",
]


def _pedir_permiso_nuevo():
    if not ARCHIVO_CLIENTE.exists():
        raise FileNotFoundError(
            f"No encuentro {ARCHIVO_CLIENTE}. Baja el JSON de Google Cloud "
            "(ver README, paso 2) y guárdalo con ese nombre."
        )
    flujo = InstalledAppFlow.from_client_secrets_file(str(ARCHIVO_CLIENTE), PERMISOS)
    return flujo.run_local_server(port=0)


def obtener_credenciales():
    credenciales = None
    if ARCHIVO_TOKEN.exists():
        credenciales = Credentials.from_authorized_user_file(str(ARCHIVO_TOKEN), PERMISOS)

    if credenciales and credenciales.valid:
        return credenciales

    if credenciales and credenciales.expired and credenciales.refresh_token:
        try:
            credenciales.refresh(Request())
        except RefreshError:
            credenciales = None  # el token ya no sirve, se pide permiso otra vez
    else:
        credenciales = None

    if credenciales is None:
        credenciales = _pedir_permiso_nuevo()

    ARCHIVO_TOKEN.write_text(credenciales.to_json(), encoding="utf-8")
    return credenciales


def servicio_gmail():
    return build("gmail", "v1", credentials=obtener_credenciales())


def servicio_drive():
    return build("drive", "v3", credentials=obtener_credenciales())
