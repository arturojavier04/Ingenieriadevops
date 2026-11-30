# Pipeline CI/CD y métricas

El [workflow](../../.github/workflows/ci-cd.yml) se activa por push y PR hacia `main`, `develop` y `feature/ep3-observabilidad`, y admite ejecución manual. Los cuatro controles pueden correr en paralelo. `despliegue` depende de todos mediante `needs` y se omite en eventos de PR.

```mermaid
flowchart TD
  Evento["Push, PR o ejecución manual"] --> Pruebas["pruebas: Maven, JaCoCo y JAR"]
  Evento --> Auditoria["auditoria: políticas y unittest"]
  Evento --> Trivy["vulnerabilidades: Trivy"]
  Evento --> Sonar["sonarqube: Maven, análisis y Quality Gate"]
  Pruebas --> Gate["Cuatro jobs aprobados y evento distinto de PR"]
  Auditoria --> Gate
  Trivy --> Gate
  Sonar --> Gate
  Gate --> Docker["despliegue: simulación Docker y comprobación HTTP"]
```

`pruebas` guarda el JAR y los reportes Surefire. `despliegue` reutiliza el JAR, construye y etiqueta la imagen, prepara credenciales temporales y descarga MySQL antes de medir. El [medidor](../../scripts/ci_metrics.py) toma el tiempo desde `docker compose up` hasta HTTP 200 o fallo. El workflow recoge logs tras un fallo y limpia los contenedores del runner al terminar.

## Artefactos y definiciones

| Medición | Serie o artefacto | Interpretación |
| --- | --- | --- |
| Workflow completo | `ep3_workflow_duration_seconds` | Segundos entre `run_started_at` y fin del último job ejecutado del intento |
| Job Docker completo | `ep3_docker_job_duration_seconds` | Segundos entre inicio y fin del job Docker, incluida su preparación |
| Despliegue Docker simulado | `ep3_simulated_deployment_duration_seconds`, `ep3-deployment-<intento>` | Segundos desde Compose hasta HTTP 200 o fallo. El JSON guarda resultado |
| Cobertura global de líneas CI | `ep3_ci_jacoco_line_coverage_percent`, `ep3-coverage-<intento>` | El JSON usa los contadores globales de `jacoco.xml` generado en el job de pruebas |
| Identidad | `ep3_github_run_id`, `ep3_github_run_number`, `ep3_github_run_attempt`, `ep3_ci_run_info` | ID, número, intento y SHA |
| Fechas y disponibilidad | `ep3_ci_last_refresh_timestamp_seconds`, `ep3_ci_run_completed_timestamp_seconds`, `ep3_ci_stale`, `ep3_github_api_ok`, `ep3_ci_coverage_status`, `ep3_ci_deployment_status` | Fechas Unix, antigüedad, estado de API y estado de cada artefacto |

Los JSON incorporan ID de ejecución, intento, commit y fecha de medición. El [exportador](../../ms-producto/observabilidad/ci_metrics_exporter.py) consulta el último push completado, incluidos fallos, y comprueba que el artefacto corresponde al mismo intento y SHA. El refresco habitual es cada cinco minutos. Excluye mediciones de ejecuciones de más de siete días. Una repetición parcial puede carecer de un artefacto y aparecer como no disponible.

Estados de artefacto: `0` sin datos, `1` disponible, `2` ausente, `3` requiere autorización, `4` error y `5` antiguo. La descarga del ZIP devolvió HTTP 401 sin autenticación. La opción de lectura requiere autorización y permiso **Actions: Read** limitado al repositorio. El [overlay opcional](../../ms-producto/compose.ci-metrics-auth.yaml) monta un archivo de credencial local mediante un secreto de Compose. Sigue desactivado.

## Referencias históricas

La [ejecución #45](https://github.com/arturojavier04/Ingenieriadevops/actions/runs/46298630389) del commit base aprobó los cinco jobs y generó el JAR y los reportes JUnit. El exportador actual obtiene 155 s de workflow y 71 s de job Docker desde sus metadatos. Las tres duraciones y la cobertura por artefacto aún no se han validado juntas en una ejecución real del workflow actualizado. La cobertura local de 94,97% permanece en el reporte JaCoCo local.

La [ejecución PR #46](https://github.com/arturojavier04/Ingenieriadevops/actions/runs/46298634833) aprobó el workflow y omitió el despliegue. Las capturas históricas documentan la omisión por fallo en #25, el pipeline completo #33 y las verificaciones JaCoCo de #39 y #41. Ver el [índice de evidencias](evidencias/README.md).

El registro previo también documenta el pipeline inicial #24, el fallo de Trivy por límite HTTP 429 en #26 y la ejecución #29 aprobada tras la corrección Docker.
