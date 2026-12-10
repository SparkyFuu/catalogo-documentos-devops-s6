# Catálogo de documentos — DevOps, semana 6

**Autor:** Alejandro Valenzuela  
**Asignatura:** DevOps (DEVPS1301), Unidad 2

La aplicación presenta un catálogo simulado de una unidad administrativa. Permite revisar el título, categoría, versión y fecha de actualización de seis documentos, filtrar por categoría y consultar si la API está disponible. Los datos son ficticios; no se cargan documentos reales ni se utilizan cuentas o contraseñas.

## 1. Arquitectura y archivos

El navegador accede a `http://localhost:8080`. Nginx sirve la interfaz y reenvía `/api/documentos` y `/health` a `http://api:5000`, usando el nombre del servicio dentro de la red `red_catalogo`. La API devuelve JSON desde `config/documentos.json`. El puerto 5000 no se publica en el computador.

| Archivo o carpeta | Función |
| --- | --- |
| `frontend/src/` | Interfaz HTML, CSS y JavaScript. |
| `frontend/Dockerfile` | Construcción del servicio Nginx. |
| `api/src/app.py` | API Flask y lectura del catálogo. |
| `api/tests/test_api.py` | Pruebas unitarias de la API. |
| `api/tests/prueba_http.py` | Pruebas HTTP pasando por el frontend. |
| `api/requirements.txt` | Versiones de Flask y Gunicorn. |
| `api/Dockerfile` | Construcción de la API con un usuario sin privilegios. |
| `config/nginx.conf` | Proxy de Nginx hacia `api:5000`. |
| `config/documentos.json` | Seis documentos ficticios, en tres categorías. |
| `compose.yaml` | Servicios, red, volumen, variables y healthchecks. |
| `.github/workflows/ci-pipeline.yml` | Validación, construcción, pruebas y deploy simulado. |
| `.env.example` | Configuración de ejemplo sin información sensible. |
| `.gitignore` y `.dockerignore` | Exclusiones de Git y del contexto de construcción. |
| `evidencias/` | Carpeta reservada para las capturas de ejecución. |

Se utiliza `compose.yaml`, como solicita el texto de la tarea, aunque la imagen de referencia muestra el nombre anterior `docker-compose.yml`. No se necesitan ambos archivos.

## 2. Requisitos

- Docker Desktop iniciado, con contenedores Linux y Docker Compose v2.
- Git y una cuenta de GitHub para publicar el repositorio y ejecutar Actions.
- Editor de código y navegador.
- Puerto local 8080 disponible y conexión a Internet para descargar las imágenes.

La primera construcción descarga `nginx:alpine`, `python:3.12-slim` y las dependencias de Python. No hace falta instalar Python en el computador para ejecutar los servicios o las pruebas desde los contenedores.

## 3. Configuración y arranque local

Descargar o clonar el proyecto y abrir una terminal en la carpeta que contiene `compose.yaml`.

Crear la configuración local. En PowerShell:

```powershell
Copy-Item .env.example .env
```

En CMD:

```cmd
copy .env.example .env
```

En macOS, Linux o Git Bash:

```bash
cp .env.example .env
```

Después, los siguientes comandos son iguales en las tres alternativas:

```bash
docker --version
docker compose version
docker compose config
docker compose up -d --build
docker compose ps
```

`docker compose config` debe terminar sin errores y mostrar los dos servicios. Esperar a que `api` y `frontend` indiquen `healthy` en `docker compose ps`. Nginx depende de que la API supere su comprobación de salud inicial. Abrir **http://localhost:8080** en el navegador: deben aparecer seis documentos, tres categorías y el estado de la API.

El único puerto publicado es `127.0.0.1:8080:80`: corresponde al mapeo 8080:80 de la tarea, limitado al computador personal. `expose: 5000` describe el puerto interno de la API y no lo publica en el equipo anfitrión.

## 4. Pruebas y comunicación entre servicios

### Pruebas unitarias

Con las imágenes construidas:

```bash
docker compose run --rm --no-deps api python -m unittest discover -s tests -v
```

Las seis pruebas verifican salud, catálogo completo, filtro de categoría, categoría sin resultados, archivo ausente y JSON mal formado. Se usan datos temporales para no modificar el catálogo del proyecto. Una prueba que valida un error 503 se considera correcta cuando la API responde precisamente con ese error controlado.

### Prueba HTTP del conjunto

Con ambos servicios iniciados:

```bash
docker compose exec api python tests/prueba_http.py http://frontend
```

