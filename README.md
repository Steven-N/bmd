<div align="center">

# bmd

**Fast, offline-native Markdown viewer with built-in Mermaid, LaTeX, syntax highlighting, and live reload.**

Written in [Blood](https://github.com/anomalyco/blood) · Single ~4.6 MB binary · Desktop GUI, Terminal ANSI, and HTML5 export

[![Release](https://img.shields.io/github/v/release/Steven-N/bmd?style=flat-square&color=3b5bdb)](https://github.com/Steven-N/bmd/releases/latest)
[![CI](https://img.shields.io/github/actions/workflow/status/Steven-N/bmd/ci.yml?style=flat-square&label=CI)](https://github.com/Steven-N/bmd/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-475569?style=flat-square)](LICENSE)

</div>

---

## Install

```sh
curl -fsSL https://raw.githubusercontent.com/Steven-N/bmd/main/install.sh | sh
```

Installs the latest SHA-256-verified binary (`macos-arm64` full GUI + CLI; `linux-x86_64` and `linux-arm64` CLI-only `-t` / `--html` / `--mermaid` pending [anomalyco/blood#229](https://github.com/anomalyco/blood/issues/229)) to `~/.local/bin` — override with `BMD_INSTALL_DIR` / `BMD_VERSION`, or download directly from [Releases](https://github.com/Steven-N/bmd/releases/latest).

## Usage

```sh
bmd README.md                           # desktop window with live reload
bmd examples/                           # browse a repo with fuzzy search & Outline
bmd --demo                              # open the built-in showcase
bmd -t README.md                        # terminal ANSI output (SSH & pipes)
bmd --html doc.md > preview.html        # standalone HTML5 + inline Mermaid SVGs + MathML
bmd --mermaid chart.mmd > chart.svg     # convert a Mermaid file directly to SVG
```

**Shortcuts:** `t` Dark/Light · `s` / `Cmd+B` sidebar · `r` / `Cmd+R` reload · `Backspace` back · `q` quit

---

## What's Built In

- **Native GUI & Terminal** — Virtualized scrolling, instant Dark/Light themes, atomic-save live reload, and `-t` ANSI rendering.
- **Mermaid Diagrams** — Flowcharts (nested subgraphs, shapes, orthogonal bus routing), `sequenceDiagram`, and `stateDiagram-v2` rendered natively on GPU and exported as SVG.
- **LaTeX Math** — Inline (`$...$`, `` $`...`$ ``) and display (`$$...$$`, ```` ```math ````) with AMS-LaTeX / KaTeX lowering, W3C MathML in `--html`, and Unicode math in `-t`.
- **Modern Markdown** — GFM tables, clickable checkboxes (saved atomically back to disk), YAML frontmatter, GitHub Alerts, GFM Footnotes, local images/SVGs, syntax highlighting, and one-click Copy buttons.
- **Repo Sidebar** — `.gitignore`-aware file finder with fuzzy search, auto-following Outline, and relative `.md` link navigation.
- **Offline by Construction** — `package.blood` declares `caps: [.Fs, .Env, .Stdio, .Clock]` (no `.Net` or `.Process`), enforced at compile time.

---

## Benchmarks

Measured on Apple M4 Pro (macOS 15.4.1, arm64) across [`demo.md`](examples/demo.md) (2.3 KB), [`stress.md`](examples/stress.md) (15.1 KB), and `mega.md` (453 KB, 30× `stress.md`).

![Terminal ANSI benchmark comparison](docs/bench-terminal.png)

![HTML export benchmark comparison](docs/bench-html.png)

<details>
<summary><strong>Full data tables, methodology & fairness notes</strong></summary>

Tool versions: `bmd 0.3.0`, `glow 3.1.0`, `rich 15.0.0` (Python 3.14, Pygments 2.21), `marked 18.4.4` (Node.js v25.6), `python-markdown 3.11.4` (Python 3.14).

**Terminal ANSI (median CLI latency & peak RSS)**

| Input | `bmd -t` (Blood) | `glow` (Go) | `rich` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **4.9 ms** (4.5 MB) | 27.3 ms (23.3 MB) | 88.1 ms (29.2 MB) |
| `stress.md` (15.1 KB) | **5.4 ms** (4.8 MB) | 63.4 ms (28.5 MB) | 133.3 ms (33.0 MB) |
| `mega.md` (453 KB) | **7.8 ms** (6.6 MB) | 1,264.0 ms (132.3 MB) | 851.4 ms (63.9 MB) |

**HTML Export (median CLI latency & peak RSS)**

| Input | `bmd --html` (+ Mermaid SVG & MathML) | `marked` (Node.js) | `python-markdown` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **4.0 ms** (5.0 MB) | 76.1 ms (59.8 MB) | 51.5 ms (25.1 MB) |
| `stress.md` (15.1 KB) | **6.1 ms** (5.3 MB) | 71.6 ms (61.8 MB) | 51.8 ms (24.1 MB) |
| `mega.md` (453 KB) | **11.2 ms** (11.7 MB) | 90.9 ms (85.6 MB) | 173.3 ms (34.0 MB) |

- **Process startup vs. warm rendering:** On a 5-byte `# hi` file, startup floors are **4.3–4.4 ms** (`bmd`), **15.5 ms** (`glow`), **51.8 ms** (`python-markdown`), **64.8 ms** (`rich`), and **65.6 ms** (`marked` / Node.js). Warm in-process on 453 KB `mega.md` (no startup): `bmd --html` **4.8 ms** (with 180 Mermaid SVGs + 300 MathML), V8-warm `marked` **9.4 ms** (HTML only), `python-markdown` **126.3 ms**.
- **Terminal syntax-highlighting scope:** `bmd -t` renders fenced code blocks in dim monospace (syntax highlighting runs in GUI mode), whereas `glow` (Chroma + `glamour` reflow) and `rich` (Pygments) highlight all 540 fenced blocks in `mega.md`.
- **Pure-prose control (453 KB, zero code blocks):** `bmd -t` **6.1 ms** vs. `glow` **287.5 ms** and `rich` **638.1 ms** (`glow -s notty` on `mega.md` takes **99.2 ms** vs. `bmd -t` **7.8 ms** CLI / **1.5 ms** in-process).
- **Reproduce:** `blood bench` (24 in-process microbenchmarks), `python3 bench/bench.py`, `python3 bench/plot_benchmarks.py`, or `python3 bench/stress_suite.py`.

</details>

---

## Build from Source

Requires [Blood](https://github.com/anomalyco/blood) (`0.0.20`) and Clang 16+ (on Linux, install `clang` only for headless/CLI builds until [anomalyco/blood#229](https://github.com/anomalyco/blood/issues/229) is fixed):

```sh
git clone https://github.com/Steven-N/bmd.git && cd bmd
blood check && blood test && blood lint bmd
blood build bmd.main --opt 3 --lto thin -o bmd
```

[MIT License](LICENSE)
