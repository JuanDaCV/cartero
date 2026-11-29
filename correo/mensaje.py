"""Armado y envío de un correo con la API de Gmail."""

import base64
import mimetypes
import time
from email.message import EmailMessage
from pathlib import Path

from googleapiclient.errors import HttpError

from .plantillas import html_a_texto

REINTENTOS = 3
ERRORES_TEMPORALES = {429, 500, 502, 503, 504}


def construir_mensaje(destinatario, asunto, cuerpo_html, copia=None, adjuntos=()):
    mensaje = EmailMessage()
    mensaje["To"] = destinatario
    mensaje["Subject"] = asunto
    if copia:
        mensaje["Cc"] = copia

    mensaje.set_content(html_a_texto(cuerpo_html))
    mensaje.add_alternative(cuerpo_html, subtype="html")

    for ruta in adjuntos:
        ruta = Path(ruta)
        if not ruta.exists():
            raise FileNotFoundError(f"No existe el adjunto: {ruta}")
        tipo, _ = mimetypes.guess_type(ruta.name)
        principal, secundario = (tipo or "application/octet-stream").split("/", 1)
        mensaje.add_attachment(
            ruta.read_bytes(), maintype=principal, subtype=secundario, filename=ruta.name
        )
    return mensaje


def _a_base64(mensaje):
    return base64.urlsafe_b64encode(mensaje.as_bytes()).decode()


def enviar(gmail, mensaje, como_borrador=False):
    """Envía el correo (o lo deja como borrador). Reintenta si Google está ocupado."""
    cuerpo = {"raw": _a_base64(mensaje)}
    for intento in range(1, REINTENTOS + 1):
        try:
            if como_borrador:
                return gmail.users().drafts().create(
                    userId="me", body={"message": cuerpo}
                ).execute()
            return gmail.users().messages().send(userId="me", body=cuerpo).execute()
        except HttpError as error:
            if error.resp.status in ERRORES_TEMPORALES and intento < REINTENTOS:
                time.sleep(2 ** intento)
                continue
            raise
