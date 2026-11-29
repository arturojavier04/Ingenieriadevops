"""Controlled tests for the Actions measurement and exporter."""

import datetime as dt
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import MagicMock, patch
import urllib.error
import xml.etree.ElementTree as ET
import zipfile

import ci_metrics

spec = importlib.util.spec_from_file_location(
    "exporter", Path(__file__).resolve().parents[1] / "ms-producto/observabilidad/ci_metrics_exporter.py",
)
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)

RUN = {
    "id": 123456789, "run_number": 7, "run_attempt": 2, "head_sha": "a" * 40,
    "run_started_at": "2026-11-29T12:00:00Z", "conclusion": "success",
}
JOBS = [
    {"name": "Pruebas automatizadas", "started_at": "2026-11-29T12:00:10Z",
     "completed_at": "2026-11-29T12:01:15Z", "conclusion": "success"},
    {"name": exporter.DOCKER_JOB, "started_at": "2026-11-29T12:02:00Z",
     "completed_at": "2026-11-29T12:03:00Z", "conclusion": "success"},
]
NOW = dt.datetime(2026, 11, 29, 12, 4, tzinfo=dt.timezone.utc).timestamp()
COVERAGE = {"id": 1, "name": "ep3-coverage-2", "expired": False}
DEPLOYMENT = {"id": 2, "name": "ep3-deployment-2", "expired": False}


def artifact(kind, **values):
    buffer = io.BytesIO()
    record = dict(
        schema=1, kind=kind, run_id=RUN["id"], run_attempt=2, commit=RUN["head_sha"],
        measured_at="2026-11-29T12:02:25Z",
    )
    record.update(values)
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(f"{kind}.json", json.dumps(record))
    return buffer.getvalue()


class ExporterTests(unittest.TestCase):
    def example(self, artifacts=(), conclusion="success", now=NOW, token="test-only-placeholder", jobs=JOBS):
        api = [
            {"workflow_runs": [dict(RUN, conclusion=conclusion)]},
            {"jobs": jobs},
            {"artifacts": list(artifacts)},
        ]
        return patch.object(exporter, "_api", side_effect=api), now, token

    def test_success_with_zip_artifacts_keeps_three_durations_distinct(self):
        api, now, token = self.example([COVERAGE, DEPLOYMENT])
        zips = [artifact("coverage", covered=33, missed=146),
                artifact("deployment", duration_seconds=25.25, result="success")]
        with api as request, patch.object(exporter, "_request", side_effect=zips):
            m, delay = exporter.collect(now, token)
        self.assertIn("/attempts/2/jobs", request.call_args_list[1].args[0])
        self.assertEqual(delay, 0)
        self.assertEqual(m["ep3_workflow_duration_seconds"], 180)
        self.assertEqual(m["ep3_docker_job_duration_seconds"], 60)
        self.assertEqual(m["ep3_simulated_deployment_duration_seconds"], 25.25)
        self.assertEqual(m["ep3_simulated_deployment_success"], 1)
        self.assertAlmostEqual(m["ep3_ci_jacoco_line_coverage_percent"], 100 * 33 / 179)
        self.assertIn(f'commit="{RUN["head_sha"]}"', exporter.render(m))

    def test_failed_deployment_preserves_duration_and_failure(self):
        jobs = [JOBS[0], dict(JOBS[1], conclusion="failure")]
        api, now, token = self.example([DEPLOYMENT], conclusion="failure", jobs=jobs)
        with api, patch.object(exporter, "_request", return_value=artifact(
            "deployment", duration_seconds=33, result="readiness_timeout",
        )):
            m, _ = exporter.collect(now, token)
        self.assertEqual(m["ep3_simulated_deployment_success"], 0)
        self.assertEqual(m["ep3_simulated_deployment_duration_seconds"], 33)

    def test_absent_expired_or_previous_attempt_artifact_is_not_reused(self):
        previous = dict(COVERAGE, name="ep3-coverage-1")
        api, now, token = self.example([previous, dict(DEPLOYMENT, expired=True)])
        with api, patch.object(exporter, "_request") as download:
            m, _ = exporter.collect(now, token)
        download.assert_not_called()
        self.assertEqual(m["ep3_ci_coverage_status"], exporter.MISSING)
        self.assertEqual(m["ep3_ci_deployment_status"], exporter.MISSING)
        self.assertNotIn("ep3_ci_jacoco_line_coverage_percent ", exporter.render(m))

    def test_public_metadata_without_artifact_token(self):
        api, now, token = self.example(token=None)
        with api as request:
            m, _ = exporter.collect(now, token)
        self.assertEqual(request.call_count, 2)
        self.assertEqual(m["ep3_ci_deployment_status"], exporter.AUTH_REQUIRED)
        self.assertEqual(m["ep3_workflow_duration_seconds"], 180)

    def test_mismatched_commit_or_attempt_is_rejected(self):
        api, now, token = self.example([COVERAGE])
        with api, patch.object(exporter, "_request", return_value=artifact(
            "coverage", covered=33, missed=146, run_attempt=1,
        )):
            m, _ = exporter.collect(now, token)
        self.assertEqual(m["ep3_ci_coverage_status"], exporter.ERROR)

    def test_http_failure_and_rate_limit(self):
        with patch.object(exporter, "_api", side_effect=exporter.GitHubError(429, 900)):
            m, delay = exporter.collect(NOW)
        self.assertEqual(delay, 900)
        self.assertEqual(m["ep3_github_api_ok"], 0)
        self.assertNotIn("ep3_workflow_duration_seconds ", exporter.render(m))

    def test_artifact_http_failure_keeps_public_timing(self):
        api, now, token = self.example([COVERAGE])
        with api, patch.object(exporter, "_request", side_effect=exporter.GitHubError(401)):
            m, _ = exporter.collect(now, token)
        self.assertEqual(m["ep3_ci_coverage_status"], exporter.AUTH_REQUIRED)
        self.assertEqual(m["ep3_workflow_duration_seconds"], 180)

    def test_stale_attempt_keeps_identity_and_drops_measurements(self):
        api, now, token = self.example(now=NOW + exporter.MAX_AGE_SECONDS)
        with api as request:
            m, _ = exporter.collect(now, token)
        self.assertEqual(request.call_count, 2)
        self.assertEqual(m["ep3_ci_stale"], 1)
        self.assertEqual(m["ep3_ci_coverage_status"], exporter.STALE)
        self.assertNotIn("ep3_docker_job_duration_seconds ", exporter.render(m))

    def test_skipped_docker_job_has_no_duration(self):
        api, now, token = self.example(jobs=[JOBS[0], dict(JOBS[1], conclusion="skipped")])
        with api:
            m, _ = exporter.collect(now, token)
        self.assertNotIn("ep3_docker_job_duration_seconds ", exporter.render(m))

    def test_signed_zip_redirect_does_not_forward_authorization(self):
        headers = {"Location": "https://example.invalid/signed"}
        redirect = urllib.error.HTTPError("https://api.github.com/test", 302, "Found", headers, None)
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"zip"
        with patch.object(exporter.urllib.request, "build_opener") as build:
            open_request = build.return_value.open
            open_request.side_effect = [redirect, response]
            self.assertEqual(exporter._request("https://api.github.com/test", token="test-only-placeholder"), b"zip")
        first, second = [call.args[0] for call in open_request.call_args_list]
        self.assertTrue(first.has_header("Authorization"))
        self.assertFalse(second.has_header("Authorization"))

    def test_invalid_zip_preserves_metadata_and_reports_error(self):
        api, now, token = self.example([COVERAGE])
        with api, patch.object(exporter, "_request", return_value=b"not a ZIP"):
            m, _ = exporter.collect(now, token)
        self.assertEqual(m["ep3_ci_coverage_status"], exporter.ERROR)
        self.assertNotIn("ep3_ci_jacoco_line_coverage_percent ", exporter.render(m))


