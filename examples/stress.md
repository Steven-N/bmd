# bmd Stress Test Document

This document is designed to stress-test **parsing, Mermaid layout & vector rendering, LaTeX typesetting, multi-language syntax highlighting, GFM tables, deep outlines, and scrolling** in `bmd`.

Jump anywhere via the **Outline** sidebar, toggle Dark/Light mode with **`t`**, or open sibling files like [demo.md](./demo.md) and [architecture.md](./architecture.md).

> **Benchmark target:** This file is also used as the large-document input in `bench/bench.py` to measure cold-start latency, rendering throughput, and peak resident memory (RSS) across Markdown renderers.

---

## 1. Complex Mermaid Diagrams

### 1.1 Multi-Subgraph Microservice Topology

```mermaid
flowchart TB
    Client(["Browser / Mobile Client"]) --> Edge["Edge CDN"]
    Edge --> WAF{"WAF / Rate Limit"}
    WAF -->|Blocked| Drop["429 / 403 Response"]
    WAF -->|Allowed| GW["API Gateway"]

    subgraph AuthZone["Authentication"]
        GW --> AuthSvc["Auth Service"]
        AuthSvc --> JWKS[("Key Cache")]
        AuthSvc -.-> Audit["Audit Log"]
    end

    subgraph CoreZone["Core Services"]
        GW ==> OrderSvc["Order Service"]
        GW --> CatalogSvc["Catalog Service"]
        GW --> SearchSvc["Search Service"]
        OrderSvc --> Queue[("Event Broker")]
        Queue --> Billing["Billing Worker"]
        Queue --> Notify["Notification Worker"]
        Queue --> Analytics["Analytics Ingest"]
    end

    subgraph DataZone["Storage Layer"]
        OrderSvc --> PrimaryDB[("Primary Postgres")]
        CatalogSvc --> ReadReplica[("Read Replica")]
        SearchSvc --> Index[("Inverted Index")]
        PrimaryDB -.-> ReadReplica
        Analytics --> Warehouse[("Columnar Store")]
    end
```

### 1.2 Compiler & Incremental Verification Pipeline

```mermaid
flowchart LR
    Src["Source .blood"] --> Lex["Lexer"]
    Lex --> Parse["Parser"]
    Parse --> AST["Content-Addressed Store"]
    AST --> Cache{"Cache Hit?"}
    Cache -->|Yes| Skip["Reuse Checked IR"]
    Cache -->|No| TypeCheck["Type & Effect Check"]
    TypeCheck --> Own["Ownership & Linearity"]
    Own --> Lint["Soundness Lints"]
    Lint --> Lower["LLVM IR Lowering"]
    Skip --> Link["Native Linker"]
    Lower --> Opt["Opt / LTO / PGO"]
    Opt --> Link
    Link --> Bin(["Native Binary"])
```

### 1.3 Distributed Consensus State Machine

```mermaid
flowchart TD
    Start(["Node Boot"]) --> Follower["Follower State"]
    Follower -->|Election Timeout| Candidate["Candidate State"]
    Candidate -->|RequestVote Majority| Leader["Leader State"]
    Candidate -->|Higher Term Seen| Follower
    Candidate -->|Split Vote Timeout| Candidate
    Leader -->|AppendEntries Heartbeat| Replicate["Replicate Log"]
    Replicate -->|Quorum Ack| Commit["Commit Entry"]
    Commit --> Apply["Apply to State Machine"]
    Apply --> Leader
    Leader -.->|Higher Term Discovered| Follower
```

### 1.4 CI/CD Release Fan-Out

```mermaid
flowchart LR
    Tag["git push v0.1.1"] --> Trigger["GitHub Actions"]
    Trigger --> Mac["macos-arm64 (macos-15)"]
    Trigger --> LinX["linux-x86_64 (ubuntu-24.04)"]
    Trigger --> LinA["linux-arm64 (ubuntu-24.04-arm)"]
    Mac --> Checksum["SHA256SUMS.txt"]
    LinX --> Checksum
    LinA --> Checksum
    Checksum --> Release(["GitHub Release"])
```

### 1.5 Query Optimizer Stages

```mermaid
flowchart TD
    SQL["SQL Query"] --> Binder["Name & Type Binder"]
    Binder --> Logical["Logical Plan"]
    Logical --> Pushdown["Predicate & Projection Pushdown"]
    Pushdown --> JoinOrder{"Cost-Based Join Reorder"}
    JoinOrder -->|Small Build| HashJoin["Hash Join"]
    JoinOrder -->|Pre-Sorted| MergeJoin["Sort-Merge Join"]
    HashJoin --> Vector["Vectorized Execution"]
    MergeJoin --> Vector
    Vector --> Output(["Arrow RecordBatch"])
```

