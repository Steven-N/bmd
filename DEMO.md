# bmd — Interactive Demo

Welcome to **bmd**, a native Markdown, Mermaid, and LaTeX viewer written in **Blood** with zero Electron, zero Chromium, zero `unsafe`, and a compiler-enforced offline sandbox.

> Try editing this file in Neovim, Helix, or VS Code while `bmd DEMO.md` is open—it reloads live on save, including atomic rename-on-save!

## Live Mermaid Flowcharts

```mermaid
flowchart TD
    Edit["Save .md in Editor"] --> Watch["std.sys.Fs.lstat (250ms)"]
    Watch --> Parse["pkg/md EventStream"]
    Parse --> Layout["Typography · Tables · Lists"]
    Parse --> Syntax["pkg/syntax Lexer"]
    Parse --> Mmd["pkg/mermaid -> pkg/svg"]
    Parse --> Math["pkg/math.tex Appendix G"]
    Layout --> Window["pkg/ui Native GPU Window"]
    Syntax --> Window
    Mmd --> Window
    Math --> Window
```

## Native LaTeX Equations

Displayed natively via `pkg/math.tex` (`FallbackMetrics`) + `pkg/ui` GPU text & rule primitives:

$$
\nabla \times \mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t}
$$

```math
f(x) = \sum_{n=0}^{\infty} \frac{f^{(n)}(a)}{n!}(x - a)^n
```

## Syntax-Highlighted Code Blocks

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

## Task Lists & GFM Tables

- [x] Press **`t`** to toggle Dark / Light theme (Mermaid diagrams re-render to match!)
- [x] Press **`s`** or **`Cmd+B`** to toggle the Files & Outline sidebar
- [x] Press **`r`** or **`Cmd+R`** to force reload
- [x] Click relative links like [README.md](./README.md) to navigate in-app (`Backspace` goes back)
- [ ] Enjoy zero Electron overhead

| Feature | Engine | Capability |
| --- | --- | --- |
| GFM Parsing & ANSI | `pkg/md` | Pure (`caps: []`) |
| Mermaid Diagrams | `pkg/mermaid` + `pkg/svg` | Pure (`caps: []`) |
| LaTeX Math | `pkg/math.tex` | Pure (`caps: []`) |
| Syntax Highlighting | `pkg/syntax` | Pure (`caps: []`) |
| Fuzzy File Filter | `pkg/fuzzy` | Pure (`caps: []`) |
| Native Window | `pkg/ui` + `pkg/ui.app` | No `.Net`, No `.Process` |
