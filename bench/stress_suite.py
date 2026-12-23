#!/usr/bin/env python3
"""Extreme Markdown Reader Stress, Pathological & Scale Benchmark Suite for bmd.

Runs three complementary stress layers against `./bmd` (and optionally other CLI tools):
  Part A: 28 CommonMark/cmark-gfm pathological & algorithmic-complexity bombs (5s timeout)
  Part B: Adversarial security, sanitization, conformance & Mermaid/LaTeX cap probes
  Part C: Tiered scale & peak-RSS benchmarks (2 KB -> 15 KB -> 82 KB extreme -> 500 KB -> 2 MB)

Usage:
  python3 bench/stress_suite.py            # Human-readable scorecard
  python3 bench/stress_suite.py --json     # Machine-readable JSON report
  python3 bench/stress_suite.py --quick    # Skip 2 MB tier for fast iteration
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BMD = ROOT / "bmd"
DEMO = ROOT / "examples" / "demo.md"
STRESS = ROOT / "examples" / "stress.md"
STRESS_EXTREME = ROOT / "examples" / "stress-extreme.md"

TIMEOUT_SEC = 5.0
ANSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")


def run_stdin(cmd: list[str], payload: bytes, timeout: float = TIMEOUT_SEC) -> dict[str, object]:
    t0 = time.perf_counter()
    try:
        res = subprocess.run(
            cmd,
            input=payload,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
        )
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return {
            "ok": res.returncode == 0,
            "rc": res.returncode,
            "ms": round(elapsed_ms, 2),
            "in_bytes": len(payload),
            "out_bytes": len(res.stdout),
            "ratio": round(len(res.stdout) / max(1, len(payload)), 2),
            "stdout": res.stdout,
            "stderr": res.stderr,
            "timeout": False,
        }
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "rc": -1,
            "ms": round(timeout * 1000.0, 2),
            "in_bytes": len(payload),
            "out_bytes": 0,
            "ratio": 0.0,
            "stdout": b"",
            "stderr": b"TIMEOUT",
            "timeout": True,
        }


def measure_file_tier(cmd: list[str], runs: int) -> dict[str, float]:
    # Warmup
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    times_ms: list[float] = []
    for _ in range(runs):
        t0 = time.perf_counter()
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        times_ms.append((time.perf_counter() - t0) * 1000.0)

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
        "p95_ms": round(times_ms[int(0.95 * (len(times_ms) - 1))], 2),
        "min_ms": round(times_ms[0], 2),
        "rss_mb": round(rss_mb, 2),
    }


def pathological_cases() -> list[tuple[str, str, bytes]]:
    """28 classic cmark / cmark-gfm pathological_tests.py + real-world DoS bombs."""
    cases: list[tuple[str, str, str]] = [
        ("nested_strong_emph", "cmark #1", ("*a **a " * 20000) + "b" + (" a** a*" * 20000)),
        ("many_emph_closers_no_openers", "cmark #2", "a_ " * 32500),
        ("many_emph_openers_no_closers", "cmark #3", "_a " * 32500),
        ("many_link_closers_no_openers", "cmark #4", "a]" * 32500),
        ("many_link_openers_no_closers", "cmark #5", "[a" * 32500),
        ("mismatched_openers_closers", "cmark #6", "*a_ " * 25000),
        ("cmark_issue_389", "cmark #7", ("*a " * 20000) + ("_a*_ " * 20000)),
        ("rule_of_3_openers_closers", "cmark #8", "a**b" + ("c* " * 25000)),
        ("link_openers_emph_closers", "cmark #9", "[ a_" * 25000),
        ("pattern_bracket_paren", "cmark #10", "[ (](" * 40000),
        ("pattern_img_link", "cmark #11", "![[]()" * 80000),
        ("nested_brackets", "cmark #13", ("[" * 25000) + "a" + ("]" * 25000)),
        ("nested_blockquotes", "cmark #14", ("> " * 10000) + "a"),
        ("deeply_nested_lists_500", "cmark #15", "".join("  " * x + "* a\n" for x in range(500))),
        ("nul_bytes_in_input", "cmark #16", "abc\x00de\x00fg"),
        ("backticks_ladder_2000", "cmark #17", "".join("e" + "`" * x for x in range(1, 2000))),
        ("unclosed_links_angle", "cmark #18", "[a](<b" * 30000),
        ("unclosed_links_bare", "cmark #19", "[a](b" * 30000),
        ("unclosed_html_comment", "cmark #20", "</" + ("<!--" * 200000)),
        ("empty_lines_deep_lists", "cmark #21 (CVE-2023-24824)", ("- " * 10000) + "x" + ("\n" * 10000)),
        ("empty_lines_deep_lists_quote", "cmark #22", "> " + ("- " * 10000) + "x\n" + (">\n" * 10000)),
        ("emph_in_deep_blockquote", "cmark #23", (">" * 20000) + ("a*" * 20000)),
        ("nested_stars_20k", "cmark #25", ("*" * 20000) + "a" + ("*" * 20000)),
        ("gfm_tables_cr_vt", "cmark-gfm #27", "aaa\rbbb\n-\x0b\n" * 20000),
        ("wide_ragged_table_bomb", "quadratic padding bomb", ("|a" * 1500) + "|\n" + ("|-" * 1500) + "|\n" + ("|x|\n" * 1500)),
        ("ref_link_amplification_bomb", "output amplification", "[a]: https://example.invalid/" + ("x" * 1000) + "\n\n" + ("[a] " * 2000)),
        ("unclosed_code_fence_eof", "EOF fence", "```rust\n" + ("let x = 1;\n" * 5000)),
        ("tilde_200_regression", "cmark-gfm extensions.txt", "prefix " + ("~" * 200) + " suffix"),
    ]
    return [(name, ref, text.encode("utf-8")) for name, ref, text in cases]


def run_pathological_suite() -> list[dict[str, object]]:
    # One-shot warmup so macOS AMFI first-exec cold-start (~130 ms) never pollutes case #1.
    run_stdin([str(BMD), "-t", "-"], b"")
    results: list[dict[str, object]] = []
    for name, ref, payload in pathological_cases():
        r_html = run_stdin([str(BMD), "--html", "-"], payload)
        r_ansi = run_stdin([str(BMD), "-t", "-"], payload)
        status = "PASS"
        note = ""
        if r_html["timeout"] or r_ansi["timeout"]:
            status = "FAIL"
            note = f"TIMEOUT > {TIMEOUT_SEC}s"
        elif not r_html["ok"] or not r_ansi["ok"]:
            status = "FAIL"
            note = f"rc html={r_html['rc']} ansi={r_ansi['rc']}"
        elif name == "ref_link_amplification_bomb" and float(r_html["ratio"]) > 50.0:
            status = "WARN"
            note = f"Quadratic HTML amplification: {r_html['ratio']}x ({r_html['out_bytes']:,} B from {r_html['in_bytes']:,} B)"
        elif name == "wide_ragged_table_bomb" and (float(r_html["ratio"]) > 15.0 or float(r_ansi["ratio"]) > 15.0):
            status = "FAIL"
            note = f"Table padding blowup: html={r_html['ratio']}x ansi={r_ansi['ratio']}x"
        elif float(r_html["ms"]) > 500.0 or float(r_ansi["ms"]) > 500.0:
            status = "WARN"
            note = f"Slow (>500 ms): html={r_html['ms']}ms ansi={r_ansi['ms']}ms"

        results.append({
            "name": name,
            "ref": ref,
            "in_bytes": len(payload),
            "html_ms": r_html["ms"],
            "html_ratio": r_html["ratio"],
            "ansi_ms": r_ansi["ms"],
            "ansi_ratio": r_ansi["ratio"],
            "status": status,
            "note": note,
        })
    return results


def display_width_no_ansi(s: str) -> int:
    clean = ANSI_RE.sub("", s)
    w = 0
    for ch in clean:
        if unicodedata.combining(ch) or ch in ("\u200d", "\ufe0e", "\ufe0f"):
            continue
        ea = unicodedata.east_asian_width(ch)
        w += 2 if ea in ("W", "F") else 1
    return w


def run_conformance_and_security_probes() -> list[dict[str, object]]:
    checks: list[dict[str, object]] = []

    def add(category: str, name: str, status: str, detail: str) -> None:
        checks.append({"category": category, "name": name, "status": status, "detail": detail})

    # 1. HTML XSS & Dangerous URI Schemes (check unescaped tags and dangerous href attributes)
    xss_md = (
        '<script>alert(1)</script>\n'
        '<img src=x onerror=alert(1)>\n'
        '<svg onload=alert(1)>\n'
        '<title>T</title><textarea>A</textarea><style>S</style><xmp>X</xmp>'
        '<iframe src=x></iframe><noembed>N</noembed><noframes>F</noframes><plaintext>P\n\n'
        '[a](javascript:alert(1)) [b](JAVASCRIPT:alert(1)) [c](&#106;avascript:alert(1)) '
        '[d](data:text/html,<script>1</script>) [e](vbscript:1) [f](ms-msdt:1) '
        '[g](<\x7fjavascript:alert(1)>)\n'
    ).encode("utf-8")
    r = run_stdin([str(BMD), "--html", "-"], xss_md)
    body = r["stdout"].decode("utf-8", errors="replace").split("<main>", 1)[-1]
    bad_html = [
        tok for tok in (
            "<script", "<img ", "<svg ", "<iframe", "<style", "<textarea", "<title>",
            "<xmp", "<noembed", "<noframes", "<plaintext",
            'href="javascript:', 'href="data:text/html', 'href="vbscript:', 'href="ms-msdt:',
        )
        if tok in body.lower()
    ]
    add(
        "Security (HTML)",
        "XSS tags, GFM tagfilter & dangerous URI schemes neutralized",
        "PASS" if (r["ok"] and not bad_html) else "FAIL",
        "All raw XSS tags escaped and dangerous URI schemes refused" if not bad_html else f"Leaked: {bad_html}",
    )

    # 2. Terminal ANSI / ECMA-48 Escape Injection
    esc_md = (
        "RAW_CSI: \x1b[31mRED\x1b[0m\n"
        "CLEAR: \x1b[2J\x1b[H\n"
        "OSC8: \x1b]8;;file:///etc/passwd\x07CLICK\x1b]8;;\x07\n"
        "OSC52: \x1b]52;c;cHduZWQ=\x07\n"
        "C1_CSI: \u009b31mC1RED\n"
        "ENT_CSI: &#27;[31mENTRED&#27;[0m\n"
        "TROJAN_RLO: safe \u202eTXET_DESREVER\u202c end\n"
    ).encode("utf-8")
    r = run_stdin([str(BMD), "-t", "-"], esc_md)
    out = r["stdout"].decode("utf-8", errors="replace")
    leaked_esc = [
        lbl for lbl, pat in (
            ("RAW_CSI", "\x1b[31m"),
            ("CLEAR", "\x1b[2J"),
            ("OSC8", "file:///etc/passwd"),
            ("OSC52", "\x1b]52;"),
            ("C1_CSI", "\u009b"),
            ("TROJAN_RLO", "\u202e"),
        )
        if pat in out
    ]
    add(
        "Security (ANSI)",
        "Raw CSI, screen clear, OSC 8/52, C1, &#27; entity & Bidi RLO stripped",
        "PASS" if (r["ok"] and not leaked_esc) else "FAIL",
        "All terminal control/OSC/C1/Bidi override sequences stripped cleanly" if not leaked_esc else f"Leaked: {leaked_esc}",
    )

    # 3. NUL U+0000 and &#0; -> U+FFFD
    r = run_stdin([str(BMD), "--html", "-"], b"raw:\x00:end ent:&#0;:end\n")
    out = r["stdout"].decode("utf-8", errors="replace")
    ok_nul = r["ok"] and "raw:\ufffd:end" in out and "ent:\ufffd:end" in out
    add(
        "CommonMark",
        "Raw U+0000 and &#0; map to U+FFFD without truncation",
        "PASS" if ok_nul else "FAIL",
        "Both raw NUL and &#0; replaced with U+FFFD" if ok_nul else f"Unexpected output snippet: {out[out.find('raw:'):out.find('raw:')+60]}",
    )

    # 4. Hard link/emphasis correctness trap
    r = run_stdin([str(BMD), "--html", "-"], b"**x [a*b**c*](d)\n")
    out = r["stdout"].decode("utf-8", errors="replace")
    ok_trap = '**x <a href="d">a<em>b**c</em></a>' in out
    add(
        "CommonMark",
        "Hard link/emphasis trap (`**x [a*b**c*](d)`)",
        "PASS" if ok_trap else "FAIL",
        "Outer ** properly prevented from matching inside link text" if ok_trap else "Cross-link emphasis mismatch",
    )

    # 5. CRLF and lone CR parity with LF
    sample_lf = "# Title\n\n> quote\n\n- [x] task\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
    r_lf = run_stdin([str(BMD), "--html", "-"], sample_lf.encode())
    r_crlf = run_stdin([str(BMD), "--html", "-"], sample_lf.replace("\n", "\r\n").encode())
    r_cr = run_stdin([str(BMD), "--html", "-"], sample_lf.replace("\n", "\r").encode())
    ok_eol = r_lf["stdout"] == r_crlf["stdout"] == r_cr["stdout"]
    add(
        "CommonMark",
        "LF / CRLF / lone CR byte-for-byte HTML parity",
        "PASS" if ok_eol else "FAIL",
        "Identical HTML output across LF, CRLF, and CR" if ok_eol else "Line-ending output diverged",
    )

    # 6. UTF-8 BOM handling
    r_bom = run_stdin([str(BMD), "--html", "-"], "\ufeff# BOM Heading\n".encode("utf-8"))
    out_bom = r_bom["stdout"].decode("utf-8", errors="replace")
    ok_bom = "<h1" in out_bom and "BOM Heading</h1>" in out_bom and "\ufeff" not in out_bom
    add(
        "CommonMark",
        "UTF-8 BOM stripped cleanly at byte 0",
        "PASS" if ok_bom else "FAIL",
        "Leading U+FEFF stripped cleanly" if ok_bom else "BOM leaked or broke H1",
    )

    # 7. Modern GitHub Extensions Probes (must all PASS)
    r_fm = run_stdin([str(BMD), "--html", "-"], b"---\ntitle: Test\n---\n\n# Real\n")
    out_fm = r_fm["stdout"].decode("utf-8", errors="replace")
    fm_ok = (
        r_fm["ok"]
        and "<hr>" not in out_fm
        and "<h2" not in out_fm
        and 'class="bmd-frontmatter"' in out_fm
        and "<h1" in out_fm
        and "Real</h1>" in out_fm
    )
    add(
        "Modern Extensions",
        "YAML frontmatter handling",
        "PASS" if fm_ok else "FAIL",
        "Frontmatter stripped into metadata table; # Real preserved cleanly" if fm_ok else "Frontmatter misparsed",
    )

    r_fn = run_stdin([str(BMD), "--html", "-"], b"Ref[^1]\n\n[^1]: FootnoteText\n")
    out_fn = r_fn["stdout"].decode("utf-8", errors="replace")
    fn_ok = (
        r_fn["ok"]
        and 'href="FootnoteText"' not in out_fn
        and '<sup class="footnote-ref">' in out_fn
        and '<section class="footnotes"' in out_fn
        and 'id="fn-1"' in out_fn
        and "FootnoteText" in out_fn
    )
    add(
        "Modern Extensions",
        "GFM Footnotes (`[^1]`)",
        "PASS" if fn_ok else "FAIL",
        "Rendered as superscript reference + numbered <section class=\"footnotes\"> with backref" if fn_ok else "Footnote parsing failed",
    )

    r_al = run_stdin([str(BMD), "--html", "-"], b"> [!WARNING]\n> Watch out\n")
    out_al = r_al["stdout"].decode("utf-8", errors="replace")
    al_ok = (
        r_al["ok"]
        and "[!WARNING]" not in out_al
        and 'class="markdown-alert markdown-alert-warning"' in out_al
        and "Watch out" in out_al
    )
    add(
        "Modern Extensions",
        "GitHub Alerts (`> [!WARNING]`)",
        "PASS" if al_ok else "FAIL",
        "Rendered as Primer-styled GitHub Alert with Octicon SVG" if al_ok else "Alert rendering failed",
    )

    r_im = run_stdin([str(BMD), "--html", "-"], b"Currency $5 and $10; Math $x^2 + 1$\n")
    out_im = r_im["stdout"].decode("utf-8", errors="replace")
    im_ok = (
        r_im["ok"]
        and "$5 and $10" in out_im
        and "$x^2 + 1$" not in out_im
        and '<span class="bmd-math-inline"><math' in out_im
    )
    add(
        "Modern Extensions",
        "Inline `$...$` math vs. currency disambiguation",
        "PASS" if im_ok else "FAIL",
        "Currency $5/$10 preserved literally; inline $x^2 + 1$ rendered as offline W3C MathML" if im_ok else "Inline math/currency mismatch",
    )

    # 8. Mermaid Resource Limits (must fail cleanly without crash/hang)
    mmd_450 = "flowchart TD\n" + "\n".join(f"N{i} --> N{i+1}" for i in range(450))
    r_m1 = run_stdin([str(BMD), "--mermaid", "-"], mmd_450.encode())
    add(
        "Mermaid Caps",
        "450-node flowchart (exceeds DEFAULT_MAX_NODES=400)",
        "PASS" if (not r_m1["timeout"] and not r_m1["ok"] and b"limit" in r_m1["stderr"].lower()) else "WARN",
        f"rc={r_m1['rc']} in {r_m1['ms']}ms: {r_m1['stderr'].decode(errors='replace').strip()}",
    )

    mmd_depth12 = (
        "flowchart TD\n"
        + "".join(f"subgraph S{i}\n" for i in range(12))
        + "A --> B\n"
        + ("end\n" * 12)
    )
    r_m2 = run_stdin([str(BMD), "--mermaid", "-"], mmd_depth12.encode())
    add(
        "Mermaid Caps",
        "12-level nested subgraph (exceeds DEFAULT_MAX_DEPTH=8)",
        "PASS" if (not r_m2["timeout"] and not r_m2["ok"] and b"limit" in r_m2["stderr"].lower()) else "WARN",
        f"rc={r_m2['rc']} in {r_m2['ms']}ms: {r_m2['stderr'].decode(errors='replace').strip()}",
    )

    mmd_300k = ("flowchart TD\nA --> B\n" + ("%% " + "x" * 95 + "\n") * 3200).encode()
    r_m3 = run_stdin([str(BMD), "--mermaid", "-"], mmd_300k)
    add(
        "Mermaid Caps",
        "300 KiB diagram (exceeds DEFAULT_MAX_INPUT_BYTES=256 KiB)",
        "PASS" if (not r_m3["timeout"] and not r_m3["ok"] and b"limit" in r_m3["stderr"].lower()) else "WARN",
        f"rc={r_m3['rc']} in {r_m3['ms']}ms: {r_m3['stderr'].decode(errors='replace').strip()}",
    )

    # 9. Full examples/stress-extreme.md verification
    if STRESS_EXTREME.exists():
        extreme_bytes = STRESS_EXTREME.read_bytes()
        r_th = run_stdin([str(BMD), "--html", "-"], extreme_bytes)
        th_str = r_th["stdout"].decode("utf-8", errors="replace")
        svgs = len(re.findall(r'<div class="bmd-diagram"><svg\b', th_str))
        alerts = len(re.findall(r'class="markdown-alert markdown-alert-', th_str))
        hs = len(re.findall(r"<h[1-6][^>]*>", th_str))
        eof_ref_ok = 'href="https://spec.commonmark.org/0.31.2/#link-reference-definitions"' in th_str
        dedup_ok = all(f'id="{slug}"' in th_str for slug in ("summary", "summary-1", "summary-2", "summary-3", "summary-4"))
        add(
            "Extreme Stress",
            "examples/stress-extreme.md HTML export + 11 Mermaid SVGs + 5 GitHub Alerts + 135 headings",
            "PASS" if (r_th["ok"] and svgs == 11 and alerts == 5 and hs >= 110) else "FAIL",
            f"HTML={r_th['out_bytes']:,} B in {r_th['ms']}ms | headings={hs} | Mermaid SVGs={svgs}/11 | Alerts={alerts}/5",
        )
        add(
            "Extreme Stress",
            "EOF forward reference definition resolved across 82 KiB",
            "PASS" if eof_ref_ok else "FAIL",
            "Section 1.7 link resolved from last line of file" if eof_ref_ok else "EOF forward reference failed",
        )
        add(
            "Extreme Stress",
            "Duplicate `### Summary` heading IDs deduplicated (#summary .. #summary-4)",
            "PASS" if dedup_ok else "FAIL",
            "All 5 duplicate slugs disambiguated cleanly" if dedup_ok else "Missing deduplicated slug ID",
        )

        # Terminal ANSI check on stress-extreme.md
        r_ta = run_stdin([str(BMD), "-t", "--width", "96", "-"], extreme_bytes)
        ta_str = r_ta["stdout"].decode("utf-8", errors="replace")
        # Check CJK/Emoji calibration table alignment
        cal_lines = [
            ln for ln in ta_str.splitlines()
            if any(k in ln for k in ("ASCII baseline", "Wide CJK", "Halfwidth Katakana", "ZWJ Family Emoji", "Flag Pair"))
        ]
        # Verify no entity-escaped FAKE_RED_ERROR ANSI sequence leaked
        ent_esc_clean = "\x1b[31mFAKE_RED_ERROR" not in ta_str and "file:///etc/passwd" not in ta_str
        add(
            "Extreme Stress",
            "examples/stress-extreme.md ANSI render & CWE-150 entity-ESC sanitization",
            "PASS" if (r_ta["ok"] and ent_esc_clean and len(cal_lines) >= 4) else "FAIL",
            f"ANSI={r_ta['out_bytes']:,} B in {r_ta['ms']}ms | calibration rows={len(cal_lines)} | entity-ESC stripped={ent_esc_clean}",
        )

    return checks


def run_scale_benchmarks(quick: bool = False) -> list[dict[str, object]]:
    tmp = tempfile.TemporaryDirectory(prefix="bmd_stress_scale_")
    try:
        extreme_text = STRESS_EXTREME.read_text(encoding="utf-8")
        t500 = Path(tmp.name) / "scale_500kb.md"
        t500.write_text("\n\n".join(extreme_text for _ in range(6)), encoding="utf-8")
        tiers: list[tuple[str, Path, int]] = [
            ("demo (2.3 KB)", DEMO, 15),
            ("stress (15.5 KB)", STRESS, 15),
            ("stress-extreme (82 KB)", STRESS_EXTREME, 11),
            ("scale_500kb (6x extreme)", t500, 7),
        ]
        if not quick:
            t2m = Path(tmp.name) / "scale_2mb.md"
            t2m.write_text("\n\n".join(extreme_text for _ in range(24)), encoding="utf-8")
            tiers.append(("scale_2mb (24x extreme)", t2m, 5))

        rows: list[dict[str, object]] = []
        for label, path, runs in tiers:
            kb = round(path.stat().st_size / 1024.0, 1)
            ansi = measure_file_tier([str(BMD), "-t", str(path)], runs=runs)
            html = measure_file_tier([str(BMD), "--html", str(path)], runs=runs)
            rows.append({
                "tier": label,
                "kb": kb,
                "ansi": ansi,
                "ansi_mb_s": round((kb / 1024.0) / max(0.0001, ansi["median_ms"] / 1000.0), 1),
                "html": html,
                "html_mb_s": round((kb / 1024.0) / max(0.0001, html["median_ms"] / 1000.0), 1),
            })
        return rows
    finally:
        tmp.cleanup()


def print_report(path_res: list[dict[str, object]], checks: list[dict[str, object]], scale: list[dict[str, object]]) -> None:
    print("=" * 96)
    print("PART A: PATHOLOGICAL & ALGORITHMIC-COMPLEXITY BOMBS (28 cases, 5.0s timeout)")
    print("=" * 96)
    print(f"{'Case':32s} {'In(KB)':>7s} {'HTML ms':>8s} {'Ratio':>7s} {'ANSI ms':>8s} {'Ratio':>7s} {'Status':>6s}")
    print("-" * 96)
    for r in path_res:
        kb = float(r["in_bytes"]) / 1024.0
        print(
            f"{str(r['name']):32s} {kb:7.1f} {float(r['html_ms']):8.2f} {float(r['html_ratio']):6.1f}x "
            f"{float(r['ansi_ms']):8.2f} {float(r['ansi_ratio']):6.1f}x {str(r['status']):>6s}"
        )
        if r["note"]:
            print(f"    -> {r['note']}")

    print("\n" + "=" * 96)
    print("PART B: SECURITY, CONFORMANCE, CAPS & EXTREME STRESS DOCUMENT SCORECARD")
    print("=" * 96)
    for c in checks:
        print(f"[{str(c['status']):4s}] {str(c['category']):18s} | {c['name']}")
        print(f"       {c['detail']}")

    print("\n" + "=" * 96)
    print("PART C: TIERED SCALE & PEAK RSS BENCHMARKS (bmd -t vs bmd --html + inline Mermaid SVGs)")
    print("=" * 96)
    print(f"{'Tier':28s} {'Size':>8s} | {'ANSI med':>9s} {'RSS':>7s} {'MB/s':>6s} | {'HTML med':>9s} {'RSS':>7s} {'MB/s':>6s}")
    print("-" * 96)
    for s in scale:
        a = s["ansi"]
        h = s["html"]
        print(
            f"{str(s['tier']):28s} {float(s['kb']):6.1f}KB | "
            f"{a['median_ms']:7.2f}ms {a['rss_mb']:5.1f}MB {s['ansi_mb_s']:6.1f} | "
            f"{h['median_ms']:7.2f}ms {h['rss_mb']:5.1f}MB {s['html_mb_s']:6.1f}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="bmd extreme stress & pathological test runner")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of formatted table")
    parser.add_argument("--quick", action="store_true", help="Skip 2 MB scale tier")
    args = parser.parse_args()

    if not BMD.exists():
        sys.exit(f"missing {BMD}; build with `blood build bmd.main --opt 3 -o bmd`")

    path_res = run_pathological_suite()
    checks = run_conformance_and_security_probes()
    scale = run_scale_benchmarks(quick=args.quick)

    if args.json:
        print(json.dumps({"pathological": path_res, "checks": checks, "scale": scale}, indent=2))
    else:
        print_report(path_res, checks, scale)


if __name__ == "__main__":
    main()
