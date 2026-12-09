#!/usr/bin/env python3
"""smoke_test.py - end-to-end self-check: spec -> render -> read-back verify.

Runs chartgen.py + verify_svg.py on every bundled example/demo spec and fails
(exit 1) if any step fails. This is the "does it still work after a change"
gate and documents the exact runtime call sequence.

Usage:
  python smoke_test.py [--work DIR]
Exit: 0 = all examples pass; 1 = at least one step failed.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
NATURE = os.path.join(SKILL, "references", "styles", "nature.json")
DEFAULT = os.path.join(SKILL, "references", "styles", "default.json")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work", default=os.path.join(os.getcwd(), "smoke_work"))
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)

    cases = [
        (os.path.join(SKILL, "examples", "transformer-benchmark", "spec.json"), NATURE),
        (os.path.join(SKILL, "demo", "caseB_scatter.json"), DEFAULT),
        (os.path.join(SKILL, "demo", "caseC_heatmap.json"), DEFAULT),
    ]

    results = []
    for spec, style in cases:
        name = os.path.splitext(os.path.basename(spec))[0]
        wd = os.path.join(args.work, name)
        os.makedirs(wd, exist_ok=True)
        steps = {}

        r = run([sys.executable, os.path.join(HERE, "chartgen.py"),
                 "--spec", spec, "--style", style, "--outdir", wd])
        steps["chartgen"] = r.returncode
        if r.returncode != 0:
            results.append({"case": name, "steps": steps, "status": "FAIL",
                            "error": r.stdout[-300:] + r.stderr[-300:]})
            continue

        cid = json.load(open(spec, encoding="utf-8-sig"))["chart_id"]
        svg = os.path.join(wd, cid + ".svg")
        glyphs = os.path.join(wd, cid + ".glyphs.json")
        r = run([sys.executable, os.path.join(HERE, "verify_svg.py"),
                 "--svg", svg, "--glyphs", glyphs, "--style", style])
        steps["verify"] = r.returncode
        ok = steps["chartgen"] == 0 and steps["verify"] == 0
        results.append({"case": name, "steps": steps,
                        "status": "OK" if ok else "FAIL",
                        "error": ("" if ok else r.stdout[-300:])})

    failed = [r for r in results if r["status"] != "OK"]
    print(json.dumps({"smoke": "science-chart-craft", "cases": results,
                      "failed": len(failed)}, ensure_ascii=False, indent=2))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
