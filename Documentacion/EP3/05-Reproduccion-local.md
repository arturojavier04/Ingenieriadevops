# Reproducción local

## Requisitos

- Docker Engine operativo con contenedores Linux y Docker Compose con soporte para `!override` (2.24.4 o posterior). Validado con Docker 29.9.2 y Compose 5.6.1.
- Acceso a los registros de imágenes y Maven Central para la primera construcción. El exportador usa GitHub por HTTPS.
- Git y Python 3 para las pruebas y auditoría Python desde la raíz. Maven y Java 21 se ejecutan mediante `maven:3.9-eclipse-temurin-21`.
- El repositorio contiene `mvnw` y `mvnw.cmd`, pero falta `.mvn/wrapper/maven-wrapper.properties`. El procedimiento usa Maven en Docker.

## Preparación en PowerShell

Desde la raíz de una copia que contenga los cambios EP3:

```powershell
Set-Location ms-producto
Copy-Item .env.example .env.ep3.local
```

Completa `.env.ep3.local` en un editor con valores de desarrollo nuevos para `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD` y `GF_SECURITY_ADMIN_PASSWORD`. El archivo contiene secretos locales e inicializa MySQL y Grafana en volúmenes nuevos. En un volumen existente se conservan las credenciales ya configuradas. No muestres `docker compose config` sin `--quiet` cuando el entorno contiene credenciales.

Crea `.env.ep3.compose.yaml` en el mismo directorio con este contenido. El archivo es local e ignorado por Git.

```yaml
services:
  ms-producto:
    image: ms-producto-ep3-local:dev
    ports: !override
      - "127.0.0.1:18083:8083"
  grafana:
    environment:
      GF_SECURITY_ADMIN_PASSWORD: ${GF_SECURITY_ADMIN_PASSWORD:?Falta la contraseña local de Grafana}
```

El laboratorio de validación usa los mismos nombres de archivos ignorados y publica la API en 18083. Su override asigna la etiqueta local `ms-producto:ep3-local-0b95629`. Para una copia limpia, el ejemplo usa una etiqueta propia. Los archivos Compose versionados siguen siendo la definición de servicios. El Compose base publica 8083 cuando se ejecuta sin override.

Comprueba que 18083, 9090 y 3000 estén libres para la copia que vas a iniciar. Para ejecutar en paralelo, usa otro nombre de proyecto y sustituye cuidadosamente los puertos en el override. Reutiliza el nombre `devops-ep3-local` solo para administrar el entorno que le pertenece.

```powershell
$ep3 = @(
  '--env-file', '.env.ep3.local', '-p', 'devops-ep3-local',
  '-f', 'compose.yaml', '-f', 'compose.observabilidad.yaml',
  '-f', '.env.ep3.compose.yaml'
)
docker compose @ep3 config --quiet
docker compose @ep3 build ms-producto
docker compose @ep3 up -d
docker compose @ep3 ps
```

## Comprobación de servicios

| Qué comprobar | URL o método |
| --- | --- |
| API | [Listado de productos](http://127.0.0.1:18083/api/productos), HTTP 200 |
| Actuator | [Health](http://127.0.0.1:18083/actuator/health), HTTP 200 y `UP`. [Info](http://127.0.0.1:18083/actuator/info) y [Prometheus](http://127.0.0.1:18083/actuator/prometheus), HTTP 200 |
| Prometheus | [Targets](http://127.0.0.1:9090/targets) y [editor de consultas](http://127.0.0.1:9090/query) |
| Grafana | [Inicio de sesión](http://127.0.0.1:3000/login). Usuario `admin` y contraseña local configurada |
| Logs | [Grafana Explore](http://127.0.0.1:3000/explore), datasource **Loki EP3** |
| Exportador | `docker compose @ep3 exec -T ci-metrics-exporter wget -qO- http://127.0.0.1:9109/metrics` |

Consulta las [expresiones PromQL y LogQL](02-Monitoreo.md) y las [series CI/CD](04-Pipeline-CICD.md). Para validar el flujo local basta el modo público del exportador. La lectura opcional de ZIP requiere autorización y queda fuera de esta configuración inicial.

## Pruebas y reportes

Ejecuta Maven desde `ms-producto`. Docker monta el código en `/workspace` y conserva la caché Maven en un volumen aparte.

```powershell
$ep3Module = (Get-Location).Path
docker run --rm --mount "type=bind,source=$ep3Module,target=/workspace" --mount "type=volume,source=devops-ep3-local-maven-cache,target=/root/.m2" -w /workspace maven:3.9-eclipse-temurin-21 mvn -B -ntp '-Dsurefire.exitTimeout=120' clean verify
Set-Location ..
python -B -m unittest discover -s scripts -p 'test_*.py' -v
python -B scripts/auditoria_ep3.py
git diff --check
```

`verify` produce `ms-producto/target/site/jacoco/index.html` y `jacoco.xml`, y aplica los umbrales. Los resultados por suite quedan en `ms-producto/target/surefire-reports/`. Para abrir el HTML en PowerShell usa `Invoke-Item ms-producto/target/site/jacoco/index.html`. Estos directorios se generan localmente y están ignorados.
