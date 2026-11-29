"""Pruebas sin internet y sin cuenta de Google: python -m unittest"""

import unittest

from correo.mensaje import construir_mensaje
from correo.plantillas import faltantes, html_a_texto, rellenar


class PruebasPlantillas(unittest.TestCase):
    def test_rellena_y_escapa(self):
        self.assertEqual(rellenar("Hola {nombre}", {"nombre": "A & B"}), "Hola A &amp; B")

    def test_asunto_no_escapa(self):
        self.assertEqual(rellenar("{x}", {"x": "A & B"}, escapar_html=False), "A & B")

    def test_css_no_se_toca(self):
        css = "<style>p {color: red}</style>{nombre}"
        self.assertEqual(rellenar(css, {"nombre": "Ana"}), "<style>p {color: red}</style>Ana")

    def test_columnas_faltantes(self):
        self.assertEqual(faltantes("{a} {b}", ["a"]), ["b"])

    def test_texto_plano(self):
        self.assertEqual(html_a_texto("<p>Hola</p><p>Chao</p>"), "Hola\nChao")


class PruebasMensaje(unittest.TestCase):
    def test_tiene_texto_y_html(self):
        m = construir_mensaje("a@b.com", "Asunto con ñ", "<p>Hola</p>")
        tipos = [p.get_content_type() for p in m.walk()]
        self.assertIn("text/plain", tipos)
        self.assertIn("text/html", tipos)

    def test_adjunto_inexistente(self):
        with self.assertRaises(FileNotFoundError):
            construir_mensaje("a@b.com", "x", "<p>x</p>", adjuntos=["no_existe.pdf"])


if __name__ == "__main__":
    unittest.main()