class MeasurementTests(unittest.TestCase):
    def test_valid_global_jacoco_line_counter(self):
        xml = b'<report><package><counter type="LINE" covered="1" missed="0"/></package><counter type="LINE" covered="33" missed="146"/></report>'
        self.assertEqual(ci_metrics.line_counts(io.BytesIO(xml)), {"covered": 33, "missed": 146})

    def test_invalid_jacoco_xml_and_missing_global_counter(self):
        with self.assertRaises(ET.ParseError):
            ci_metrics.line_counts(io.BytesIO(b"<report>"))
        with self.assertRaises(ValueError):
            ci_metrics.line_counts(io.BytesIO(b"<report/>"))

    def test_deploy_measures_compose_and_readiness(self):
        response = MagicMock()
        response.__enter__.return_value.status = 200
        with patch.object(ci_metrics.subprocess, "run") as compose, patch.object(
            ci_metrics.urllib.request, "urlopen", return_value=response,
        ), patch.object(ci_metrics.time, "monotonic", side_effect=[20.0, 33.5]):
            self.assertEqual(ci_metrics.deploy(), {"result": "success", "duration_seconds": 13.5})
        self.assertEqual(compose.call_args.args[0][-2:], ["--pull", "never"])

    def test_deploy_reports_compose_failure(self):
        with patch.object(ci_metrics.subprocess, "run", side_effect=subprocess.CalledProcessError(1, "compose")), patch.object(
            ci_metrics.time, "monotonic", side_effect=[20.0, 22.0],
        ):
            self.assertEqual(ci_metrics.deploy(), {"result": "compose_failed", "duration_seconds": 2.0})

    def test_deploy_reports_readiness_timeout(self):
        with patch.object(ci_metrics.subprocess, "run"), patch.object(
            ci_metrics.urllib.request, "urlopen", side_effect=TimeoutError,
        ) as request, patch.object(ci_metrics.time, "sleep"), patch.object(
            ci_metrics.time, "monotonic", side_effect=[20.0, 110.0],
        ):
            self.assertEqual(ci_metrics.deploy(), {"result": "readiness_timeout", "duration_seconds": 90.0})
        self.assertEqual(request.call_count, 30)


if __name__ == "__main__":
    unittest.main()
