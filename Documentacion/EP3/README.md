EP3 — Ingeniería DevOps



Descripción del proyecto



Implementación de prácticas DevOps sobre el microservicio ms-producto, desarrollado con Java 21, Spring Boot, Maven y MySQL.



La evaluación incorpora observabilidad, automatización CI/CD, análisis de seguridad, controles de calidad y protección de la rama principal.



El despliegue en Kubernetes y la integración de su monitoreo en la nube forman parte de la siguiente etapa del proyecto.



Tecnologías utilizadas



Área



Herramientas



Backend



Java 21, Spring Boot, Maven



Base de datos



MySQL



Contenedores



Docker y Docker Compose



Monitoreo



Spring Boot Actuator, Micrometer y Prometheus



Visualización



Grafana



CI/CD



GitHub Actions



Calidad de código



SonarQube Cloud



Seguridad



Trivy y auditoría Python



Control de versiones



Git y GitHub



Documentación técnica



Documento



Descripción



01-Arquitectura.md



Arquitectura, componentes e integración



02-Monitoreo.md



Actuator, Prometheus y Grafana



03-Seguridad.md



Auditoría, Trivy, SonarQube y protección de ramas



04-Pipeline-CICD.md



Trabajos del pipeline, pruebas y controles de despliegue



05-Kubernetes.md



Pendiente de integración con el trabajo de Kubernetes



06-Conclusiones.md



Pendiente de redacción y validación individual



Ejecución local



Requisitos: Docker Desktop y Docker Compose.



Desde la carpeta ms-producto:



docker compose -f compose.yaml -f compose.observabilidad.yaml up -d --build



Comprobar los servicios:



docker compose -f compose.yaml -f compose.observabilidad.yaml ps



Servicios



Servicio



Dirección



API de productos



http://localhost:8083/api/productos



Actuator



http://localhost:8083/actuator/health



Prometheus



http://localhost:9090



Grafana



http://localhost:3000



Evidencias CI/CD



Ejecuciones de GitHub Actions



Pull Request #22 — Protección de main



Entre las pruebas realizadas se encuentran:



Ejecución exitosa de pruebas Maven.



Análisis de vulnerabilidades mediante Trivy.



Análisis de calidad mediante SonarQube.



Auditoría automatizada de seguridad.



Bloqueo del despliegue ante una falla de auditoría.



Bloqueo del merge ante la ausencia de aprobación requerida.



Estado de implementación



Implementado y probado:



Instrumentación del microservicio con Actuator y Micrometer.



Recolección de métricas con Prometheus.



Dashboard Grafana con cinco paneles.



Pipeline CI/CD con cinco trabajos.



Escaneo de vulnerabilidades y análisis estático.



Políticas de seguridad y protección de main.



Pendiente de integración o validación:



Kubernetes y despliegue cloud.



Observabilidad del entorno Kubernetes.



Centralización de logs.



Métricas de cobertura y duración del despliegue en Grafana.



Evidencias finales y conclusiones individuales.