Esta prueba llama a Nginx desde la red de Compose; Nginx reenvía las consultas a la API. Comprueba el HTML, `/health`, el catálogo, los campos, los identificadores y un filtro de categoría. No basta con recibir HTTP 200: también se revisa el contenido devuelto.

Para verificar además el acceso publicado desde el computador, abrir estas direcciones en el navegador:

- `http://localhost:8080/`
- `http://localhost:8080/health`
- `http://localhost:8080/api/documentos`
- `http://localhost:8080/api/documentos?categoria=Operaciones`

En PowerShell también se puede usar:

```powershell
curl.exe -f http://localhost:8080/health
curl.exe -f http://localhost:8080/api/documentos
```

En macOS, Linux o Git Bash se utiliza `curl -f` con las mismas direcciones.

Si se dispone de Python 3 instalado, la prueba HTTP también se puede ejecutar desde el computador con `python api/tests/prueba_http.py http://localhost:8080` (en Windows puede ser `py` y en macOS/Linux, `python3`). El pipeline usa esta alternativa desde el runner de GitHub.

## 5. Logs, salud y detención

```bash
docker compose ps
docker compose logs --tail=50 api
docker compose logs --tail=50 frontend
docker compose exec frontend wget -qO- http://api:5000/health
docker compose down
docker compose ps -a
```

El comando `wget` confirma que el frontend puede resolver el nombre `api` y consultar su puerto interno. Los logs de Gunicorn y Nginx permiten revisar las solicitudes y sus códigos de respuesta. El último `ps -a` debe quedar sin servicios de este proyecto después de `down`.

El healthcheck de la API consulta su propio `/health`; el del frontend pasa por Nginx hacia la API. Por eso se utiliza `127.0.0.1` dentro de cada healthcheck, pero nunca como destino de la comunicación entre contenedores. La política `unless-stopped` puede reiniciar un contenedor cuyo proceso termina; un estado `unhealthy` por sí solo no dispara ese reinicio.

## 6. Repositorio y pipeline de GitHub Actions

