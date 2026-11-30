"""Security rules tested against temporary files with synthetic inputs."""

from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import auditoria_ep3 as auditoria


DOCKERFILE = """FROM maven:3.9-eclipse-temurin-21 AS build
FROM eclipse-temurin:21-jre
USER 10001:10001
HEALTHCHECK CMD curl -fsS http://localhost:8083/api/productos
ENTRYPOINT ["java", "-jar", "app.jar"]
"""


class AuditoriaTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        for path in auditoria.DOCKERFILES:
            self.write(path, DOCKERFILE)

    def write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_legitimate_placeholders_roles_and_documentation(self):
        self.write(".env.example", "MYSQL_PASSWORD=replace-me\nAPI_KEY=<value>\n")
        self.write("README.md", "PASSWORD=description-of-variable\n")
        self.write(".github/workflows/ci.yml", "  id-token: write\n")
        self.write("compose.yaml", "image: mysql:8.4\nMYSQL_PASSWORD: ${MYSQL_PASSWORD}\n")
        files = [".env.example", "README.md", ".github/workflows/ci.yml", "compose.yaml"]
        self.assertEqual(auditoria.audit(self.root, files), [])

    def test_sensitive_filenames_and_known_token_formats(self):
        synthetic = "gh" + "p_" + "x" * 36
        self.write("config.properties", "client.value=" + synthetic)
        self.write("config.txt", "-----BEGIN " + "OPENSSH PRIVATE KEY-----\n")
        self.write(".env.local", "")
        self.write("id_ed25519", "")
        self.write("old.p12", "")
        files = [".env.local", "id_ed25519", "old.p12", "config.properties", "config.txt"]
        failures = auditoria.audit(self.root, files)
        self.assertEqual(len(failures), 5)
        self.assertNotIn(synthetic, "\n".join(failures))

    def test_checks_effective_final_docker_stage_and_disabled_healthcheck(self):
        self.write(auditoria.DOCKERFILES[0], """FROM eclipse-temurin:21-jre AS build
USER 10001
FROM ubuntu:latest
USER 0:0
HEALTHCHECK NONE
ENTRYPOINT []
""")
        combined = "\n".join(auditoria.audit(self.root, []))
        for instruction in ("FROM", "USER", "HEALTHCHECK", "ENTRYPOINT"):
            self.assertIn(instruction, combined)

    def test_compose_rejects_floating_image_privilege_and_socket(self):
        self.write("compose.yaml", """services:
  test:
    image: service:latest
    privileged: true
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
""")
        self.assertEqual(len(auditoria.audit(self.root, ["compose.yaml"])), 3)

    def test_cli_nonzero_on_tracked_credential_without_printing_value(self):
        fake = "synthetic-" + "value-only-for-this-test"
        self.write("settings.properties", "service.password=" + fake)
        script = self.root / "scripts" / "auditoria_ep3.py"
        script.parent.mkdir()
        shutil.copyfile(auditoria.__file__, script)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "add", "settings.properties"], cwd=self.root, check=True)
        result = subprocess.run([sys.executable, "-B", str(script)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("settings.properties:1", result.stdout)
        self.assertNotIn(fake, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
