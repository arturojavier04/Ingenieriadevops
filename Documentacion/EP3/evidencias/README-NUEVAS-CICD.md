# Evidencias históricas complementarias — JaCoCo y métricas CI/CD

Estas capturas son **adicionales** a las evidencias ya existentes. Se recortaron para mostrar el contenido pertinente y evitar barras del navegador y elementos ajenos a la evaluación. Se conserva el contenido técnico visible, sin alterar sus resultados.

| Archivo | Indicador | Evidencia |
|---|---|---|
| [JaCoCo local anterior](cobertura/01-jacoco-cobertura-local.png) | IE3, IE4 | Reporte JaCoCo local con **20% de instrucciones** y **0% de ramas** |
| [Ejecución #39](pipeline/03-ejecucion-39-jacoco-ci.png) | IE4, IE6 | Cinco trabajos exitosos y duración de **2m 31s** |
| [XML en #41](cobertura/02-jacoco-xml-actions.png) | IE3, IE4 | Actions comprueba un `jacoco.xml` no vacío de aproximadamente 31 KB |
| [SonarQube en la rama](seguridad/04-sonarqube-quality-gate-rama.png) | IE5, IE4 | Quality Gate aprobado y cobertura de código nuevo sin calcular |
| [Dashboard operacional](monitoreo/05-dashboard-operacional-grafana.png) | IE1, IE3 | Disponibilidad, CPU, memoria JVM, tráfico HTTP y eventos de error |
| [Dashboard CI/CD anterior](monitoreo/06-dashboard-metricas-cicd.png) | IE3 | **151 s** entre jobs, **57 s** de job Docker y **18,4%** de cobertura global local de líneas |
| [PromQL anterior](monitoreo/07-consultas-prometheus-cicd.png) | IE1, IE3 | Consultas del exportador anterior. Las series vigentes se describen en el [pipeline](../04-Pipeline-CICD.md) |

## Alcance y limitaciones

- Las duraciones corresponden a las ejecuciones consultadas por el exportador local; no representan necesariamente una media histórica.
- El porcentaje de **18,4%** es cobertura de **líneas** del reporte JaCoCo local; el **20%** es cobertura de **instrucciones**. No deben confundirse.
- La importación del XML en SonarQube está documentada en los registros de análisis, pero la vista capturada del Quality Gate no muestra un porcentaje global de cobertura.
- Estas evidencias corresponden a CI/CD y observabilidad local. No acreditan despliegue Kubernetes en la nube.

La [matriz IE1–IE6](Matriz-IE1-IE6.md) identifica las capturas vigentes pendientes.
