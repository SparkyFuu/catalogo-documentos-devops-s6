"""Pruebas de las respuestas de Flask, sin depender de Docker."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.app import app


class PruebasCatalogo(unittest.TestCase):
    def setUp(self):
        self.directorio = tempfile.TemporaryDirectory()
        self.archivo = Path(self.directorio.name) / "documentos.json"
        self.documentos = [
            {"id": 1, "titulo": "Procedimiento de compras", "categoria": "Administración",
             "version": "1.0", "fecha_actualizacion": "2026-12-01"},
            {"id": 2, "titulo": "Guía de vacaciones", "categoria": "Recursos Humanos",
             "version": "1.1", "fecha_actualizacion": "2026-12-02"},
        ]
        self.archivo.write_text(json.dumps(self.documentos), encoding="utf-8")
        self.config_original = app.config["DATA_FILE"]
        app.config.update(TESTING=True, DATA_FILE=str(self.archivo))
        self.cliente = app.test_client()

    def tearDown(self):
        app.config["DATA_FILE"] = self.config_original
        self.directorio.cleanup()

    def test_health_disponible(self):
        respuesta = self.cliente.get("/health")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json["estado"], "ok")
        self.assertEqual(respuesta.json["documentos"], 2)

    def test_catalogo_completo(self):
        respuesta = self.cliente.get("/api/documentos")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json["total"], 2)
        self.assertEqual(respuesta.json["documentos"], self.documentos)

    def test_filtro_por_categoria(self):
        respuesta = self.cliente.get("/api/documentos", query_string={"categoria": "administración"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json["total"], 1)
        self.assertEqual(respuesta.json["documentos"][0]["id"], 1)

    def test_categoria_sin_resultados(self):
        respuesta = self.cliente.get("/api/documentos", query_string={"categoria": "No existe"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json, {"documentos": [], "total": 0})

    def test_catalogo_no_disponible(self):
        self.archivo.unlink()
        with self.assertLogs(app.logger, level="ERROR"):
            respuesta = self.cliente.get("/health")
        self.assertEqual(respuesta.status_code, 503)
        self.assertEqual(respuesta.json["estado"], "error")
        with self.assertLogs(app.logger, level="ERROR"):
            respuesta = self.cliente.get("/api/documentos")
        self.assertEqual(respuesta.status_code, 503)
        self.assertIn("error", respuesta.json)

    def test_catalogo_mal_formado(self):
        self.archivo.write_text("{json incompleto", encoding="utf-8")
        with self.assertLogs(app.logger, level="ERROR"):
            respuesta = self.cliente.get("/health")
        self.assertEqual(respuesta.status_code, 503)


if __name__ == "__main__":
    unittest.main()
