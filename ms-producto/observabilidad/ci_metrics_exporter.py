"""Public GitHub Actions durations + local JaCoCo coverage, exposed for Prometheus.

No credentials needed for this public repo. No code execution or GitHub writes.
"""
import datetime as dt
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = os.getenv('GITHUB_REPOSITORY', 'arturojavier04/Ingenieriadevops')
BRANCH = os.getenv('GITHUB_BRANCH', 'feature/ep3-observabilidad')
WORKFLOW = os.getenv('GITHUB_WORKFLOW', 'ci-cd.yml')
JACOCO_XML = os.getenv('JACOCO_XML', '/data/jacoco/jacoco.xml')
REFRESH_SECONDS = 600
_lock = threading.Lock()
_cache = {'at': 0.0, 'github_ok': 0, 'pipeline': None, 'docker': None, 'run': None}


def _api(url):
    req = urllib.request.Request(url, headers={
        'User-Agent': 'ep3-ci-metrics-exporter',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    })
    with urllib.request.urlopen(req, timeout=12) as response:
        return json.load(response)


def _seconds(a, b):
    try:
        def parse(s):
            return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
        return max(0.0, (parse(b) - parse(a)).total_seconds())
    except (ValueError, TypeError, AttributeError):
        return None


def _refresh():
    now = time.monotonic()
    with _lock:
        if now - _cache['at'] < REFRESH_SECONDS:
            return dict(_cache)
        # Throttle failed requests too, to respect the unauthenticated API limit.
        _cache['at'] = now
        query = urllib.parse.urlencode({'branch': BRANCH, 'event': 'push', 'status': 'completed', 'per_page': 5})
        base = f'https://api.github.com/repos/{REPO}/actions'
        result = dict(_cache)
        try:
            runs = _api(f'{base}/workflows/{urllib.parse.quote(WORKFLOW)}/runs?{query}').get('workflow_runs', [])
            # Take the newest successful run, so a temporary failure doesn't remove the dashboard.
            run = next((r for r in runs if r.get('conclusion') == 'success'), None)
            if not run:
                raise ValueError('No successful workflow push runs were found')
            jobs = _api(f'{base}/runs/{run["id"]}/jobs?per_page=100').get('jobs', [])
            active = [j for j in jobs if j.get('started_at') and j.get('completed_at')]
            if not active:
                raise ValueError('Successful run has no completed jobs')
            starts = min(j['started_at'] for j in active)
            ends = max(j['completed_at'] for j in active)
            docker = next((j for j in active if 'Despliegue simulado con Docker' in j.get('name', '')), None)
            pipeline = _seconds(starts, ends)
            docker_seconds = _seconds(docker['started_at'], docker['completed_at']) if docker else None
            result.update(github_ok=1, pipeline=pipeline, docker=docker_seconds, run=run.get('run_number'))
        except (urllib.error.URLError, TimeoutError, ValueError, KeyError, json.JSONDecodeError) as exc:
            print(f'GitHub API unavailable; keeping last values: {exc}', flush=True)
            result['github_ok'] = 0
        _cache.update(result)
        return dict(_cache)


def _coverage():
    try:
        tree = ET.parse(JACOCO_XML)
        counters = [c for c in tree.getroot().findall('counter') if c.get('type') == 'LINE']
        counter = counters[-1]
        covered, missed = int(counter.get('covered')), int(counter.get('missed'))
        if covered + missed:
            return 100.0 * covered / (covered + missed)
    except (OSError, ValueError, IndexError, AttributeError, ET.ParseError):
        pass
    return None


def _metrics():
    r = _refresh()
    lines = [
        '# HELP ep3_github_api_ok Whether the GitHub Actions API fetched successfully (1 or 0).',
        '# TYPE ep3_github_api_ok gauge',
        f'ep3_github_api_ok {r["github_ok"]}',
    ]
    for name, description, value in [
        ('ep3_pipeline_duration_seconds', 'Elapsed duration of the latest successful push workflow, from first job start to last job finish.', r['pipeline']),
        ('ep3_docker_job_duration_seconds', 'Duration of the Docker deployment-simulation job in the latest successful push workflow.', r['docker']),
        ('ep3_jacoco_line_coverage_percent', 'Local JaCoCo total line coverage percentage from the mounted XML; not CI run coverage.', _coverage()),
    ]:
        lines.extend((f'# HELP {name} {description}', f'# TYPE {name} gauge'))
        if value is not None:
            lines.append(f'{name} {value:.4f}')
    lines += ['# HELP ep3_github_run_number Latest successful push run number observed.', '# TYPE ep3_github_run_number gauge']
    if r['run'] is not None:
        lines.append(f'ep3_github_run_number {r["run"]}')
    return '\n'.join(lines) + '\n'


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/metrics':
            self.send_error(404)
            return
        body = _metrics().encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain; version=0.0.4; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', 9109), Handler).serve_forever()
