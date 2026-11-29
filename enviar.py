"""Envío de correos desde una tabla, usando Gmail.

Por defecto SOLO SIMULA: muestra qué correos saldrían y no envía nada.
Para enviar de verdad se agrega --enviar.

Ejemplos:
    python enviar.py --datos datos/ejemplo.csv --plantilla plantillas/ejemplo.html --asunto "Hola {nombre}"
    python enviar.py --datos datos/ejemplo.csv --plantilla plantillas/ejemplo.html --asunto "Hola {nombre}" --limite 1 --enviar
"""

import argparse
import logging
import re
import time
from pathlib import Path

from correo import registro
from correo.datos import leer_tabla
from correo.mensaje import construir_mensaje, enviar
from correo.plantillas import faltantes, rellenar

FORMATO_CORREO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def leer_argumentos():
    p = argparse.ArgumentParser(description="Envía correos personalizados desde una tabla.")
    origen = p.add_mutually_exclusive_group(required=True)
    origen.add_argument("--datos", help="Archivo local .csv o .xlsx")
    origen.add_argument("--drive", help="Nombre del archivo en Google Drive")
    p.add_argument("--hoja", help="Nombre de la hoja (solo Excel)")
    p.add_argument("--plantilla", required=True, help="Archivo .html con marcadores {columna}")
    p.add_argument("--asunto", required=True, help="Asunto; también admite {columna}")
    p.add_argument("--columna-correo", default="correo", help="Columna con el correo (por defecto: correo)")
    p.add_argument("--columna-copia", help="Columna con el correo en copia (opcional)")
    p.add_argument("--columna-adjunto", help="Columna con la ruta de un adjunto (opcional)")
    p.add_argument("--limite", type=int, help="Procesar solo las primeras N filas (para probar)")
    p.add_argument("--pausa", type=float, default=2.0, help="Segundos entre correos (por defecto: 2)")
    p.add_argument("--enviar", action="store_true", help="Enviar de verdad (sin esto solo simula)")
    p.add_argument("--borrador", action="store_true", help="Con --enviar: deja los correos como borrador en Gmail")
    p.add_argument("--repetir", action="store_true", help="Enviar aunque ya se haya enviado antes")
    return p.parse_args()


def cargar_filas(args):
    if args.drive:
        from correo.autenticacion import servicio_drive
        from correo.datos import descargar_de_drive

        ruta = descargar_de_drive(servicio_drive(), args.drive)
        logging.info("Archivo bajado de Drive: %s", ruta)
        return leer_tabla(ruta, args.hoja)
    return leer_tabla(args.datos, args.hoja)


def validar_columnas(filas, args, plantilla):
    """Para antes de enviar nada si falta una columna que la plantilla necesita."""
    columnas = filas[0].keys() if filas else []
    pendientes = faltantes(plantilla + args.asunto, columnas)
    obligatorias = [args.columna_correo]
    obligatorias += [c for c in (args.columna_copia, args.columna_adjunto) if c]
    pendientes += [c for c in obligatorias if c not in columnas]
    if pendientes:
        raise SystemExit(
            f"Faltan columnas en la tabla: {', '.join(sorted(set(pendientes)))}\n"
            f"Columnas que sí hay: {', '.join(columnas)}"
        )


def main():
    args = leer_argumentos()
    registro.configurar_log()

    plantilla = Path(args.plantilla).read_text(encoding="utf-8")
    filas = cargar_filas(args)
    if not filas:
        raise SystemExit("La tabla no tiene filas.")
    validar_columnas(filas, args, plantilla)

    gmail = None
    if args.enviar:
        from correo.autenticacion import servicio_gmail

        gmail = servicio_gmail()
    else:
        logging.info("MODO SIMULACIÓN: no se envía nada. Usa --enviar para enviar de verdad.")

    enviados_antes = registro.cargar_enviados()
    contadores = {"enviados": 0, "omitidos": 0, "errores": 0}

    for numero, fila in enumerate(filas[: args.limite], start=1):
        destinatario = fila[args.columna_correo].strip()
        asunto = rellenar(args.asunto, fila, escapar_html=False)

        if not FORMATO_CORREO.match(destinatario):
            logging.warning("Fila %d: correo no válido '%s', se omite", numero, destinatario)
            contadores["omitidos"] += 1
            continue
        if not args.repetir and registro.clave(destinatario, asunto) in enviados_antes:
            logging.info("Fila %d: ya se envió a %s, se omite", numero, destinatario)
            contadores["omitidos"] += 1
            continue

        try:
            copia = fila[args.columna_copia].strip() if args.columna_copia else None
            adjunto = fila[args.columna_adjunto].strip() if args.columna_adjunto else ""
            mensaje = construir_mensaje(
                destinatario, asunto, rellenar(plantilla, fila),
                copia=copia or None, adjuntos=[adjunto] if adjunto else [],
            )
            if not args.enviar:
                logging.info("Fila %d: [simulado] para %s | %s", numero, destinatario, asunto)
                contadores["enviados"] += 1
                continue

            enviar(gmail, mensaje, como_borrador=args.borrador)
            estado = "borrador" if args.borrador else "enviado"
            registro.anotar(destinatario, asunto, estado)
            logging.info("Fila %d: %s para %s | %s", numero, estado, destinatario, asunto)
            contadores["enviados"] += 1
            time.sleep(args.pausa)
        except Exception as error:  # una fila con problema no frena las demás
            logging.error("Fila %d (%s): %s", numero, destinatario, error)
            contadores["errores"] += 1

    logging.info(
        "Resumen: %d %s, %d omitidos, %d con error",
        contadores["enviados"], "procesados" if not args.enviar else "enviados",
        contadores["omitidos"], contadores["errores"],
    )


if __name__ == "__main__":
    main()
