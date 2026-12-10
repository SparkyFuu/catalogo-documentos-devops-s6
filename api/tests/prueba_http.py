"""Prueba real por HTTP. Usar la URL del frontend, no el puerto de Flask."""
import json
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

base_url = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080").rstrip("/")


def pedir(ruta, es_json=True):
    with urlopen(base_url + ruta, timeout=5) as respuesta:
        if respuesta.status != 200:
            raise AssertionError(f"{ruta}: HTTP {respuesta.status}")
        contenido = respuesta.read().decode("utf-8")
        if es_json and "application/json" not in respuesta.headers.get("Content-Type", ""):
            raise AssertionError(f"{ruta}: se esperaba JSON")
    return json.loads(contenido) if es_json else contenido


def comprobar(condicion, mensaje):
    if not condicion:
        raise AssertionError(mensaje)


try:
    pagina = pedir("/", es_json=False)
    comprobar("Catálogo de documentos" in pagina, "No se recibió la página del catálogo")
    print("OK frontend: HTTP 200 y título correcto")

    salud = pedir("/health")
    comprobar(salud.get("estado") == "ok", "La API no está disponible")
    print("OK /health: HTTP 200, estado=ok")

    catalogo = pedir("/api/documentos")
    documentos = catalogo.get("documentos")
    comprobar(isinstance(documentos, list) and len(documentos) > 0, "Catálogo vacío o inválido")
    comprobar(catalogo.get("total") == len(documentos), "Total incoherente")
    comprobar(salud.get("documentos") == len(documentos), "El healthcheck y el catálogo no coinciden")
    campos = {"id", "titulo", "categoria", "version", "fecha_actualizacion"}
    comprobar(all(isinstance(doc, dict) and campos.issubset(doc) for doc in documentos), "Faltan campos")
    ids = [doc["id"] for doc in documentos]
    comprobar(len(ids) == len(set(ids)), "Hay identificadores repetidos")
    print(f"OK /api/documentos: {len(documentos)} documentos con los campos requeridos")

    categoria = documentos[0]["categoria"]
    filtrado = pedir("/api/documentos?" + urlencode({"categoria": categoria}))
    esperados = [doc for doc in documentos if doc["categoria"] == categoria]
    comprobar(filtrado.get("documentos") == esperados, "El filtro no devuelve los documentos esperados")
    comprobar(filtrado.get("total") == len(esperados), "Total del filtro incorrecto")
    print(f"OK filtro de categoría: {categoria}, {len(esperados)} documentos")
    print("RESULTADO: todas las comprobaciones HTTP fueron satisfactorias")
except Exception as error:
    print(f"ERROR: {error}", file=sys.stderr)
    sys.exit(1)
