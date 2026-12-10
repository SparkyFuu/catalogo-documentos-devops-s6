"""API local de un catálogo de documentos ficticios."""
import json
import os
from pathlib import Path

from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False
app.config["APP_NAME"] = os.getenv("APP_NAME", "Catalogo administrativo de ejemplo")
app.config["DATA_FILE"] = os.getenv(
    "DATA_FILE", str(Path(__file__).resolve().parents[2] / "config" / "documentos.json")
)


def cargar_documentos():
    with open(app.config["DATA_FILE"], encoding="utf-8") as archivo:
        documentos = json.load(archivo)
    if not isinstance(documentos, list) or not documentos:
        raise ValueError("El catálogo debe ser una lista con documentos")
    campos = {"id", "titulo", "categoria", "version", "fecha_actualizacion"}
    for documento in documentos:
        if not isinstance(documento, dict) or not campos.issubset(documento):
            raise ValueError("Hay un documento incompleto")
    return documentos


@app.get("/health")
def health():
    try:
        documentos = cargar_documentos()
    except (OSError, ValueError):
        app.logger.exception("No se pudo leer el catálogo")
        return jsonify(estado="error", servicio=app.config["APP_NAME"]), 503
    return jsonify(estado="ok", servicio=app.config["APP_NAME"], documentos=len(documentos))


@app.get("/api/documentos")
def listar_documentos():
    try:
        documentos = cargar_documentos()
    except (OSError, ValueError):
        app.logger.exception("No se pudo leer el catálogo")
        return jsonify(error="No se pudo cargar el catálogo"), 503
    categoria = request.args.get("categoria", "").strip()
    if categoria:
        documentos = [
            documento for documento in documentos
            if documento["categoria"].casefold() == categoria.casefold()
        ]
    return jsonify(documentos=documentos, total=len(documentos))


if __name__ == "__main__":
    # Solo se usa para la práctica local. El modo de depuración está desactivado.
    app.run(host="0.0.0.0", port=5000, debug=False)
