"""Plantillas HTML con marcadores {columna}.

Ejemplo: "Hola {nombre}" se llena con la columna "nombre" de cada fila.
"""

import html
import re

MARCADOR = re.compile(r"\{(\w+)\}")


def columnas_usadas(texto):
    """Nombres de columna que aparecen en el texto como {columna}."""
    return set(MARCADOR.findall(texto))


def rellenar(texto, fila, escapar_html=True):
    """Cambia cada {columna} por el valor de la fila.

    En el cuerpo HTML se escapan los valores (&, <, >) para que un dato
    raro no rompa el correo. En el asunto no hace falta.
    """

    def reemplazo(coincidencia):
        valor = str(fila[coincidencia.group(1)])
        return html.escape(valor) if escapar_html else valor

    return MARCADOR.sub(reemplazo, texto)


def faltantes(texto, columnas_disponibles):
    """Columnas que la plantilla pide y la tabla no tiene."""
    return sorted(columnas_usadas(texto) - set(columnas_disponibles))


def html_a_texto(contenido_html):
    """Versión en texto plano del correo, para clientes que no muestran HTML."""
    sin_estilos = re.sub(r"(?is)<(style|head).*?</\1>", "", contenido_html)
    con_saltos = re.sub(r"(?i)<br\s*/?>|</p>|</tr>|</h\d>", "\n", sin_estilos)
    sin_etiquetas = re.sub(r"<[^>]+>", "", con_saltos)
    lineas = [linea.strip() for linea in html.unescape(sin_etiquetas).splitlines()]
    return "\n".join(l for l in lineas if l)
