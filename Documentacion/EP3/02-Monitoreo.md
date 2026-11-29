EP3 — Monitoreo y observabilidad del microservicio



Proyecto: Ingeniería DevOps — ms-producto

Asignatura: Ingeniería DevOps

Tecnologías: Spring Boot Actuator, Micrometer, Prometheus, Grafana y Docker Compose

Indicadores relacionados: IE1 e IE3

Entorno implementado: Local, mediante contenedores Docker.



1\. Objetivo



Implementar un sistema de monitoreo para el microservicio ms-producto, que permita comprobar su disponibilidad, consultar métricas de rendimiento y visualizar su comportamiento mediante dashboards.



La solución permite observar indicadores operacionales de la aplicación sin tener que consultar manualmente el estado del proceso Java.



2\. Arquitectura de observabilidad



La solución incorpora cuatro componentes principales:



Componente



Función



ms-producto



Microservicio Spring Boot que expone la API REST



Spring Boot Actuator



Publica información de salud y métricas



Prometheus



Recolecta periódicamente las métricas



Grafana



Presenta las métricas mediante paneles visuales



MySQL se utiliza como base de datos del microservicio.



Flujo de monitoreo



&#x20;                 Cliente HTTP

&#x20;                      |

&#x20;                      v

&#x20;             API ms-producto:8083

&#x20;                      |

&#x20;                      v

&#x20;             Spring Boot Actuator

&#x20;                      |

&#x20;               /actuator/prometheus

&#x20;                      |

&#x20;                      v

&#x20;                  Prometheus

&#x20;                      |

&#x20;                      v

&#x20;                   Grafana

&#x20;                      |

&#x20;                      v

&#x20;            Dashboard de monitoreo



Prometheus consulta periódicamente el endpoint de métricas del microservicio. Grafana consulta a Prometheus y presenta la información mediante visualizaciones.



3\. Instrumentación con Actuator y Micrometer



Se incorporaron las siguientes dependencias en ms-producto/pom.xml:



<dependency>

&#x20;   <groupId>org.springframework.boot</groupId>

&#x20;   <artifactId>spring-boot-starter-actuator</artifactId>

</dependency>



<dependency>

&#x20;   <groupId>io.micrometer</groupId>

&#x20;   <artifactId>micrometer-registry-prometheus</artifactId>

</dependency>



Actuator proporciona endpoints operacionales y Micrometer permite exponer métricas compatibles con Prometheus.



La configuración se incorporó en:



ms-producto/src/main/resources/application.properties



management.endpoints.web.exposure.include=health,info,prometheus

management.endpoint.health.show-details=never

management.metrics.tags.application=ms-producto



La etiqueta application=ms-producto permite identificar las métricas correspondientes a este servicio.



4\. Endpoints de monitoreo



Los endpoints utilizados durante las verificaciones fueron:



Endpoint



Propósito



Resultado comprobado



/actuator/health



Estado de salud de la aplicación



HTTP 200, estado UP



/actuator/prometheus



Exposición de métricas



HTTP 200



/api/productos



Comprobación funcional de la API



HTTP 200



Ejemplos de consulta local:



curl.exe http://localhost:8083/actuator/health



curl.exe http://localhost:8083/actuator/prometheus



curl.exe http://localhost:8083/api/productos



La respuesta de salud verificada fue:



{

&#x20; "groups": \["liveness", "readiness"],

&#x20; "status": "UP"

}



Estos endpoints permiten evaluar tanto el estado del proceso como el funcionamiento básico de la API REST.



5\. Configuración de Prometheus



La configuración del recolector se encuentra en:



ms-producto/observabilidad/prometheus.yml



Se estableció una frecuencia de recolección de métricas de 15 segundos.



global:

&#x20; scrape\_interval: 15s

&#x20; evaluation\_interval: 15s



scrape\_configs:

&#x20; - job\_name: "ms-producto"

&#x20;   metrics\_path: /actuator/prometheus

&#x20;   static\_configs:

&#x20;     - targets: \["ms-producto:8083"]



Prometheus accede al microservicio utilizando el nombre del servicio Docker y su puerto interno.



La consulta de disponibilidad utilizada fue:



up{job="ms-producto"}



Durante las pruebas, su resultado fue 1, indicando que Prometheus podía consultar satisfactoriamente el objetivo configurado.



6\. Configuración de Grafana



Grafana se incorporó mediante el archivo:



ms-producto/compose.observabilidad.yaml



El servicio utiliza el puerto local 3000 y consulta a Prometheus en:



http://prometheus:9090



Se configuró el aprovisionamiento automático de la fuente de datos y del dashboard.



Archivos principales:



observabilidad/grafana/provisioning/datasources/prometheus.yaml



observabilidad/grafana/provisioning/dashboards/dashboards.yaml



