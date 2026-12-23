# bmd

A fast, native Markdown viewer with built-in Mermaid diagrams, LaTeX math, syntax highlighting, and live reload — written in [Blood](https://github.com/anomalyco/blood).

`bmd` opens Markdown files in a native desktop window (or renders directly in your terminal with `-t` over SSH and pipes), ships as a single ~4.2 MB binary, and stays strictly offline: its Blood capability manifest omits `.Net` and `.Process`, so opening an untrusted file cannot make network requests or run shell commands.

---

## Quick Start

Install the latest prebuilt release binary (macOS Apple Silicon, Linux x86_64, Linux arm64):

```sh
curl -fsSL https://raw.githubusercontent.com/Steven-N/bmd/main/install.sh | sh
```

The installer verifies the archive's SHA-256 checksum against `SHA256SUMS.txt` and places `bmd` in `~/.local/bin` (override with `BMD_INSTALL_DIR` or pin a release with `BMD_VERSION=v0.2.1`).

Or grab a release tarball directly from [GitHub Releases](https://github.com/Steven-N/bmd/releases/latest), extract `bmd`, and put it on your `PATH`.

Then try it out:

```sh
bmd --demo                 # open the built-in showcase
bmd README.md              # open a file with live reload
bmd examples/              # browse the included examples (demo, architecture, stress test)
```

---

## Features

- **Native desktop window** — Fast startup (~4.2 MB binary), smooth scrolling, and Dark/Light themes.
- **Mermaid diagrams** — Renders flowcharts (with nested subgraphs, diamonds, cylinders, and orthogonal bus routing), `sequenceDiagram`, and `stateDiagram-v2` natively with GPU vectors and text, re-themed live when toggling Dark/Light mode.
- **LaTeX math** — Typesets `$$...$$`, ```` ```math ````, and ```` ```latex ```` blocks natively (fractions, integrals, sums, matrices, piecewise cases).
- **Syntax highlighting** — Highlights fenced code blocks for Blood, Rust, Python, JS/TS, C, SQL, Shell, JSON, and Diff.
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

### HTML Export (median latency & peak RSS)

`bmd --html` also lays out and inlines every Mermaid diagram as static SVG (1 / 6 / 180 SVGs respectively); `marked` and `python-markdown` emit HTML only.

| Input | `bmd --html` (Blood + Mermaid SVG) | `marked` (Node.js) | `python-markdown` (Python) |
| --- | ---: | ---: | ---: |
| `demo.md` (2.3 KB) | **3.7 ms** (4.8 MB) | 59.1 ms (59.7 MB) | 39.6 ms (23.0 MB) |
| `stress.md` (15.1 KB) | **3.7–5.2 ms** (5.1 MB) | 58.3 ms (59.6 MB) | 44.4 ms (23.7 MB) |
| 454 KB mega doc | **8.9 ms** (10.7 MB) | 78.8 ms (86.0 MB) | 160.3 ms (32.9 MB) |

### On-Disk Footprint

| Tool | Size on Disk | Scope |
| --- | ---: | --- |
| **bmd** (Blood) | **4.2 MB** | Native GUI + Mermaid + LaTeX + Terminal + HTML |
| **glow** (Go) | 25.5 MB | Terminal Markdown viewer |
| **Obsidian.app** (Electron) | 514.5 MB | Full Markdown knowledge base / editor |
| **VS Code.app** (Electron) | 1,580.9 MB | Full code editor |

Reproduce locally with `blood bench` (15 in-process microbenchmarks in `bench.blood`: ~63 µs for all 6 stress Mermaid diagrams, ~128 µs for HTML + 6 SVGs, ~76 ns scroll-spy) or `python3 bench/bench.py` for cross-tool comparisons.

---

## Examples

Included under [`examples/`](examples/):

- [`examples/demo.md`](examples/demo.md) — Quick interactive overview of Mermaid, LaTeX, code highlighting, and tables.
- [`examples/architecture.md`](examples/architecture.md) — Sample engineering RFC with subgraphs and equations.
- [`examples/stress.md`](examples/stress.md) — Heavy stress test with 6 complex Mermaid flowcharts, 10 LaTeX equations, 9 code languages, a 24-row table, and 30+ headings.

---

## Building from Source

Requires the [Blood toolchain](https://github.com/anomalyco/blood) (`blood` 0.0.20) and Clang 16+.

```sh
git clone https://github.com/Steven-N/bmd.git
cd bmd

# Typecheck, run tests (including stress test), and lint
blood check
blood test
blood lint doc.blood media.blood mermaid_scene.blood mermaid_layout.blood files.blood gui.blood main.blood bmd_tests.blood bench.blood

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
git tag v0.2.1
git push origin v0.2.1
```

You can also trigger a build manually from the **Actions → Release** tab via `workflow_dispatch`.

---

## Architecture

`package.blood` declares `caps: [.Fs, .Env, .Stdio, .Clock]` (omitting `.Net`, `.Process`, and `.Db`) and composes Blood's first-party packages:

| File | Responsibility |
| --- | --- |
| `package.blood` | Capability manifest and locked dependencies |
| `doc.blood` | GFM parsing (`md`), syntax pre-lexing (`syntax`), ANSI and standalone HTML renderers |
| `mermaid_scene.blood` | Custom `MmdScene` vector/text IR, CoreText-calibrated wrapping, shape geometry, and zero-alloc SVG emitter |
| `mermaid_layout.blood` | Compound hierarchical Sugiyama layouter, orthogonal bus router, native `sequenceDiagram` & `stateDiagram-v2` |
| `media.blood` | Mermaid layout adapter, local image decoding (`image`, `svg`), LaTeX layout (`math.tex`) |
| `files.blood` | `.gitignore`-aware discovery (`walk`), fuzzy filtering (`fuzzy`), file change detection, relative link resolution |
| `gui.blood` | Native desktop window, themes, toolbar, fuzzy sidebar, scroll-spy + Outline jump, layered Mermaid/Math rendering (`ui`, `ui.app`) |
| `main.blood` | CLI flags, stdin/file/directory loading, mode dispatch |
| `bmd_tests.blood` | Unit, media, filesystem, headless UI, scroll-spy, and `examples/stress.md` stress tests |
| `bench.blood` | 15 `blood bench` microbenchmarks covering parse, Mermaid, math, HTML/ANSI, GUI draw, and scroll-spy |

---

## License

[MIT](LICENSE)