El código está publicado en la rama `main` del repositorio [SparkyFuu/catalogo-documentos-devops-s6](https://github.com/SparkyFuu/catalogo-documentos-devops-s6). El historial verificable es el que aparece en la pestaña de commits de ese repositorio; los registros de pruebas locales anteriores se conservan como antecedentes y no representan commits remotos adicionales.

Para obtener una copia del proyecto publicado:

```bash
git clone https://github.com/SparkyFuu/catalogo-documentos-devops-s6.git
cd catalogo-documentos-devops-s6
```

Luego se siguen las instrucciones de configuración y ejecución local de las secciones 3 a 5. Para comprobar la versión de una copia con historial Git, usar `git rev-parse HEAD` y contrastarla con GitHub. La entrega en ZIP se prepara a partir de los archivos publicados; el historial remoto completo se consulta mediante el clon.

Antes de publicar nuevos cambios, revisar que `.env` no esté incluido:

```bash
git status
git check-ignore .env
git ls-files .env
```

`check-ignore` debe mostrar `.env` y `git ls-files .env` no debe mostrar archivos. Si el archivo ya estaba versionado, quitarlo del índice con `git rm --cached .env`, revisar su contenido y cambiar cualquier credencial real expuesta antes de publicar. Para cambios posteriores, usar una rama de trabajo y un pull request hacia `main`.

El archivo `.github/workflows/ci-pipeline.yml` se activa con `push` y `pull_request` hacia `main`. También permite ejecución manual desde Actions. Ejecuta:

1. Checkout y copia de las variables ficticias.
2. Validación mediante `docker compose config`.
3. Construcción de las dos imágenes.
4. Pruebas unitarias de Flask.
5. Inicio del entorno de pruebas y espera de healthchecks.
6. Pruebas HTTP por `http://localhost:8080`.
7. Revisión del estado y deploy simulado, que **solo imprime** el comando local `docker compose up -d --build`.
8. Logs y limpieza de los contenedores, incluso si una prueba falla.

### Ejecuciones verificadas

El estado de las ejecuciones se consulta en [GitHub Actions del proyecto](https://github.com/SparkyFuu/catalogo-documentos-devops-s6/actions).

La [ejecución verificada con checkout actualizado, 48577850044](https://github.com/SparkyFuu/catalogo-documentos-devops-s6/actions/runs/48577850044), terminó **correctamente** y corresponde al commit `868b68d517bc6adcb176c1027ffd5bf6f6a141ce`. Se identifica como evidencia de esa versión; los commits posteriores de documentación pueden generar nuevas ejecuciones.

- Duración total: 33 segundos; job: 29 segundos.
- Construcción de las imágenes: correcta, en 9 segundos.
- Pruebas unitarias: seis casos correctos; `unittest` informó 0,036 segundos y el paso completo de CI duró 1 segundo.
- Inicio y espera de healthchecks: correctos, en 11 segundos.
- Pruebas HTTP: frontend y `/health` con HTTP 200, seis documentos y dos resultados al filtrar la categoría de prueba.
- Ambos servicios alcanzaron el estado `healthy`; el deploy simulado, la detención y el cierre automático del checkout terminaron correctamente.

La [primera ejecución, 48576822503](https://github.com/SparkyFuu/catalogo-documentos-devops-s6/actions/runs/48576822503), también fue satisfactoria, pero mostraba una advertencia sobre Node 20 en `actions/checkout@v4`. El workflow se actualizó a `actions/checkout@v7.0.1`, que utiliza Node 24. La segunda ejecución validó el cambio y su resumen no mostró anotaciones. Referencia: [release oficial de checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1).

El entorno temporal del runner se levanta para probar la integración. La etapa de deploy no despliega en un servidor externo. La ejecución satisfactoria en GitHub no reemplaza la comprobación y las capturas de Docker Desktop en el computador personal, que siguen pendientes.

## 7. Configuración y seguridad

- `.env.example` contiene únicamente un nombre ficticio del servicio. El proyecto no requiere secretos.
- `.env` queda excluido de Git y del contexto de construcción. No adjuntar archivos reales de configuración a las evidencias.
- Si se incorporaran credenciales en otra versión, se deben proporcionar mediante variables de entorno o secretos del entorno; no escribirlas en el código o en el workflow.
- La API no expone el puerto 5000 al anfitrión y se ejecuta con `appuser`, sin privilegios de administrador.
- El archivo JSON se monta como volumen de solo lectura. Los cambios se realizan en el archivo versionado del proyecto, no desde la API.
- Nginx y Flask comparten una red propia. No se necesitan bases de datos ni servicios externos.
- El workflow utiliza `contents: read` y no publica imágenes ni tiene permisos de escritura.

Como mejoras posteriores se puede agregar un escaneo de imágenes, fijar los digest de las imágenes base y establecer revisión obligatoria de pull requests. El escaneo no forma parte de esta implementación.

## 8. Errores que conviene revisar

| Problema | Causa posible y corrección |
| --- | --- |
| Nginx responde 502 | Revisar que `proxy_pass` apunte a `http://api:5000`, que Flask escuche en `0.0.0.0:5000` y que ambos servicios compartan la red. `localhost:5000` en Nginx apuntaría al contenedor equivocado. |
| `/api/documentos` responde 404 | Conservar la ruta usando `proxy_pass http://api:5000;` sin una barra final que sustituya `/api/`. |
| No inicia el frontend | Confirmar que el puerto 8080 esté libre y que la API esté `healthy`. Detener solo el proceso que ocupe ese puerto si corresponde. |
| Healthcheck con error 503 | Revisar que `config/documentos.json` exista, sea JSON válido y contenga la lista de documentos con los campos requeridos. |
| El workflow no aparece | Revisar ruta y extensión del archivo y que el push sea a `main` o que el pull request tenga `main` como destino. |
| Compose no reconoce `--wait` | Actualizar Docker Desktop/Compose v2. El pipeline necesita esta opción para esperar los healthchecks. |

## 9. Estado de las evidencias

La carpeta `evidencias/` conserva registros de las verificaciones locales previas: seis pruebas unitarias satisfactorias, validación real de `docker compose config` y prueba HTTP con Nginx, Gunicorn y Flask como procesos locales. `LEEME.md` describe su alcance. El repositorio y la ejecución de GitHub Actions se pueden consultar mediante los enlaces de la sección 6.

Las dos ejecuciones de Actions fueron satisfactorias; la segunda validó también la actualización de checkout y está identificada en la sección 6. Los registros `actions_run1.txt` y `actions_run2.txt` conservan la evidencia de esas ejecuciones. **Continúan pendientes las capturas del editor, Docker Desktop, el navegador y la verificación de los contenedores en el computador personal.** La prueba local anterior de Nginx utilizó una configuración temporal adaptada a procesos del mismo equipo; no se presenta como una prueba de la red de Docker.

## Fuentes técnicas

- Docker: [Compose file reference](https://docs.docker.com/reference/compose-file/).
- Docker: [Control startup and shutdown order](https://docs.docker.com/compose/how-tos/startup-order/).
- Nginx: [proxy_pass](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass).
- Flask: [Testing Flask applications](https://flask.palletsprojects.com/en/stable/testing/).
- GitHub: [Workflow syntax for GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).
