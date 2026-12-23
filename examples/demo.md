# bmd — Interactive Demo

Welcome to **bmd**, a native Markdown viewer with built-in Mermaid diagrams, LaTeX math, syntax highlighting, and live reload.

> Try editing and saving this file in your editor while `bmd examples/demo.md` is open — the window refreshes automatically while keeping your place.

## Mermaid Diagrams

Diagrams are laid out and rendered locally, and automatically switch palettes when you press **`t`**:

```mermaid
flowchart TD
    Edit["Edit .md File"] --> Reload["Live Reload"]
    Reload --> Parse["Parse Markdown"]
    Parse --> Text["Typography & Tables"]
    Parse --> Code["Syntax Highlighting"]
    Parse --> Diagram["Mermaid -> Vector GPU"]
    Parse --> Math["LaTeX Math"]
    Text --> Window["Native Window"]
    Code --> Window
    Diagram --> Window
    Math --> Window
```

## LaTeX Equations

Both `$$...$$` display blocks and fenced `math` / `latex` blocks are supported:

$$
\nabla \times \mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t}
$$

```math
f(x) = \sum_{n=0}^{\infty} \frac{f^{(n)}(a)}{n!}(x - a)^n
```

## Syntax Highlighting

```blood
namespace example

pub fn sum_squares(xs: [u64]) -> u64 {
    let total: u64 = 0u64
    for x in xs {
        total = total + x * x
    }
    total
}
```

```python
def quicksort(xs: list[int]) -> list[int]:
    if len(xs) <= 1:
        return xs
    pivot = xs[len(xs) // 2]
    return (
        quicksort([x for x in xs if x < pivot])
        + [x for x in xs if x == pivot]
        + quicksort([x for x in xs if x > pivot])
    )
```

## Shortcuts, Links & Tables

- [x] Press **`t`** to toggle Dark and Light mode
- [x] Press **`s`** or **`Cmd+B`** to toggle the Files & Outline sidebar
- [x] Press **`r`** or **`Cmd+R`** to reload manually
- [x] Click relative links to jump between docs (`Backspace` returns): [architecture.md](./architecture.md), [stress.md](./stress.md), [README.md](../README.md)
- [ ] Try editing a diagram or equation above and saving

| Mode | Command | Best for |
| --- | --- | --- |
| Desktop window | `bmd examples/demo.md` | Reading docs with diagrams, math, and live reload |
| Folder browser | `bmd examples/` | Navigating a repo's Markdown files with fuzzy search |
| Terminal ANSI | `bmd -t examples/demo.md` | Quick previews over SSH or piped from stdin |
| Standalone HTML | `bmd --html examples/demo.md` | Sharing a single HTML file with inlined Mermaid SVGs |
