#!/usr/bin/env python3
"""Reproducible benchmark comparing bmd against common Markdown renderers & viewers.

Measures median latency (ms), peak RSS (MB), and binary/app size across:
  - Terminal ANSI rendering: bmd -t  vs  glow (Go)  vs  rich (Python)
  - HTML export:             bmd --html (+ inline Mermaid SVGs)  vs  marked (Node)  vs  python-markdown
  - Footprint:               bmd  vs  glow  vs  Obsidian.app / VS Code.app (when installed)
"""

from __future__ import annotations

import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BMD = ROOT / "bmd"
DEMO = ROOT / "examples" / "demo.md"
STRESS = ROOT / "examples" / "stress.md"


def find_tool(name: str, extra: list[str] | None = None) -> str | None:
    for cand in (extra or []):
        if Path(cand).exists():
            return cand
    return shutil.which(name)


def run_timed(cmd: list[str], runs: int = 11) -> dict[str, float]:
    # Warmup
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    times_ms: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        times_ms.append((time.perf_counter() - t0) * 1000.0)

    # Peak RSS via /usr/bin/time -l (macOS: bytes) or -v (Linux: KiB)
    rss_mb = 0.0
    if sys.platform == "darwin":
        res = subprocess.run(
            ["/usr/bin/time", "-l", *cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        m = re.search(r"(\d+)\s+maximum resident set size", res.stderr)
        if m:
            rss_mb = int(m.group(1)) / (1024.0 * 1024.0)
    else:
        res = subprocess.run(
            ["/usr/bin/time", "-v", *cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            check=True,
        )
        m = re.search(r"Maximum resident set size.*?:\s*(\d+)", res.stderr)
        if m:
            rss_mb = int(m.group(1)) / 1024.0

    times_ms.sort()
    return {
        "median_ms": round(statistics.median(times_ms), 2),
        "min_ms": round(times_ms[0], 2),
        "p95_ms": round(times_ms[int(0.95 * (len(times_ms) - 1))], 2),
        "rss_mb": round(rss_mb, 2),
    }


def dir_or_file_mb(path: Path) -> float | None:
    if not path.exists():
        return None
    if path.is_file():
        return round(path.stat().st_size / (1024.0 * 1024.0), 2)
    out = subprocess.check_output(["du", "-sk", str(path)], text=True)
    kb = int(out.split()[0])
    return round(kb / 1024.0, 1)


def main() -> None:
    if not BMD.exists():
        sys.exit(f"missing {BMD}; build with `blood build bmd.main --opt 3 -o bmd`")

    glow = find_tool("glow", ["/tmp/bmd-bench/bin/glow"])
    marked = find_tool("marked", ["/tmp/bmd-bench/node/node_modules/.bin/marked"])
    py_bench = find_tool("python3", ["/tmp/bmd-bench/py/bin/python"])

    # Build a synthetic ~400 KB mega-document (30x stress.md)
    stress_text = STRESS.read_text()
    tmp = tempfile.TemporaryDirectory(prefix="bmd_bench_doc_")
    mega = Path(tmp.name) / "mega.md"
    mega.write_text("\n\n".join(stress_text for _ in range(30)))

    inputs = [
        ("demo", DEMO, round(DEMO.stat().st_size / 1024.0, 1)),
        ("stress", STRESS, round(STRESS.stat().st_size / 1024.0, 1)),
        ("mega", mega, round(mega.stat().st_size / 1024.0, 1)),
    ]

    results: dict[str, object] = {
        "inputs_kb": {k: kb for k, _, kb in inputs},
        "terminal": {},
        "html": {},
        "footprint_mb": {},
    }

    # Check if python bench env has rich / markdown
    has_rich = False
    has_pymd = False
    if py_bench:
        has_rich = subprocess.run([py_bench, "-c", "import rich"], stderr=subprocess.DEVNULL).returncode == 0
        has_pymd = subprocess.run([py_bench, "-c", "import markdown"], stderr=subprocess.DEVNULL).returncode == 0

    for label, path, _ in inputs:
        runs = 15 if label != "mega" else 7
        term_row: dict[str, dict[str, float]] = {}
        term_row["bmd -t (Blood)"] = run_timed([str(BMD), "-t", str(path)], runs=runs)
        if glow:
            term_row["glow (Go)"] = run_timed([glow, "-s", "dark", "-w", "88", str(path)], runs=runs)
        if has_rich and py_bench:
            term_row["rich (Python)"] = run_timed(
                [py_bench, "-m", "rich.markdown", str(path)], runs=min(runs, 5)
            )
        results["terminal"][label] = term_row  # type: ignore[index]

        html_row: dict[str, dict[str, float]] = {}
        html_row["bmd --html (Blood + Mermaid SVG)"] = run_timed([str(BMD), "--html", str(path)], runs=runs)
        if marked:
            html_row["marked (Node.js)"] = run_timed([marked, "-i", str(path)], runs=runs)
        if has_pymd and py_bench:
            html_row["python-markdown (Python)"] = run_timed(
                [py_bench, "-m", "markdown", "-x", "tables", "-x", "fenced_code", str(path)],
                runs=min(runs, 7),
            )
        results["html"][label] = html_row  # type: ignore[index]

    fp: dict[str, float] = {}
    fp["bmd (Blood native GUI + CLI)"] = dir_or_file_mb(BMD) or 0.0
    if glow:
        fp["glow (Go CLI only)"] = dir_or_file_mb(Path(glow)) or 0.0
    for app_label, app_path in [
        ("Obsidian.app (Electron)", Path("/Applications/Obsidian.app")),
        ("VS Code.app (Electron)", Path("/Applications/Visual Studio Code.app")),
    ]:
        sz = dir_or_file_mb(app_path)
        if sz is not None:
            fp[app_label] = sz
    results["footprint_mb"] = fp

    print(json.dumps(results, indent=2))
    tmp.cleanup()


if __name__ == "__main__":
    main()
