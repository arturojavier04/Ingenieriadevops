"""Expose the latest completed push attempt without reusing older metrics."""

import datetime as dt
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.getenv("GITHUB_REPOSITORY", "arturojavier04/Ingenieriadevops")
BRANCH = os.getenv("GITHUB_BRANCH", "feature/ep3-observabilidad")
WORKFLOW = os.getenv("GITHUB_WORKFLOW", "ci-cd.yml")
TOKEN_PATH = Path("/run/secrets/ep3_github_actions_token")
REFRESH_SECONDS = 300
MAX_AGE_SECONDS = 7 * 24 * 3600
MAX_ZIP_BYTES = 65536
MAX_JSON_BYTES = 4096
DOCKER_JOB = "Despliegue simulado con Docker"
METRICS = {
    "ep3_github_api_ok": "Public workflow and job API request succeeded.",
    "ep3_ci_stale": "Selected completed run exceeds the seven-day freshness limit.",
    "ep3_ci_coverage_status": "Coverage status: 0 unknown, 1 available, 2 missing, 3 authorization required, 4 error, 5 stale.",
    "ep3_ci_deployment_status": "Deployment measurement status: same codes as coverage.",
    "ep3_workflow_duration_seconds": "Selected attempt: run start through last completed executed job.",
    "ep3_docker_job_duration_seconds": "Selected attempt: full Docker simulation job.",
    "ep3_simulated_deployment_duration_seconds": "Docker Compose start through HTTP 200 or failure.",
    "ep3_simulated_deployment_success": "Docker simulation outcome: 1 ready, 0 failed.",
    "ep3_ci_jacoco_line_coverage_percent": "Global JaCoCo line coverage from the selected CI attempt.",
    "ep3_github_run_number": "Selected GitHub Actions run number.",
    "ep3_github_run_id": "Selected GitHub Actions run ID.",
    "ep3_github_run_attempt": "Selected GitHub Actions run attempt.",
    "ep3_ci_last_refresh_timestamp_seconds": "Unix timestamp of the successful metadata refresh for this snapshot.",
    "ep3_ci_run_completed_timestamp_seconds": "Unix timestamp of the last executed job completion.",
    "ep3_ci_run_info": "Information about the selected run commit.",
}
UNKNOWN, AVAILABLE, MISSING, AUTH_REQUIRED, ERROR, STALE = range(6)
_lock = threading.Lock()
_next_refresh = 0.0
_snapshot = {}


class GitHubError(Exception):
    def __init__(self, status=0, retry_delay=0):
        super().__init__(f"HTTP {status}" if status else "network error")
        self.status = status
        self.retry_delay = retry_delay


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _retry_delay(headers):
    delays = []
    for field, offset in (("Retry-After", 0), ("X-RateLimit-Reset", time.time())):
        if field == "X-RateLimit-Reset" and headers.get("X-RateLimit-Remaining") != "0":
            continue
        try:
            delays.append(float(headers[field]) - offset)
        except (ValueError, TypeError, KeyError):
            pass
    return max([0, *delays])


def _request(url, token=None, max_bytes=2_000_000, redirect=False):
    headers = {"User-Agent": "ep3-ci-metrics-exporter"}
    if not redirect:
        headers.update(Accept="application/vnd.github+json", **{"X-GitHub-Api-Version": "2022-11-28"})
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=6) as response:
            body = response.read(max_bytes + 1)
            if len(body) > max_bytes:
                raise ValueError("Response exceeds size limit")
            return body
    except urllib.error.HTTPError as exc:
        with exc:
            if not redirect and token and exc.code == 302:
                location = exc.headers.get("Location", "")
                destination = urllib.parse.urlparse(location)
                if destination.scheme == "https" and destination.hostname and not destination.username:
                    # The signed storage URL is fetched without GitHub credentials.
                    return _request(location, max_bytes=max_bytes, redirect=True)
            raise GitHubError(exc.code, _retry_delay(exc.headers)) from None
    except (OSError, urllib.error.URLError):
        raise GitHubError() from None


def _api(url, token=None):
    return json.loads(_request(url, token))


def _artifact_json(base, artifact, kind, token):
    archive = _request(f"{base}/artifacts/{int(artifact['id'])}/zip", token, MAX_ZIP_BYTES)
    digest = artifact.get("digest")
    if digest and digest != "sha256:" + hashlib.sha256(archive).hexdigest():
        raise ValueError("Artifact digest mismatch")
    with zipfile.ZipFile(io.BytesIO(archive)) as contents:
        members = contents.infolist()
        if len(members) != 1 or members[0].filename != f"{kind}.json" or members[0].file_size > MAX_JSON_BYTES:
            raise ValueError("Unexpected artifact contents")
        return json.loads(contents.read(members[0]))


def _timestamp(value):
    stamp = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Timestamp requires a timezone")
    return stamp.timestamp()


def _duration(start, end):
    if not start or not end:
        return None
    duration = _timestamp(end) - _timestamp(start)
    return duration if duration >= 0 else None


def _artifact_metrics(record, kind, run):
    if (record["schema"], record["kind"], record["run_id"], record["run_attempt"], record["commit"]) != (
        1, kind, run["id"], run["run_attempt"], run["head_sha"],
    ):
        raise ValueError("Artifact does not match selected attempt")
    _timestamp(record["measured_at"])
    if kind == "coverage":
        covered, missed = record["covered"], record["missed"]
        if any(type(n) is not int or n < 0 for n in (covered, missed)) or covered + missed == 0:
            raise ValueError("Invalid coverage totals")
        return {"ep3_ci_jacoco_line_coverage_percent": 100.0 * covered / (covered + missed)}
    duration, result = record["duration_seconds"], record["result"]
    if (type(duration) not in (int, float) or not math.isfinite(duration) or duration < 0
            or result not in ("success", "compose_failed", "readiness_timeout")):
        raise ValueError("Invalid deployment measurement")
    return {
        "ep3_simulated_deployment_duration_seconds": duration,
        "ep3_simulated_deployment_success": int(result == "success"),
    }


