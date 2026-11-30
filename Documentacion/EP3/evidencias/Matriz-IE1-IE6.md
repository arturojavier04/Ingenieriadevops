# Matriz de evidencias de EP3

Los resultados **locales** proceden de las etapas 2 a 6 sobre la rama de trabajo. Las ejecuciones **históricas** corresponden al workflow publicado antes de estos cambios. El [índice histórico](README.md) enlaza las 20 capturas conservadas. Los nombres de la última columna son sugerencias para capturas pendientes.

| IE | Evidencia y comando o método | Resultado observado | Contexto y estado | Captura |
| --- | --- | --- | --- | --- |
| IE1 | API y Actuator mediante `curl.exe` a `/api/productos`, `/actuator/health`, `/actuator/info` y `/actuator/prometheus` | HTTP 200 en los cuatro. Health `UP` y métricas expuestas | Local · verificada | Pendiente: `monitoreo/08-actuator-health.png`, `monitoreo/09-actuator-prometheus.png` |
| IE1 | Prometheus `/targets` y dashboard operacional. Consulta `up{job="ms-producto"}` | Dos targets `UP`. Dashboard con CPU, heap, HTTP y errores | Local · verificada | [Dashboard histórico](monitoreo/05-dashboard-operacional-grafana.png). Pendiente: `monitoreo/10-targets-up.png`, `monitoreo/11-dashboard-operacional-actual.png` |
| IE1 | GET de listado y consulta Loki por servicio | Entrada `Obteniendo todos los productos` recibida y dashboard de logs aprovisionado | Local · verificada | Pendiente: `monitoreo/12-dashboard-logs.png` |
| IE1 | GET de producto inexistente y filtro LogQL por nivel `ERROR` | HTTP 404 en la operación. Error correlacionado dentro de la ventana de la solicitud y API en 200 antes y después | Local · verificada en Etapa 3 | Pendiente: `monitoreo/13-http404-loki.png` |
| IE2 | Kubernetes, despliegue, trazabilidad y observabilidad cloud | Evidencia por aportar con el trabajo del compañero | Pendiente de integración | Pendiente de evidencia del compañero |
| IE3 | Dashboard CI/CD y PromQL de duración e identidad | Ejecución #45, intento 1, ID 46298630389, SHA `0b95629ff3a0e57d3218559c1398a52a423471a3`. Workflow 155 s, job Docker 71 s | Consulta local de datos históricos de GitHub · verificada | [Dashboard anterior](monitoreo/06-dashboard-metricas-cicd.png) y [PromQL anterior](monitoreo/07-consultas-prometheus-cicd.png). Pendiente: `monitoreo/14-dashboard-cicd-actual.png`, `monitoreo/15-promql-cicd-actual.png` |
| IE3 | PromQL de CPU y heap del dashboard operacional | Recursos con muestras de Micrometer y paneles aprovisionados | Local · verificada | [Dashboard histórico](monitoreo/05-dashboard-operacional-grafana.png). Pendiente: `monitoreo/11-dashboard-operacional-actual.png` |
| IE3 | `scripts/ci_metrics.py`, pruebas Python y lectura de artefactos | Temporización y lectura validadas con respuestas controladas. Generador local leyó 170/179 líneas. ZIP anónimo devolvió 401. Métricas remotas de despliegue efectivo y cobertura sin serie | Local · pruebas controladas verificadas. Ejecución nueva pendiente y descarga bloqueada por autorización | Pendientes: `pipeline/04-artefactos-intento-remoto.png`, `monitoreo/16-cicd-artefactos-remotos.png` |
| IE4 | [Arquitectura](../01-Arquitectura.md), [guía](../05-Reproduccion-local.md), [pipeline](../04-Pipeline-CICD.md) e [índice](README.md) | Topología local, dependencias, procedimientos y estados documentados | Documentación local · revisada | Diagramas Mermaid en los archivos enlazados |
| IE5 | `mvn clean verify` y JaCoCo HTML/XML | 24 pruebas Java, 94,97% líneas, 95,00% ramas, 97,22% instrucciones. Umbrales 80% y 70% aprobados | Local · verificada | [JaCoCo local anterior](cobertura/01-jacoco-cobertura-local.png). Pendiente: `cobertura/03-jacoco-local-actual.png`, `cobertura/04-maven-verify-actual.png` |
| IE5 | `python -B scripts/auditoria_ep3.py` y `python -B -m unittest discover -s scripts -p 'test_*.py' -v` | Auditoría aprobada y 21 pruebas Python aprobadas | Local · verificada | [Rechazo histórico](seguridad/01-auditoria-python-rechazo.png). Pendiente: `seguridad/07-auditoria-y-python.png` |
| IE5 | Jobs históricos de Trivy y SonarQube | Trivy rechazó y aprobó ejecuciones anteriores. SonarQube informó aprobación histórica del Quality Gate | Remota histórica · verificada para esas ejecuciones | [Trivy](seguridad/03-trivy-superado.png), [SonarQube](seguridad/06-sonarqube-quality-gate-pr22.png) |
| IE5 | Ruleset y revisión del PR #22 | Capturas de ruleset activo y merge bloqueado por revisión. Configuración efectiva actual pendiente | Remota histórica · evidencia disponible | [Ruleset](seguridad/04-ruleset-activo.png), [PR bloqueado](seguridad/05-pr22-merge-bloqueado.png). Pendiente: `seguridad/08-reglas-vigentes-main.png` |
| IE6 | `mvn -Dtest=MsProductoApplicationTests,ProductoControllerTest clean verify` en copia aislada | Ocho pruebas aprobadas, cobertura insuficiente y Maven salió 1 en JaCoCo | Local · verificada en Etapa 5 | Pendiente: `pipeline/05-jaCoCo-rechazo-local.png` |
| IE6 | `mvn -Dtest=Etapa5IntentionalFailureTest verify` en copia temporal | Surefire salió 1 ante una aserción deliberadamente fallida. La prueba se retiró | Local · verificada en Etapa 5 | Pendiente: `pipeline/06-surefire-rechazo-local.png` |
| IE6 | Caso `test_cli_nonzero_on_tracked_credential_without_printing_value` contra repositorio temporal | El proceso auditor salió 1 y dejó el valor ficticio fuera de la salida | Local · verificada | Pendiente: `pipeline/07-auditoria-rechazo-local.png` |
| IE6 | `needs` en workflow y gráfica histórica de Actions #25 | El job de despliegue requiere los cuatro controles. #25 mostró despliegue omitido | Configuración local e histórico remoto · verificados. Nuevos checks en runner pendientes | [Omisión histórica](pipeline/01-auditoria-fallida-despliegue-omitido.png). Pendiente: `pipeline/08-gate-omision-remota.png` |