### 1.6 Document Rendering Pass Order

```mermaid
flowchart LR
    Quads["1. Background Quads"] --> Tris["2. Triangulated Polygons"]
    Tris --> Images["3. Uploaded Textures"]
    Images --> Strokes["4. Analytic SDF Strokes"]
    Strokes --> Glyphs["5. CoreText Glyphs"]
```

---

## 2. Heavy LaTeX Mathematics

### 2.1 Electromagnetism (Maxwell's Equations)

$$
\nabla \cdot \mathbf{E} = \frac{\rho}{\varepsilon_0}, \qquad \nabla \times \mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t}
$$

$$
\nabla \cdot \mathbf{B} = 0, \qquad \nabla \times \mathbf{B} = \mu_0 \mathbf{J} + \mu_0 \varepsilon_0 \frac{\partial \mathbf{E}}{\partial t}
$$

### 2.2 Fluid Dynamics (Navier-Stokes)

$$
\rho \left( \frac{\partial \mathbf{u}}{\partial t} + \mathbf{u} \cdot \nabla \mathbf{u} \right) = -\nabla p + \mu \nabla^2 \mathbf{u} + \mathbf{f}
$$

### 2.3 Quantum Mechanics (Time-Dependent Schrödinger)

$$
i\hbar \frac{\partial}{\partial t}\Psi(\mathbf{r}, t) = \left[ -\frac{\hbar^2}{2m}\nabla^2 + V(\mathbf{r}, t) \right] \Psi(\mathbf{r}, t)
$$

### 2.4 Fourier Transform & Parseval's Identity

```math
\hat{f}(\xi) = \int_{-\infty}^{\infty} f(x)\, e^{-2\pi i x \xi}\, dx
```

$$
\int_{-\infty}^{\infty} |f(x)|^2\, dx = \int_{-\infty}^{\infty} |\hat{f}(\xi)|^2\, d\xi
$$

### 2.5 Probability & Information Theory

$$
P(A \mid B) = \frac{P(B \mid A)\, P(A)}{\sum_{i=1}^{n} P(B \mid A_i)\, P(A_i)}
$$

$$
H(X) = -\sum_{i=1}^{n} p(x_i)\log_2 p(x_i), \qquad D_{\mathrm{KL}}(P \parallel Q) = \sum_{x} P(x)\log\frac{P(x)}{Q(x)}
$$

### 2.6 Linear Algebra & Piecewise Functions

```math
A = \begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}, \qquad \det(A) = \cos^2\theta + \sin^2\theta = 1
```

```math
\mathrm{ReLU}(x) = \begin{cases} x & \text{if } x > 0 \\ 0 & \text{if } x \le 0 \end{cases}
```

---

## 3. Multi-Language Syntax Highlighting

### 3.1 Blood

```blood
namespace stress.ring

@derive(Copy, Eq)
pub struct RingHeader {
    pub head: u64
    pub tail: u64
    pub mask: u64
}

pub struct RingBuf<T> {
    pub hdr: RingHeader
    pub items: Vec<Option<T>>
}

pub fn RingBuf.with_power_of_two<T>(pow2: u64) -> RingBuf<T> {
    let cap = if pow2 < 2u64 { 2u64 } else { pow2 }
    let items = Vec.with_capacity<Option<T>>(cap)
    for _ in 0u64..cap {
        items.push(.None)
    }
    RingBuf {
        hdr: RingHeader { head: 0u64, tail: 0u64, mask: cap - 1u64 }
        items: move items
    }
}

pub fn RingBuf.len<T>(r: RingBuf<T>) -> u64 {
    r.hdr.tail - r.hdr.head
}

pub fn RingBuf.push<T>(mut r: RingBuf<T>, move val: T) -> bool {
    if r.len() > r.hdr.mask {
        return false
    }
    let slot = r.hdr.tail & r.hdr.mask
    r.items[slot] = .Some(move val)
    r.hdr.tail = r.hdr.tail + 1u64
    true
}
```

### 3.2 Rust

```rust
use std::collections::HashMap;

#[derive(Debug, Clone)]
pub struct Bucket {
    pub tokens: f64,
    pub last_refill_ms: u64,
}

pub struct RateLimiter {
    capacity: f64,
    refill_per_ms: f64,
    buckets: HashMap<String, Bucket>,
}

impl RateLimiter {
    pub fn new(capacity: f64, refill_per_sec: f64) -> Self {
        Self {
            capacity,
            refill_per_ms: refill_per_sec / 1000.0,
            buckets: HashMap::new(),
        }
    }

    pub fn allow(&mut self, key: &str, now_ms: u64) -> bool {
        let entry = self.buckets.entry(key.to_string()).or_insert(Bucket {
            tokens: self.capacity,
            last_refill_ms: now_ms,
        });
        let elapsed = now_ms.saturating_sub(entry.last_refill_ms) as f64;
        entry.tokens = (entry.tokens + elapsed * self.refill_per_ms).min(self.capacity);
        entry.last_refill_ms = now_ms;
        if entry.tokens >= 1.0 {
            entry.tokens -= 1.0;
            true
        } else {
            false
        }
    }
}
```

