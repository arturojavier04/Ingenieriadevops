# Preparación de la publicación

## Inventario por etapa

| Etapa | Archivos |
| --- | --- |
| 3 · Logging | `ms-producto/Dockerfile`, bloques de logging de `ms-producto/compose.observabilidad.yaml`, `observabilidad/{logback.xml,config.alloy,loki.yaml}`, `observabilidad/grafana/dashboard-logs.json`, `observabilidad/grafana/provisioning/datasources/loki.yaml` |
| 4 · Métricas | `.github/workflows/ci-cd.yml`, bloque exportador de `ms-producto/compose.observabilidad.yaml`, `ms-producto/compose.ci-metrics-auth.yaml`, `observabilidad/{ci_metrics_exporter.py,prometheus.yml}`, `observabilidad/grafana/dashboard-ci-cd.json`, `scripts/{ci_metrics.py,test_ci_metrics.py}` |
| 5 · Controles | `ms-producto/pom.xml`, `ProductoHttpTest.java`, `ProductoServiceImplTest.java`, `scripts/{auditoria_ep3.py,test_auditoria_ep3.py}`, paso Python de `.github/workflows/ci-cd.yml` y digests de Prometheus/Grafana en Compose |
| 6 · Documentación | README raíz, documentación EP3, matriz de evidencias y plantilla `ms-producto/.env.example` |

Las rutas que comienzan por `observabilidad/` están dentro de `ms-producto`. Los reportes `target/`, las opciones de editor `.vscode/` y los archivos locales `.env.ep3.local` y `.env.ep3.compose.yaml` permanecen ignorados. La ruta propuesta `.env.ep3.actions-token` también se ignora. La plantilla `.env.example` contiene campos vacíos.

Archivos históricos cuyo propósito actual puede revisar el equipo: `ms-producto/test.txt`, `ms-producto/src/main/java/com/dropcl/msproducto/feature2.txt` y `ms-producto/src/main/java/com/dropcl/msproducto/hotfix.txt`. Los JSON `dashboard-ms-producto.json` y `dashboard-ms-producto-classic.json` comparten UID y solo el primero se aprovisiona en Compose.

## Agrupación propuesta de commits

1. **Logging local.** Dockerfile, configuraciones Loki/Alloy/Logback, datasource, dashboard de logs y bloques de logging de Compose.
2. **Métricas CI/CD.** Generador, pruebas de métricas, exportador, dashboard, configuración Prometheus, overlay opcional y bloques del workflow y Compose relacionados con métricas.
3. **Calidad y cumplimiento.** POM, suites nuevas Java y Python, auditoría, paso de pruebas Python y digests de imágenes. Agrupar las pruebas Java con los umbrales para que el mismo commit cumpla el gate.
4. **Documentación y evidencia.** README, documentación EP3 y plantilla de entorno. Incorporar las capturas nuevas únicamente cuando existan y estén revisadas.

`ci-cd.yml` y `compose.observabilidad.yaml` tienen cambios de varias etapas. Revisar esos archivos por bloques al preparar los commits y validar cada grupo antes de publicarlo.

## Validaciones remotas por completar

- Ejecutar el workflow publicado en push y PR. Registrar SHA, intento y conclusiones de los checks.
- Confirmar que el bloqueo de JaCoCo, Surefire y auditoría impide el job Docker mediante ensayos coordinados.
- Comprobar el escaneo Trivy y el Quality Gate con el XML nuevo. Revisar por separado las condiciones de cobertura de código nuevo.
- Validar reglas, revisiones y checks exigidos en `main` con acceso autorizado.
- Confirmar los JSON de cobertura y despliegue del mismo intento. Con autorización, comprobar lectura y visualización del ZIP en el exportador.
- Integrar la evidencia de Kubernetes, cloud y monitoreo aportada por el compañero.

## Apartados a completar por el equipo

- Justificaciones técnicas y comparación de alternativas en palabras del equipo.
- Conclusiones académicas, análisis crítico y reflexiones individuales.
- Integración, responsabilidades y evidencias del trabajo cloud.
- Declaración de uso de IA, referencias exigidas y revisión de autoría.

### Inventario factual de asistencia de IA

| Herramienta | Uso registrado |
| --- | --- |
| Codex | Inspección y diagnóstico técnico, ejecución de comandos y pruebas, edición asistida de configuraciones y código, revisión del formato Markdown, organización de evidencias y preparación de diagramas y procedimientos factuales en EP3 |
| Claude | Mencionada en el README histórico por el equipo como apoyo de sintaxis y comandos. Los integrantes deben confirmar su alcance y la referencia aplicable |

La declaración final y su validación corresponden a los integrantes.
