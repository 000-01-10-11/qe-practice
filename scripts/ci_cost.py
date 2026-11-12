"""Turn a CI run's job timings into wall time, billed minutes and list price."""
import json
import math
import sys
from datetime import datetime

# USD per minute, GitHub-hosted standard runners (docs: billing/reference/actions-runner-pricing).
RATES = {"ubuntu": 0.006, "windows": 0.010, "macos": 0.062}
MONTHLY_RUNS = 400  # from docs/ci-budget.md


def ts(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def runner_family(labels):
    text = " ".join(labels).lower()
    for family in RATES:
        if family in text:
            return family
    return "ubuntu"


def main(run_path, jobs_path):
    run = json.load(open(run_path))
    jobs = json.load(open(jobs_path))["jobs"]
    rows, billed_total, cost_total = [], 0, 0.0
    starts, ends = [], []
    for job in jobs:
        if not job.get("started_at") or not job.get("completed_at"):
            continue
        start, end = ts(job["started_at"]), ts(job["completed_at"])
        starts.append(start)
        ends.append(end)
        seconds = max((end - start).total_seconds(), 0)
        billed = math.ceil(seconds / 60) if seconds else 0
        family = runner_family(job.get("labels", []))
        cost = billed * RATES[family]
        billed_total += billed
        cost_total += cost
        rows.append((job["name"], job.get("conclusion") or "-", seconds, billed, family, cost))

    wall = (max(ends) - ts(run["run_started_at"])).total_seconds() if ends else 0
    print(f"### CI run #{run['run_number']} ({run.get('conclusion')}) on `{run['head_branch']}`\n")
    print("| Job | Result | Duration | Billed min | Runner | List price |")
    print("|---|---|---:|---:|---|---:|")
    for name, conclusion, seconds, billed, family, cost in rows:
        print(f"| {name} | {conclusion} | {int(seconds // 60)}m {int(seconds % 60):02d}s | {billed} | {family} | ${cost:.3f} |")
    print(f"\n**Wall time:** {int(wall // 60)}m {int(wall % 60):02d}s  ")
    print(f"**Billed minutes:** {billed_total}  ")
    print(f"**List price per run:** ${cost_total:.3f}  ")
    print(f"**At {MONTHLY_RUNS} runs/month:** ${cost_total * MONTHLY_RUNS:,.2f}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
