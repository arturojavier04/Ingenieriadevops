EP3 — Arquitectura técnica del proyecto Ingeniería DevOps



Proyecto: ms-producto

Asignatura: Ingeniería DevOps

Arquitectura: Microservicio REST con persistencia, observabilidad y pipeline CI/CD automatizado

Estado: Arquitectura local y CI/CD implementados. Kubernetes y despliegue cloud pendientes de integración.



1\. Objetivo de la arquitectura



El proyecto tiene como objetivo implementar y administrar un microservicio de productos utilizando tecnologías de desarrollo backend, contenedorización, integración continua, seguridad y observabilidad.



Durante la Evaluación Parcial 3 se extendió la implementación realizada anteriormente, incorporando herramientas para supervisar la aplicación, verificar automáticamente la calidad del código y controlar los despliegues.



La arquitectura se organiza en tres áreas principales:



Aplicación: microservicio Java y base de datos MySQL.



Observabilidad: Spring Boot Actuator, Prometheus y Grafana.



Automatización: GitHub Actions, Maven, Python, Trivy, SonarQube y Docker.



El despliegue en Kubernetes se considera una ampliación pendiente y será implementado de forma independiente antes de la integración final.



2\. Componentes principales



Componente



Tecnología



Responsabilidad



Backend



Java 21 y Spring Boot



Implementar la API REST



Persistencia



Spring Data JPA



Acceso a los datos



Base de datos



MySQL 8.4



Almacenamiento persistente



Construcción



Maven



Compilación, pruebas y empaquetado



Contenedores



Docker



Empaquetado y ejecución



Orquestación local



Docker Compose



Inicio y conexión de servicios



Instrumentación



Actuator y Micrometer



Exposición de métricas



Métricas



Prometheus



Recolección y almacenamiento temporal



Visualización



Grafana



Dashboard de observabilidad



CI/CD



GitHub Actions



Automatización de verificaciones



Seguridad



Python y Trivy



Auditoría y vulnerabilidades



Calidad



SonarQube Cloud



Análisis estático y Quality Gate



Gobierno del código



GitHub Rulesets



Protección de la rama principal



3\. Arquitectura de ejecución local



El microservicio ms-producto se ejecuta mediante Docker Compose, junto con una base de datos MySQL.



La API REST utiliza el puerto 8083 para atender solicitudes HTTP.



Diagrama lógico



&#x20;                     Usuario / Cliente HTTP

&#x20;                               |

&#x20;                               v

&#x20;                   +-----------------------+

&#x20;                   | API REST ms-producto  |

&#x20;                   | Spring Boot / Java 21 |

&#x20;                   |       :8083           |

&#x20;                   +-----------------------+

&#x20;                        |             |

&#x20;                        |             +-----------------+

&#x20;                        v                               |

&#x20;                  +-----------+                         v

&#x20;                  | MySQL 8.4 |                  Spring Boot Actuator

&#x20;                  | Base de   |                         |

&#x20;                  | datos     |                         v

&#x20;                  +-----------+                 /actuator/prometheus

&#x20;                                                         |

&#x20;                                                         v

&#x20;                                                  +------------+

&#x20;                                                  | Prometheus |

&#x20;                                                  |   :9090    |

&#x20;                                                  +------------+

&#x20;                                                         |

&#x20;                                                         v

&#x20;                                                  +------------+

&#x20;                                                  |  Grafana   |

&#x20;                                                  |   :3000    |

&#x20;                                                  +------------+



El microservicio se comunica con MySQL para persistir y consultar información.



En paralelo, Actuator y Micrometer proporcionan métricas que Prometheus recolecta periódicamente.



Grafana consulta estas métricas y las presenta mediante paneles visuales.



4\. Estructura del microservicio



El backend utiliza una organización basada en capas de Spring Boot.



Entre sus componentes principales se encuentran:



Controller: recibe las solicitudes HTTP y entrega las respuestas de la API.



Service: implementa las operaciones y reglas de negocio.



Repository: proporciona acceso a los datos mediante Spring Data JPA.



Model o Entity: representa los datos persistentes de la aplicación.



Esta separación permite mantener responsabilidades diferenciadas y facilita las pruebas automatizadas.



Las pruebas existentes verifican operaciones de los controladores y el arranque del contexto de Spring Boot.



5\. Base de datos



El sistema utiliza MySQL 8.4 como motor de persistencia en el entorno Docker.



La base de datos se administra mediante un servicio de Docker Compose.



Se utilizan variables de entorno para suministrar las credenciales necesarias durante la ejecución.



En GitHub Actions, el trabajo de despliegue genera contraseñas temporales para evitar almacenar contraseñas fijas dentro del workflow.



Los archivos locales .env no deben incorporarse al repositorio cuando contienen información sensible.



6\. Contenedorización



El proyecto utiliza dos Dockerfiles.



Dockerfile principal



Ubicación:



ms-producto/Dockerfile



Se utiliza para construir el microservicio desde el código fuente mediante una compilación Maven.



Incluye:



Construcción con Maven y Java 21.



Imagen final basada en Java 21 JRE.



Usuario de ejecución sin privilegios de root.



Healthcheck HTTP.



Instrucción de inicio mediante ENTRYPOINT.



Dockerfile para CI/CD



Ubicación:



ms-producto/Dockerfile.ci



Se utiliza en el pipeline para generar una imagen a partir del JAR previamente compilado.



Este diseño evita realizar una segunda compilación Maven durante el despliegue automatizado.