## Guía de captura

- **Health y métricas:** abre [Health](http://127.0.0.1:18083/actuator/health) y [Actuator Prometheus](http://127.0.0.1:18083/actuator/prometheus). En la segunda vista, localiza `jvm_memory_used_bytes` o `process_cpu_usage`. Guarda las capturas 08 y 09.
- **Prometheus y operación:** abre [Targets](http://127.0.0.1:9090/targets) y el [dashboard operacional](http://127.0.0.1:3000/d/adm8ctj/ep3-observabilidad-ms-producto). Guarda las capturas 10 y 11.
- **Logs:** abre el [dashboard de logs](http://127.0.0.1:3000/d/ep3-ms-producto-logs/ep3-logs-de-ms-producto) para la captura 12. Para 13, ejecuta `curl.exe -i http://127.0.0.1:18083/api/productos/2147483646` en la base de laboratorio, confirma el 404 y consulta en [Explore](http://127.0.0.1:3000/explore), datasource **Loki EP3**, con `{project="devops-ep3-local",service="ms-producto",level="ERROR"} |= "Error al obtener producto: Producto no encontrado"`. Ajusta la ventana a la solicitud. Si la retención expulsó el registro histórico, documenta el nuevo ensayo con su propia fecha.
- **CI/CD:** captura 14 en el [dashboard CI/CD](http://127.0.0.1:3000/d/ep3-cicd-metrics/ep3-metricas-ci-cd). Para 15, usa el [editor Prometheus](http://127.0.0.1:9090/query) con `ep3_workflow_duration_seconds`, `ep3_docker_job_duration_seconds`, `ep3_ci_run_info`, `ep3_ci_coverage_status` y `ep3_ci_deployment_status`. Después de publicar y autorizar la lectura, captura los artefactos desde el [workflow Actions](https://github.com/arturojavier04/Ingenieriadevops/actions/workflows/ci-cd.yml) y añade `ep3_simulated_deployment_duration_seconds` y `ep3_ci_jacoco_line_coverage_percent` para la captura 16.
- **Java y auditoría:** abre el HTML local con `Invoke-Item ms-producto/target/site/jacoco/index.html` desde la raíz para la captura 03. Captura el resumen de Maven y `All coverage checks have been met` para 04. Usa los comandos de la tabla para la captura de auditoría 07 y los negativos 05–07. Ejecuta el caso de auditoría aislado con `python -B -m unittest discover -s scripts -p 'test_auditoria_ep3.py' -v`.
- **Validación remota:** captura únicamente tras la publicación y coordinación del equipo. Usa [Actions](https://github.com/arturojavier04/Ingenieriadevops/actions), el [PR #22](https://github.com/arturojavier04/Ingenieriadevops/pull/22) y las reglas visibles con acceso autorizado. Oculta valores sensibles y deja visibles el número, intento, SHA y resultado que correspondan.

## Evidencias finales verificadas - EP3

Esta seccion actualiza los estados anteriores.

| Indicador | Evidencia | Resultado |
| --- | --- | --- |
| IE1 | [Actuator Health](monitoreo/08-actuator-health.png) | Servicio UP |
| IE1 | [Metricas Actuator](monitoreo/09-actuator-prometheus.png) | Metricas expuestas |
| IE1 | [Prometheus](monitoreo/10-targets-up.png) | Dos targets UP |
| IE1 | [Dashboard operacional](monitoreo/11-dashboard-operacional-actual.png) | CPU, memoria y HTTP |
| IE1 | [Dashboard logs](monitoreo/12-dashboard-logs.png) | Logs centralizados |
| IE1 | [Error Loki](monitoreo/13-http404-loki.png) | HTTP 404 correlacionado |
| IE2 | Kubernetes y cloud | Pendiente de integracion |
| IE3 | [Dashboard CI/CD](monitoreo/14-dashboard-cicd-actual.png) | Operativo parcialmente |
| IE3 | [Duracion workflow](monitoreo/15-promql-cicd-actual.png) | 132 segundos |
| IE3 | [Duracion Docker](monitoreo/15b-promql-docker-duration.png) | 55 segundos |
| IE3 | [Identificacion CI](monitoreo/15c-promql-run-info.png) | Run 47, intento 2 |
| IE3 | [Estado cobertura](monitoreo/15d-promql-coverage-status.png) | Requiere autorizacion |
| IE3 | [Estado despliegue](monitoreo/15e-promql-deployment-status.png) | Requiere autorizacion |
| IE3 | [Artefactos](pipeline/04-artefactos-intento-remoto.png) | Publicados correctamente |
| IE4 | [Cierre tecnico](../06-Cierre-tecnico.md) | Resultados documentados |
| IE5 | [JaCoCo](cobertura/03-jacoco-local-actual.png) | 94,97% lineas y 95% ramas |
| IE5 | [Maven](cobertura/04-maven-verify-actual.png) | BUILD SUCCESS |
| IE5 | [Auditoria y Python](seguridad/07-auditoria-y-python.png) | 21 pruebas aprobadas |
| IE5 | [Pipeline positivo](pipeline/09-pipeline-positivo-47.png) | Cinco jobs aprobados |
| IE5 | [Proteccion PR](seguridad/09-pr23-merge-bloqueado.png) | Merge bloqueado |
| IE6 | [Pipeline negativo](pipeline/08-gate-omision-remota.png) | Despliegue omitido |
| IE6 | [Rechazo JaCoCo](pipeline/09-jacoco-rechazo-remoto.png) | BUILD FAILURE |

### Ejecuciones remotas

- [Pipeline positivo 47](https://github.com/arturojavier04/Ingenieriadevops/actions/runs/46319604799/attempts/2)
- [Pipeline negativo 49](https://github.com/arturojavier04/Ingenieriadevops/actions/runs/46324861939)
- [PR de integracion 22](https://github.com/arturojavier04/Ingenieriadevops/pull/22)

### Pendientes

- Autorizacion de descarga automatica de artefactos: HTTP 403.
- Cobertura CI de 94,9721% y despliegue efectivo de 25,82 segundos confirmados en artefactos, pero no visualizados automaticamente en Grafana.
- Integracion Kubernetes y cloud.
- Verificacion administrativa de las reglas de proteccion.
- Surefire y auditoria negativos verificados localmente; JaCoCo negativo verificado tambien en GitHub Actions.
