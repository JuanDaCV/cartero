"""Registro de lo ya enviado, para no mandar el mismo correo dos veces."""

import csv
import logging
from datetime import datetime
from pathlib import Path

ARCHIVO = Path("registro") / "enviados.csv"
LOG = Path("logs") / "envios.log"


def configurar_log():
    LOG.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()],
    )


def _clave(destinatario, asunto):
    return (destinatario.strip().lower(), asunto.strip())


def cargar_enviados():
    if not ARCHIVO.exists():
        return set()
    with ARCHIVO.open(newline="", encoding="utf-8") as f:
        return {_clave(fila["destinatario"], fila["asunto"]) for fila in csv.DictReader(f)}


def anotar(destinatario, asunto, estado="enviado"):
    ARCHIVO.parent.mkdir(exist_ok=True)
    es_nuevo = not ARCHIVO.exists()
    with ARCHIVO.open("a", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        if es_nuevo:
            escritor.writerow(["fecha", "destinatario", "asunto", "estado"])
        escritor.writerow([datetime.now().isoformat(timespec="seconds"), destinatario, asunto, estado])


def clave(destinatario, asunto):
    return _clave(destinatario, asunto)