observabilidad/grafana/dashboard-ms-producto.json



La fuente de datos aprovisionada utiliza el nombre prometheus-ep3 y el identificador prometheus.



Esta configuración permite conservar el dashboard como código versionado, evitando depender exclusivamente de cambios manuales en la interfaz de Grafana.



7\. Dashboard implementado



Se creó el dashboard:



EP3 - Observabilidad ms-producto.



Contiene cinco paneles operacionales.



7.1. Disponibilidad del microservicio



up{job="ms-producto"}



Un valor de 1 indica que el objetivo está disponible para Prometheus. Un valor de 0 indica un fallo en la recolección.



7.2. Uso de CPU



process\_cpu\_usage{application="ms-producto"} \* 100



Permite visualizar el porcentaje de CPU utilizado por el proceso de la aplicación, según la métrica reportada por la JVM.



7.3. Memoria utilizada por la JVM



sum(jvm\_memory\_used\_bytes{application="ms-producto",area="heap"})



Permite observar la memoria heap utilizada por la aplicación Java, expresada originalmente en bytes.



7.4. Solicitudes HTTP



sum(rate(http\_server\_requests\_seconds\_count{application="ms-producto",uri!="/actuator/prometheus"}\[5m]))



Permite visualizar la tasa de solicitudes HTTP por segundo durante una ventana de cinco minutos, excluyendo el endpoint de métricas.



Se generaron solicitudes de prueba al endpoint /api/productos para comprobar la visualización de tráfico.



7.5. Eventos de error



sum(rate(logback\_events\_total{application="ms-producto",level="error"}\[5m]))



Permite visualizar la tasa de eventos registrados con nivel ERROR, siempre que la métrica esté disponible y etiquetada como corresponde.



Durante la validación inicial, el panel mostró un valor de cero.



Este indicador no sustituye una plataforma de consulta de logs centralizados.



8\. Despliegue local de observabilidad



Los servicios fueron configurados mediante Docker Compose.



Para iniciar el sistema completo desde la carpeta ms-producto:



docker compose -f compose.yaml -f compose.observabilidad.yaml up -d --build



Para comprobar el estado de los contenedores:



docker compose -f compose.yaml -f compose.observabilidad.yaml ps



Direcciones utilizadas:



Servicio



Dirección local



API REST



http://localhost:8083/api/productos



Actuator Health



http://localhost:8083/actuator/health



Prometheus



http://localhost:9090



Grafana



http://localhost:3000



La ejecución local permitió comprobar el funcionamiento conjunto de MySQL, Spring Boot, Prometheus y Grafana.



9\. Validación técnica



Las pruebas realizadas incluyeron:



Construcción y ejecución del microservicio.



Comprobación de disponibilidad mediante Actuator.



Verificación de la exposición de métricas Prometheus.



Comprobación de la conexión entre Prometheus y ms-producto.



Consulta de up{job="ms-producto"}.



Configuración de Grafana y visualización de cinco paneles.



Generación de tráfico HTTP de prueba.



Reinicio de Grafana y verificación del aprovisionamiento automático del dashboard.



Se corrigieron problemas relacionados con el identificador de la fuente de datos y la codificación UTF-8 del archivo JSON del dashboard.



Después de estas correcciones, se verificó que Grafana podía cargar la configuración y mostrar las métricas.



10\. Evidencias requeridas



Se recomienda incorporar las siguientes capturas:



Evidencia



Indicador que respalda



Actuator Health con estado UP



IE1



Prometheus con consulta up=1



IE1



Dashboard Grafana con cinco paneles



IE1 e IE3



Contenedores Docker en ejecución



IE1



Archivos de configuración versionados



IE4



Las capturas deben acompañarse de una breve explicación del resultado observado.



11\. Limitaciones actuales



La implementación descrita corresponde al monitoreo local.



Todavía deben completarse:



Centralización y consulta de logs mediante una herramienta especializada.



Métricas de duración del despliegue y cobertura de pruebas en Grafana.



Monitoreo de los servicios desplegados en Kubernetes.



Integración de observabilidad con la infraestructura en la nube.



Configuración y validación de alertas operacionales, si corresponde a los requisitos finales.



Estas actividades deberán integrarse a la arquitectura conjunta antes de la entrega definitiva.



12\. Decisiones técnicas



Se utilizó Actuator para exponer información operacional directamente desde Spring Boot y Micrometer para adaptar las métricas al formato de Prometheus.



Prometheus se seleccionó como recolector de series temporales por su integración con aplicaciones instrumentadas y su lenguaje de consultas PromQL.



Grafana se utilizó para construir visualizaciones que facilitan la interpretación de la disponibilidad, el consumo de recursos y la actividad HTTP.



La configuración del dashboard mediante archivos versionados permite reproducir y mantener las visualizaciones utilizando el repositorio del proyecto.
