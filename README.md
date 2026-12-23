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

Measured on Apple M4 Pro (macOS 15.4.1, arm64) using [`bench/bench.py`](bench/bench.py) across `examples/demo.md` (2.3 KB), `examples/stress.md` (15.1 KB: 6 Mermaid diagrams, 10 LaTeX equations, 9 code blocks, 24-row table), and a synthetic 453 KB document (`mega.md`, 30× `stress.md`). Tool versions: `bmd 0.3.0`, `glow 3.1.0`, `rich 15.0.0` (Python 3.14, Pygments 2.21), `marked 18.4.4` (Node.js v25.6), and `python-markdown 3.11.4` (Python 3.14).

### Terminal ANSI Rendering (median CLI latency & peak RSS)

| Input | `bmd -t` (Blood) | `glow` (Go) | `rich` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **4.9 ms** (4.5 MB) | 27.3 ms (23.3 MB) | 88.1 ms (29.2 MB) |
| `stress.md` (15.1 KB) | **5.4 ms** (4.8 MB) | 63.4 ms (28.5 MB) | 133.3 ms (33.0 MB) |
| `mega.md` (453 KB) | **7.8 ms** (6.6 MB) | 1,264.0 ms (132.3 MB) | 851.4 ms (63.9 MB) |

![Terminal ANSI benchmark comparison](docs/bench-terminal.png)

### HTML Export (median CLI latency & peak RSS)

`bmd --html` also lays out and inlines every Mermaid diagram as static SVG (1 / 6 / 180 SVGs respectively) and converts LaTeX equations to MathML; `marked` and `python-markdown` emit HTML only.

| Input | `bmd --html` (Blood + Mermaid SVG) | `marked` (Node.js) | `python-markdown` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **4.0 ms** (5.0 MB) | 76.1 ms (59.8 MB) | 51.5 ms (25.1 MB) |
| `stress.md` (15.1 KB) | **6.1 ms** (5.3 MB) | 71.6 ms (61.8 MB) | 51.8 ms (24.1 MB) |
| `mega.md` (453 KB) | **11.2 ms** (11.7 MB) | 90.9 ms (85.6 MB) | 173.3 ms (34.0 MB) |

![HTML export benchmark comparison](docs/bench-html.png)

### Methodology & Fairness Notes

- **Process startup vs. rendering work:** On small files, CLI wall-clock latency is dominated by runtime startup — on a 5-byte `# hi` file, medians are **4.3–4.4 ms** (`bmd`, mostly macOS GUI framework dynamic loading), **15.5 ms** (`glow`), **51.8 ms** (`python-markdown`), **64.8 ms** (`rich`), and **65.6 ms** (`marked` / Node.js, which is why `marked` measures ~72–76 ms on both `demo.md` and `stress.md`). Excluding startup (warm in-process on 453 KB `mega.md`): `bmd --html` takes **4.8 ms** (including 180 Mermaid SVGs + 300 MathML equations), V8-warm `marked` takes **9.4 ms** (HTML only), and `python-markdown` takes **126.3 ms**.
- **Terminal syntax-highlighting scope:** In terminal mode (`-t`), `bmd` renders fenced code blocks in dim monospace (syntax highlighting runs in GUI mode) while converting LaTeX to Unicode math. By contrast, `glow` (Chroma + `glamour` per-character ANSI reflow, emitting 13.5 MB of ANSI bytes for `mega.md`) and `rich` (Pygments) highlight fenced code blocks — `mega.md` contains 540 fenced blocks (270 code, 180 Mermaid, 90 Math), which account for ~92% of `glow`'s time and ~26% of `rich`'s time.
- **Pure-prose control (zero code blocks):** To isolate parser and ANSI layout throughput without syntax highlighters, we measured a 453 KB pure-prose Markdown document (headings, lists, blockquotes, tables, inline formatting, zero code fences): CLI medians were **6.1 ms** for `bmd -t`, **287.5 ms** for `glow`, and **638.1 ms** for `rich` (and even `glow -s notty` with all ANSI styling disabled takes **99.2 ms** on `mega.md` vs. `bmd -t`'s **7.8 ms** CLI / **1.5 ms** in-process).

Reproduce locally with `blood bench` (24 in-process microbenchmarks in `benches/bmd_bench.blood`, covering parse, Mermaid, math, HTML/ANSI, virtualized GUI first draw, scroll redraw, theme toggle, copy click, resize, and scroll-spy), `python3 bench/bench.py` for cross-tool CLI comparisons, `python3 bench/plot_benchmarks.py` to regenerate the charts, or `python3 bench/stress_suite.py` for pathological complexity and scale suites.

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