### 3.3 Python

```python
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Sample:
    name: str
    latency_ms: float
    rss_mb: float


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = (len(ordered) - 1) * p
    lo = int(idx)
    hi = min(lo + 1, len(ordered) - 1)
    frac = idx - lo
    return ordered[lo] * (1.0 - frac) + ordered[hi] * frac


def summarize(samples: Iterable[Sample]) -> dict[str, float]:
    latencies = [s.latency_ms for s in samples]
    return {
        "p50": percentile(latencies, 0.50),
        "p95": percentile(latencies, 0.95),
        "p99": percentile(latencies, 0.99),
    }
```

### 3.4 TypeScript

```typescript
export interface HeadingNode {
  level: number;
  title: string;
  blockIndex: number;
}

export function buildSlugMap(headings: readonly HeadingNode[]): Map<string, number> {
  const counts = new Map<string, number>();
  const out = new Map<string, number>();
  for (const h of headings) {
    const base = h.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    const seen = counts.get(base) ?? 0;
    counts.set(base, seen + 1);
    const slug = seen === 0 ? base : `${base}-${seen}`;
    out.set(slug, h.blockIndex);
  }
  return out;
}
```

### 3.5 C

```c
#include <stdint.h>
#include <stddef.h>

uint64_t fnv1a_64(const uint8_t *data, size_t len) {
    uint64_t hash = 14695981039346656037ULL;
    for (size_t i = 0; i < len; i++) {
        hash ^= (uint64_t)data[i];
        hash *= 1099511628211ULL;
    }
    return hash;
}
```

### 3.6 SQL

```sql
WITH daily_stats AS (
    SELECT
        date_trunc('day', created_at) AS day,
        service_name,
        count(*) AS requests,
        percentile_cont(0.99) WITHIN GROUP (ORDER BY duration_ms) AS p99_ms
    FROM request_logs
    WHERE created_at >= now() - INTERVAL '14 days'
    GROUP BY 1, 2
)
SELECT
    day,
    service_name,
    requests,
    round(p99_ms::numeric, 2) AS p99_ms
FROM daily_stats
WHERE p99_ms > 50.0
ORDER BY day DESC, p99_ms DESC;
```

### 3.7 Shell

```sh
#!/bin/sh
set -eu

for target in macos-arm64 linux-x86_64 linux-arm64; do
  archive="bmd-v0.1.1-${target}.tar.gz"
  if [ -f "dist/${archive}" ]; then
    shasum -a 256 "dist/${archive}"
  fi
done
```

### 3.8 JSON

```json
{
  "name": "bmd",
  "version": "0.1.1",
  "capabilities": ["Fs", "Env", "Stdio", "Clock"],
  "forbidden": ["Net", "Process", "Db"],
  "targets": ["macos-arm64", "linux-x86_64", "linux-arm64"],
  "stress_metrics": {
    "mermaid_diagrams": 6,
    "latex_equations": 10,
    "code_languages": 9
  }
}
```

### 3.9 Diff

```diff
--- a/media.blood
+++ b/media.blood
-pub fn rasterize_mermaid(source: str, dark: bool, max_width: u64) -> Result<RasterImage, str> {
-    let svg_doc = mermaid.render_svg(source, style)?
-    let surface = svg.render_with_background(svg_bytes, final_w, 0u64, bg)?
+pub fn layout_mermaid_block(source: str, dark: bool, max_width: f32) -> MermaidAsset {
+    let diag = mermaid.parse(source)?
+    let scene = mermaid.layout(diag, style)?
+    .Ready { scene: move scene }
 }
```

---

## 4. Large GFM Table (24 Rows)