def _artifact_status(error):
    if error.status in (404, 410):
        return MISSING
    if error.status == 401 or (error.status == 403 and not error.retry_delay):
        return AUTH_REQUIRED
    return ERROR


def collect(now, token=None):
    """Return metrics and any GitHub retry delay for this refresh."""
    metrics = {"ep3_github_api_ok": 0, "ep3_ci_coverage_status": UNKNOWN, "ep3_ci_deployment_status": UNKNOWN}
    base = f"https://api.github.com/repos/{REPO}/actions"
    query = urllib.parse.urlencode({"branch": BRANCH, "event": "push", "status": "completed", "per_page": 1})
    try:
        runs = _api(f"{base}/workflows/{urllib.parse.quote(WORKFLOW, safe='')}/runs?{query}", token)["workflow_runs"]
        if not runs:
            return dict(metrics, ep3_github_api_ok=1, ep3_ci_last_refresh_timestamp_seconds=now), 0
        run = runs[0]
        run_id, attempt, sha = int(run["id"]), int(run["run_attempt"]), run["head_sha"]
        if not re.fullmatch(r"[0-9a-f]{40}", sha):
            raise ValueError("Invalid run commit")
        jobs = _api(f"{base}/runs/{run_id}/attempts/{attempt}/jobs?per_page=100", token)["jobs"]
        executed = [j for j in jobs if j.get("completed_at") and j.get("started_at")
                    and j.get("conclusion") != "skipped"]
        if not executed:
            raise ValueError("No completed executed jobs")
        end = max(j["completed_at"] for j in executed)
        completed_at = _timestamp(end)
        workflow = _duration(run["run_started_at"], end)
        docker = next((j for j in executed if j["name"] == DOCKER_JOB), None)
        job = _duration(docker["started_at"], docker["completed_at"]) if docker else None
    except GitHubError as exc:
        print(f"GitHub metadata unavailable: {exc}", flush=True)
        return metrics, exc.retry_delay
    except (ValueError, KeyError, TypeError, AttributeError):
        print("Unexpected GitHub metadata", flush=True)
        return metrics, 0

    stale = now - completed_at > MAX_AGE_SECONDS
    metrics.update(
        ep3_github_api_ok=1, ep3_ci_stale=int(stale), ep3_github_run_id=run_id,
        ep3_github_run_number=run["run_number"], ep3_github_run_attempt=attempt,
        ep3_ci_run_info=sha, ep3_ci_last_refresh_timestamp_seconds=now,
        ep3_ci_run_completed_timestamp_seconds=completed_at,
    )
    kinds = {"coverage": "ep3_ci_coverage_status", "deployment": "ep3_ci_deployment_status"}
    if stale:
        metrics.update({metric: STALE for metric in kinds.values()})
        return metrics, 0

    metrics.update(ep3_workflow_duration_seconds=workflow, ep3_docker_job_duration_seconds=job)
    if not token:
        metrics.update({metric: AUTH_REQUIRED for metric in kinds.values()})
        return metrics, 0
    try:
        artifacts = _api(f"{base}/runs/{run_id}/artifacts?per_page=100", token)["artifacts"]
        by_name = {a["name"]: a for a in artifacts if not a["expired"]}
    except GitHubError as exc:
        metrics.update({metric: _artifact_status(exc) for metric in kinds.values()})
        return metrics, exc.retry_delay
    except (ValueError, KeyError, TypeError):
        metrics.update({metric: ERROR for metric in kinds.values()})
        return metrics, 0

    retry = 0
    for kind, status_metric in kinds.items():
        artifact = by_name.get(f"ep3-{kind}-{attempt}")
        metrics[status_metric] = MISSING
        if artifact is None:
            continue
        if retry:
            metrics[status_metric] = ERROR
            continue
        try:
            metrics.update(_artifact_metrics(_artifact_json(base, artifact, kind, token), kind, run))
            metrics[status_metric] = AVAILABLE
        except GitHubError as exc:
            metrics[status_metric] = _artifact_status(exc)
            retry = exc.retry_delay
        except (ValueError, KeyError, TypeError, OverflowError, RuntimeError, zipfile.BadZipFile):
            metrics[status_metric] = ERROR
    return metrics, retry


def _refresh():
    global _snapshot, _next_refresh
    with _lock:
        now = time.monotonic()
        if now >= _next_refresh:
            try:
                token = TOKEN_PATH.read_text(encoding="utf-8").strip() if TOKEN_PATH.is_file() else None
            except (OSError, UnicodeError):
                token = None
                print("Unable to read the optional GitHub Actions token file", flush=True)
            _snapshot, retry = collect(time.time(), token)
            _next_refresh = time.monotonic() + max(REFRESH_SECONDS, retry)
        return _snapshot


def render(metrics):
    lines = []
    for name, value in metrics.items():
        if value is None:
            continue
        lines.extend((f"# HELP {name} {METRICS[name]}", f"# TYPE {name} gauge"))
        if name == "ep3_ci_run_info":
            lines.append(f'{name}{{commit="{value}"}} 1')
        else:
            lines.append(f"{name} {value}")
    return "\n".join(lines) + "\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return
        body = render(_refresh()).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 9109), Handler).serve_forever()
