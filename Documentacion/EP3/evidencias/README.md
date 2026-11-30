# Evidencias visuales de la EP3 — Ingeniería DevOps

Este índice conserva capturas históricas. Los resultados vigentes, los comandos y los nombres de las capturas pendientes figuran en la [matriz IE1–IE6](Matriz-IE1-IE6.md). Las siete imágenes complementarias se describen en [JaCoCo y métricas CI/CD históricas](README-NUEVAS-CICD.md).

## Monitoreo (IE1 e IE3)

| Archivo | Evidencia |
|---|---|
| [01-grafana-solicitudes-http.png](monitoreo/01-grafana-solicitudes-http.png) | Panel de solicitudes HTTP en Grafana (IE1) |
| [02-grafana-dashboard-cinco-paneles.png](monitoreo/02-grafana-dashboard-cinco-paneles.png) | Dashboard de observabilidad en fase de configuración (IE1, IE3) |
| [03-grafana-dashboard-operativo.png](monitoreo/03-grafana-dashboard-operativo.png) | Dashboard con cinco paneles; disponibilidad reportada como 1 (IE1) |
| [04-grafana-consulta-disponibilidad.png](monitoreo/04-grafana-consulta-disponibilidad.png) | Consulta de disponibilidad con valor 1, visualizada en Grafana (IE1) |

**Precisión:** las capturas verifican gráficos de **Grafana**, no sustituyen una captura directa de la interfaz de Prometheus. Tampoco prueban, por sí solas, duración de despliegue o cobertura en Grafana.

## Seguridad y calidad (IE5)

| Archivo | Evidencia |
|---|---|
| [01-auditoria-python-rechazo.png](seguridad/01-auditoria-python-rechazo.png) | Auditoría local rechazando incumplimiento simulado (IE5, IE6) |
| [02-trivy-vulnerabilidades-detectadas.png](seguridad/02-trivy-vulnerabilidades-detectadas.png) | Log de Trivy mostrando hallazgos críticos antes de la corrección (IE5) |
| [03-trivy-superado.png](seguridad/03-trivy-superado.png) | Ejecución histórica exitosa de Trivy y resto de comprobaciones disponibles entonces (IE5) |
| [04-ruleset-activo.png](seguridad/04-ruleset-activo.png) | Ruleset Active para rama default main (IE5) |
| [05-pr22-merge-bloqueado.png](seguridad/05-pr22-merge-bloqueado.png) | PR #22 con 11 checks correctos y merge bloqueado por revisión (IE5) |
| [06-sonarqube-quality-gate-pr22.png](seguridad/06-sonarqube-quality-gate-pr22.png) | Bot SonarQube: Quality Gate passed; indica 0.0% coverage en código nuevo (IE5) |

**Precisión:** los logs de Trivy con vulnerabilidades son antecedentes de la implementación; no describen el estado final. El Quality Gate de SonarQube aprueba, pero la captura informa **0.0% de cobertura en código nuevo**, por lo que no acredita cobertura de pruebas.

## CI/CD y bloqueo de despliegue (IE6)

| Archivo | Evidencia |
|---|---|
| [01-auditoria-fallida-despliegue-omitido.png](pipeline/01-auditoria-fallida-despliegue-omitido.png) | Prueba controlada, rama test/ep3-bloqueo-seguridad: auditoría fallida, Docker omitido (IE6) |
| [02-pipeline-exitoso-cinco-trabajos.png](pipeline/02-pipeline-exitoso-cinco-trabajos.png) | Ejecución #33: cinco trabajos aprobados, duración total 2m27s (IE6) |
| [03-trivy-falla-bloquea-despliegue.png](pipeline/03-trivy-falla-bloquea-despliegue.png) | Fallo de Trivy con despliegue omitido en ejecución intermedia (IE6) |

## Fuentes y trazabilidad

- [Pull Request #22 — revisión requerida y merge bloqueado](https://github.com/arturojavier04/Ingenieriadevops/pull/22)
- [Ejecuciones GitHub Actions](https://github.com/arturojavier04/Ingenieriadevops/actions)
- Ejecución #25: falla simulada de auditoría y despliegue omitido.
- Ejecución #33: pipeline completo exitoso.

### Correspondencia con las capturas originales

| Archivo organizado | Nombre del archivo original |
|---|---|
| `monitoreo/01-grafana-solicitudes-http.png` | `Captura de pantalla 2026-11-29 112907.png` |
| `monitoreo/02-grafana-dashboard-cinco-paneles.png` | `Captura de pantalla 2026-11-29 113249.png` |
| `monitoreo/03-grafana-dashboard-operativo.png` | `Captura de pantalla 2026-11-29 115811.png` |
| `monitoreo/04-grafana-consulta-disponibilidad.png` | `Captura de pantalla 2026-11-29 111600.png` |
| `seguridad/01-auditoria-python-rechazo.png` | `Captura de pantalla 2026-11-29 122454.png` |
| `seguridad/02-trivy-vulnerabilidades-detectadas.png` | `Captura de pantalla 2026-11-29 124309.png` |
| `seguridad/03-trivy-superado.png` | `Captura de pantalla 2026-11-29 130143.png` |
| `seguridad/04-ruleset-activo.png` | `Captura de pantalla 2026-11-29 142940.png` |
| `seguridad/05-pr22-merge-bloqueado.png` | `Captura de pantalla 2026-11-29 143325.png` |
| `seguridad/06-sonarqube-quality-gate-pr22.png` | `Captura de pantalla 2026-11-29 143325.png` |
| `pipeline/01-auditoria-fallida-despliegue-omitido.png` | `Captura de pantalla 2026-11-29 122310.png` |
| `pipeline/02-pipeline-exitoso-cinco-trabajos.png` | `Captura de pantalla 2026-11-29 142241.png` |
| `pipeline/03-trivy-falla-bloquea-despliegue.png` | `Captura de pantalla 2026-11-29 124425.png` |



## Evidencias finales EP3

Se incorporaron 20 capturas nuevas y se conservaron las 20 historicas.

La documentacion contiene evidencias de:

- Monitoreo mediante Actuator, Prometheus y Grafana.
- Centralizacion de errores mediante Alloy y Loki.
- Metricas de GitHub Actions.
- Cobertura y pruebas automatizadas.
- Auditoria de seguridad.
- Bloqueo automatico del despliegue.
- Proteccion de Pull Requests.

Consultar la [matriz actualizada de evidencias](Matriz-IE1-IE6.md#evidencias-finales-verificadas---ep3).

Los resultados pendientes de autorizacion y de integracion cloud permanecen identificados en la matriz.
