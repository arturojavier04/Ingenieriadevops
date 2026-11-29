# Monitoreo y logging de ms-producto

## Métricas y disponibilidad

Spring Boot Actuator expone `/actuator/health`, `/actuator/info` y `/actuator/prometheus`. Micrometer adapta las métricas de aplicación y JVM al formato Prometheus. Actuator y Micrometer están declarados en el [POM](../../ms-producto/pom.xml) y la exposición se configura en [application.properties](../../ms-producto/src/main/resources/application.properties).

Prometheus consulta `ms-producto:8083/actuator/prometheus` cada 15 s y `ci-metrics-exporter:9109/metrics` cada 60 s. En el entorno validado ambos targets estaban `UP`. Grafana aprovisiona los datasources `prometheus` y `loki-ep3`, junto con los dashboards de operación, CI/CD y logs.

| Panel operacional | PromQL |
| --- | --- |
| Disponibilidad del scrape | `up{job="ms-producto"}` |
| CPU de proceso (%) | `process_cpu_usage{application="ms-producto"} * 100` |
| Heap JVM (bytes) | `sum(jvm_memory_used_bytes{application="ms-producto",area="heap"})` |
| Solicitudes HTTP/s | `sum(rate(http_server_requests_seconds_count{application="ms-producto",uri!="/actuator/prometheus"}[5m]))` |
| Eventos de error/s | `sum(rate(logback_events_total{application="ms-producto",level="error"}[5m]))` |

El panel `up` describe el scrape. Actuator Health informa la salud de la aplicación. Las tasas necesitan muestras de más de un scrape. El panel de eventos resume el nivel de logging y Loki permite consultar las entradas.

## Logs centralizados

[Logback](../../ms-producto/observabilidad/logback.xml) escribe fecha, nivel, logger y mensajes operativos seleccionados en un archivo rotado. El archivo compartido excluye valores dinámicos, trazas y contexto de diagnóstico. [Alloy](../../ms-producto/observabilidad/config.alloy) lee el archivo en un volumen de solo lectura, conserva sus posiciones y aplica etiquetas de servicio, contenedor, proyecto y nivel. [Loki](../../ms-producto/observabilidad/loki.yaml) almacena los registros y Grafana los consulta desde una red interna. El recolector no monta el socket Docker.

En [Grafana Explore](http://127.0.0.1:3000/explore), selecciona **Loki EP3** y ajusta el intervalo a la hora de la operación:

```logql
{service="ms-producto"}
{project="devops-ep3-local",service="ms-producto"} |= "Started MsProductoApplication"
{service="ms-producto"} |= "Obteniendo todos los productos"
{project="devops-ep3-local",service="ms-producto",level="ERROR"} |= "Error al obtener producto: Producto no encontrado"
```

En el ensayo local del 29 de noviembre de 2026, un GET de un producto inexistente devolvió HTTP 404 y Loki recuperó el `ERROR` de las 18:57:44.623 de Santiago dentro de la ventana de la solicitud. Los GET del listado devolvieron 200 antes y después. La retención configurada es de 72 horas. La expiración efectiva no se observó durante la prueba y Alloy sigue el archivo activo, por lo que una interrupción durante una rotación puede afectar la recolección.

Consulta la [guía local](05-Reproduccion-local.md), la [matriz de evidencias](evidencias/Matriz-IE1-IE6.md) y las [métricas CI/CD](04-Pipeline-CICD.md).
