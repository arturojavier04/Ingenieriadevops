\# EP3 — Políticas de seguridad y auditoría automatizada



\*\*Proyecto:\*\* Ingeniería DevOps — ms-producto

\*\*Tecnologías:\*\* Java 21, Spring Boot, Maven, Docker, GitHub Actions, Trivy y SonarQube Cloud

\*\*Indicadores relacionados:\*\* IE5 e IE6

\*\*Estado:\*\* Implementación técnica y pruebas de seguridad realizadas.



\## 1. Objetivo



Implementar controles automatizados de calidad y seguridad dentro del pipeline CI/CD del microservicio `ms-producto`, permitiendo detectar incumplimientos antes del despliegue.



La solución combina auditoría de configuraciones, análisis de dependencias, análisis estático de código y políticas de protección de ramas.



\## 2. Herramientas implementadas



| Herramienta | Función |

|---|---|

| GitHub Actions | Automatización de integración continua y despliegue simulado |

| Python | Ejecución de políticas propias de auditoría |

| Trivy | Identificación de vulnerabilidades conocidas en dependencias |

| SonarQube Cloud | Análisis de calidad y seguridad del código |

| GitHub Rulesets | Restricciones de integración hacia la rama `main` |

| Maven | Construcción del proyecto y ejecución de pruebas automatizadas |



\## 3. Auditoría automatizada de seguridad



Se implementó el archivo:



`/scripts/auditoria\_ep3.py`



Este script comprueba cuatro condiciones:



1\. El Dockerfile declara un usuario distinto de `root`.

2\. La imagen incluye una instrucción `HEALTHCHECK`.

3\. La aplicación dispone de una instrucción `ENTRYPOINT`.

4\. No se encuentran versionados archivos `.env` ni determinadas extensiones utilizadas habitualmente para almacenar credenciales privadas.



Ante un incumplimiento, el script termina con código de salida `1`.



\*\*Limitación:\*\* estas comprobaciones verifican configuraciones específicas y nombres de archivos. No sustituyen una auditoría integral de secretos ni un análisis de vulnerabilidades.



\## 4. Análisis de vulnerabilidades con Trivy



Se integró Trivy en el workflow:



`.github/workflows/ci-cd.yml`



La política configurada considera:



\- Escaneo del sistema de archivos y dependencias detectables en `ms-producto`.

\- Severidad bloqueante: `CRITICAL`.

\- Exclusión de vulnerabilidades sin corrección disponible mediante `ignore-unfixed`.

\- Código de salida `1` cuando se detectan hallazgos que incumplen la política.



Durante las primeras ejecuciones se identificaron vulnerabilidades críticas relacionadas con dependencias Java.



Se actualizó el parent de Spring Boot y posteriormente se obtuvo una ejecución exitosa del escaneo bajo la política definida.



\*\*Limitación:\*\* un escaneo exitoso no demuestra ausencia total de vulnerabilidades, dado que existen severidades y hallazgos no incluidos en el criterio bloqueante actual.



\## 5. Análisis de calidad con SonarQube Cloud



Se integró SonarQube Cloud con GitHub Actions, utilizando autenticación sin secretos mediante OIDC.



El análisis se ejecuta sobre el proyecto Maven ubicado en `ms-producto/`.



El pipeline utiliza la opción:



`sonar.qualitygate.wait=true`



Esto permite esperar el resultado del Quality Gate y rechazar el trabajo cuando no se cumplen sus condiciones.



Se verificó una ejecución exitosa del análisis de SonarQube y un Quality Gate aprobado.



\*\*Observación:\*\* se identificó que el reporte de cobertura de código todavía debe integrarse mediante una herramienta como JaCoCo para disponer de mediciones de cobertura representativas.



\## 6. Bloqueo automático del despliegue



El trabajo de despliegue depende de cuatro verificaciones obligatorias:



```yaml

needs: \[pruebas, auditoria, vulnerabilidades, sonarqube]

```



El despliegue únicamente continúa cuando las cuatro verificaciones finalizan correctamente.



\### Prueba controlada de incumplimiento



Se creó una rama temporal:



`test/ep3-bloqueo-seguridad`



En ella se incorporó un incumplimiento simulado que obligó a la auditoría a terminar con código de salida `1`.



\*\*Resultados de la ejecución #25:\*\*



| Trabajo | Resultado |

|---|---|

| Auditoría de seguridad | Fallido |

| Pruebas Maven | Exitoso |

| Despliegue Docker | Omitido |



Esta prueba demostró que un incumplimiento en un control obligatorio impide ejecutar el trabajo de despliegue, incluso cuando las pruebas funcionales terminan correctamente.



La falla deliberada quedó aislada de la rama principal de desarrollo.



\## 7. Protección de la rama main



Se creó el ruleset:



\*\*EP3 - Proteccion de main\*\*



La configuración establece un flujo de integración mediante Pull Requests, con una revisión aprobatoria obligatoria y verificaciones de seguridad y calidad.



Los controles requeridos incluyen:



\- Análisis de calidad SonarQube.

\- Análisis de vulnerabilidades Trivy.

\- Auditoría de seguridad EP3.

\- Pruebas automatizadas Maven.



El Pull Request #22 permitió verificar el resultado de esta política: aunque las comprobaciones automáticas aprobaron, GitHub mostró el mensaje `Merging is blocked` hasta recibir una revisión autorizada.



Esto proporciona evidencia del control de integración sobre `main`.



\## 8. Evidencias



| Evidencia | Qué demuestra |

|---|---|

| GitHub Actions #25 | Rechazo de auditoría y despliegue omitido |

| GitHub Actions #29 | Funcionamiento del análisis de vulnerabilidades junto a pruebas y auditoría |

| GitHub Actions #33 | Integración exitosa de los cinco trabajos del pipeline |

| Pull Request #22 | Quality Gate aprobado y bloqueo por revisión pendiente |

| Ejecuciones posteriores | Reutilización del JAR de Maven y ejecución exitosa del pipeline completo |



\*\*Pull Request #22:\*\*

https://github.com/arturojavier04/Ingenieriadevops/pull/22



\*\*Pipeline:\*\*

https://github.com/arturojavier04/Ingenieriadevops/actions



Las capturas correspondientes deben almacenarse en `Documentacion/EP3/evidencias/`, identificando la ejecución y el indicador al que corresponden.



\## 9. Decisiones técnicas



Se decidió combinar herramientas complementarias en lugar de depender de un único analizador.



La auditoría Python comprueba políticas específicas del proyecto; Trivy examina vulnerabilidades conocidas; SonarQube evalúa características de calidad y seguridad del código; y GitHub Rulesets establece condiciones para integrar cambios.



También se incorporó la reutilización del JAR generado por Maven mediante artefactos de GitHub Actions. Esto evita recompilar el microservicio durante el despliegue Docker y reduce solicitudes duplicadas a los repositorios de dependencias.



\## 10. Limitaciones y mejoras pendientes



\- Incorporar reportes de cobertura de pruebas mediante JaCoCo.

\- Revisar periódicamente las versiones de herramientas y dependencias.

\- Evaluar la ampliación del criterio de Trivy a vulnerabilidades `HIGH`.

\- Conservar evidencia de la aplicación efectiva de las políticas de protección.

\- Integrar las futuras tareas de Kubernetes sin omitir los controles de calidad y seguridad existentes.



\---
