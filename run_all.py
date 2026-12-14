"""
run_all.py
One command that rebuilds every panel, table and figure from data/raw/, then
runs the tests (PRD operating rule 4).

Run from the repo root:
    .venv/bin/python run_all.py              # everything, then the tests
    .venv/bin/python run_all.py --no-tests   # skip the tests
    .venv/bin/python run_all.py --from 04    # start at a later step

Each step runs in its own process, in order, with the same Python that runs
this file. The run stops at the first step that fails. A timing log is written
to output/logs/run_all.log.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
LOG = ROOT / "output" / "logs" / "run_all.log"

# Deterministic numerics. With several threads, or with Python's per-run hash
# randomization changing the order fixed effects are processed in, sums in the
# near-singular few-cluster covariances ran in a different order each time, so
# some SEs and intervals changed in the 4th decimal between runs. One thread
# and a fixed hash seed make every run identical (checked 2026-12-14).
ENV = {**os.environ, "PYTHONHASHSEED": "0", **{v: "1" for v in [
    "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS"]}}

# Order matters: 02 builds the panels everything else reads, 03 writes
# metal_characteristics.csv used by 04, and 07 reuses 04 to 06.
STEPS = [
    "00_config",
    "01_audit",
    "02_clean",
    "03_mapping",
    "04_analysis_a",
    "05_analysis_b",
    "06_analysis_c",
    "07_robustness",
    "08_make_tables_figures",
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--from", dest="start", default="00",
                    help="first step to run, by number (e.g. 04)")
    ap.add_argument("--no-tests", action="store_true", help="skip pytest")
    args = ap.parse_args()

    steps = [s for s in STEPS if s[:2] >= args.start.zfill(2)]
    LOG.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"run_all started {datetime.now():%Y-%m-%d %H:%M:%S}",
             f"python: {sys.executable}"]
    t_all = time.time()

    for step in steps:
        path = SRC / f"{step}.py"
        if not path.exists():
            print(f"[skip] {step}.py not found")
            lines.append(f"{step}: skipped (not found)")
            continue
        print(f"\n=== {step} ===", flush=True)
        t0 = time.time()
        r = subprocess.run([sys.executable, str(path)], cwd=ROOT, env=ENV)
        dt = time.time() - t0
        lines.append(f"{step}: exit {r.returncode}, {dt:.1f}s")
        if r.returncode != 0:
            lines.append("STOPPED")
            LOG.write_text("\n".join(lines) + "\n")
            print(f"\n{step} failed (exit {r.returncode}). Stopped. See {LOG}")
            return r.returncode

    if not args.no_tests:
        print("\n=== tests ===", flush=True)
        t0 = time.time()
        r = subprocess.run([sys.executable, "-m", "pytest", "-q",
                            "-p", "no:warnings"], cwd=ROOT)
        lines.append(f"tests: exit {r.returncode}, {time.time() - t0:.1f}s")
        if r.returncode != 0:
            LOG.write_text("\n".join(lines) + "\n")
            print(f"\nTests failed. See {LOG}")
            return r.returncode

    lines.append(f"total: {time.time() - t_all:.1f}s, all steps succeeded")
    LOG.write_text("\n".join(lines) + "\n")
    print(f"\nAll steps succeeded in {time.time() - t_all:.0f}s. Log: {LOG}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
