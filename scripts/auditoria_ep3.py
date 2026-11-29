
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCKERFILE = ROOT / "ms-producto" / "Dockerfile"

errores = []

def comprobar(condicion, mensaje):
    if condicion:
        print(f"[OK] {mensaje}")
    else:
        print(f"[ERROR] {mensaje}")
        errores.append(mensaje)

print("=== EP3: Auditoría de seguridad ===")

dockerfile = DOCKERFILE.read_text(encoding="utf-8")

comprobar(
    bool(re.search(r"(?im)^USER\s+(?!0(?:\s|$)|root(?:\s|$))\S+", dockerfile)),
    "Dockerfile utiliza un usuario no root"
)

comprobar(
    bool(re.search(r"(?im)^HEALTHCHECK\s+", dockerfile)),
    "Dockerfile contiene HEALTHCHECK"
)

comprobar(
    bool(re.search(r"(?im)^ENTRYPOINT\s+", dockerfile)),
    "Dockerfile define ENTRYPOINT"
)

resultado = subprocess.run(
    ["git", "ls-files", "--cached"],
    cwd=ROOT,
    capture_output=True,
    text=True,
    check=True,
)

archivos = resultado.stdout.splitlines()

archivos_env = [
    nombre for nombre in archivos
    if Path(nombre).name == ".env"
    or nombre.endswith((".pem", ".p12", ".pfx"))
]

comprobar(
    not archivos_env,
    "No hay archivos .env ni claves privadas comunes versionados"
)

comprobar(
    False,
    "PRUEBA CONTROLADA EP3: incumplimiento de seguridad simulado"
)
print()
if errores:
    print(f"AUDITORÍA RECHAZADA: {len(errores)} incumplimiento(s)")
    sys.exit(1)

print("AUDITORÍA APROBADA")
sys.exit(0)
