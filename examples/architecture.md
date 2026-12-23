# Design Note: Event-Driven Rendering in bmd

A concise sample RFC showing how `bmd` renders engineering design docs.
Related examples: [demo.md](./demo.md) · [stress.md](./stress.md) · [README.md](../README.md)

## Pipeline Overview

```mermaid
flowchart LR
    subgraph Input["Input & Discovery"]
        File["Markdown File"] --> Stat["lstat Change Check"]
        Dir["Repo Directory"] --> Walk["gitignore Walk + Fuzzy"]
    end
    subgraph Core["Pure Document Core"]
        Stat --> MD["GFM EventStream"]
        MD --> Syntax["Syntax Pre-Lex"]
        MD --> Mermaid["Mermaid Sugiyama Layout"]
        MD --> Tex["TeX Box Layout"]
    end
    subgraph Present["Presentation"]
        Syntax --> Memo["Memoized col_rev"]
        Mermaid --> Memo
        Tex --> Memo
        Memo --> GPU["Native GPU Window"]
    end
```

## Little's Law & Tail Latency Budget

For an interactive frame rate target of 120 Hz ($T_{\text{frame}} = 8.33\text{ ms}$), steady-state redraw cost must remain well below a single frame interval:

$$
T_{\text{frame}} = \frac{1}{f_{\text{refresh}}}, \qquad L = \lambda W
$$

With document-column memoization (`View.col_rev`), hover and scroll turns avoid re-emitting document blocks completely, keeping frame work proportional only to viewport composition.

## Core Capability Boundary

```blood
Package {
    name: "bmd"
    caps: [.Fs, .Env, .Stdio, .Clock]
}
```

| Capability | Granted | Reason |
| --- | :---: | --- |
| `.Fs` | Yes | Read local Markdown files, images, and directory listings |
| `.Env` | Yes | CLI arguments and terminal environment |
| `.Stdio` | Yes | Stdin pipe input and `-t` / `--html` / `--mermaid` output |
| `.Clock` | Yes | Live-reload polling timer |
| `.Net` | No | Offline guarantee — remote requests cannot compile |
| `.Process` | No | Never spawns shell commands or subprocesses |
