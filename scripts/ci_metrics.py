"""Generate run-scoped coverage and Docker simulation metrics in GitHub Actions."""

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET


def line_counts(xml_path):
    report = ET.parse(xml_path).getroot()
    counters = report.findall("./counter[@type='LINE']")
    if report.tag != "report" or len(counters) != 1:
        raise ValueError("JaCoCo must contain one global LINE counter")
    covered, missed = (int(counters[0].attrib[key]) for key in ("covered", "missed"))
    if min(covered, missed) < 0 or covered + missed == 0:
        raise ValueError("Invalid JaCoCo line totals")
    return {"covered": covered, "missed": missed}


def deploy():
    start = time.monotonic()
    result = "compose_failed"
    try:
        subprocess.run(
            ["docker", "compose", "up", "-d", "--no-build", "--pull", "never"],
            check=True, timeout=180,
        )
    except (OSError, subprocess.SubprocessError):
        return {"result": result, "duration_seconds": time.monotonic() - start}

    result = "readiness_timeout"
    for attempt in range(30):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8083/api/productos", timeout=3) as response:
                if response.status == 200:
                    result = "success"
                    break
        except (OSError, urllib.error.URLError):
            pass
        if attempt < 29:
            time.sleep(3)
    return {"result": result, "duration_seconds": time.monotonic() - start}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("coverage", "deployment"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--xml", type=Path, default=Path("target/site/jacoco/jacoco.xml"))
    args = parser.parse_args()
    record = {
        "schema": 1,
        "kind": args.kind,
        "run_id": int(os.environ["GITHUB_RUN_ID"]),
        "run_attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]),
        "commit": os.environ["GITHUB_SHA"],
    }
    values = line_counts(args.xml) if args.kind == "coverage" else deploy()
    record.update(values, measured_at=dt.datetime.now(dt.timezone.utc).isoformat())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record) + "\n", encoding="utf-8")
    print(json.dumps(record))
    return int(args.kind == "deployment" and values["result"] != "success")


if __name__ == "__main__":
    raise SystemExit(main())
