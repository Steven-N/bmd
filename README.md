# bmd

A fast, native Markdown viewer with built-in Mermaid diagrams, LaTeX math, syntax highlighting, and live reload — written in [Blood](https://github.com/anomalyco/blood).

`bmd` opens Markdown files in a native desktop window (or renders directly in your terminal with `-t` over SSH and pipes), ships as a single ~4.6 MB binary, and stays strictly offline: its Blood capability manifest omits `.Net` and `.Process`, so opening an untrusted file cannot make network requests or run shell commands.

---

## Quick Start

Install the latest prebuilt release binary (macOS Apple Silicon, Linux x86_64, Linux arm64):

```sh
curl -fsSL https://raw.githubusercontent.com/Steven-N/bmd/main/install.sh | sh
```

The installer verifies the archive's SHA-256 checksum against `SHA256SUMS.txt` and places `bmd` in `~/.local/bin` (override with `BMD_INSTALL_DIR` or pin a release with `BMD_VERSION=v0.3.0`).

Or grab a release tarball directly from [GitHub Releases](https://github.com/Steven-N/bmd/releases/latest), extract `bmd`, and put it on your `PATH`.

Then try it out:

```sh
bmd --demo                 # open the built-in showcase
bmd README.md              # open a file with live reload
bmd examples/              # browse the included examples (demo, architecture, stress tests)
```

---

## Features

- **Native desktop window** — Fast startup (~4.6 MB binary), virtualized smooth scrolling, and Dark/Light themes.
- **Mermaid diagrams** — Renders flowcharts (with nested subgraphs, diamonds, cylinders, and orthogonal bus routing), `sequenceDiagram`, and `stateDiagram-v2` natively with GPU vectors and text, re-themed live when toggling Dark/Light mode.
- **LaTeX math** — Typesets inline (`$...$`, `` $`...`$ ``) and display (`$$...$$`, ```` ```math ````, ```` ```latex ````) math natively with AMS-LaTeX / KaTeX compatibility lowering (fractions, integrals, sums, matrices, piecewise cases), offline W3C MathML Core in HTML export, and Unicode math in terminal mode.
- **Modern Markdown extensions** — Parses YAML frontmatter (`--- ... ---`), renders styled GitHub Alerts (`> [!NOTE]`, `[!TIP]`, `[!IMPORTANT]`, `[!WARNING]`, `[!CAUTION]`), and resolves GFM Footnotes (`[^label]`) with jump/backlinks.
- **Syntax highlighting & copy buttons** — Highlights fenced code blocks for Blood, Rust, Python, JS/TS, C, SQL, Shell, JSON, and Diff, with one-click Copy buttons on code, LaTeX, Mermaid, and YAML frontmatter blocks.
- **Local images** — Displays local PNG, JPEG, WebP, GIF, and SVG images while blocking remote URLs under the offline policy.
- **Interactive checklists & lists** — Click GFM task checkboxes (`- [ ]` / `- [x]`) right in the viewer to toggle them and atomically save the change back to disk; renders hierarchical nested bullets and aligned ordered lists.
- **Live reload** — Watches the open file and refreshes automatically on save, including atomic save-and-rename from editors like Neovim, Helix, and VS Code.
- **Files & outline sidebar** — Walks repositories respecting `.gitignore`, filters files with fuzzy search, highlights the active section as you scroll, jumps directly to headings from the Outline, and follows relative `.md` links with Back navigation.
- **Terminal & export modes** — Print ANSI-styled Markdown to stdout (`-t`), export standalone HTML5 with inline Mermaid SVGs (`--html`), or render `.mmd` files to SVG (`--mermaid`).

---

## Usage

```sh
# Open a Markdown file in a desktop window with live reload
bmd README.md

# Browse all Markdown docs in a directory or repo (fuzzy sidebar)
bmd examples/

# Open the stress test (6 complex Mermaid diagrams, 10 LaTeX equations, 9 code languages)
bmd examples/stress.md

# Open the built-in interactive demo
bmd --demo

# Render ANSI-styled Markdown in the terminal (great for SSH or pipes)
bmd -t README.md
cat SPEC.md | bmd -t --width 100

# Export standalone HTML5 with inlined Mermaid SVGs
bmd --html examples/demo.md > preview.html

# Convert a Mermaid diagram directly to SVG
bmd --mermaid diagram.mmd > diagram.svg
```

### Keyboard Shortcuts

| Key | Action |
| --- | --- |
| `t` | Toggle Dark / Light theme |
| `s` / `Cmd+B` | Toggle Files & Outline sidebar |
| `r` / `Cmd+R` | Reload current file |
| `Backspace` | Go back after opening a relative `.md` link |
| `q` / `Cmd+Q` | Quit |

---

## Benchmarks

Measured on Apple Silicon macOS using [`bench/bench.py`](bench/bench.py) across `examples/demo.md` (2.3 KB), `examples/stress.md` (15.1 KB: 6 Mermaid diagrams, 10 LaTeX equations, 9 code blocks, 24-row table), and a synthetic 454 KB document (30× `stress.md`).

### Terminal ANSI Rendering (median latency & peak RSS)

| Input | `bmd -t` (Blood) | `glow` (Go) | `rich` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **3.9 ms** (4.2 MB) | 20.6 ms (24.8 MB) | 66.1 ms (28.0 MB) |
| `stress.md` (15.1 KB) | **3.0 ms** (4.3 MB) | 69.4 ms (37.2 MB) | 103.6 ms (30.5 MB) |
| 454 KB mega doc | **3.9 ms** (5.5 MB) | 8,230.5 ms (153.5 MB) | 750.2 ms (62.9 MB) |

```mermaid
xychart-beta
    title "Terminal ANSI Latency on stress.md (15.1 KB, ms — lower is faster)"
    x-axis ["bmd -t (Blood)", "glow (Go)", "rich (Python)"]
    y-axis "Median Latency (ms)" 0 --> 115
    bar [3.0, 69.4, 103.6]
```

### HTML Export (median latency & peak RSS)

`bmd --html` also lays out and inlines every Mermaid diagram as static SVG (1 / 6 / 180 SVGs respectively); `marked` and `python-markdown` emit HTML only.

| Input | `bmd --html` (Blood + Mermaid SVG) | `marked` (Node.js) | `python-markdown` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **3.7 ms** (4.8 MB) | 59.1 ms (59.7 MB) | 39.6 ms (23.0 MB) |
| `stress.md` (15.1 KB) | **3.7–5.2 ms** (5.1 MB) | 58.3 ms (59.6 MB) | 44.4 ms (23.7 MB) |
| 454 KB mega doc | **8.9 ms** (10.7 MB) | 78.8 ms (86.0 MB) | 160.3 ms (32.9 MB) |

```mermaid
xychart-beta
    title "HTML Export Latency on 454 KB Document (ms — lower is faster)"
    x-axis ["bmd --html", "marked (Node.js)", "python-markdown"]
    y-axis "Median Latency (ms)" 0 --> 175
    bar [8.9, 78.8, 160.3]
```

Reproduce locally with `blood bench` (24 in-process microbenchmarks in `benches/bmd_bench.blood`, covering parse, Mermaid, math, HTML/ANSI, virtualized GUI first draw, scroll redraw, theme toggle, copy click, resize, and scroll-spy), `python3 bench/bench.py` for cross-tool CLI comparisons, or `python3 bench/stress_suite.py` for pathological complexity and scale suites.

---

## Examples

Included under [`examples/`](examples/):

- [`examples/demo.md`](examples/demo.md) — Quick interactive overview of Mermaid, LaTeX, code highlighting, and tables.
- [`examples/architecture.md`](examples/architecture.md) — Sample engineering RFC with subgraphs and equations.
- [`examples/stress.md`](examples/stress.md) — Heavy stress test with 6 complex Mermaid flowcharts, 10 LaTeX equations, 9 code languages, a 24-row table, and 30+ headings.
- [`examples/stress-extreme.md`](examples/stress-extreme.md) — Extreme conformance & stress test covering CommonMark 0.31.2, GFM 0.29, YAML frontmatter, GitHub Alerts, GFM Footnotes, inline/display LaTeX, Unicode/RTL, Mermaid edge cases, and security sanitization.

---

## Building from Source

Requires the [Blood toolchain](https://github.com/anomalyco/blood) (`blood` 0.0.20) and Clang 16+.

```sh
git clone https://github.com/Steven-N/bmd.git
cd bmd

# Typecheck, run tests (including stress test), and lint
blood check
blood test
blood lint bmd

# Build an optimized native binary
blood build bmd.main --opt 3 --lto thin -o bmd

# Open the examples directory
./bmd examples/
```

On Linux, install the standard Wayland/X11 and text development libraries (`libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libharfbuzz-dev libfontconfig1-dev libfreetype-dev libdbus-1-dev`) alongside `clang`.

---

## Releasing

Releases are built and published automatically by [`.github/workflows/release.yml`](.github/workflows/release.yml). Push a version tag to cut a release for macOS arm64, Linux x86_64, and Linux arm64:

```sh
git tag v0.3.0
git push origin v0.3.0
```

You can also trigger a build manually from the **Actions → Release** tab via `workflow_dispatch`.

---

## Architecture

`package.blood` declares `caps: [.Fs, .Env, .Stdio, .Clock]` (omitting `.Net`, `.Process`, and `.Db`) and composes Blood's first-party packages, auto-discovering sources in `src/`, tests in `tests/`, and benchmarks in `benches/`:

| Path | Responsibility |
| --- | --- |
| `package.blood` | Capability manifest and locked dependencies |
| `src/main.blood` | CLI flags, stdin/file/directory loading, mode dispatch |
| `src/files.blood` | `.gitignore`-aware discovery (`walk`), zero-clone fuzzy filtering (`fuzzy`), file stamps, relative link resolution |
| `src/media.blood` | Asset enums (`MediaAsset`, `MermaidAsset`, `MathAsset`), Mermaid adapters, local image/SVG decoding (`image`, `svg`) |
| `src/text_util.blood` | Shared zero-copy ASCII predicates/trimmers, case-insensitive comparison, XML/HTML escaping, and snippet previews |
| `src/doc/` | Document AST (`model`), GFM + lazy parser (`parse`), ANSI (`render_ansi`) and standalone HTML5 (`render_html`) exporters |
| `src/ext/` | Unified SIMD extension scanner (`scan`), YAML frontmatter (`frontmatter`), GitHub Alerts (`alerts`), GFM Footnotes (`footnotes`), and math shielding + MathML/Unicode emitters (`math_shield`) |
| `src/math/` | Calibrated `BmdMathMetrics` + `PrebakedMathGlyphs` (`metrics`), alias/symbol tables (`tables`), O(n) AMS-LaTeX / KaTeX lowering (`lower`), structured error diagnostics (`diagnostics`) |
| `src/mermaid/` | Theme-recolorable `MmdScene` IR (`scene`), shapes (`shapes`), zero-alloc SVG emitter (`svg`), Sugiyama graph/ranking (`graph`), BIT crossing + CSR bus routing (`routing`), `stateDiagram-v2` (`state`), `sequenceDiagram` (`sequence`), and dispatcher (`dispatch`) |
| `src/gui/` | Centralized layout constants (`layout_consts`), palettes/styles (`theme`), lazy asset + fine-grained revision state (`state`), Fenwick virtualized scrolling & scroll-spy (`scroll`), coalesced inline flow (`inline_flow`), card/block renderers with Copy buttons (`blocks`), chrome & outline (`chrome`), and desktop runner (`runner`) |
| `tests/` | 5 modular test suites (`harness`, `doc_ext`, `latex`, `mermaid`, `gui`) with 38 tests including `ui.lint_layout`, WCAG contrast, SVG edge-bleed, math overlap, and perf invariants |
| `benches/` | 24 `blood bench` microbenchmarks (`bmd_bench.blood`) + embedded fixture (`fixtures.blood`), alongside `bench/stress_suite.py` |

---

## License

[MIT](LICENSE)
