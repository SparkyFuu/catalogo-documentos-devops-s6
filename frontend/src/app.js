const tabla = document.querySelector("#documentos");
const selector = document.querySelector("#categoria");
const estado = document.querySelector("#estado");
const resumen = document.querySelector("#resumen");
const boton = document.querySelector("#actualizar");
const ultimaConsulta = document.querySelector("#ultima-consulta");

async function obtenerJSON(ruta) {
  const respuesta = await fetch(ruta, { cache: "no-store" });
  if (!respuesta.ok) throw new Error(`HTTP ${respuesta.status}`);
  return respuesta.json();
}

function mostrarMensaje(mensaje) {
  tabla.replaceChildren();
  const fila = document.createElement("tr");
  const celda = document.createElement("td");
  celda.colSpan = 4;
  celda.textContent = mensaje;
  fila.appendChild(celda);
  tabla.appendChild(fila);
}

function mostrarDocumentos(documentos) {
  tabla.replaceChildren();
  if (documentos.length === 0) {
    mostrarMensaje("No hay documentos para esta categoría.");
    return;
  }
  for (const documento of documentos) {
    const fila = document.createElement("tr");
    for (const campo of ["titulo", "categoria", "version", "fecha_actualizacion"]) {
      const celda = document.createElement("td");
      celda.textContent = documento[campo];
      fila.appendChild(celda);
    }
    tabla.appendChild(fila);
  }
}

async function cargarCatalogo(actualizarCategorias = false) {
  selector.disabled = true;
  boton.disabled = true;
  try {
    const categoriaActual = selector.value;
    const ruta = actualizarCategorias ? "/api/documentos" :
      `/api/documentos?categoria=${encodeURIComponent(categoriaActual)}`;
    const [salud, catalogo] = await Promise.all([
      obtenerJSON("/health"), obtenerJSON(ruta)
    ]);
    if (salud.estado !== "ok" || !Array.isArray(catalogo.documentos)) {
      throw new Error("Respuesta no válida");
    }
    let documentos = catalogo.documentos;
    if (actualizarCategorias) {
      selector.replaceChildren(new Option("Todas las categorías", ""));
      const categorias = [...new Set(documentos.map(doc => doc.categoria))].sort();
      for (const categoria of categorias) selector.add(new Option(categoria, categoria));
      if (categorias.includes(categoriaActual)) selector.value = categoriaActual;
      if (selector.value) documentos = documentos.filter(doc => doc.categoria === selector.value);
    }
    mostrarDocumentos(documentos);
    resumen.textContent = `${documentos.length} documentos encontrados`;
    estado.className = "estado correcto";
    estado.textContent = "API disponible. Catálogo conectado.";
    ultimaConsulta.textContent = `Última consulta: ${new Date().toLocaleTimeString("es-CL")}`;
    selector.disabled = false;
  } catch (error) {
    estado.className = "estado error";
    estado.textContent = "No fue posible conectar con la API.";
    resumen.textContent = "Catálogo no disponible";
    ultimaConsulta.textContent = "";
    mostrarMensaje("Revisa el estado de los servicios e intenta actualizar.");
    console.error("Error al consultar el catálogo:", error.message);
  } finally {
    boton.disabled = false;
  }
}

selector.addEventListener("change", () => cargarCatalogo());
boton.addEventListener("click", () => cargarCatalogo(true));
cargarCatalogo(true);
