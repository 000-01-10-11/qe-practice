"""Repeat the unit suite with shuffled order and report a per-test failure count."""
import argparse
import collections
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--workers", default="4")
    args = parser.parse_args()

    failures = collections.Counter()
    green = 0
    durations = []
    os.makedirs("reports", exist_ok=True)
    for i in range(1, args.runs + 1):
        report = f"reports/flake-{i}.xml"
        started = time.monotonic()
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-m", "not contract", "-n", args.workers,
             "-p", "randomly", f"-p", "no:cacheprovider", f"--randomly-seed={i}", f"--junitxml={report}"],
            capture_output=True, text=True,
        )
        durations.append(time.monotonic() - started)
        failed = []
        for case in ET.parse(report).getroot().iter("testcase"):
            if case.find("failure") is not None or case.find("error") is not None:
                failed.append(f"{case.get('classname')}::{case.get('name')}")
        failures.update(failed)
        green += result.returncode == 0
        print(f"run {i:>2}: {'PASS' if result.returncode == 0 else 'FAIL'} {', '.join(failed)}")

    lines = [
        f"### Flake check: {green}/{args.runs} green runs ({100 * green / args.runs:.0f}% pass rate)\n",
        f"Workers per run: {args.workers}. Mean run time: {sum(durations) / len(durations):.1f}s\n",
        "| Test | Failed runs |", "|---|---:|",
    ]
    lines += [f"| `{name}` | {count}/{args.runs} |" for name, count in failures.most_common()] or ["| none | 0 |"]
    summary = "\n".join(lines)
    print(summary)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
            fh.write(summary + "\n")


if __name__ == "__main__":
    main()
