"""Lectura de la tabla con los destinatarios (CSV, Excel o Google Drive)."""

import io
from pathlib import Path

import pandas as pd
from googleapiclient.http import MediaIoBaseDownload

TIPO_GOOGLE_SHEET = "application/vnd.google-apps.spreadsheet"
TIPO_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def _normalizar_columna(nombre):
    """'Nombre Proveedor ' -> 'nombre_proveedor' (así se usa en las plantillas)."""
    return str(nombre).strip().lower().replace(" ", "_")


def leer_tabla(ruta, hoja=None):
    """Devuelve la tabla como lista de diccionarios, todo como texto."""
    ruta = Path(ruta)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe el archivo de datos: {ruta}")

    if ruta.suffix.lower() == ".csv":
        tabla = pd.read_csv(ruta, dtype=str)
    elif ruta.suffix.lower() in (".xlsx", ".xlsm"):
        tabla = pd.read_excel(ruta, sheet_name=hoja or 0, dtype=str)
    else:
        raise ValueError("Solo se aceptan archivos .csv o .xlsx")

    tabla = tabla.fillna("")
    tabla.columns = [_normalizar_columna(c) for c in tabla.columns]
    return tabla.to_dict(orient="records")


def descargar_de_drive(drive, nombre, carpeta_destino="datos"):
    """Baja de Drive un archivo por nombre. Devuelve la ruta local."""
    nombre_seguro = nombre.replace("\\", "\\\\").replace("'", "\\'")
    respuesta = drive.files().list(
        q=f"name = '{nombre_seguro}' and trashed = false",
        fields="files(id, name, mimeType)",
    ).execute()
    archivos = respuesta.get("files", [])
    if not archivos:
        raise FileNotFoundError(f"No encontré '{nombre}' en tu Drive. Revisa el nombre.")

    archivo = archivos[0]
    destino = Path(carpeta_destino) / archivo["name"]

    if archivo["mimeType"] == TIPO_GOOGLE_SHEET:
        destino = destino.with_suffix(".xlsx")
        peticion = drive.files().export_media(fileId=archivo["id"], mimeType=TIPO_XLSX)
    else:
        peticion = drive.files().get_media(fileId=archivo["id"])

    memoria = io.BytesIO()
    descargador = MediaIoBaseDownload(memoria, peticion)
    terminado = False
    while not terminado:
        _, terminado = descargador.next_chunk()

    destino.parent.mkdir(exist_ok=True)
    destino.write_bytes(memoria.getvalue())
    return destino
