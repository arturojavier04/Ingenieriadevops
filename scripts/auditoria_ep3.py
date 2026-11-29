"""Controles de configuración y búsqueda focalizada de credenciales."""

from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
DOCKERFILES = ("ms-producto/Dockerfile", "ms-producto/Dockerfile.ci")
TEXT_EXTENSIONS = {
    ".cfg", ".cmd", ".conf", ".env", ".ini", ".java", ".json", ".md", ".properties",
    ".ps1", ".py", ".sh", ".sql", ".toml", ".txt", ".xml", ".yaml", ".yml",
}
PRIVATE_FILE = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
TOKEN = re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{45,}|(?:AKIA|ASIA)[A-Z0-9]{16})\b")
PRIVATE_KEY = re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")
LITERAL = re.compile(
    r"""(?ix) ^\s*(?:-\s*)?(?:export\s+)?["']?"""
    r"""(?:[\w.-]*[_.-])?(?:password|passwd|secret|token|api[_-]?key|access[_-]?key)"""
    r"""["']?\s*[:=]\s*(?P<value>.*?)\s*$"""
)
PLACEHOLDER = re.compile(
    r"(?i)^(?:<[^>]+>|example|changeme|change[-_ ]?me|replace[-_ ]?me|dummy|placeholder|"
    r"your[-_][\w-]+|x{3,}|(?:example|dummy|placeholder)[-_][\w-]+)$"
)


def issue(path, line, message):
    return f"{path}:{line}: {message}"


def pinned_image(image):
    if re.search(r"@sha256:[0-9a-f]{64}$", image):
        return True
    name = image.rsplit("/", 1)[-1]
    _, separator, tag = name.partition(":")
    return bool(separator and re.match(r"v?\d", tag) and "$" not in tag)


def dockerfile_issues(path, content):
    failures = []
    stages = set()
    runtime = {}
    for i, line in enumerate(content.splitlines(), 1):
        match = re.match(r"\s*(FROM|USER|HEALTHCHECK|ENTRYPOINT)\s+(.+)", line, re.IGNORECASE)
        if not match:
            continue
        instruction, value = match[1].upper(), match[2].strip()
        if instruction == "FROM":
            fields = re.sub(r"^(?:--\S+\s+)+", "", value).split()
            image = fields[0]
            if image.lower() != "scratch" and image.lower() not in stages and not pinned_image(image):
                failures.append(issue(path, i, "FROM requiere versión explícita o digest"))
            if len(fields) >= 3 and fields[1].lower() == "as":
                stages.add(fields[2].lower())
            runtime.clear()
        else:
            runtime[instruction] = (i, value)
    for instruction in ("USER", "HEALTHCHECK", "ENTRYPOINT"):
        i, value = runtime.get(instruction, (1, ""))
        absent = not value or value.upper() == "NONE"
        if instruction == "USER":
            user = value.split(":", 1)[0].strip().lower()
            absent = absent or user == "root" or bool(re.fullmatch(r"0+", user)) or "$" in user
        elif instruction == "ENTRYPOINT":
            absent = absent or bool(re.fullmatch(r"\[\s*\]", value))
        if absent:
            failures.append(issue(path, i, f"{instruction} inválido o ausente en la etapa final"))
    return failures


def sensitive_issues(path, content):
    failures = []
    for i, line in enumerate(content.splitlines(), 1):
        if PRIVATE_KEY.search(line) or TOKEN.search(line):
            failures.append(issue(path, i, "material de clave o token reconocido"))
        # La documentación puede describir variables y políticas legítimas.
        if path.suffix == ".md":
            continue
        assignment = LITERAL.match(line)
        if assignment:
            raw = re.split(r"\s+#", assignment["value"], maxsplit=1)[0].strip().rstrip(",;")
            value = raw.strip("\"'").strip()
            source_expression = path.suffix in (".py", ".java") and not raw.startswith(('"', "'"))
            oidc_permission = path.parent.name == "workflows" and bool(
                re.fullmatch(r"\s*id-token:\s*(?:write|read|none)\s*", line)
            )
            if (not source_expression and not oidc_permission and value
                    and value not in ("null", "~", "None") and not value.startswith(("$", "{{"))
                    and not PLACEHOLDER.fullmatch(value)):
                failures.append(issue(path, i, "asignación literal de credencial"))
        if path.name.startswith("compose") and path.suffix in (".yaml", ".yml"):
            setting = line.strip()
            if setting.startswith("#"):
                continue
            image = re.match(r"""image:\s*['"]?([^'"\s#]+)""", setting)
            # This reference identifies the local build consumed by the CI Docker job.
            local_build = image and path.name == "compose.yaml" and image[1] == "ms-producto:ep2"
            if image and not local_build and not pinned_image(image[1]):
                failures.append(issue(path, i, "imagen Compose requiere versión explícita o digest"))
            if re.match(r"privileged:\s*(?:true|yes|on)\b", setting, re.IGNORECASE):
                failures.append(issue(path, i, "contenedor privilegiado"))
            if re.search(r"(?:docker\.sock|//\./pipe/docker_engine)", setting, re.IGNORECASE):
                failures.append(issue(path, i, "referencia al socket de administración de Docker"))
    return failures


def audit(root, files):
    failures = []
    for filename in sorted(set(files) | set(DOCKERFILES)):
        path = Path(filename)
        name = path.name.lower()
        if ((name == ".env" or name.startswith(".env."))
                and not name.endswith((".example", ".sample", ".template"))):
            failures.append(issue(path, 1, "archivo de entorno local"))
        if path.suffix.lower() in PRIVATE_FILE or re.fullmatch(r"id_(?:rsa|dsa|ecdsa|ed25519)", name):
            failures.append(issue(path, 1, "nombre de archivo de clave o almacén privado"))
        full_path = root / path
        is_dockerfile = filename in DOCKERFILES
        if is_dockerfile and not full_path.is_file():
            failures.append(issue(path, 1, "Dockerfile requerido ausente"))
            continue
        if not (is_dockerfile or path.suffix.lower() in TEXT_EXTENSIONS or name.startswith(".env.")):
            continue
        if full_path.is_symlink() or not full_path.is_file():
            continue
        content = full_path.read_text(encoding="utf-8", errors="replace")
        failures.extend(sensitive_issues(path, content))
        if is_dockerfile:
            failures.extend(dockerfile_issues(path, content))
    return failures


def main(root=ROOT):
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root, capture_output=True, check=True,
    )
    files = result.stdout.decode("utf-8", errors="replace").split("\0")
    failures = audit(root, filter(None, files))
    print("=== EP3: Auditoría de seguridad ===")
    for failure in failures:
        print(f"[ERROR] {failure}")
    print(f"AUDITORÍA RECHAZADA: {len(failures)} incumplimiento(s)" if failures else "AUDITORÍA APROBADA")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
