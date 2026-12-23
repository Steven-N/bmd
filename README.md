# bmd

**A fast, native Markdown, Mermaid, and LaTeX viewer written in [Blood](https://github.com/anomalyco/blood).**

Zero Electron. Zero Chromium. Zero `unsafe` in application code. Compiler-enforced offline sandbox.

```
package.blood
  caps: [.Fs, .Env, .Stdio, .Clock]
  // No .Net · No .Process · No .Db
```

Opening an untrusted `README.md` in `bmd` **cannot** phone home, fetch remote tracking pixels, execute JavaScript, or spawn shell processes—verified by the Blood compiler at build time.

- **Single native binary:** `4.2 MB` (`--opt 3` on Apple Silicon macOS)
- **CLI cold start (`bmd -t DEMO.md`):** `~3.3 ms` median
- **Verification:** `blood check` clean, `blood lint` 0 findings, 11/11 unit & headless UI tests passing

---

## Features

- **Native GPU desktop window (`pkg/ui` + `pkg/ui.app`)** — macOS, Linux, and Windows native rendering with Dark & Light themes.
- **Rendered Mermaid diagrams (`pkg/mermaid` + `pkg/svg`)** — flowcharts and diagrams laid out and rasterized locally on the CPU to HiDPI RGBA8 textures, automatically re-themed when you press `t`.
- **Native LaTeX display math (`pkg/math.tex`)** — `$$...$$` and ```` ```math ```` / ```` ```latex ```` blocks laid out with TeXbook Appendix G box-and-glue geometry.
- **Syntax-highlighted code blocks (`pkg/syntax`)** — zero-allocation lexer supporting Blood, Rust, Python, JS/TS, C, SQL, Shell, JSON, and Diff.
- **Local image rendering (`pkg/image` + `pkg/svg`)** — renders local PNG, JPEG, WebP, GIF, and SVG images while blocking remote `http(s)://` URLs under the offline policy.
- **Live reload on save** — watches file metadata (`std.sys.Fs.lstat`) so editor saves (including atomic rename-on-save in Neovim/Helix/VS Code or live AI coding agent edits) refresh cleanly.
- **Repo sidebar & outline (`pkg/walk` + `pkg/fuzzy`)** — `.gitignore`-aware Markdown discovery, live fuzzy filtering, clickable relative `.md` links with Back history, and heading outline.
- **Terminal & export modes** — works over SSH or pipes (`bmd -t`), exports standalone HTML5 with inline Mermaid SVGs (`bmd --html`), and renders `.mmd` files straight to SVG (`bmd --mermaid`).

---

## Quick Start

Requires the [Blood toolchain](https://github.com/anomalyco/blood) (`blood` + Clang 16+).

```sh
git clone git@github.com:steven-n/bmd.git
cd bmd

# Verify types, ownership, capabilities, and tests
blood check
blood test

# Build an optimized native binary
blood build bmd.main --opt 3 -o bmd

# Try the interactive showcase (Mermaid + LaTeX + syntax highlighting)
./bmd DEMO.md
```

---

## Usage

```sh
# Open a Markdown file in a native window with live reload
bmd README.md

# Browse all Markdown docs in a directory or repository (with fuzzy sidebar)
bmd ./docs

# Open the built-in showcase document
bmd --demo

# Render ANSI-styled Markdown to the terminal (great over SSH or in pipes)
bmd -t README.md
cat SPEC.md | bmd -t --width 100

# Export standalone HTML5 with inlined SVG Mermaid diagrams
bmd --html DEMO.md > preview.html

# Convert a Mermaid diagram directly to SVG
bmd --mermaid diagram.mmd > diagram.svg
```

### Keyboard Shortcuts (GUI)

| Key | Action |
| --- | --- |
| `t` | Toggle Dark / Light theme (re-renders Mermaid diagrams to match) |
| `s` / `Cmd+B` | Toggle Files & Outline sidebar |
| `r` / `Cmd+R` | Force reload from disk |
| `Backspace` | Navigate back after clicking a relative `.md` link |
| `q` / `Cmd+Q` | Quit |

---

## Architecture

| File | Responsibility |
| --- | --- |
| `package.blood` | Capability manifest (`caps: [.Fs, .Env, .Stdio, .Clock]`, no `.Net`/`.Process`) |
| `doc.blood` | GFM block/inline AST parser (`pkg/md`), syntax pre-lexing (`pkg/syntax`), ANSI & standalone HTML renderers |
| `media.blood` | Mermaid → SVG → RGBA8 rasterizer (`pkg/mermaid` + `pkg/svg`), local image decoder (`pkg/image`), LaTeX layouter (`pkg/math.tex`) |
| `files.blood` | `.gitignore`-aware Markdown discovery (`pkg/walk`), fuzzy filter (`pkg/fuzzy`), `lstat` live-watch stamps, relative link resolver |
| `gui.blood` | Native GPU window, Dark/Light palettes, toolbar, fuzzy sidebar, GFM tables, `MathBox` & `ImageId` rendering (`pkg/ui` + `pkg/ui.app`) |
| `main.blood` | CLI flag parser, `stdin`/file/directory loader, mode dispatch |
| `bmd_tests.blood` | Unit, media-rasterization, filesystem (`TempDir`/`MemFs`), and headless `ui.Scene` draw tests |

---

## License

MIT
