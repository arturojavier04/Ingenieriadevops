# Arquitectura de ms-producto

`ms-producto` es una API REST de productos, categorías y tallas. Usa Spring Boot 4.0.10, Java 21, Spring Data JPA y MySQL 8.4. Los controladores reciben solicitudes HTTP, los servicios aplican reglas de negocio y los repositorios gestionan el acceso a datos. El perfil de pruebas usa H2 en memoria.

## Topología local

```mermaid
flowchart LR
  Cliente --> API["ms-producto"]
  API --> DB["MySQL"]
  API --> Actuator["Actuator y Micrometer"]
  Actuator --> Prom["Prometheus"]
  Actions["GitHub Actions"] --> Exportador["Exportador CI/CD"]
  Exportador --> Prom
  API --> Archivo["Archivo operativo de Logback"]
  Archivo --> Alloy["Grafana Alloy"]
  Alloy --> Loki
  Prom --> Grafana
  Loki --> Grafana
```

| Servicio | Función |
| --- | --- |
| `ms-producto` | API, health y métricas. Puerto 8083 dentro del contenedor |
| `mysql` | Persistencia en `mysql_data`, healthcheck y acceso por red de Compose |
| `prometheus` | Scrape del microservicio y del exportador, con volumen local |
| `grafana` | Datasources y tres dashboards aprovisionados desde archivos |
| `ci-metrics-exporter` | Metadatos públicos de Actions y lectura autenticada opcional de artefactos |
| `loki` | Almacenamiento local TSDB para logs, con retención configurada de 72 horas |
| `alloy` | Lectura del archivo de aplicación y envío de logs a Loki |

[Compose base](../../ms-producto/compose.yaml) contiene MySQL y la aplicación. [Compose de observabilidad](../../ms-producto/compose.observabilidad.yaml) añade los otros cinco servicios y el logging. MySQL no publica puertos al host. Loki y Alloy usan la red interna de logging, a la que también se conecta Grafana. El exportador escucha en el puerto 9109 de la red Compose.

## Imágenes y ejecución

El [Dockerfile](../../ms-producto/Dockerfile) construye con Maven 3.9 y Java 21. La imagen final usa Java 21 JRE, UID/GID `10001:10001` y un healthcheck HTTP en `/api/productos`. El [Dockerfile de CI](../../ms-producto/Dockerfile.ci) reutiliza el JAR publicado por el job de pruebas. Grafana y Prometheus están fijados por digest, Loki usa la versión 3.7.11 y Alloy la 1.22.0. MySQL y las imágenes base con etiquetas de serie pueden actualizarse bajo la misma etiqueta.

La ejecución automatizada es una simulación Docker en un runner temporal. Los [jobs y sus dependencias](04-Pipeline-CICD.md) pertenecen al entorno de CI. El clúster, la infraestructura cloud y su evidencia de monitoreo corresponden al compañero y están pendientes de integración.
