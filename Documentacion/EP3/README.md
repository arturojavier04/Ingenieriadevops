# EP3 — Observabilidad, calidad y cumplimiento

La rama `feature/ep3-observabilidad` contiene la preparación local de EP3 para `ms-producto`. El commit base es `0b95629`. Los cambios de las etapas 3 a 6 permanecen en el árbol de trabajo y todavía requieren publicación y revisión en el [PR #22](https://github.com/arturojavier04/Ingenieriadevops/pull/22).

## Índice

- [Arquitectura y componentes](01-Arquitectura.md)
- [Monitoreo, PromQL y LogQL](02-Monitoreo.md)
- [Seguridad, calidad y cumplimiento](03-Seguridad.md)
- [Workflow, artefactos y métricas CI/CD](04-Pipeline-CICD.md)
- [Guía de reproducción desde una copia limpia](05-Reproduccion-local.md)
- [Matriz de evidencias y lista de capturas](evidencias/Matriz-IE1-IE6.md)
- [Índice de capturas históricas](evidencias/README.md)
- [Preparación de la publicación y apartados del equipo](06-Cierre-tecnico.md)

## Estado de verificación

| Contexto | Alcance |
| --- | --- |
| Validado localmente | Siete servicios, API y Actuator, ambos targets de Prometheus, tres dashboards Grafana, logging con Loki y Alloy. Maven aprobó 24 pruebas y Python aprobó 21 |
| Cobertura local | 170/179 líneas (94,97%), 19/20 ramas (95,00%) y 770/792 instrucciones (97,22%). Umbrales Maven de 80% para líneas y 70% para ramas |
| GitHub, evidencia histórica | La ejecución #45 de `0b95629` aprobó los cinco jobs. El dashboard lee sus metadatos públicos y muestra 155 s de workflow y 71 s de job Docker. Las capturas previas conservan su contexto |
| Pendiente de validación remota | Publicación y lectura autenticada de los JSON del mismo intento, nuevos controles bloqueantes en Actions y reglas efectivas de protección de ramas |
| Trabajo del compañero | Kubernetes, infraestructura cloud, despliegue orquestado, trazabilidad y monitoreo cloud. Pendientes de integración y evidencia para IE2 |

La cobertura de la tabla procede del XML JaCoCo local. El dashboard CI/CD solo admite cobertura del artefacto correspondiente al intento remoto que muestra.
