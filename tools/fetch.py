"""Refresh the data files that the README figures are drawn from.

Reads two things from GitHub's public API:
  1. The evaluation results committed in the AWS credential misuse lab.
  2. The latest finished test run on main for each project in data/projects.json.

Writes data/aws-lab.json and data/tests.json. The output has no "fetched at"
time on purpose, so the files only change when the source data changes.
"""
import json
import os
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

API = "https://api.github.com"
OWNER = "sfazliddinov385"
AWS_REPO = "aws-credential-misuse-detection-lab"
AWS_DIR = "eval/results"
LOCAL_TZ = ZoneInfo("America/Chicago")
DATA = Path(__file__).resolve().parent.parent / "data"


def get(path, raw=False):
    headers = {
        "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "about-me-figures",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(f"{API}{path}", headers=headers)
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as err:  # retried, then raised
            last = err
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"GET {path} failed: {last}")


def local_date(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(LOCAL_TZ).date().isoformat()


def tally_aws(incidents, evaluation):
    """Count caught attacks by the gap between attacker actions, for both methods."""
    by_gap = {}
    for row in incidents:
        try:
            gap = float(row["pace"])
        except (TypeError, ValueError):
            continue  # the replayed real-world timing profile has no fixed gap
        slot = by_gap.setdefault(gap, {"gap_seconds": gap, "attacks": 0, "credwatch": 0, "rate_limit": 0})
        slot["attacks"] += 1
        slot["credwatch"] += bool(row["detected"]["combined"])
        slot["rate_limit"] += bool(row["detected"]["naive"])
    if len(by_gap) < 3:
        raise ValueError("results file no longer has per-attack pace data")
    points = []
    for gap in sorted(by_gap):
        slot = by_gap[gap]
        slot["gap_seconds"] = int(gap) if gap == int(gap) else gap
        points.append(slot)
    metrics = evaluation["metrics"]
    return {
        "points": points,
        "false_alarms_per_day": {
            "credwatch": round(metrics["combined"]["false_alerts_per_day"], 1),
            "rate_limit": round(metrics["naive"]["false_alerts_per_day"], 1),
        },
    }


def fetch_aws():
    incidents = get(f"/repos/{OWNER}/{AWS_REPO}/contents/{AWS_DIR}/held-incidents.json", raw=True)
    evaluation = get(f"/repos/{OWNER}/{AWS_REPO}/contents/{AWS_DIR}/evaluation.json", raw=True)
    commit = get(f"/repos/{OWNER}/{AWS_REPO}/commits?path={AWS_DIR}&per_page=1")[0]
    out = {
        "source": {
            "repo": f"{OWNER}/{AWS_REPO}",
            "path": AWS_DIR,
            "commit": commit["sha"][:7],
            "changed": local_date(commit["commit"]["committer"]["date"]),
        }
    }
    out.update(tally_aws(incidents, evaluation))
    return out


def fetch_tests():
    out = []
    for project in json.loads((DATA / "projects.json").read_text()):
        runs = get(
            f"/repos/{OWNER}/{project['repo']}/actions/workflows/{project['workflow']}/runs"
            "?branch=main&status=completed&per_page=20"
        ).get("workflow_runs", [])
        if runs:
            run = runs[0]
            out.append({
                "repo": project["repo"],
                "workflow": project["workflow"],
                "result": run["conclusion"],
                "date": local_date(run["created_at"]),
                "commit": run["head_sha"][:7],
                "url": run["html_url"],
                "history": [item["conclusion"] for item in runs],
            })
        else:
            out.append({"repo": project["repo"], "workflow": project["workflow"], "result": "no runs"})
    return out


def write(name, value):
    (DATA / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    write("aws-lab.json", fetch_aws())
    write("tests.json", fetch_tests())
    print("data refreshed", file=sys.stderr)
