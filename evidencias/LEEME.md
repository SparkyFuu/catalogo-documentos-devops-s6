# Evidencias de verificación

Los registros locales de la tabla siguiente contienen salidas reales de pruebas realizadas el 9 de diciembre de 2026. Las ejecuciones de GitHub Actions identificadas más abajo corresponden al 10 de diciembre de 2026.

| Archivo | Alcance |
| --- | --- |
| `pruebas_unitarias.txt` | Seis pruebas de Flask con resultado correcto. |
| `validacion_compose.txt` | Docker CLI 28.0.1, Compose 2.39.4 y comando `docker compose config` exitoso. Incluye la limitación del daemon. |
| `integracion_nginx_local.txt` | Nginx 1.28.0, Gunicorn 23.0.0 y Flask 3.1.2, ejecutados fuera de Docker. Prueba HTTP correcta y cierre de los procesos. |
| `nginx_accesos_local.txt` y `gunicorn_local.txt` | Logs de los dos procesos durante la integración local. |

Para la prueba local se adaptó una copia temporal de la configuración de Nginx a `127.0.0.1:5000`. El archivo `config/nginx.conf` entregado conserva `api:5000`, como requiere Compose. La validación declarativa no necesita un daemon, pero construir y ejecutar contenedores sí.

## Repositorio y ejecuciones de Actions

El proyecto está publicado en [SparkyFuu/catalogo-documentos-devops-s6](https://github.com/SparkyFuu/catalogo-documentos-devops-s6), rama `main`. El historial remoto verificable corresponde a los commits de ese repositorio. Las pruebas locales descritas arriba son antecedentes separados.

La [ejecución 48577850044](https://github.com/SparkyFuu/catalogo-documentos-devops-s6/actions/runs/48577850044) terminó **correctamente** y corresponde al commit `868b68d517bc6adcb176c1027ffd5bf6f6a141ce`, con `actions/checkout@v7.0.1`. Duró 33 segundos en total, con un job de 29 segundos. La construcción duró 9 segundos; las seis pruebas unitarias pasaron y `unittest` informó 0,036 segundos, mientras que el paso completo de CI duró 1 segundo; el inicio y la espera de salud terminaron en 11 segundos. Las pruebas HTTP comprobaron frontend y `/health` con estado 200, seis documentos y dos resultados del filtro. Ambos servicios estuvieron `healthy`; el deploy simulado, la detención y el post-checkout terminaron correctamente. El resumen no mostró anotaciones. El registro de esta ejecución se conserva en `actions_run2.txt`.

La [primera ejecución verificada, 48576822503](https://github.com/SparkyFuu/catalogo-documentos-devops-s6/actions/runs/48576822503), también terminó correctamente sobre el commit `6fc271a1c65765b89b5dbbd714651327d4e403ff`. Se conserva como antecedente en `actions_run1.txt`. Mostraba una advertencia sobre Node 20 en `actions/checkout@v4`; la actualización a `v7.0.1` con Node 24 quedó validada en la segunda ejecución.

Los registros y las capturas deben identificarse con la ejecución a la que pertenecen. Los estados posteriores se pueden consultar en [Actions del proyecto](https://github.com/SparkyFuu/catalogo-documentos-devops-s6/actions).

## Capturas y registro de referencia

| Archivo | Ejecución | Qué permite revisar |
| --- | --- | --- |
| `actions_resumen_inicial.jpg` | Run 1 | Resultado general satisfactorio de la primera versión. |
| `actions_etapas.jpg` | Run 1 | Etapas ejecutadas y sus tiempos. |
| `actions_pruebas_unitarias.jpg` | Run 1 | Seis pruebas unitarias correctas. |
| `actions_integracion_salud.jpg` | Run 1 | Respuestas HTTP y estado saludable de ambos servicios. |
| `actions_resumen_final.jpg` | Run 2 | Resultado satisfactorio de la versión con checkout actualizado. |
| `actions_detencion_run2.jpg` | Run 2 | Paso de detención del entorno de pruebas. |
| `actions_run2.txt` | Run 2 | Registro textual de validación, construcción, pruebas, salud y cierre. |

## Verificaciones pendientes en el computador personal

1. Vista de la estructura completa en el editor y de los archivos Dockerfile/Compose.
2. `docker compose up -d --build`, servicios `healthy` en `docker compose ps` y aplicación en `http://localhost:8080` con Docker Desktop.
3. Filtro por categoría, petición de frontend a `http://api:5000/health` y logs de ambos servicios.
4. `docker compose down` seguido de `docker compose ps -a`, sin servicios del proyecto activos.

Las dos ejecuciones satisfactorias de Actions acreditan la integración en el runner de GitHub. Ese resultado no reemplaza las evidencias del computador personal; los registros locales anteriores tampoco se presentan como capturas de Docker Desktop ni de GitHub.
