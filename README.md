# bmd

A fast, native Markdown viewer with built-in Mermaid diagrams, LaTeX math, syntax highlighting, and live reload — written in [Blood](https://github.com/anomalyco/blood).

`bmd` opens Markdown files in a native desktop window (or renders directly in your terminal with `-t` over SSH and pipes), ships as a single ~4 MB binary, and stays strictly offline: its Blood capability manifest omits `.Net` and `.Process`, so opening an untrusted file cannot make network requests or run shell commands.

---

## Quick Start

Install the latest prebuilt release binary (macOS Apple Silicon, Linux x86_64, Linux arm64):

```sh
curl -fsSL https://raw.githubusercontent.com/Steven-N/bmd/main/install.sh | sh
```

The installer verifies the archive's SHA-256 checksum against `SHA256SUMS.txt` and places `bmd` in `~/.local/bin` (override with `BMD_INSTALL_DIR` or pin a release with `BMD_VERSION=v0.1.0`).

Or grab a release tarball directly from [GitHub Releases](https://github.com/Steven-N/bmd/releases/latest), extract `bmd`, and put it on your `PATH`.

Then try it out:

```sh
bmd --demo          # open the built-in showcase
bmd README.md       # open a file with live reload
bmd ./docs          # browse a folder of Markdown docs
```

---

## Features

- **Native desktop window** — Fast startup (~4 MB binary), smooth scrolling, and Dark/Light themes.
- **Mermaid diagrams** — Renders flowcharts and diagrams locally and re-themes them when you toggle Dark/Light mode.
- **LaTeX math** — Typesets `$$...$$`, ```` ```math ````, and ```` ```latex ```` blocks natively.
- **Syntax highlighting** — Highlights fenced code blocks for Blood, Rust, Python, JS/TS, C, SQL, Shell, JSON, and Diff.
- **Local images** — Displays local PNG, JPEG, WebP, GIF, and SVG images while blocking remote URLs under the offline policy.
- **Live reload** — Watches the open file and refreshes automatically on save, including atomic save-and-rename from editors like Neovim, Helix, and VS Code.
- **Files & outline sidebar** — Walks repositories respecting `.gitignore`, filters files with fuzzy search, displays a heading outline, and follows relative `.md` links with Back navigation.
- **Terminal & export modes** — Print ANSI-styled Markdown to stdout (`-t`), export standalone HTML5 with inline Mermaid SVGs (`--html`), or render `.mmd` files to SVG (`--mermaid`).

---

## Usage

```sh
# Open a Markdown file in a desktop window with live reload
bmd README.md

# Browse all Markdown docs in a directory or repo (fuzzy sidebar)
bmd ./docs

# Open the built-in interactive demo
bmd --demo

# Render ANSI-styled Markdown in the terminal (great for SSH or pipes)
bmd -t README.md
cat SPEC.md | bmd -t --width 100

# Export standalone HTML5 with inlined Mermaid SVGs
bmd --html DEMO.md > preview.html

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

## Building from Source

Requires the [Blood toolchain](https://github.com/anomalyco/blood) (`blood` 0.0.19) and Clang 16+.

```sh
git clone https://github.com/Steven-N/bmd.git
cd bmd

# Typecheck, run tests, and lint
blood check
blood test
blood lint doc.blood media.blood files.blood gui.blood main.blood bmd_tests.blood

# Build an optimized native binary
blood build bmd.main --opt 3 -o bmd

# Try the demo document
./bmd DEMO.md
```

On Linux, install the standard Wayland/X11 and text development libraries (`libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libharfbuzz-dev libfontconfig1-dev libfreetype-dev libdbus-1-dev`) alongside `clang`.

---

## Releasing

Releases are built and published automatically by [`.github/workflows/release.yml`](.github/workflows/release.yml). Push a version tag to cut a release for macOS arm64, Linux x86_64, and Linux arm64:

```sh
git tag v0.1.0
git push origin v0.1.0
```

You can also trigger a build manually from the **Actions → Release** tab via `workflow_dispatch`.

---

## Architecture

`package.blood` declares `caps: [.Fs, .Env, .Stdio, .Clock]` (omitting `.Net`, `.Process`, and `.Db`) and composes Blood's first-party packages:

| File | Responsibility |
| --- | --- |
| `package.blood` | Capability manifest and locked dependencies |
| `doc.blood` | GFM parsing (`md`), syntax pre-lexing (`syntax`), ANSI and standalone HTML renderers |
| `media.blood` | Mermaid-to-RGBA8 rasterization (`mermaid`, `svg`), local image decoding (`image`), LaTeX layout (`math.tex`) |
| `files.blood` | `.gitignore`-aware discovery (`walk`), fuzzy filtering (`fuzzy`), file change detection, relative link resolution |
| `gui.blood` | Native desktop window, themes, toolbar, fuzzy sidebar, tables, math & image rendering (`ui`, `ui.app`) |
| `main.blood` | CLI flags, stdin/file/directory loading, mode dispatch |
| `bmd_tests.blood` | Unit, media-rasterization, filesystem, and headless UI tests |

---

## License

[MIT](LICENSE)