La reutilización del artefacto reduce descargas duplicadas y mejora la separación entre las fases de construcción y ejecución.



7\. Sistema de observabilidad



La solución utiliza tres herramientas complementarias.



Spring Boot Actuator



Expone endpoints operacionales para consultar el estado de salud y las métricas de la aplicación.



Endpoints principales:



/actuator/health



/actuator/prometheus



Prometheus



Consulta el endpoint de métricas cada 15 segundos.



La configuración se encuentra en:



ms-producto/observabilidad/prometheus.yml



Su función es recolectar métricas de disponibilidad, uso de recursos y actividad de la aplicación.



Grafana



Permite consultar y visualizar las métricas recolectadas.



El dashboard implementado contiene cinco paneles:



Disponibilidad de ms-producto.



Uso de CPU.



Memoria heap de la JVM.



Tasa de solicitudes HTTP.



Tasa de eventos de error.



El dashboard y la conexión a Prometheus están definidos mediante archivos versionados.



Limitación: esta solución proporciona métricas locales, pero no implementa todavía centralización completa de logs ni monitoreo de Kubernetes.



8\. Arquitectura del pipeline CI/CD



La automatización se encuentra en:



.github/workflows/ci-cd.yml



El pipeline se ejecuta mediante GitHub Actions y contiene cinco trabajos.



&#x20;                PUSH / PULL REQUEST

&#x20;                         |

&#x20;         +---------------+---------------+

&#x20;         |               |               |

&#x20;         v               v               v

&#x20;      Maven           Trivy          SonarQube

&#x20;      Pruebas       Seguridad         Calidad

&#x20;         |               |               |

&#x20;         +---------------+---------------+

&#x20;                         |

&#x20;                  Auditoría Python

&#x20;                         |

&#x20;                         v

&#x20;            Verificación de resultados

&#x20;                         |

&#x20;               +---------+---------+

&#x20;               |                   |

&#x20;               v                   v

&#x20;            APROBADO             FALLIDO

&#x20;               |                   |

&#x20;               v                   v

&#x20;         Docker Compose        Despliegue

&#x20;         (simulado)             bloqueado



En la implementación real, los cuatro trabajos de validación son independientes y pueden ejecutarse en paralelo.



El trabajo despliegue tiene declarada la siguiente dependencia:



needs:

&#x20; - pruebas

&#x20; - auditoria

&#x20; - vulnerabilidades

&#x20; - sonarqube



Esto establece una política de bloqueo del despliegue ante el incumplimiento de cualquiera de las verificaciones obligatorias.



9\. Seguridad de la arquitectura



Se incorporaron controles preventivos en diferentes niveles.



Nivel



Control



Imagen Docker



Usuario no root y healthcheck



Repositorio



Auditoría de archivos sensibles versionados



Dependencias



Trivy con política de vulnerabilidades críticas



Código fuente



SonarQube con Quality Gate



Integración



GitHub Ruleset para proteger main



CI/CD



Dependencias obligatorias entre trabajos



La ejecución controlada #25 permitió comprobar que un incumplimiento de seguridad bloquea automáticamente el despliegue.



El Pull Request #22 permitió demostrar que las verificaciones aprobadas no sustituyen la revisión humana exigida por la política de integración.



10\. Validación técnica



Durante el desarrollo se realizaron las siguientes comprobaciones:



Ejecución satisfactoria de ocho pruebas automatizadas.



Compilación y empaquetado del microservicio.



Verificación HTTP 200 de la API REST.



Consulta del estado UP de Actuator.



Recolección de métricas mediante Prometheus.



Visualización de cinco paneles en Grafana.



Análisis de vulnerabilidades mediante Trivy.



Análisis de calidad mediante SonarQube.



Demostración de bloqueo automático del despliegue.



Ejecución exitosa del pipeline completo.



Verificación de la protección de main mediante Pull Request.



Estas comprobaciones demuestran el funcionamiento de los componentes implementados hasta esta etapa.



11\. Evolución prevista: Kubernetes y nube



La siguiente ampliación de la arquitectura contempla desplegar el microservicio en Kubernetes sobre infraestructura cloud.



Esta sección será completada una vez que se implemente y valide el despliegue correspondiente.



Aspectos que deben documentarse posteriormente:



Proveedor cloud utilizado.



Infraestructura y configuración del clúster.



Manifiestos Kubernetes.



Configuración de Deployments, Services y Secrets.



Estrategia de exposición del microservicio.



Persistencia y conexión con la base de datos.



Monitoreo y trazabilidad de los servicios desplegados.



Evidencia de disponibilidad y pruebas del entorno.



Estado actual: pendiente de implementación y validación por el integrante responsable.



12\. Decisiones y consideraciones técnicas



La arquitectura separa la construcción del microservicio, el control de calidad y la ejecución en contenedores.



Se adoptaron herramientas especializadas para cada responsabilidad, permitiendo mantener controles independientes y facilitar el diagnóstico de errores.



La reutilización del JAR entre Maven y Docker evita reconstrucciones innecesarias.



El aprovisionamiento de Grafana mediante archivos facilita la reproducción de las configuraciones.



Las dependencias del pipeline permiten aplicar políticas de seguridad antes del despliegue.



La protección de main añade una revisión humana al proceso de integración.



La arquitectura puede ampliarse incorporando Kubernetes, métricas del pipeline y centralización de logs, manteniendo los controles implementados.
