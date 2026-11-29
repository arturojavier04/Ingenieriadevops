EP3 — Documentación del pipeline CI/CD



Proyecto: Ingeniería DevOps — ms-producto

Asignatura: Ingeniería DevOps

Tecnologías: GitHub Actions, Maven, Java 21, Spring Boot, Docker, Python, Trivy y SonarQube Cloud

Indicadores relacionados: IE4, IE5 e IE6



1\. Objetivo



Diseñar e implementar un pipeline de integración continua y despliegue automatizado para el microservicio ms-producto, incorporando verificaciones de calidad, pruebas funcionales y controles de seguridad.



El objetivo es impedir que cambios que incumplan las políticas establecidas avancen hacia la etapa de despliegue.



2\. Ubicación del pipeline



El workflow principal se encuentra en:



.github/workflows/ci-cd.yml



Se ejecuta mediante GitHub Actions.



Está configurado para activarse con:



Push a main, develop y feature/ep3-observabilidad.



Pull Requests dirigidos a esas ramas.



Ejecución manual mediante workflow\_dispatch.



La etapa de despliegue simulado no se ejecuta en eventos pull\_request.



3\. Arquitectura del pipeline



El pipeline se organiza en cinco trabajos principales.



Etapas de verificación independientes:



Análisis de calidad mediante SonarQube.



Análisis de vulnerabilidades mediante Trivy.



Auditoría de seguridad mediante Python.



Pruebas automatizadas y construcción del JAR mediante Maven.



Etapa dependiente:



Construcción de imagen y despliegue simulado con Docker.



Los primeros cuatro trabajos pueden ejecutarse de forma paralela.



El despliegue utiliza la siguiente configuración:



needs:

&#x20; - pruebas

&#x20; - auditoria

&#x20; - vulnerabilidades

&#x20; - sonarqube



Por lo tanto, si cualquiera de esos trabajos falla, el despliegue no continúa.



4\. Análisis de calidad: SonarQube



El trabajo sonarqube utiliza Java 21 y Maven.



Primero compila el proyecto y ejecuta sus pruebas automatizadas.



Después se autentica en SonarQube Cloud mediante OIDC y ejecuta el análisis estático.



Se configuró:



sonar.qualitygate.wait=true



Esto permite esperar el resultado del Quality Gate antes de finalizar el trabajo.



El Quality Gate evalúa el cumplimiento de los criterios de calidad configurados en SonarQube.



Evidencia: En la ejecución #33, el análisis SonarQube finalizó correctamente.



5\. Análisis de vulnerabilidades: Trivy



El trabajo vulnerabilidades prepara el entorno Java y resuelve las dependencias Maven.



Posteriormente ejecuta Trivy sobre los archivos del proyecto.



Configuración principal:



scan-type: fs

scan-ref: ms-producto

scanners: vuln

severity: CRITICAL

ignore-unfixed: true

exit-code: '1'



Esta política rechaza el trabajo cuando Trivy identifica vulnerabilidades críticas que cumplen los criterios configurados.



Durante la implementación se detectaron vulnerabilidades en dependencias transitivas y se actualizó Spring Boot.



Tras la actualización, se obtuvo una ejecución del análisis que cumplió la política definida.



6\. Auditoría automatizada: Python



El trabajo auditoria ejecuta:



python3 scripts/auditoria\_ep3.py



El script verifica configuraciones de seguridad del Dockerfile y la ausencia de determinados archivos sensibles en el repositorio.



El trabajo falla si detecta un incumplimiento.



Este mecanismo permite implementar políticas propias y comprobarlas automáticamente en cada ejecución del pipeline.



7\. Pruebas automatizadas: Maven



El trabajo pruebas ejecuta:



mvn -B -ntp clean verify



Esta instrucción realiza la compilación, ejecución de pruebas y generación del artefacto Java.



Durante la implementación se verificó que el proyecto completara satisfactoriamente ocho pruebas automatizadas.



Los resultados JUnit se conservan como artefactos de GitHub Actions.



También se almacena el archivo JAR para que pueda ser utilizado posteriormente por Docker.



8\. Construcción y despliegue Docker



El trabajo despliegue depende de la aprobación de los cuatro trabajos anteriores.



Su funcionamiento consiste en:



Descargar el repositorio.



Recuperar el JAR generado durante las pruebas Maven.



Construir una imagen Docker mediante Dockerfile.ci.



Generar contraseñas temporales para MySQL.



Iniciar los servicios mediante Docker Compose.



Comprobar el estado de los contenedores.



Consultar el endpoint /api/productos.



Detener los contenedores al finalizar.



El despliegue se considera exitoso cuando la API responde correctamente con HTTP 200.



Importante: este despliegue se ejecuta dentro del entorno temporal de GitHub Actions. No equivale a un despliegue persistente en Kubernetes ni en una infraestructura cloud.



9\. Reutilización de artefactos



Inicialmente Docker recompilaba el proyecto utilizando Maven dentro del Dockerfile.



Esto provocaba descargas repetidas desde Maven Central y problemas de limitación de solicitudes HTTP 429.



Para corregirlo se implementó un Dockerfile adicional:



ms-producto/Dockerfile.ci



La nueva estrategia utiliza:



actions/upload-artifact para conservar el JAR.



actions/download-artifact para recuperarlo.



Docker para construir una imagen sin volver a ejecutar Maven.



Esta decisión reduce compilaciones duplicadas y evita consultas innecesarias durante el despliegue.



El Dockerfile original se conserva para la construcción local.



10\. Pruebas y evidencias



Ejecución



Resultado



Evidencia



\#24



Pipeline aprobado con auditoría y Maven



Funcionamiento inicial de controles



\#25



Auditoría fallida y despliegue omitido



Bloqueo automático



\#26



Trivy fallido por limitación HTTP 429



Diagnóstico de dependencias



\#29



Pipeline aprobado tras corrección de Docker



Integración de Trivy



\#33



Cinco trabajos aprobados



Integración con SonarQube



Pull Request #22



Verificaciones aprobadas; merge bloqueado



Protección de main



La ejecución #33 finalizó con los cinco trabajos aprobados en aproximadamente 2 minutos y 27 segundos.



Posteriormente se verificó nuevamente la ejecución conjunta de SonarQube, Trivy, auditoría, pruebas y Docker después de reorganizar el workflow.



11\. Protección de la rama principal



Se configuró un ruleset para la rama main.



La política exige utilizar Pull Requests, obtener al menos una revisión aprobatoria y superar las verificaciones automatizadas antes del merge.



El Pull Request #22 permitió comprobar esta restricción: GitHub mostró Merging is blocked debido a la ausencia de la aprobación requerida.



12\. Conclusión técnica de la implementación



El pipeline incorpora controles de calidad, seguridad y pruebas como condiciones obligatorias para continuar hacia el despliegue simulado.



Su estructura modular permite añadir futuras etapas, como análisis de cobertura, construcción de imágenes para Kubernetes y verificaciones de despliegue en la nube.



La implementación demuestra la automatización de controles preventivos y la capacidad de impedir que cambios que incumplan las políticas definidas avancen en el flujo CI/CD.
