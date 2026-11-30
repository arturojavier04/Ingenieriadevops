# Seguridad, calidad y auditoría

## Controles del repositorio

| Control | Configuración vigente | Evidencia |
| --- | --- | --- |
| JaCoCo | `report` y `check` en Maven `verify`, con mínimos globales 0,80 de líneas y 0,70 de ramas. Genera XML y HTML | 94,97% de líneas, 95,00% de ramas y 97,22% de instrucciones, medidos localmente |
| Pruebas | Java con JUnit, Mockito y MockMvc. Python con `unittest` | 24 Java y 21 Python aprobadas localmente |
| Auditoría | Archivos de entorno y claves, patrones de credenciales, etapa final de ambos Dockerfiles, imágenes flotantes, contenedores privilegiados y referencias al socket Docker | Auditoría local aprobada. Infracción ficticia aislada produjo salida 1 |
| Trivy | Escaneo de sistema de archivos de `ms-producto` y dependencias. Severidad `CRITICAL`, `ignore-unfixed: true`, `exit-code: 1` | Ejecuciones históricas de rechazo y aprobación. Workflow actualizado pendiente de ejecutar |
| SonarQube Cloud | OIDC, importación de `target/site/jacoco/jacoco.xml` y espera bloqueante mediante `sonar.qualitygate.wait=true` | Quality Gate histórico aprobado. Política actual de cobertura en código nuevo pendiente de verificar |
| Protección de `main` | Evidencia histórica de ruleset activo y aprobación requerida en el PR | Lista vigente de checks, reglas y excepciones pendiente de comprobación con permisos |

La cobertura global de líneas cuenta líneas alcanzadas. La cobertura global de ramas cuenta alternativas ejecutadas. La cobertura de código nuevo de SonarQube corresponde al alcance definido por esa plataforma. Una captura histórica del PR muestra 0,0% en código nuevo y otra vista de rama lo muestra sin calcular.

La auditoría reporta ruta, línea y regla para evitar imprimir el valor examinado. Es una revisión focalizada de archivos y configuraciones y tiene alcance distinto al análisis de dependencias de Trivy. Ambos Dockerfiles declaran usuario sin privilegios, healthcheck y entrypoint. Dependabot conserva las comprobaciones configuradas para Maven, Docker y GitHub Actions.

## Bloqueo local y remoto

- **Cobertura baja:** el subconjunto original de ocho pruebas aprobó en una copia aislada. `jacoco:check` rechazó el 18,44% de líneas y 0% de ramas. Maven salió con código 1.
- **Prueba fallida:** una aserción deliberada en otra copia aislada detuvo Surefire y produjo salida 1. El archivo de prueba temporal se retiró.
- **Auditoría:** una asignación ficticia en un repositorio temporal hizo que el auditor saliera con código 1. La suite verifica que el valor quede fuera de la salida.
- **GitHub histórico:** la ejecución #25 con auditoría fallida omitió el despliegue. Las evidencias intermedias también documentan un fallo de Trivy con despliegue omitido.
- **Pendiente:** ejecutar los cambios actuales en Actions, confirmar el comportamiento de los checks y comprobar los controles aplicados en el PR.

Fuentes del repositorio: [auditoría](../../scripts/auditoria_ep3.py), [pruebas de auditoría](../../scripts/test_auditoria_ep3.py), [POM](../../ms-producto/pom.xml), [workflow](../../.github/workflows/ci-cd.yml) e [índice de capturas](evidencias/README.md).
