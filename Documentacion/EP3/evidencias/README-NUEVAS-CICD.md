# Evidencias complementarias EP3 — JaCoCo y métricas CI/CD

Estas capturas son **adicionales** a las evidencias ya existentes. Se recortaron para mostrar el contenido pertinente y evitar barras del navegador y elementos ajenos a la evaluación. Se conserva el contenido técnico visible, sin alterar sus resultados.

| Archivo | Indicador | Evidencia |
|---|---|---|
| `cobertura/01-jacoco-cobertura-local.png` | IE3, IE4 | Reporte JaCoCo local: **20% de instrucciones**, **0% de ramas**. Es una medición distinta de la cobertura de líneas. |
| `pipeline/03-ejecucion-39-jacoco-ci.png` | IE4, IE6 | GitHub Actions #39: cinco trabajos exitosos y duración total de **2m 31s**. |
| `cobertura/02-jacoco-xml-actions.png` | IE3, IE4 | GitHub Actions #41: se comprueba que `target/site/jacoco/jacoco.xml` existe y no está vacío (~31 KB). |
| `seguridad/04-sonarqube-quality-gate-rama.png` | IE5, IE4 | SonarQube para `feature/ep3-observabilidad`: Quality Gate aprobado. La cobertura de código nuevo figura como **no calculada** por insuficientes líneas elegibles; esto **no** demuestra cobertura alta. |
| `monitoreo/05-dashboard-operacional-grafana.png` | IE1, IE3 | Dashboard existente: disponibilidad, CPU, memoria JVM, tráfico HTTP y eventos de error. |
| `monitoreo/06-dashboard-metricas-cicd.png` | IE3 | Dashboard CI/CD: **151 s** pipeline, **57 s** despliegue Docker, **18,4%** cobertura de líneas JaCoCo. |
| `monitoreo/07-consultas-prometheus-cicd.png` | IE1, IE3 | Consultas PromQL para `ep3_pipeline_duration_seconds`, `ep3_docker_job_duration_seconds` y `ep3_jacoco_line_coverage_percent`, con datos devueltos por Prometheus. |

## Alcance y limitaciones

- Las duraciones corresponden a las ejecuciones consultadas por el exportador local; no representan necesariamente una media histórica.
- El porcentaje de **18,4%** es cobertura de **líneas** del reporte JaCoCo local; el **20%** es cobertura de **instrucciones**. No deben confundirse.
- La importación del XML en SonarQube está documentada en los registros de análisis, pero la vista capturada del Quality Gate no muestra un porcentaje global de cobertura.
- Estas evidencias corresponden a CI/CD y observabilidad local. No acreditan despliegue Kubernetes en la nube.

## Integración

Descomprimir el ZIP en la raíz del repositorio. Las rutas están preparadas para fusionarse con `Documentacion/EP3/evidencias/` sin reemplazar las capturas existentes. Este archivo utiliza un nombre distinto (`README-NUEVAS-CICD.md`) para conservar el README anterior.