| # | Component | Subsystem | Allocation Profile | Complexity | Status |
| ---: | --- | --- | --- | :---: | :---: |
| 1 | Block scanner | `md` | Streaming event batch | O(n) | Ready |
| 2 | Inline parser | `md` | Reusable scratch buffer | O(n) | Ready |
| 3 | Table splitter | `md` | Zero-copy cell spans | O(n) | Ready |
| 4 | ANSI renderer | `md` | Single byte buffer | O(n) | Ready |
| 5 | HTML5 renderer | `md` | Single byte buffer | O(n) | Ready |
| 6 | Flowchart parser | `mermaid` | Bounded arena limits | O(V + E) | Ready |
| 7 | Cycle breaker | `mermaid` | Iterative DFS | O(V + E) | Ready |
| 8 | Rank assignment | `mermaid` | Kahn longest-path | O(V + E) | Ready |
| 9 | Crossing min | `mermaid` | Barycenter sweeps | O(k E) | Ready |
| 10 | Triangulator | `mermaid` | Ear-clip polygons | O(m^2) | Ready |
| 11 | TeX lexer | `math.tex` | Bounded token stream | O(n) | Ready |
| 12 | TeX parser | `math.tex` | Flat node arena | O(n) | Ready |
| 13 | TeX layouter | `math.tex` | Appendix G boxes | O(n) | Ready |
| 14 | Syntax lexer | `syntax` | Zero heap per line | O(n) | Ready |
| 15 | SVG parser | `svg` | Streaming XML 1.0 | O(n) | Ready |
| 16 | Image decoder | `image` | Bounded pixel caps | O(W H) | Ready |
| 17 | Directory walker | `walk` | gitignore + d_type | O(files) | Ready |
| 18 | Fuzzy scorer | `fuzzy` | Smart-case subsequence | O(n m) | Ready |
| 19 | Stat watcher | `std.sys.Fs` | Single `lstat` per tick | O(1) | Ready |
| 20 | Retained layout | `ui` | Slab + `col_rev` memo | O(visible) | Ready |
| 21 | Vector strokes | `ui.canvas` | Analytic SDF chunks | O(strokes) | Ready |
| 22 | Glyph atlas | `ui` | Native CoreText GPU | O(glyphs) | Ready |
| 23 | Outline scroll | `bmd` | Live `rect_of` jump | O(1) | Ready |
| 24 | Offline sandbox | `package.blood` | Compile-time `caps` | O(1) | Enforced |

---

## 5. Deep Outline & Long-Form Prose Sections

The sections below add depth to the Outline sidebar so clicking any heading from top to bottom verifies accurate scroll positioning across a long document.

### 5.1 Typography & Line Wrapping

Readable documentation relies on consistent measure (around 70 to 90 characters per line), clear visual hierarchy between headings and body text, and generous vertical rhythm around diagrams, code blocks, and tables. When a user resizes the window narrower or toggles the sidebar, every paragraph re-wraps cleanly without horizontal clipping.

### 5.2 Blockquotes & Nested Callouts

> Long-lived technical documents benefit from clear callouts that separate design rationale from reference tables.
>
> Clicking an Outline item should always land the target heading cleanly near the top of the scroll viewport with comfortable top margin, regardless of how tall the Mermaid diagrams or code blocks above it happen to be.

### 5.3 Deeply Nested Lists & Checklists

- Top-level verification pass
  - Check Mermaid text centering across all 6 diagrams
    - Verify subgraph titles and decision diamond labels
    - Verify dotted and thick stroke rendering
  - Check LaTeX layout across all 10 equations
    - Verify fraction bars, integrals, sums, and matrices
    - Verify piecewise `cases` alignment
  - Check syntax highlighting across all 9 languages
- Interactive controls pass
  - [x] Jump from Section 1 to Section 5.6 via Outline click
  - [x] Jump back to top heading via Outline click
  - [x] Toggle Dark and Light themes repeatedly (`t`)
  - [x] Toggle sidebar (`s` / `Cmd+B`) and verify smooth reflow
  - [x] Filter files in the Files tab (`demo`, `arch`, `stress`)
  - [ ] Edit and save this file while open to verify live reload

### 5.4 Memory Stability Under Theme Toggles

Toggling between Dark and Light modes rebuilds Mermaid scenes in the matching color palette and increments `doc_rev` so the memoized document column re-emits once. Because Mermaid diagrams render natively as GPU vectors and glyphs rather than rasterized RGBA bitmaps, toggling themes allocates no large pixel buffers and uploads zero textures.

### 5.5 Offline Capability Enforcement

Unlike browser-based or Electron previewers, `bmd` declares an explicit capability set in `package.blood` that excludes `.Net` and `.Process`. Any accidental attempt by a dependency or future feature to open a network socket or execute a subprocess fails compilation immediately rather than relying on runtime flags or documentation.

### 5.6 End-of-Document Anchor

If you clicked **5.6 End-of-Document Anchor** in the Outline sidebar and landed right here smoothly at the bottom of the 50+ block document, Outline navigation is working end-to-end.

Navigate to sibling examples: [demo.md](./demo.md) · [architecture.md](./architecture.md) · [README.md](../README.md)
