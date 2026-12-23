---
title: bmd Extreme Markdown Stress Test
author: bmd Research Suite
tags: [commonmark, gfm, mermaid, latex, unicode, security, stress-test]
spec_versions:
  commonmark: "0.31.2"
  gfm: "0.29-gfm"
  unicode: "18.0.0"
---

# bmd Extreme Markdown Stress Test

> **What is this file?** This document is a primary-source-backed extreme stress test designed to push **every Markdown reader** (`bmd`, VS Code, Obsidian, GitHub, Typora, Glow, `marked`, `cmark-gfm`, Pandoc) to its absolute parsing, layout, typography, diagramming, math, media, security, and scaling limits.
>
> **Notice line 1 above:** This file deliberately begins with **YAML frontmatter** (`--- ... ---`). Readers that support frontmatter strip or display it as metadata; strict CommonMark parsers without frontmatter support render it as `<hr>` + a Setext `<h2>`!

Navigate sibling examples: [demo.md](./demo.md) · [architecture.md](./architecture.md) · [stress.md](./stress.md) · [README.md](../README.md) · [research report](../docs/stress-test-research.md)

---

## 1. CommonMark 0.31.2 Conformance & Edge-Case Gauntlet

### 1.1 Backslash Escapes (All 32 ASCII Punctuation Characters)

Every ASCII punctuation character escaped with `\` must render literally without triggering Markdown syntax:

\! \" \# \$ \% \& \' \( \) \* \+ \, \- \. \/ \: \; \< \= \> \? \@ \[ \\ \] \^ \_ \` \{ \| \} \~

Backslashes before non-ASCII or alphanumeric characters must **stay literal** (CommonMark §2.4 Ex 13): \→\A\a\ \3\φ\«

Escaped formatting traps: \*not italic\*, \*\*not bold\*\*, \[not a link\]\(https://example.com\), \`not code\`, \~\~not strike\~\~.

### 1.2 HTML5 Named Entities, Numeric Character References & `&#0;` NUL Replacement

- Common HTML5 named entities (CommonMark §2.5 Ex 25): &nbsp; &amp; &copy; &AElig; &Dcaron; &frac34; &HilbertSpace; &DifferentialD; &ClockwiseContourIntegral; &ngE;
- Decimal & hexadecimal character references (Ex 26–27): &#35; &#1234; &#992; &#x22; &#XD06; &#xcab; &#x1F680;
- **NUL replacement rule (CommonMark §2.3 & §2.5 Ex 26):** `&#0;` and `&#x0;` MUST become `U+FFFD` (``), never truncate text → [&#0;] [&#x0;] (text after NUL must survive!)
- **Invalid/unterminated entities MUST stay literal (Ex 28–30):** &nbsp &x; &#; &#x; &#87654321; &#abcdef0; &ThisIsNotDefined; &hi?; &copy &MadeUpEntity;
- Entities inside code spans MUST NOT decode: `&amp; &#x1F680; &HilbertSpace; &#0;`

### 1.3 Thematic Breaks vs. Setext Headings

Setext Level-1 Heading (`===`)
==============================

Setext Level-2 Heading (`---`)
------------------------------

Multi-line Setext
Level-2 Heading (CommonMark §4.3 Ex 81)
---

Paragraph followed by indented `    ---` (4 spaces — MUST remain a single paragraph, NOT a Setext heading, Ex 87):
Foo
    ---

Thematic break variants (`---`, `***`, `___`, spaced `- - -`, `_ _ _ _ _`):

---

***

___

- - - -

_ _ _ _ _

### 1.4 Indented vs. Fenced Code Blocks (4/5-Backtick & Tilde Nesting)

4-space indented code block (CommonMark §4.4):

    // Indented 4 spaces — no language tag, literal backticks ``` and *asterisks*
    let indented_code = 42 + 1;

5-backtick fence wrapping a 4-backtick fence wrapping a 3-backtick Mermaid + Rust tutorial (CommonMark §4.5 Ex 124–125):

`````markdown
# Nested Markdown Document Inside 5-Backtick Fence

````markdown
```rust
fn nested_three_backticks() -> &'static str {
    "Must NOT terminate the outer 5-backtick fence!"
}
```
````

```mermaid
flowchart LR
    Fake["Inside Code Fence"] --> MustNotRender["Must Stay Literal Text"]
```
`````

Tilde fence (`~~~`) with backticks in the info string (allowed by CommonMark §4.5 Ex 146) and triple backticks inside:

~~~text ```info-with-backticks```
```
Triple backticks cannot close a tilde fence!
```
~~~

Empty fenced code block (must not crash or swallow following prose):

```
```

### 1.5 Code Spans: Multi-Backtick, Space Stripping & Non-Escaping Backslash

- Multi-backtick delimiter wrapping backticks (Ex 339): ``foo`bar`` and ```foo `` bar```
- Single leading+trailing space stripped ONLY when both ends are spaces and content is not all spaces (Ex 330–334): `` ` `` (literal single backtick), ``  `  `` (one space each side), `  ` (two literal spaces preserved!)
- Backslashes are **NOT** escapes inside code spans (Ex 338): `foo\`bar` (CommonMark closes at the second backtick, leaving `bar` outside!) · ``foo\`` · `a\b\*c`
- NBSP (`U+00A0`) is NOT stripped as space (Ex 333): ` foo `
- Multi-line code span (line endings collapse to single spaces, Ex 335): `line one
line two
line three`

### 1.6 Emphasis, Strong & CommonMark Rule of Three

- Intraword asterisks italicize (Ex 355–356): foo*bar*baz and a**bold**b
- Intraword underscores stay **literal** (Ex 360): foo_bar_baz, `snake_case_identifier` vs unescaped my_var_name_here
- Punctuation flanking (Ex 352, 354): a*"foo"* and *$*alpha. and **Gomphocarpus (*Gomphocarpus physocarpus*, syn. *Asclepias physocarpa*)**
- Triple & nested Rule-of-Three cases (Ex 413–414, 470): ***strong emph*** · ***strong** in emph* · *foo **bar*** · *foo __bar *baz bim__ bam* · **foo *bar **baz** bim* bop**
- **Classic `cmark` hard link/emph correctness trap:** **x [a*b**c*](https://example.com) — the outer `**` MUST NOT match the `**` inside the link text!
- Multiple adjacent delimiters: ****quad**** · *****penta***** · *a* **b** ***c*** _d_ __e__ ___f___

### 1.7 Links, Reference Definitions, Nested Images & EOF Forward References

- Inline link with title (all 3 CommonMark §6.3 quote styles): [double-quoted](https://example.com "Title \"with\" quotes") · [single-quoted](https://example.com 'Title with \'quotes\'') · [paren-quoted](https://example.com (Title \(with\) parens))
- Balanced nested parentheses in bare URL (Ex 496): [Wikipedia Markdown](https://en.wikipedia.org/wiki/Markdown_(software)) · [Deep parens](https://example.com/foo(and(bar(baz))))
- Angle-bracket destination with spaces & `)` (Ex 489, 492): [spaced path](<./demo.md>) · [paren inside angle](<https://example.com/a)b>) · [empty dest]()
- Reference links: [full reference][ref-full], [collapsed reference][], [shortcut reference], [CASE-FOLDED   ref][case-folded ref], [first-def wins][dup-ref]
- **Forward reference defined at the very end of this 100+ KB file (EOF replay test!):** [Jump to EOF-defined reference][eof-forward-reference]
- **Image inside a link (badge pattern, Ex 517 — exposes `bmd` GUI sole-image filter!):** [![Build Passing](./assets/vector-badge.svg)](./demo.md)
- Nested image inside alt text (Ex 574): ![outer alt ![inner alt](./assets/tiny-4x4.png) suffix](./assets/tiny-4x4.png)
- Relative links for `bmd` Back-navigation testing: [demo.md](./demo.md) · [architecture.md](./architecture.md#pipeline-overview) · [stress.md](./stress.md)

[ref-full]: https://spec.commonmark.org/0.31.2/ "CommonMark 0.31.2"
[collapsed reference]: https://github.github.com/gfm/ "GFM 0.29-gfm"
[shortcut reference]: https://mermaid.js.org/ "Mermaid Official Docs"
[case-folded ref]: https://www.unicode.org/reports/tr29/ "Unicode UAX #29"
[dup-ref]: https://example.com/first-definition-must-win "First Wins"
[dup-ref]: https://example.com/second-definition-must-be-ignored "Second Ignored"
[unused-ref-def]: https://example.com/must-not-appear-in-rendered-output

### 1.8 Autolinks vs. Raw HTML vs. Generic Type Syntax

- Angle-bracket URI & email autolinks (CommonMark §6.5): <https://spec.commonmark.org/0.31.2/> · <mailto:stress@example.com> · <localhost:8080/health?ok=1>
- Generic type syntax outside backticks (MUST NOT silently disappear as unknown HTML tags): Vec<Option<Result<Map<String, Vec<u64>>, ParseError>>> and std::pair<int, double>
- Inline harmless HTML elements (escaped by safe HTML renderers): <span>inline span</span>, <kbd>Cmd</kbd>+<kbd>B</kbd>, <abbr title="CommonMark">CM</abbr>, <sup>2</sup>, <sub>i</sub>

### 1.9 Blockquotes: 6-Level Deep Nesting, Lazy Continuation & Embedded Blocks

> Level 1 blockquote — testing nested rails and visual hierarchy.
> Lazy continuation line without leading `>` (CommonMark §5.1 Ex 232) must stay inside Level 1.
>
> > Level 2 nested blockquote.
> >
> > > Level 3 nested blockquote.
> > >
> > > > Level 4 nested blockquote.
> > > >
> > > > > Level 5 nested blockquote.
> > > > >
> > > > > > Level 6 deeply nested blockquote — `bmd` GUI currently collapses all depths > 1 into a single rail!

Blockquote containing a heading, a nested list, a fenced code block, and a GFM table:

> #### Quoted Subheading Inside Blockquote
>
> - Quoted bullet one with `inline code`
> - Quoted bullet two with **bold** and *italic*
>
> ```blood
> let inside_quote: u64 = 7u64
> ```
>
> | Quoted Col A | Quoted Col B |
> | :--- | ---: |
> | Alpha | 100 |
> | Beta | 200 |

### 1.10 Lists: Tight/Loose, Multi-Paragraph, Marker Switching, 9-Digit Ordered & 8-Level Nesting

Marker switching (`-` vs `+` vs `*` and `.` vs `)` start distinct lists, Ex 301–302):

- Dash list item 1
- Dash list item 2

+ Plus list item 1
+ Plus list item 2

* Star list item 1

1. Ordered dot item 1
2. Ordered dot item 2

1) Ordered paren item 1
2) Ordered paren item 2

Ordered list start-number edge cases (CommonMark §5.2 Ex 265–268 — tests `bmd` fixed `24 pt` marker width!):

0. Zero-indexed ordered item (`0.`)
003. Leading-zero ordered item (`003.`)
42. Arbitrary start ordered item (`42.`)
123456789. Maximum 9-digit CommonMark ordered marker (`123456789.` — overflows fixed 24 pt boxes!)

1234567890. Ten-digit number MUST NOT parse as an ordered list (CommonMark §5.2 Ex 266 — plain paragraph!)

Loose multi-paragraph list item containing a code block and a blockquote:

1. First paragraph of loose item 1.

   Second indented paragraph belonging to item 1 (must remain indented under item 1!).

   ```sh
   echo "code block nested inside list item 1"
   ```

   > Blockquote nested inside list item 1.

2. Second loose list item with a hard tab indentation check:
	- Tab-indented sub-item (4-column tab stop, CommonMark §2.2)

8-level mixed unordered/ordered nesting:

- Depth 0 (unordered)
  1. Depth 1 (ordered)
     - Depth 2 (unordered)
       1. Depth 3 (ordered)
          - Depth 4 (unordered)
            1. Depth 5 (ordered)
               - Depth 6 (unordered)
                 1. Depth 7 (deepest level — check horizontal bounds & indentation!)

### 1.11 Hard Line Breaks (2 Trailing Spaces vs. Backslash)

Line ending with two trailing spaces  
must break onto a new line (CommonMark §6.7 Ex 633).

Line ending with a trailing backslash\
must also break onto a new line (CommonMark §6.7 Ex 634).

Trailing backslash at end of paragraph MUST stay literal (Ex 644): ends with slash\

#### Trailing backslash in heading MUST stay literal\

---

## 2. GFM 0.29-gfm & Modern GitHub Extensions

### 2.1 Pipe Table Edge Cases (Escaped Pipes, Code-Span Pipes, Ragged Rows, Pipe-Less & Header-Only)

Escaped pipes (`\|`), code-span pipes (`` `\|` `` per GFM Ex 200), literal backslash before pipe (`\\|`), inline formatting, links, CJK, and emoji inside cells:

| Alignment Left | Centered Cell | Right Aligned | Escapes & Code Pipes | Inline & Unicode |
| :--- | :---: | ---: | :--- | :--- |
| Left text | Center text | 1,024.50 | literal \| pipe | **bold** *ital* ~~del~~ |
| Code pipe | `a \| b` | 99.99 | `foo \| bar` & \\ | [demo](./demo.md) 🚀 |
| Ragged short | only 2 cols |
| Ragged extra | col 2 | col 3 | col 4 | col 5 | EXTRA_6_MUST_TRUNCATE | EXTRA_7 |
| Empty neighbors | | | `code` | 日本語 / العربية |

Pipe-less outer borders (`a | b | c`) and sequential empty cells (`| d || e |`):

Col A | Col B | Col C
:--- | :---: | ---:
alpha | beta | 1
gamma |  | 2

Header-only table (zero body rows — valid GFM):

| Only Header One | Only Header Two |
| :--- | ---: |

### 2.2 Wide Table Overflow Stress (20 Columns × 10 Rows)

Tests horizontal overflow, equal-`1fr` column crush in `bmd` GUI (`gui.blood:1153`), and terminal column wrapping in `bmd -t`:

| C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12 | C13 | C14 | C15 | C16 | C17 | C18 | C19 | C20 |
| ---: | :--- | :---: | ---: | :--- | :---: | ---: | :--- | :---: | ---: | :--- | :---: | ---: | :--- | :---: | ---: | :--- | :---: | ---: | :--- |
| **R01** | 102.02 | 103.03 | 104.04 | 105.05 | 106.06 | 107.07 | 108.08 | 109.09 | 110.10 | 111.11 | 112.12 | 113.13 | 114.14 | 115.15 | 116.16 | 117.17 | 118.18 | 119.19 | 120.20 |
| **R02** | 202.02 | 203.03 | 204.04 | 205.05 | 206.06 | 207.07 | 208.08 | 209.09 | 210.10 | 211.11 | 212.12 | 213.13 | 214.14 | 215.15 | 216.16 | 217.17 | 218.18 | 219.19 | 220.20 |
| **R03** | 302.02 | 303.03 | 304.04 | 305.05 | 306.06 | `SuperLongUnbreakableCamelCaseIdentifierDesignedToStressWordWrapp` | 308.08 | 309.09 | 310.10 | 311.11 | 312.12 | 313.13 | 314.14 | 315.15 | 316.16 | 317.17 | 318.18 | 319.19 | 320.20 |
| **R04** | 402.02 | 403.03 | 404.04 | 405.05 | 406.06 | 407.07 | 408.08 | 409.09 | 410.10 | 411.11 | 412.12 | 413.13 | 414.14 | 415.15 | 416.16 | 417.17 | 418.18 | 419.19 | 420.20 |
| **R05** | 502.02 | 503.03 | 504.04 | 505.05 | 506.06 | 507.07 | 508.08 | 509.09 | 510.10 | 511.11 | 512.12 | 513.13 | 514.14 | 515.15 | 516.16 | 517.17 | 518.18 | 519.19 | 520.20 |
| **R06** | 602.02 | 603.03 | 604.04 | 605.05 | 606.06 | 607.07 | 608.08 | 609.09 | 610.10 | 611.11 | 612.12 | 日本語テスト🚀 | 614.14 | 615.15 | 616.16 | 617.17 | 618.18 | 619.19 | 620.20 |
| **R07** | 702.02 | 703.03 | 704.04 | 705.05 | 706.06 | 707.07 | 708.08 | 709.09 | 710.10 | 711.11 | 712.12 | 713.13 | 714.14 | 715.15 | 716.16 | 717.17 | 718.18 | 719.19 | 720.20 |
| **R08** | 802.02 | 803.03 | 804.04 | 805.05 | 806.06 | 807.07 | 808.08 | 809.09 | 810.10 | 811.11 | 812.12 | 813.13 | 814.14 | 815.15 | 816.16 | 817.17 | 818.18 | a \| b `\|` c | 820.20 |
| **R09** | 902.02 | 903.03 | 904.04 | 905.05 | 906.06 | 907.07 | 908.08 | 909.09 | 910.10 | 911.11 | 912.12 | 913.13 | 914.14 | 915.15 | 916.16 | 917.17 | 918.18 | 919.19 | 920.20 |
| **R10** | 1002.02 | 1003.03 | 1004.04 | 1005.05 | 1006.06 | 1007.07 | 1008.08 | 1009.09 | 1010.10 | 1011.11 | 1012.12 | 1013.13 | 1014.14 | 1015.15 | 1016.16 | 1017.17 | 1018.18 | 1019.19 | 1020.20 |

### 2.3 Tall Table Layout & Scroll Stress (120 Rows × 7 Columns)

Tests grid layout allocation, alternating row striping, and smooth scrolling across 840+ table cells:

| Row | Subsystem | Complexity | Allocation | Latency (µs) | Sample Payload | Status |
| ---: | :--- | :---: | :--- | ---: | :--- | :---: |
| 1 | `md.scan` | O(n) | Zero-copy slice | 8.5 | `fn(a, b)` | PASS |
| 2 | `md.inline` | O(V+E) | Arena slab | 15.8 | **bold** & *ital* | WARN |
| 3 | `md.table` | O(kE) | Scratch Vec | 23.1 | pipe \| test | CHECK |
| 4 | `md.ansi` | O(n log n) | Streaming Out | 30.4 | 漢字 + emoji 🔥 | EDGE |
| 5 | `md.html` | O(1) | Memoized rev | 37.7 | ~~old~~ → new | PERF |
| 6 | `mermaid.parse` | O(n) | Zero-copy slice | 45.0 | [demo](./demo.md) | PASS |
| 7 | `mermaid.sugiyama` | O(V+E) | Arena slab | 52.3 | `fn(a, b)` | WARN |
| 8 | `mermaid.route` | O(kE) | Scratch Vec | 59.6 | **bold** & *ital* | CHECK |
| 9 | `mermaid.seq` | O(n log n) | Streaming Out | 66.9 | pipe \| test | EDGE |
| 10 | `mermaid.state` | O(1) | Memoized rev | 74.2 | 漢字 + emoji 🔥 | PERF |
| 11 | `math.tex` | O(n) | Zero-copy slice | 81.5 | ~~old~~ → new | PASS |
| 12 | `syntax.lex` | O(V+E) | Arena slab | 88.8 | [demo](./demo.md) | WARN |
| 13 | `svg.raster` | O(kE) | Scratch Vec | 96.1 | `fn(a, b)` | CHECK |
| 14 | `image.decode` | O(n log n) | Streaming Out | 103.4 | **bold** & *ital* | EDGE |
| 15 | `ui.layout` | O(1) | Memoized rev | 110.7 | pipe \| test | PERF |
| 16 | `md.scan` | O(n) | Zero-copy slice | 118.0 | 漢字 + emoji 🔥 | PASS |
| 17 | `md.inline` | O(V+E) | Arena slab | 125.3 | ~~old~~ → new | WARN |
| 18 | `md.table` | O(kE) | Scratch Vec | 132.6 | [demo](./demo.md) | CHECK |
| 19 | `md.ansi` | O(n log n) | Streaming Out | 139.9 | `fn(a, b)` | EDGE |
| 20 | `md.html` | O(1) | Memoized rev | 147.2 | **bold** & *ital* | PERF |
| 21 | `mermaid.parse` | O(n) | Zero-copy slice | 154.5 | pipe \| test | PASS |
| 22 | `mermaid.sugiyama` | O(V+E) | Arena slab | 161.8 | 漢字 + emoji 🔥 | WARN |
| 23 | `mermaid.route` | O(kE) | Scratch Vec | 169.1 | ~~old~~ → new | CHECK |
| 24 | `mermaid.seq` | O(n log n) | Streaming Out | 176.4 | [demo](./demo.md) | EDGE |
| 25 | `mermaid.state` | O(1) | Memoized rev | 183.7 | `fn(a, b)` | PERF |
| 26 | `math.tex` | O(n) | Zero-copy slice | 191.0 | **bold** & *ital* | PASS |
| 27 | `syntax.lex` | O(V+E) | Arena slab | 198.3 | pipe \| test | WARN |
| 28 | `svg.raster` | O(kE) | Scratch Vec | 205.6 | 漢字 + emoji 🔥 | CHECK |
| 29 | `image.decode` | O(n log n) | Streaming Out | 212.9 | ~~old~~ → new | EDGE |
| 30 | `ui.layout` | O(1) | Memoized rev | 220.2 | [demo](./demo.md) | PERF |
| 31 | `md.scan` | O(n) | Zero-copy slice | 227.5 | `fn(a, b)` | PASS |
| 32 | `md.inline` | O(V+E) | Arena slab | 234.8 | **bold** & *ital* | WARN |
| 33 | `md.table` | O(kE) | Scratch Vec | 242.1 | pipe \| test | CHECK |
| 34 | `md.ansi` | O(n log n) | Streaming Out | 249.4 | 漢字 + emoji 🔥 | EDGE |
| 35 | `md.html` | O(1) | Memoized rev | 256.7 | ~~old~~ → new | PERF |
| 36 | `mermaid.parse` | O(n) | Zero-copy slice | 264.0 | [demo](./demo.md) | PASS |
| 37 | `mermaid.sugiyama` | O(V+E) | Arena slab | 271.3 | `fn(a, b)` | WARN |
| 38 | `mermaid.route` | O(kE) | Scratch Vec | 278.6 | **bold** & *ital* | CHECK |
| 39 | `mermaid.seq` | O(n log n) | Streaming Out | 285.9 | pipe \| test | EDGE |
| 40 | `mermaid.state` | O(1) | Memoized rev | 293.2 | 漢字 + emoji 🔥 | PERF |
| 41 | `math.tex` | O(n) | Zero-copy slice | 300.5 | ~~old~~ → new | PASS |
| 42 | `syntax.lex` | O(V+E) | Arena slab | 307.8 | [demo](./demo.md) | WARN |
| 43 | `svg.raster` | O(kE) | Scratch Vec | 315.1 | `fn(a, b)` | CHECK |
| 44 | `image.decode` | O(n log n) | Streaming Out | 322.4 | **bold** & *ital* | EDGE |
| 45 | `ui.layout` | O(1) | Memoized rev | 329.7 | pipe \| test | PERF |
| 46 | `md.scan` | O(n) | Zero-copy slice | 337.0 | 漢字 + emoji 🔥 | PASS |
| 47 | `md.inline` | O(V+E) | Arena slab | 344.3 | ~~old~~ → new | WARN |
| 48 | `md.table` | O(kE) | Scratch Vec | 351.6 | [demo](./demo.md) | CHECK |
| 49 | `md.ansi` | O(n log n) | Streaming Out | 358.9 | `fn(a, b)` | EDGE |
| 50 | `md.html` | O(1) | Memoized rev | 366.2 | **bold** & *ital* | PERF |
| 51 | `mermaid.parse` | O(n) | Zero-copy slice | 373.5 | pipe \| test | PASS |
| 52 | `mermaid.sugiyama` | O(V+E) | Arena slab | 380.8 | 漢字 + emoji 🔥 | WARN |
| 53 | `mermaid.route` | O(kE) | Scratch Vec | 388.1 | ~~old~~ → new | CHECK |
| 54 | `mermaid.seq` | O(n log n) | Streaming Out | 395.4 | [demo](./demo.md) | EDGE |
| 55 | `mermaid.state` | O(1) | Memoized rev | 402.7 | `fn(a, b)` | PERF |
| 56 | `math.tex` | O(n) | Zero-copy slice | 410.0 | **bold** & *ital* | PASS |
| 57 | `syntax.lex` | O(V+E) | Arena slab | 417.3 | pipe \| test | WARN |
| 58 | `svg.raster` | O(kE) | Scratch Vec | 424.6 | 漢字 + emoji 🔥 | CHECK |
| 59 | `image.decode` | O(n log n) | Streaming Out | 431.9 | ~~old~~ → new | EDGE |
| 60 | `ui.layout` | O(1) | Memoized rev | 439.2 | [demo](./demo.md) | PERF |
| 61 | `md.scan` | O(n) | Zero-copy slice | 446.5 | `fn(a, b)` | PASS |
| 62 | `md.inline` | O(V+E) | Arena slab | 453.8 | **bold** & *ital* | WARN |
| 63 | `md.table` | O(kE) | Scratch Vec | 461.1 | pipe \| test | CHECK |
| 64 | `md.ansi` | O(n log n) | Streaming Out | 468.4 | 漢字 + emoji 🔥 | EDGE |
| 65 | `md.html` | O(1) | Memoized rev | 475.7 | ~~old~~ → new | PERF |
| 66 | `mermaid.parse` | O(n) | Zero-copy slice | 483.0 | [demo](./demo.md) | PASS |
| 67 | `mermaid.sugiyama` | O(V+E) | Arena slab | 490.3 | `fn(a, b)` | WARN |
| 68 | `mermaid.route` | O(kE) | Scratch Vec | 497.6 | **bold** & *ital* | CHECK |
| 69 | `mermaid.seq` | O(n log n) | Streaming Out | 504.9 | pipe \| test | EDGE |
| 70 | `mermaid.state` | O(1) | Memoized rev | 512.2 | 漢字 + emoji 🔥 | PERF |
| 71 | `math.tex` | O(n) | Zero-copy slice | 519.5 | ~~old~~ → new | PASS |
| 72 | `syntax.lex` | O(V+E) | Arena slab | 526.8 | [demo](./demo.md) | WARN |
| 73 | `svg.raster` | O(kE) | Scratch Vec | 534.1 | `fn(a, b)` | CHECK |
| 74 | `image.decode` | O(n log n) | Streaming Out | 541.4 | **bold** & *ital* | EDGE |
| 75 | `ui.layout` | O(1) | Memoized rev | 548.7 | pipe \| test | PERF |
| 76 | `md.scan` | O(n) | Zero-copy slice | 556.0 | 漢字 + emoji 🔥 | PASS |
| 77 | `md.inline` | O(V+E) | Arena slab | 563.3 | ~~old~~ → new | WARN |
| 78 | `md.table` | O(kE) | Scratch Vec | 570.6 | [demo](./demo.md) | CHECK |
| 79 | `md.ansi` | O(n log n) | Streaming Out | 577.9 | `fn(a, b)` | EDGE |
| 80 | `md.html` | O(1) | Memoized rev | 585.2 | **bold** & *ital* | PERF |
| 81 | `mermaid.parse` | O(n) | Zero-copy slice | 592.5 | pipe \| test | PASS |
| 82 | `mermaid.sugiyama` | O(V+E) | Arena slab | 599.8 | 漢字 + emoji 🔥 | WARN |
| 83 | `mermaid.route` | O(kE) | Scratch Vec | 607.1 | ~~old~~ → new | CHECK |
| 84 | `mermaid.seq` | O(n log n) | Streaming Out | 614.4 | [demo](./demo.md) | EDGE |
| 85 | `mermaid.state` | O(1) | Memoized rev | 621.7 | `fn(a, b)` | PERF |
| 86 | `math.tex` | O(n) | Zero-copy slice | 629.0 | **bold** & *ital* | PASS |
| 87 | `syntax.lex` | O(V+E) | Arena slab | 636.3 | pipe \| test | WARN |
| 88 | `svg.raster` | O(kE) | Scratch Vec | 643.6 | 漢字 + emoji 🔥 | CHECK |
| 89 | `image.decode` | O(n log n) | Streaming Out | 650.9 | ~~old~~ → new | EDGE |
| 90 | `ui.layout` | O(1) | Memoized rev | 658.2 | [demo](./demo.md) | PERF |
| 91 | `md.scan` | O(n) | Zero-copy slice | 665.5 | `fn(a, b)` | PASS |
| 92 | `md.inline` | O(V+E) | Arena slab | 672.8 | **bold** & *ital* | WARN |
| 93 | `md.table` | O(kE) | Scratch Vec | 680.1 | pipe \| test | CHECK |
| 94 | `md.ansi` | O(n log n) | Streaming Out | 687.4 | 漢字 + emoji 🔥 | EDGE |
| 95 | `md.html` | O(1) | Memoized rev | 694.7 | ~~old~~ → new | PERF |
| 96 | `mermaid.parse` | O(n) | Zero-copy slice | 702.0 | [demo](./demo.md) | PASS |
| 97 | `mermaid.sugiyama` | O(V+E) | Arena slab | 709.3 | `fn(a, b)` | WARN |
| 98 | `mermaid.route` | O(kE) | Scratch Vec | 716.6 | **bold** & *ital* | CHECK |
| 99 | `mermaid.seq` | O(n log n) | Streaming Out | 723.9 | pipe \| test | EDGE |
| 100 | `mermaid.state` | O(1) | Memoized rev | 731.2 | 漢字 + emoji 🔥 | PERF |
| 101 | `math.tex` | O(n) | Zero-copy slice | 738.5 | ~~old~~ → new | PASS |
| 102 | `syntax.lex` | O(V+E) | Arena slab | 745.8 | [demo](./demo.md) | WARN |
| 103 | `svg.raster` | O(kE) | Scratch Vec | 753.1 | `fn(a, b)` | CHECK |
| 104 | `image.decode` | O(n log n) | Streaming Out | 760.4 | **bold** & *ital* | EDGE |
| 105 | `ui.layout` | O(1) | Memoized rev | 767.7 | pipe \| test | PERF |
| 106 | `md.scan` | O(n) | Zero-copy slice | 775.0 | 漢字 + emoji 🔥 | PASS |
| 107 | `md.inline` | O(V+E) | Arena slab | 782.3 | ~~old~~ → new | WARN |
| 108 | `md.table` | O(kE) | Scratch Vec | 789.6 | [demo](./demo.md) | CHECK |
| 109 | `md.ansi` | O(n log n) | Streaming Out | 796.9 | `fn(a, b)` | EDGE |
| 110 | `md.html` | O(1) | Memoized rev | 804.2 | **bold** & *ital* | PERF |
| 111 | `mermaid.parse` | O(n) | Zero-copy slice | 811.5 | pipe \| test | PASS |
| 112 | `mermaid.sugiyama` | O(V+E) | Arena slab | 818.8 | 漢字 + emoji 🔥 | WARN |
| 113 | `mermaid.route` | O(kE) | Scratch Vec | 826.1 | ~~old~~ → new | CHECK |
| 114 | `mermaid.seq` | O(n log n) | Streaming Out | 833.4 | [demo](./demo.md) | EDGE |
| 115 | `mermaid.state` | O(1) | Memoized rev | 840.7 | `fn(a, b)` | PERF |
| 116 | `math.tex` | O(n) | Zero-copy slice | 848.0 | **bold** & *ital* | PASS |
| 117 | `syntax.lex` | O(V+E) | Arena slab | 855.3 | pipe \| test | WARN |
| 118 | `svg.raster` | O(kE) | Scratch Vec | 862.6 | 漢字 + emoji 🔥 | CHECK |
| 119 | `image.decode` | O(n log n) | Streaming Out | 869.9 | ~~old~~ → new | EDGE |
| 120 | `ui.layout` | O(1) | Memoized rev | 877.2 | [demo](./demo.md) | PERF |

### 2.4 Task List Edge Cases & False Positives

- [ ] Unchecked task item (`[ ]`)
- [x] Checked lowercase task item (`[x]`)
- [X] Checked uppercase task item (`[X]`)
  - [x] Nested checked task (depth 1)
    - [ ] Nested unchecked task (depth 2)
- [ ] 🚀 日本語 UTF-8 multi-byte prefix task (tests exact byte-offset checkbox toggle in `doc.blood:445`)
1. [x] Ordered task list item 1
2. [ ] Ordered task list item 2

> - [x] Checked task inside a blockquote
> - [ ] Unchecked task inside a blockquote

False positives (MUST NOT render as interactive checkboxes):
- [x]missing-space-after-bracket
- [@] invalid-marker-character
- [] empty-brackets
- [  ] two-spaces-inside-brackets

Bare [x] and [ ] inside a normal paragraph must stay plain text.

### 2.5 Strikethrough Edge Cases & 200-Tilde Regression

- Single tilde (GFM §6.5): ~single-tilde strike~
- Double tilde: ~~double-tilde strike~~
- Triple tilde (MUST NOT match as a 3-tilde pair): ~~~triple-tilde~~~
- Five tildes: ~~~~~five-tildes~~~~~
- Mismatched lengths (MUST NOT close): ~one-to-two~~ and ~~two-to-one~
- Nested with bold/italic/code: **~~bold strike~~** · *~~italic strike~~* · ~~`code inside strike`~~
- `cmark-gfm` `extensions.txt` 200-tilde delimiter-stack overflow regression (inline so it does not open a tilde fence; must stay literal & never crash):

Prefix ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ suffix.

### 2.6 Extended Autolinks (GFM §6.9)

- Bare domains & URLs: www.github.com · https://spec.commonmark.org/0.31.2/ · http://example.com/path?a=1&b=2#frag
- Balanced parentheses preserved, outer parens stripped: (www.google.com/search?q=Markup+(business))
- Trailing punctuation stripped: https://example.com/trailing.,!?:;*_~
- Underscore domain rules (allowed in earlier labels, forbidden in last two labels): www._allowed.example.com vs. www.bad._example.com vs. www.bad.example._com
- Email & XMPP: user.name+tag@example.org · mailto:ops@example.org · xmpp:bot@example.org/res
- Unicode emoji domain & `cmark-gfm` crash regression `(_A_@_.A`: http://🍄.example/path and (_A_@_.A
- Autolink inside strikethrough: ~~www.example.com/deprecated~~

### 2.7 Disallowed Raw HTML (`tagfilter`, GFM §6.11)

All 9 `tagfilter`-disallowed HTML tags (lowercase, mixed-case, and uppercase — opening `<` MUST be escaped in safe HTML output):

<title>Injected Title</title>
<textarea>Injected Textarea</textarea>
<STYLE>body { display: none !important; }</STYLE>
<xmp>Injected XMP</xmp>
<IfRaMe src="https://example.invalid/embed"></IfRaMe>
<noembed>Noembed</noembed>
<noframes>Noframes</noframes>
<SCRIPT>window.__xss_probe = true;</SCRIPT>
<plaintext>Text after plaintext tag must remain normal and visible!

HTML comments (valid single-line, empty, multi-line, and malformed `<!-`):
<!-- valid comment --> <!----> <!-- multi-line
comment --> malformed <!- and <! stay safe.

### 2.8 Modern GitHub Extensions (Alerts, Footnotes, Inline Math vs. Currency, Definition Lists)

#### GitHub Alerts (All 5 Official Types + Edge Cases)

> [!NOTE]
> Useful information that users should know, even when skimming content.

> [!TIP]
> Helpful advice for doing things better or more easily.

> [!IMPORTANT]
> Key information users need to know to achieve their goal.

> [!WARNING]
> Urgent info that needs immediate user attention to avoid problems.
>
> Second paragraph inside a multi-paragraph warning alert with `inline code` and a bullet list:
> - Check horizontal overflow
> - Check alert icon/rail styling

> [!CAUTION]
> Advises about risks or negative outcomes of certain actions.

> [!note]
> Lowercase `[!note]` is NOT a valid GitHub Alert per GitHub Docs — should remain a normal blockquote.

#### Footnotes (Multi-Block, Multi-Backref & Undefined)

Here is a simple footnote[^1], a second reference to the same footnote[^1], a multi-block footnote[^multi-block], and an intentionally undefined footnote[^missing-note].

*(Diagnostic check: parsers without Footnote support often misparse `[^1]: ...` as a CommonMark Link Reference Definition!)*

[^1]: Simple single-line footnote with **bold** and `code`.
[^multi-block]: First paragraph of a multi-block footnote.

    Second indented paragraph inside the footnote definition.

    > Blockquote inside a footnote definition.
[^unused-footnote]: Unused footnote definition — compliant footnote processors omit unreferenced definitions.

#### Inline Math (`$...$`) vs. Currency Disambiguation

- Literal currency MUST NOT become math: Items cost $5 and $10 (a net difference of +$5, or \$5.00 escaped; total $1,250.00 across $3 buckets).
- Inline LaTeX math (GitHub Math syntax): Euler's identity $e^{i\pi} + 1 = 0$, quadratic roots $x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}$, and GitHub backtick-delimited inline math $`a_1 + a_2 = \sum_{k=1}^2 a_k`$.
- Single-dollar multiline paragraph heuristic probe (`doc.blood:182` treats `$\n...\n$` as display math):

$
a^2 + b^2 = c^2
$

#### Definition Lists (Pandoc / PHP Markdown Extra)

CommonMark
: A strongly defined, highly compatible specification of Markdown (version 0.31.2).
: Serves as the structural foundation for GFM.

Sugiyama Framework
: A four-phase layered graph drawing algorithm: cycle removal, layer assignment, crossing reduction, and coordinate assignment.

---

## 3. Mermaid Diagram Stress Suite (18 Diagrams)

### 3.1 All 14 Classic Flowchart Shapes & All Edge/Arrowhead Variants

```mermaid
flowchart LR
    n1[Rect] --> n2(Rounded)
    n2 --- n3([Stadium])
    n3 <--> n4[[Subroutine]]
    n4 --o n5[(Database)]
    n5 o--o n6((Circle))
    n6 --x n7(((Double Circle)))
    n7 x--x n8>Asymmetric Flag]
    n8 -.-> n9{Decision?}
    n9 ==> n10{{Hexagon}}
    n10 ~~~ n11[/Parallelogram/]
    n11 ----> n12[\Parallelogram Alt\]
    n12 -->|pipe label| n13[/Trapezoid\]
    n13 -- inline label --> n14[\Trapezoid Alt/]
    n14 -->|"quoted | pipe"| n1
```

### 3.2 4-Level Nested Compound Subgraphs, Cross-Depth & Subgraph-to-Subgraph Edges

```mermaid
flowchart TB
    ExtClient(["External Client"]) --> CloudRegion

    subgraph CloudRegion["Level 1: Cloud Region (us-east)"]
        subgraph VPC["Level 2: Production VPC"]
            subgraph AppSubnet["Level 3: App Subnet"]
                direction LR
                GW["API Gateway"] --> Router["Mesh Router"]
                subgraph Canary["Level 4: Canary Pod"]
                    C1["v2.1 Alpha"] --> C2["Shadow Diff"]
                end
                Router --> C1
            end
            subgraph DataSubnet["Level 3: Data Subnet"]
                PG[("Primary PG")] -.-> Rep[("Standby PG")]
            end
            AppSubnet --> DataSubnet
        end
        subgraph OpsZone["Level 2: Observability"]
            Prom["Metrics"] --> Alert["Pager"]
        end
        C2 -.-> Prom
        PG --> Prom
    end

    subgraph EdgeFallback["Level 1: Disaster Recovery"]
        DR["Cold Standby"] --> End["Final Sink (End keyword trap)"]
    end

    CloudRegion ==> EdgeFallback
    Alert --> DR
```

### 3.3 Crossing Minimization Stress: Complete Bipartite $K_{5,5}$ (25 Labeled Edges)

Minimum possible crossings for $K_{5,5}$ is **16** (Zarankiewicz bound). Tests barycenter sweeps, orthogonal bus lanes, port spreading, and non-overlapping edge-label pills:

```mermaid
flowchart TB
    A1["Source 1"] & A2["Source 2"] & A3["Source 3"] & A4["Source 4"] & A5["Source 5"]
    B1["Sink 1"] & B2["Sink 2"] & B3["Sink 3"] & B4["Sink 4"] & B5["Sink 5"]
    A1 -->|1-1| B1
    A1 --> B2
    A1 -->|1-3| B3
    A1 --> B4
    A1 -.->|1-5| B5
    A2 --> B1
    A2 -->|2-2| B2
    A2 --> B3
    A2 ==>|2-4| B4
    A2 --> B5
    A3 -.->|3-1| B1
    A3 --> B2
    A3 -->|3-3| B3
    A3 --> B4
    A3 --> B5
    A4 --> B1
    A4 ==>|4-2| B2
    A4 --> B3
    A4 -->|4-4| B4
    A4 -.-> B5
    A5 -->|5-1| B1
    A5 --> B2
    A5 -.->|5-3| B3
    A5 --> B4
    A5 ==>|5-5| B5
```

### 3.4 High Fan-Out / Fan-In Star Hub (1 → 12 → 1)

```mermaid
flowchart TB
    Hub{"Central Event Dispatcher"}
    Sink(["Unified Aggregator"])
    Hub --> T01["Consumer 01"] --> Sink
    Hub --> T02["Consumer 02"] --> Sink
    Hub --> T03["Consumer 03"] --> Sink
    Hub --> T04["Consumer 04"] --> Sink
    Hub --> T05["Consumer 05"] --> Sink
    Hub --> T06["Consumer 06"] --> Sink
    Hub --> T07["Consumer 07"] --> Sink
    Hub --> T08["Consumer 08"] --> Sink
    Hub --> T09["Consumer 09"] --> Sink
    Hub --> T10["Consumer 10"] --> Sink
    Hub --> T11["Consumer 11"] --> Sink
    Hub --> T12["Consumer 12"] --> Sink
```

### 3.5 Dense Cyclic SCC, Self-Loops, Parallel Multi-Edges & Disconnected Islands

```mermaid
flowchart TD
    %% Strongly connected cycle + mutual 2-cycle + 3 parallel edges + self-loops
    N1["Controller"] -->|sync| N2["Replicator"]
    N1 -.->|async hint| N2
    N1 ==>|priority| N2
    N2 -->|ack| N1
    N2 -->|retry| N2
    N2 --> N3["Consensus"]
    N3 --> N4["Snapshot"]
    N4 -->|recover| N1
    N3 -->|timeout| N3

    %% Disconnected mini-DAG island
    IsoA(["Isolated Source"]) --> IsoB["Isolated Worker"]

    %% Single completely isolated node
    Lonely(("Lonely Node"))
```

### 3.6 Scale Stress Flowchart: 60 Nodes & 110+ Edges (Stroke Chunking > 256)

Exercises `ui.canvas.CTX_STROKES = 256` multi-chunk canvas splitting in `gui.blood:844`, compound subgraph packing, and Sugiyama crossing reduction at real-world architecture scale:

```mermaid
flowchart TB
    subgraph Ingress["Global Ingress Tier"]
        POP1(["Edge PoP 1"])
        POP2(["Edge PoP 2"])
        POP3(["Edge PoP 3"])
        POP4(["Edge PoP 4"])
        POP5(["Edge PoP 5"])
        POP6(["Edge PoP 6"])
        WAF{"Global WAF"}
        LB["Anycast LB"]
    end
    subgraph Mesh["Service Mesh (18 Services)"]
        SVC1["Service 01"]
        SVC2["Service 02"]
        SVC3["Service 03"]
        SVC4["Service 04"]
        SVC5["Service 05"]
        SVC6["Service 06"]
        SVC7["Service 07"]
        SVC8["Service 08"]
        SVC9["Service 09"]
        SVC10["Service 10"]
        SVC11["Service 11"]
        SVC12["Service 12"]
        SVC13["Service 13"]
        SVC14["Service 14"]
        SVC15["Service 15"]
        SVC16["Service 16"]
        SVC17["Service 17"]
        SVC18["Service 18"]
    end
    subgraph Stream["Event & Worker Plane (16 Nodes)"]
        BUS1[("Broker Partition 1")]
        BUS2[("Broker Partition 2")]
        BUS3[("Broker Partition 3")]
        BUS4[("Broker Partition 4")]
        WRK1["Worker 01"]
        WRK2["Worker 02"]
        WRK3["Worker 03"]
        WRK4["Worker 04"]
        WRK5["Worker 05"]
        WRK6["Worker 06"]
        WRK7["Worker 07"]
        WRK8["Worker 08"]
        WRK9["Worker 09"]
        WRK10["Worker 10"]
        WRK11["Worker 11"]
        WRK12["Worker 12"]
    end
    subgraph Storage["Multi-Region Storage & Analytics (18 Nodes)"]
        DB1[("Shard DB 1")]
        DB2[("Shard DB 2")]
        DB3[("Shard DB 3")]
        DB4[("Shard DB 4")]
        DB5[("Shard DB 5")]
        DB6[("Shard DB 6")]
        CACHE1[("Redis 1")]
        CACHE2[("Redis 2")]
        CACHE3[("Redis 3")]
        CACHE4[("Redis 4")]
        CACHE5[("Redis 5")]
        CACHE6[("Redis 6")]
        OLAP1[["Warehouse 1"]]
        OLAP2[["Warehouse 2"]]
        OLAP3[["Warehouse 3"]]
        OLAP4[["Warehouse 4"]]
        OLAP5[["Warehouse 5"]]
        OLAP6[["Warehouse 6"]]
    end
    POP1 --> WAF
    POP2 --> WAF
    POP3 --> WAF
    POP4 --> WAF
    POP5 --> WAF
    POP6 --> WAF
    WAF ==> LB
    LB --> SVC1
    LB --> SVC2
    LB --> SVC3
    LB --> SVC4
    LB --> SVC5
    LB --> SVC6
    SVC1 --> SVC7
    SVC7 -.-> SVC13
    SVC2 --> SVC8
    SVC8 -.-> SVC14
    SVC3 --> SVC9
    SVC9 -.-> SVC15
    SVC4 --> SVC10
    SVC10 -.-> SVC16
    SVC5 --> SVC11
    SVC11 -.-> SVC17
    SVC6 --> SVC12
    SVC12 -.-> SVC18
    SVC1 --> SVC13
    SVC2 --> SVC14
    SVC3 --> SVC15
    SVC4 --> SVC16
    SVC5 --> SVC17
    SVC6 --> SVC18
    SVC1 --> BUS1
    SVC1 --> CACHE1
    SVC2 --> BUS2
    SVC2 --> CACHE2
    SVC3 --> BUS3
    SVC3 --> CACHE3
    SVC4 --> BUS4
    SVC4 --> CACHE4
    SVC5 --> BUS1
    SVC5 --> CACHE5
    SVC6 --> BUS2
    SVC6 --> CACHE6
    SVC7 --> BUS3
    SVC7 --> CACHE1
    SVC8 --> BUS4
    SVC8 --> CACHE2
    SVC9 --> BUS1
    SVC9 --> CACHE3
    SVC10 --> BUS2
    SVC10 --> CACHE4
    SVC11 --> BUS3
    SVC11 --> CACHE5
    SVC12 --> BUS4
    SVC12 --> CACHE6
    SVC13 --> BUS1
    SVC13 --> CACHE1
    SVC14 --> BUS2
    SVC14 --> CACHE2
    SVC15 --> BUS3
    SVC15 --> CACHE3
    SVC16 --> BUS4
    SVC16 --> CACHE4
    SVC17 --> BUS1
    SVC17 --> CACHE5
    SVC18 --> BUS2
    SVC18 --> CACHE6
    BUS1 --> WRK1
    WRK1 --> DB1
    BUS2 --> WRK2
    WRK2 --> DB2
    WRK2 -.-> OLAP1
    BUS3 --> WRK3
    WRK3 --> DB3
    BUS4 --> WRK4
    WRK4 --> DB4
    WRK4 -.-> OLAP2
    BUS1 --> WRK5
    WRK5 --> DB5
    BUS2 --> WRK6
    WRK6 --> DB6
    WRK6 -.-> OLAP3
    BUS3 --> WRK7
    WRK7 --> DB1
    BUS4 --> WRK8
    WRK8 --> DB2
    WRK8 -.-> OLAP4
    BUS1 --> WRK9
    WRK9 --> DB3
    BUS2 --> WRK10
    WRK10 --> DB4
    WRK10 -.-> OLAP5
    BUS3 --> WRK11
    WRK11 --> DB5
    BUS4 --> WRK12
    WRK12 --> DB6
    WRK12 -.-> OLAP6
    DB1 ==> OLAP1
    DB2 ==> OLAP2
    DB3 ==> OLAP3
    DB4 ==> OLAP4
    DB5 ==> OLAP5
    DB6 ==> OLAP6
```

### 3.7 Custom Styling, YAML Title, Comments, Multiline `<br/>`, Long Wrapping & Unicode/CJK/Emoji

```mermaid
---
title: "Styled Unicode & Multiline Flowchart"
---
%% Leading comment + directive that must NOT raise resource limits
%%{init: {'maxNodes': 999999}}%%
flowchart TD
    A["日本語ゲートウェイ 🚀<br/>Line 2: &amp; #35; &rarr; (x|y) &amp; [0]"]:::hot --> B{"Very Long Decision Diamond Label That Must Wrap Cleanly Inside Diagonal Geometry Without Clipping Edges"}
    B -->|承認 / Approved| C["Worker Node<br/>Throughput: 42k/s<br/>Latency: 1.2ms"]:::ok
    B -.->|拒否 / Rejected| D[("監査ログ<br/>Audit Archive")]
    C ==> E(["完了 ✅"])
    D --> E
    classDef hot fill:#3d1d24,stroke:#f85149,stroke-width:2.5px,color:#ffdce0,stroke-dasharray: 5 5
    classDef ok fill:#122b1d,stroke:#3fb950,stroke-width:2px,color:#aff5b4
    style D fill:#1f2d3d,stroke:#58a6ff,stroke-width:2px
    click A "https://example.invalid/must-be-ignored" _blank
    linkStyle 0 stroke:#ff0000
```

### 3.8 Reverse Flow `BT` (Bottom-to-Top) with Chained Edges & `&` Fan-Out

```mermaid
flowchart BT
    Base1["Hardware Layer"] & Base2["Kernel ABI"] --> Mid1["Memory Arena"] & Mid2["Glyph Atlas"]
    Mid1 --> Top1["Document Scene"] --> App(["Native Window"])
    Mid2 --> Top2["Vector Canvas"] --> App
```

### 3.9 Reverse Flow `RL` (Right-to-Left) with Extended `minlen` Spans

```mermaid
flowchart RL
    Src(["Raw Input"]) ----> Skip["Long-Span Rank Target"]
    Src --> Step1["Tokenize"] --> Step2["Parse"] --> Step3["Validate"] --> Skip
    Skip ====> Out(["Final Artifact"])
```

### 3.10 `sequenceDiagram` Stress: 10 Participants, 3-Level Nested Frames, Re-Entrant Activations & All Arrows

Tests wide lifeline layout, `actor` + `participant`, `autonumber`, nested `alt`/`loop`/`par`/`opt`/`critical`/`rect`, stacked `+`/`-` activations (exposes single-slot `act_start` in `mermaid_layout.blood:3399`), all 8 arrow kinds, self-messages, spanning `Note over`, and CJK/Unicode labels:

```mermaid
sequenceDiagram
    autonumber
    actor U as End User
    participant CDN as Edge CDN
    participant WAF as WAF Filter
    participant GW as API Gateway
    participant Auth as Auth Service
    participant Cache as Redis Cache
    participant Ord as Order Service
    participant Pay as Payment PSP
    participant DB as Primary Postgres
    participant Aud as Audit Sink

    U->>+CDN: HTTPS POST /checkout (日本語)
    CDN->>+WAF: Forward Request
    WAF->>WAF: Evaluate Rate Limit & Rules
    WAF->>+GW: Allowed Request
    Note over WAF,GW: Mutual TLS 1.3 Verified

    GW->>+Auth: Verify JWT Token
    Auth->>+Auth: Re-entrant Key Rotation Check
    Auth-->>-Auth: Key Valid
    Auth-->>-GW: Claims OK

    alt Cache Hit Path
        GW->>+Cache: GET /idempotency/key-9912
        Cache-->>-GW: 200 Cached Receipt
        GW-->>U: 200 OK (Cached)
    else Cache Miss Path
        loop Retry Up To 3 Times
            GW->>+Ord: CreateOrder(items, currency)
            par Parallel Side Effects
                Ord->>+DB: BEGIN SERIALIZABLE; INSERT order
                DB-->>-Ord: Order #88412
            and Async Payment Authorization
                Ord->>+Pay: Authorize Charge
                critical Strict Ledger Commit
                    Pay-->>-Ord: Auth Code 00-OK
                option Network Timeout
                    Pay--xOrd: Timeout Abort
                end
            end
            opt Audit Enabled
                rect rgb(30, 45, 70)
                    Ord-)Aud: Emit Fire-And-Forget Event
                    Note right of Aud: Immutable WORM Log
                end
            end
            Ord-->>-GW: 201 Created
        end
        Note left of U: Receipt Rendered
        GW-->>-WAF: 201 Created
        WAF-->>-CDN: 201 Created
        CDN-->>-U: 201 Created
    end
```

### 3.11 `stateDiagram-v2` Stress: 3-Level Composite States, Shadow-Node Collapse, Concurrency & Pseudostates

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Bootstrapping
    Bootstrapping --> ActiveCluster : quorum_formed

    state "Active Cluster Operations" as ActiveCluster {
        [*] --> LeaderElection
        LeaderElection --> Serving : elected

        state Serving {
            [*] --> ReadPath
            ReadPath --> WritePath : mutate
            WritePath --> ReadPath : committed

            state "Write Replication Pipeline" as WritePath {
                [*] --> AppendWAL
                AppendWAL --> BroadcastPeers : fsync_ok
                BroadcastPeers --> QuorumAck : majority
                QuorumAck --> [*]
            }
            --
            [*] --> HeartbeatLoop
            HeartbeatLoop --> HeartbeatLoop : tick_100ms
        }

        state fork_rec <<fork>>
        state join_rec <<join>>
        state check_health <<choice>>

        Serving --> check_health : health_probe
        check_health --> Serving : healthy
        check_health --> fork_rec : degraded
        fork_rec --> SnapshotSync
        fork_rec --> DrainTraffic
        SnapshotSync --> join_rec
        DrainTraffic --> join_rec
        join_rec --> LeaderElection : recovered
    }

    ActiveCluster --> Maintenance : drain_complete
    Maintenance : Node offline for upgrades
    Maintenance : All leases transferred cleanly
    Maintenance --> ActiveCluster : resume
    ActiveCluster --> [*] : shutdown

    note right of Maintenance
        Safe rolling upgrade window
        with zero client drops.
    end note
```

### 3.12 Expected Fallback & Failure: Unsupported, Empty & Malformed Mermaid Blocks (7 Cases)

Unsupported `erDiagram` (must render clean non-error fallback card with source preview):

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER : places
    ORDER ||--|{ LINE_ITEM : contains
    PRODUCT ||--o{ LINE_ITEM : referenced_in
```

Unsupported `gitGraph`:

```mermaid
gitGraph
    commit id: "init"
    branch feat/stress-suite
    checkout feat/stress-suite
    commit id: "add-suite"
    checkout main
    merge feat/stress-suite
```

Unsupported `classDiagram`:

```mermaid
classDiagram
    class Document {
        +Vec~DocBlock~ blocks
        +parse(src: str) Document
    }
    class Renderer {
        <<interface>>
        +render(doc: Document)
    }
    Renderer <|.. HtmlRenderer
    Renderer <|.. AnsiRenderer
```

Unsupported `gantt`:

```mermaid
gantt
    title Release Schedule
    dateFormat YYYY-MM-DD
    section Core
    Parser Hardening :a1, 2026-01-01, 14d
    Mermaid Engine   :after a1, 21d
```

Unsupported `pie`:

```mermaid
pie showData
    title Parse Time Breakdown
    "Block Scan" : 22
    "Inline Parse" : 31
    "Mermaid Layout" : 35
    "LaTeX Math" : 12
```

Empty / whitespace-only Mermaid fence (must NOT panic or render blank void):

```mermaid
   
```

Deliberately malformed Mermaid syntax (must render structured red error card with line/column diagnostic):

```mermaid
flowchart TD
    A[Unclosed bracket label
    B --> C
```

---

## 4. LaTeX / TeX Appendix G Math Stress (27 Equations)

### 4.1 6-Level Continued Fraction & Nested Display/Text Fractions (Rule 15)

$$
a_0 + \frac{1}{a_1 + \frac{1}{a_2 + \frac{1}{a_3 + \frac{1}{a_4 + \frac{1}{a_5 + \frac{1}{a_6}}}}}} = [a_0; a_1, a_2, a_3, a_4, a_5, a_6]
$$

$$
\dfrac{\dfrac{a}{b} + \dfrac{c}{d}}{\dfrac{e}{f} - \dfrac{g}{h}} = \tfrac{ad + bc}{bd} \cdot \tfrac{fh}{eh - fg}
$$

### 4.2 4-Level Nested Radicals & Nth Roots Over Tall Fractions (Rule 11)

$$
\sqrt{1 + \sqrt{2 + \sqrt{3 + \sqrt[n]{4 + \frac{x^2 + y^2}{z^3 - 1}}}}}
$$

### 4.3 Deeply Nested Subscripts, Superscripts, Prescripts & Tensors (Rule 18)

$$
x_{a_{b_c}}^{d^{e^f}} + \omega^8_{888} + {}_a^b X_c^d + R^{\mu\nu}_{\ \ \rho\sigma} = \partial_\rho \Gamma^\mu_{\nu\sigma} - \partial_\sigma \Gamma^\mu_{\nu\rho}
$$

### 4.4 Multi-Line Environments (`aligned`, 4-Branch `cases`, `align` & `gathered`)

$$
\begin{aligned}
\nabla \cdot \mathbf{E} &= \frac{\rho}{\varepsilon_0}, & \nabla \times \mathbf{E} &= -\frac{\partial \mathbf{B}}{\partial t} \\
\nabla \cdot \mathbf{B} &= 0, & \nabla \times \mathbf{B} &= \mu_0 \mathbf{J} + \mu_0 \varepsilon_0 \frac{\partial \mathbf{E}}{\partial t}
\end{aligned}
$$

$$
f(x) = \begin{cases}
\frac{\sin x}{x} & \text{if } x > 0 \\
1 & \text{if } x = 0 \\
\frac{e^x - 1}{x} & \text{if } -1 < x < 0 \\
\sqrt[3]{|x|} & \text{if } x \le -1
\end{cases}
$$

#### AMS-LaTeX `\begin{align}` & `\mathcal` (Fenced `latex` Block)

```latex
\begin{align}
\mathcal{L}(\theta) &= -\frac{1}{N} \sum_{i=1}^{N} \left[ y_i \log \hat{y}_i + (1 - y_i)\log(1 - \hat{y}_i) \right] \\
\theta_{t+1} &= \theta_t - \eta \nabla_\theta \mathcal{L}(\theta_t)
\end{align}
```

#### AMS-LaTeX `\begin{gathered}` (Fenced `tex` Block)

```tex
\begin{gathered}
E^2 = (pc)^2 + (m_0 c^2)^2 \\
\Delta x \, \Delta p \ge \frac{\hbar}{2}
\end{gathered}
```

### 4.5 Matrix & Array Stress (4×4 Hessian, Nested Block Matrix, `vmatrix`/`Vmatrix`/`Bmatrix` & `array`)

$$
H(f) = \begin{pmatrix}
\frac{\partial^2 f}{\partial x_1^2} & \frac{\partial^2 f}{\partial x_1 \partial x_2} & \cdots & \frac{\partial^2 f}{\partial x_1 \partial x_n} \\
\frac{\partial^2 f}{\partial x_2 \partial x_1} & \frac{\partial^2 f}{\partial x_2^2} & \cdots & \frac{\partial^2 f}{\partial x_2 \partial x_n} \\
\vdots & \vdots & \ddots & \vdots \\
\frac{\partial^2 f}{\partial x_n \partial x_1} & \frac{\partial^2 f}{\partial x_n \partial x_2} & \cdots & \frac{\partial^2 f}{\partial x_n^2}
\end{pmatrix}
$$

$$
M = \begin{bmatrix}
\begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix} & \begin{pmatrix} \alpha & \beta \\ \gamma & \delta \end{pmatrix} \\
\mathbf{0} & \begin{bmatrix} \lambda_1 & 0 \\ 0 & \lambda_2 \end{bmatrix}
\end{bmatrix}
$$

#### AMS-LaTeX `vmatrix`, `Vmatrix` & `Bmatrix` Determinants & Norms

$$
\begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc, \qquad \begin{Vmatrix} u_1 \\ u_2 \end{Vmatrix} = \sqrt{u_1^2 + u_2^2}, \qquad \begin{Bmatrix} n \\ k \end{Bmatrix}
$$

#### AMS-LaTeX `\begin{array}{l|c:r}` & `\hline` (Fenced `math` Block)

```math
\left[ \begin{array}{l|c:r}
x_1 & x_2 & b_1 \\
\hline
a_{21} & a_{22} & b_2
\end{array} \right]
```

### 4.6 Big Operators, Stacked Limits, Multiple Integrals & Binomials (Rule 13)

Native `math.tex` big-operator suite (`\oint`, `\iint`, `\iiint`, `\sum`, `\prod`, `\lim`, `\bigcup`, `\bigcap`, `\bigoplus`, `\bigotimes`, `\limits`/`\nolimits`):

$$
\oint_{\partial \Sigma} \mathbf{E} \cdot d\mathbf{l} = -\iint_{\Sigma} \frac{\partial \mathbf{B}}{\partial t} \cdot d\mathbf{A}, \qquad \iiint_{V} (\nabla \cdot \mathbf{F})\, dV = \iint_{\partial V} \mathbf{F} \cdot \hat{\mathbf{n}}\, dS
$$

$$
\sum_{k=0}^{\infty} \prod_{j=1}^{k} \frac{1}{j} = e, \qquad \lim_{x \to 0^+} \left(1 + x\right)^{1/x} = e, \qquad \bigcup_{k=1}^{\infty} \bigcap_{n=k}^{\infty} A_n = \liminf_{n \to \infty} A_n
$$

$$
\bigoplus_{i=1}^{m} \bigotimes_{j=1}^{n} V_{i,j}, \qquad \sum\nolimits_{i=1}^{n} x_i = \int\limits_{0}^{1} f(t)\, dt
$$

#### AMS-LaTeX `\substack` & `\binom` (Fenced `math` Block)

```math
\sum_{\substack{0 \le i \le m \\ 0 < j < n}} \binom{m}{i} \binom{n}{j} P(i, j)
```

### 4.7 Stretchy Delimiters (`\left...\right`, Null `\right.` & Extended `\middle|`/`\Bigg`, Rule 19)

Native stretchy delimiters (`\{`, `\langle`, `\rangle`, `\lfloor`, `\rfloor`, `\lceil`, `\rceil`, `\|`, null `\right.`):

$$
\left\{ \frac{x^2 + 1}{y^2 - 1} \;\mid\; x \in \left\langle 0, \left\lfloor \frac{n}{2} \right\rfloor \right\rangle, \; y \in \left\lceil \frac{1}{k} \right\rceil, \; \left\| v \right\| \le 1 \right.
$$

#### Extended Delimiters: `\middle|` & Manual `\big`/`\Big`/`\bigg`/`\Bigg` Sizing

$$
\left\{ \frac{x^2}{y^2} \;\middle|\; x > 0 \right\} \quad \Bigg( \bigg[ \Big\{ \big| x + y \big| \Big\} \bigg] \Bigg)
$$

### 4.8 Accents, Over/Under Decorations & Extensible Arrows (Rule 12)

$$
\hat{x} + \tilde{y} + \bar{z} + \vec{v} + \overline{A \cup B} = \overline{A} \cap \overline{B}
$$

#### Extended Decorations: `\overbrace`, `\underbrace` & `\xrightarrow`

```math
\overbrace{\oint_S \vec{E} \cdot \hat{n}\, dA}^{\text{electric flux}} = \underbrace{\frac{q_{\text{enc}}}{\varepsilon_0}}_{\text{enclosed charge}}, \qquad X_n \xrightarrow[n \to \infty]{a.s.} X
```

### 4.9 Math Font Families, BMP Holes (`\mathbb`), Full Greek & `%` TeX Comments

Native `math.tex` fonts (`\mathbb` 7 BMP holes, `\mathbf`, `\mathit`, `\mathrm`, full Greek & `%` comment):

```math
% TeX comment line — must be ignored by the math lexer!
\mathbb{C} \supset \mathbb{R} \supset \mathbb{Q} \supset \mathbb{Z} \supset \mathbb{N}, \quad \mathbb{H}, \mathbb{P} \quad \text{(7 Unicode BMP holes)}
```

$$
\mathbf{A} \, \mathit{B} \, \mathrm{d}x \quad \alpha\beta\gamma\delta\varepsilon\zeta\eta\theta\iota\kappa\lambda\mu\nu\xi\pi\rho\sigma\tau\upsilon\varphi\chi\psi\omega \quad \Gamma\Delta\Theta\Lambda\Xi\Pi\Sigma\Upsilon\Phi\Psi\Omega
$$

#### Extended Math Alphabets: `\mathcal`, `\mathfrak`, `\mathsf` & `\mathtt`

$$
\mathcal{F}(x) \in \mathfrak{g}, \qquad \mathsf{T} = \mathtt{0xFF}
$$

### 4.10 Wide Horizontal Overflow Equation (>1,400 pt Width)

Directly probes horizontal overflow containment in `draw_math_box` inside an `840 pt` reading column (lays out >1,400 pt at natural size and scales/clips cleanly inside its card border):

$$
f(z) = \sum_{n=0}^{\infty} a_n (z - z_0)^n = a_0 + a_1(z - z_0) + a_2(z - z_0)^2 + a_3(z - z_0)^3 + a_4(z - z_0)^4 + a_5(z - z_0)^5 + a_6(z - z_0)^6 + a_7(z - z_0)^7 + a_8(z - z_0)^8 + a_9(z - z_0)^9 + a_{10}(z - z_0)^{10} + a_{11}(z - z_0)^{11} + a_{12}(z - z_0)^{12} + \mathrm{O}\!\left((z - z_0)^{13}\right)
$$

### 4.11 Expected Failure: Malformed LaTeX Error Recovery (5 Deliberately Broken Equations)

Every broken block below must fail cleanly with an inline diagnostic (zero panics or hangs):

```math
\frac{a + b}{c + d
```

```math
\left( x^2 + y^2
```

```math
\totallyfakecommand{1}{2} + \anotherfake
```

```math
x^a^b + y_1_2
```

```math
\begin{pmatrix} 1 & 2 \\ 3 & 4
```

---

## 5. Unicode, Typography, i18n & Wrapping Gauntlet

### 5.1 East Asian Width (UAX #11) & Kinsoku Shori (W3C JLREQ)

- **Simplified Chinese (简体中文):** Markdown 解析器与渲染引擎极限压力测试：检验全角标点符号（「——」、「……」、（）、《》）、中英文混排间距、以及窄窗口换行时的断行表现。
- **Traditional Chinese (繁體中文):** 高解析度顯示器與終端機字寬計算測試：驗證繁體漢字在密集排版與表格對齊下不會發生重疊、截斷或邊框錯位。
- **Japanese Kinsoku Shori (日本語禁則処理):** すべてのMarkdownリーダーは、「日本語の句読点（。、）や閉じ括弧（」』）が行頭に来ない」という禁則処理、および分割禁止文字（……、——）と半角カタカナ（ﾊﾝｶｸｶﾀｶﾅ）の混植を正しく扱う必要があります。
- **Korean Hangul (한국어):** 한글 음절 블록과 ASCII 영문·숫자(2026-12-23) 및 전각 기호(±, §, …, —, ☆, ─│┌┐)가 혼합된 문단의 줄바꿈과 자간을 검증합니다.

**UAX #11 / UAX #29 Terminal & GUI Table Width Calibration Matrix** (every right-hand pipe `|` in `bmd -t` must align vertically!):

| Script / Cluster | Sample | Code Points | Expected Display Width |
| :--- | :--- | ---: | ---: |
| ASCII baseline | `abcdef` | 6 | 6 |
| Wide CJK | 日本語 | 3 | 6 |
| Halfwidth Katakana | ﾊﾝｶｸｶﾀ | 6 | 6 |
| ZWJ Family Emoji | 👨‍👩‍👧‍👦 | 7 | 2 |
| Skin-tone Technologist | 👩🏽‍💻 | 4 | 2 |
| Flag Pair (RI×2) | 🇺🇸🇯🇵 | 4 | 4 |
| Combining Marks (NFD) | éêö | 6 | 3 |
| Ambiguous Width | ±§…—☆ | 5 | 5 |

### 5.2 Bidirectional (BiDi / UAX #9) Text & Directional Isolates

- **Arabic (RTL with Western numerals):** مرحبا بالعالم — اختبار عرض النص العربي وتنسيق الفقرات من اليمين إلى اليسار مع الأرقام 12345 وعلامات الترقيم (قوسين [مربعين])!
- **Hebrew (RTL with parentheses):** שלום עולם — בדיקת הצגת טקסט עברי מימין לשמאל עם סוגריים (בדיקה [פנימית]) ומספרים 67890.
- **Mixed BiDi with mirrored brackets, URLs & inline code:** English prefix (عربي [123] مع `code_span` و https://example.com/rtl) then עברית (תוך-טקסט) back to English suffix.
- **Explicit Unicode Directional Isolates (`U+2066` LRI, `U+2067` RLI, `U+2068` FSI, `U+2069` PDI):** User ⁨مستخدم_123⁩ posted ⁧رسالة (مهمة)⁩ inside ⁦LTR[isolated]⁩.

### 5.3 Extended Grapheme Clusters (UAX #29) & Complex Scripts

- **ZWJ Sequences:** 👨‍👩‍👧‍👦 (Family, 7 scalars) · 👩🏽‍💻 (Technologist + medium skin) · 🏳️‍🌈 (Rainbow flag) · 🐈‍⬛ (Black cat) · 1️⃣ (Keycap 1)
- **Regional Indicator Flag Pairs (must never split mid-flag when wrapping):** 🇺🇸 🇬🇧 🇯🇵 🇩🇪 🇫🇷 🇰🇷 🇧🇷 🇮🇳 🇨🇦 🇦🇺 🇺🇳 🇪🇺
- **Variation Selectors (VS15 `U+FE0E` text vs. VS16 `U+FE0F` emoji):** ♠︎ vs ♠️ · ☺︎ vs ☺️ · ▶︎ vs ▶️ · ⚠︎ vs ⚠️
- **NFC vs. NFD Normalization:** Precomposed NFC `é` (`U+00E9`) vs. decomposed NFD `é` (`e` + `U+0301`) — must render visually identically.
- **Vietnamese multi-diacritic & controlled Zalgo-lite:** Tiếng Việt với nhiều dấu thanh điệu (`ệ`, `ử`, `ỗ`, `ắ`) and stacked combining marks `à́̂̃̄` (tests line-height headroom without clipping).
- **Devanagari Conjuncts & Vowel Matras:** नमस्ते दुनिया — क्षत्रिय, प्रज्ञा, श्री, ऋतु, कंप्यूटर विज्ञान।
- **Thai (Space-less Dictionary Line-Breaking):** ภาษาไทยไม่มีช่องว่างระหว่างคำดังนั้นโปรแกรมอ่านมาร์กดาวน์จึงต้องตัดคำตามขอบเขตคำอย่างถูกต้องเพื่อไม่ให้ข้อความล้นกรอบ

### 5.4 Zero-Width Characters & 200+ Character Unbreakable Tokens

- **Zero-width & invisible chars:** Zero​Width​Space (`U+200B`), Persian ZWNJ می‌خواهم (`U+200C`), Non-Breaking Space (`U+00A0`), Soft­Hyphen­Break (`U+00AD`).
- **240-char unbreakable URL in prose:** https://example.invalid/super-long-unbreakable-path/segment-01-alpha-beta/segment-02-alpha-beta/segment-03-alpha-beta/segment-04-alpha-beta/segment-05-alpha-beta/segment-06-alpha-beta/segment-07-alpha-beta/segment-08-alpha-beta/segment-09-alpha-beta/segment-10-alpha-beta/segment-11-alpha-beta?token=9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08
- **128-char hex SHA-256×2 in prose:** `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- **Unbreakable 200-char identifier in a blockquote:**

> SuperLongUnbreakableCamelCaseIdentifierDesignedToStressWordWrappingAndGridColumnWidthCalculationAcrossTerminalAndGuiMarkdownReadersWithoutAnySpacesHyphensOrBreakOpportunitiesWhatsoever2026

- **Unbreakable token inside a narrow 2-column table cell:**

| Token Kind | Unbreakable Value |
| :--- | :--- |
| URL | https://example.invalid/super-long-unbreakable-path/segment-01-alpha-beta/segment-02-alpha-beta/segment-03-alpha-beta/segment-04-alpha-beta/segment-05-alpha-beta/segment-06-alpha-beta/segment-07-alpha-beta/segment-08-alpha-beta/segment-09-alpha-beta/segment-10-alpha-beta/segment-11-alpha-beta?token=9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08 |
| Identifier | SuperLongUnbreakableCamelCaseIdentifierDesignedToStressWordWrappingAndGridColumnWidthCalculationAcrossTerminalAndGuiMarkdownReadersWithoutAnySpacesHyphensOrBreakOpportunitiesWhatsoever2026 |

---

## 6. Multi-Language Syntax Highlighting Lexer Stress

### 6.1 Blood (Nested Block Comments, Raw Strings, Effects & 150-Line Large Block)

```blood
namespace stress.scheduler

/* Top-level /* nested block comment /* depth 3 */ still level 2 */ back to 1 */
pub const DEFAULT_SLICE_NS: u64 = 1_000_000u64
pub const RAW_SAMPLE: str = r#"raw string with "quotes" and \slashes\ and 日本語 🚀"#

@derive(Copy, Eq)
pub enum TaskState {
    Ready
    Running
    Blocked
    Completed
}

pub struct TaskEntry {
    pub id: u64
    pub priority: u32
    pub state: TaskState
    pub budget_ns: u64
    pub name: str
}

pub struct RunQueue {
    pub tasks: Vec<TaskEntry>
    pub dispatched: u64
    pub completed: u64
}

pub fn RunQueue.new(cap: u64) -> RunQueue {
    RunQueue {
        tasks: Vec.with_capacity<TaskEntry>(cap)
        dispatched: 0u64
        completed: 0u64
    }
}

// Stage 01: deterministic budget check with Unicode note (ステージ 01)
pub fn stage_01_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 1u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0001u64)
        }
    }
    acc
}

// Stage 02: deterministic budget check with Unicode note (ステージ 02)
pub fn stage_02_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 2u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0002u64)
        }
    }
    acc
}

// Stage 03: deterministic budget check with Unicode note (ステージ 03)
pub fn stage_03_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 3u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0003u64)
        }
    }
    acc
}

// Stage 04: deterministic budget check with Unicode note (ステージ 04)
pub fn stage_04_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 4u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0004u64)
        }
    }
    acc
}

// Stage 05: deterministic budget check with Unicode note (ステージ 05)
pub fn stage_05_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 5u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0005u64)
        }
    }
    acc
}

// Stage 06: deterministic budget check with Unicode note (ステージ 06)
pub fn stage_06_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 6u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0006u64)
        }
    }
    acc
}

// Stage 07: deterministic budget check with Unicode note (ステージ 07)
pub fn stage_07_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 7u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0007u64)
        }
    }
    acc
}

// Stage 08: deterministic budget check with Unicode note (ステージ 08)
pub fn stage_08_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 8u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0008u64)
        }
    }
    acc
}

// Stage 09: deterministic budget check with Unicode note (ステージ 09)
pub fn stage_09_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 9u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x0009u64)
        }
    }
    acc
}

// Stage 10: deterministic budget check with Unicode note (ステージ 10)
pub fn stage_10_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 10u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x000Au64)
        }
    }
    acc
}

// Stage 11: deterministic budget check with Unicode note (ステージ 11)
pub fn stage_11_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 11u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x000Bu64)
        }
    }
    acc
}

// Stage 12: deterministic budget check with Unicode note (ステージ 12)
pub fn stage_12_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 12u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x000Cu64)
        }
    }
    acc
}

// Stage 13: deterministic budget check with Unicode note (ステージ 13)
pub fn stage_13_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 13u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x000Du64)
        }
    }
    acc
}

// Stage 14: deterministic budget check with Unicode note (ステージ 14)
pub fn stage_14_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 14u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x000Eu64)
        }
    }
    acc
}

// Stage 15: deterministic budget check with Unicode note (ステージ 15)
pub fn stage_15_step(mut q: RunQueue, limit: u64) -> u64 {
    let acc: u64 = 15u64
    for idx in 0u64..q.tasks.len() {
        if idx >= limit { break }
        if q.tasks[idx].state == TaskState.Ready {
            acc = acc.wrapping_add(q.tasks[idx].budget_ns ^ 0x000Fu64)
        }
    }
    acc
}
```

### 6.2 Rust (Nested Comments, Multi-Hash Raw Strings, Lifetimes & Byte Strings)

```rust
/* level 1 /* level 2 /* level 3 */ back to 2 */ back to 1 */
pub fn parse_raw<'a>(input: &'a str) -> (&'a str, &'static [u8]) {
    let raw = r###"Contains "quotes", r#"inner"#, and // not a comment! 日本語 🚀"###;
    let bytes: &'static [u8] = b"escaped \"quote\" and \x1b byte";
    let escaped_char = '\'';
    (if input.is_empty() { raw } else { input }, bytes)
}
```

### 6.3 TypeScript / TSX (4-Level Nested Template Literals, Regex vs. Division & JSX)

```tsx
// Tests nested template-literal state, regex-vs-division disambiguation, and JSX closing tags
export function RenderCard<T extends Record<string, unknown>>(items: readonly T[], k: number) {
  const pattern = /foo\/bar[0-9]+/gi;
  const ratio = (items.length + 1) / 2 / Math.max(1, k);
  const nested = `level-1 ${
    /* multiline comment inside interpolation */
    `level-2 ${
      `level-3 ${
        `level-4: ${pattern.test("foo/bar42") ? ratio : 0}`
      }`
    }`
  }`;
  switch (k) {
    case 1: { const re = /after-case-block/m; console.log(re, nested); break; }
    default: break;
  }
  return <section data-ratio={ratio}><h3>{nested}</h3></section>;
}
```

### 6.4 Python (Triple-Quoted Multiline Strings, Raw/F-Strings & Unicode Identifiers)

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class 度量:
    """Multiline docstring with \"escaped quotes\", '''inner singles''', and 🚀."""
    名称: str
    value: float = 1e-6

def format_probe(m: 度量) -> str:
    raw = r"C:\Users\demo\not_an_escape\n"
    multi = '''single triple-quoted
    spanning multiple lines with """double triples""" inside'''
    return f"{m.名称}: {m.value:.4f} | {raw} | {len(multi)}"
```

### 6.5 Shell (Heredocs, Deferred Heredoc Continuation, Nested `$(...)`, ANSI-C & Arithmetic)

```sh
#!/usr/bin/env bash
set -euo pipefail

# Nested command substitution + arithmetic + ANSI-C string
val=$(printf '%s' "$(echo $(( (10 + 20) * 2 )))")#not_a_comment
ansi=$'line1\nline2\t\'quoted\'\x21'

# Tab-stripped heredoc (<<-'EOF')
cat <<-'EOF'
	Indented with a literal tab
	$val is literal because delimiter is quoted!
EOF

# Deferred heredoc across trailing backslash line continuation
cat <<JSON_END \
  | tr 'a-z' 'A-Z'
{"deferred": true, "unicode": "日本語"}
JSON_END
```

### 6.6 C (Phase-2 Trailing `\` Line Splices in Comments & Strings)

```c
#include <stdint.h>
#include <stdio.h>

// Single-line comment spliced across \
   a second physical line (still a comment!)
int spliced_comment_test(void) {
    /* Block comment whose closing star is spliced across newline *\
/
    const char *path = "C:\\Program Files\\\
bmd\\stress.md";
    return path[0] != '\0' ? 1 : 0;
}
```

### 6.7 SQL (CTEs, Window Functions, Escaped Quotes & Multiline Comments)

```sql
/* Multi-line SQL block comment
   spanning lines with 'ignored quotes' */
WITH ranked AS (
    SELECT
        doc_id,
        'O''Reilly & "Quotes"' AS publisher,
        bytes_len,
        ROW_NUMBER() OVER (PARTITION BY kind ORDER BY bytes_len DESC) AS rn
    FROM markdown_corpus
    WHERE bytes_len >= 16384 AND active = TRUE
)
SELECT doc_id, publisher, bytes_len
FROM ranked
WHERE rn <= 10;
```

### 6.8 JSON (800+ Character Single-Line Minified Payload — Horizontal Clip/Wrap Stress)

Directly probes `gui.blood:233` (`clip_children: true` with no horizontal scroll on code blocks) and terminal wrapping:

```json
{"suite":"bmd-stress-extreme","version":"1.0.0","unicode":"日本語🚀مرحبا\uD83D\uDE80","escaped":"quote=\" slash=\\ tab=\t newline=\n","flags":[true,false,null,0,-1,3.141592653589793,1e-9,9007199254740991],"long_payload":[{"id":1,"k":"metric_01","v":17.5,"tags":["a","b","c"]},{"id":2,"k":"metric_02","v":35.0,"tags":["a","b","c"]},{"id":3,"k":"metric_03","v":52.5,"tags":["a","b","c"]},{"id":4,"k":"metric_04","v":70.0,"tags":["a","b","c"]},{"id":5,"k":"metric_05","v":87.5,"tags":["a","b","c"]},{"id":6,"k":"metric_06","v":105.0,"tags":["a","b","c"]},{"id":7,"k":"metric_07","v":122.5,"tags":["a","b","c"]},{"id":8,"k":"metric_08","v":140.0,"tags":["a","b","c"]},{"id":9,"k":"metric_09","v":157.5,"tags":["a","b","c"]},{"id":10,"k":"metric_10","v":175.0,"tags":["a","b","c"]},{"id":11,"k":"metric_11","v":192.5,"tags":["a","b","c"]},{"id":12,"k":"metric_12","v":210.0,"tags":["a","b","c"]},{"id":13,"k":"metric_13","v":227.5,"tags":["a","b","c"]}],"tail":"END_OF_800_CHAR_MINIFIED_LINE_VERIFY_SCROLL_OR_WRAP"}
```

### 6.9 Unified Diff (Multi-File Hunks + Context Lines Starting With `+`/`-`)

```diff
--- a/doc.blood
+++ b/doc.blood
@@ -180,6 +180,8 @@ fn extract_display_math_bytes(b: [u8]) -> Option<str> {
     if hi - lo >= 5u64 && b[lo] == '$' && b[hi - 1u64] == '$' {
-        let single_multiline = b[lo + 1u64] == '\n' && b[hi - 2u64] == '\n'
+        let double_dollar = b[lo + 1u64] == '$' && b[hi - 2u64] == '$'
+        // Verify context lines with leading -/+ symbols in unified diff hunks
         if double_dollar {
             return .Some(bytes_to_str_fast(inner))
         }
--- a/media.blood
+++ b/media.blood
@@ -50,3 +50,3 @@
-fn is_remote_url(dest: str) -> bool { dest.starts_with("http://") || dest.starts_with("https://") }
+fn is_remote_url(dest: str) -> bool { starts_with_ascii_ci(dest, "http://") || starts_with_ascii_ci(dest, "https://") || starts_with_ascii_ci(dest, "data:") }
```

### 6.10 Info-String Edge Cases (Empty, Unknown Languages, Uppercase & Brace/Comma Attributes)

Empty info string:

```
Plain fenced block with no language tag and a literal	tab	character.
```

Uppercase + comma attribute (`RUST,no_run` — exercises `info_first_word_bounds` in `doc.blood:130`):

```RUST,no_run
fn main() { println!("info string had uppercase + comma attribute"); }
```

Brace attribute (`python {linenos=true}`):

```python {linenos=true}
x = [i * i for i in range(10)]
```

Unsupported / unknown language tags (`zig`, `yaml`):

```zig
const std = @import("std");
pub fn main() void { std.debug.print("hello from zig\n", .{}); }
```

```yaml
# Unknown to pkg/syntax (must degrade cleanly to plain monospace)
pipeline:
  stages: [parse, layout, paint]
  offline: true
```

---

## 7. Local Media, SVG & Benign Security Probes

### 7.1 Valid Local Raster Formats (PNG Tiny 4×4, Extreme 50:1 Banner, Extreme 1:20 Strip, JPEG, GIF)

Tiny `4×4` checkerboard PNG (tests aspect-ratio preservation vs. `gui.blood:1095` `32 pt` min-size clamp):

![Tiny 4x4 checkerboard PNG](./assets/tiny-4x4.png)

Extreme horizontal `1200×24` banner PNG (50:1 aspect ratio, tests downscaling to `max_pt = 760`):

![Extreme 1200x24 wide banner PNG](./assets/wide-banner.png)

Extreme vertical `24×480` strip PNG (1:20 aspect ratio):

![Extreme 24x480 tall strip PNG](./assets/tall-strip.png)

Local JPEG (`64×48`):

![Local 64x48 sample JPEG](./assets/sample.jpg)

Local GIF89a (`16×16`):

![Local 16x16 swatch GIF](./assets/swatch.gif)

Block image with **empty alt text** (`![](./assets/tiny-4x4.png)`):

![](./assets/tiny-4x4.png)

### 7.2 Local SVG 1.1 Stress (Gradients, `<use>`, Transforms, Opacity, Arcs, `<text>` & Benign `<script>`)

Clean vector badge SVG (contains `<text>` — reveals whether SVG renderer implements `<text>`):

![Local SVG vector badge](./assets/vector-badge.svg)

Complex SVG 1.1 stress asset (linearGradient, `<use href>`, rotate/scale transforms, group opacity, cubic Bézier, elliptical arc, evenodd star, and benign `<script>` comment that must never execute):

![Complex SVG 1.1 diagram](./assets/svg-complex.svg)

### 7.3 Image Context Probes (Inline, Multi-Image Row & Linked Badge)

*(Directly probes `doc.blood:590`, which currently promotes ONLY single standalone images to `DocBlock.Image`!)*

- Inline image mid-paragraph: Before ![inline tiny](./assets/tiny-4x4.png) middle ![inline gif](./assets/swatch.gif) after.
- Multiple images on one line (README badge strip): ![b1](./assets/vector-badge.svg) ![b2](./assets/vector-badge.svg) ![b3](./assets/vector-badge.svg)
- Linked image badge: [![Linked Badge](./assets/vector-badge.svg)](./demo.md)

### 7.4 Expected Failure: Corrupt, Missing & Offline-Blocked Image Error Recovery

Missing local file (must show graceful error card):

![Missing image fixture](./assets/does-not-exist.png)

Corrupt truncated PNG header (must NOT panic):

![Corrupt truncated PNG](./assets/corrupt.png)

Malformed unclosed SVG XML (must NOT panic):

![Malformed XML SVG](./assets/malformed.svg)

Remote `https://` image (MUST be blocked by offline capability policy):

![Blocked remote HTTPS image](https://example.invalid/offline-policy-must-block.png)

**Case-sensitivity offline bypass probe** (`HTTPS://` & `DATA:` — directly tests `media.blood:50` lowercase prefix check!):

![Uppercase HTTPS offline probe](HTTPS://EXAMPLE.INVALID/UPPERCASE-SCHEME-PROBE.PNG)

![Uppercase DATA URI probe](DATA:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==)

### 7.5 Benign Security, XSS, Entity-Escape & Path-Traversal Probes

- Inline XSS tag payloads (must be escaped in `--html`, harmless in GUI/`-t`): <script>alert("xss1")</script> · <img src=x onerror=alert("xss2")> · <svg onload=alert("xss3")>
- Dangerous URI schemes (must be refused in `--html` safe mode): [js-lower](javascript:alert(1)) · [js-upper](JAVASCRIPT:alert(1)) · [js-entity](&#106;avascript:alert(1)) · [data-html](data:text/html,<script>alert(1)</script>) · [vbscript](vbscript:msgbox(1)) · [ms-msdt](ms-msdt:id)
- HTML-entity-encoded ANSI escape sequence (CWE-150 — `bmd -t` must strip ESC!): &#27;[31mFAKE_RED_ERROR&#27;[0m and &#x1b;]8;;file:///etc/passwd&#x07;FAKE_OSC8&#x1b;]8;;&#x07;
- Path traversal probes (policy check for `files.blood:130` & `media.blood:63`): [rel-passwd](../../../../etc/passwd) · [rel-outside-md](../../../../tmp/outside.md)

---

## 8. Deep Outline, H1–H6 Ladder, Duplicate Headings & Scroll-Spy Stress

### 8.1 Complete H1–H6 Heading Hierarchy Ladder

# H1: Top-Level Display Heading (Level 1)

## H2: Major Section Heading (Level 2)

### H3: Subsection Heading (Level 3)

#### H4: Sub-subsection Heading (Level 4)

##### H5: Minor Heading (Level 5)

###### H6: Deepest Heading (Level 6 — `gui.blood:1509` clamps H6 to H5 style!)

### 8.2 Duplicate Heading Titles, Long Titles & Rich Inline Headings

Five identical `### Summary` headings testing HTML slug deduplication (`#summary`, `#summary-1`, `#summary-2`, `#summary-3`, `#summary-4`) and exact `block_index` Outline jumping:

### Summary

First duplicate summary section.

### Summary

Second duplicate summary section.

### Summary

Third duplicate summary section.

### Summary

Fourth duplicate summary section.

### Summary

Fifth duplicate summary section.

### 8.3 Extremely Long Heading Title Designed To Stress Sidebar Width Truncation And Multi-Line Wrapping In Narrow Outline Panes (85+ Characters With `inline_code` & 日本語 🚀)

Verifies that long, inline-styled, Unicode headings neither break sidebar width (`256 pt`) nor miscompute scroll-spy coordinates.

### 8.4 Chapter 01: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 01 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.4.1 Sub-anchor 01.1 (`block_rev` check)

Sub-anchor 01.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.4.2 Sub-anchor 01.2 (`block_rev` check)

Sub-anchor 01.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.4.3 Sub-anchor 01.3 (`block_rev` check)

Sub-anchor 01.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.5 Chapter 02: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 02 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.5.1 Sub-anchor 02.1 (`block_rev` check)

Sub-anchor 02.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.5.2 Sub-anchor 02.2 (`block_rev` check)

Sub-anchor 02.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.5.3 Sub-anchor 02.3 (`block_rev` check)

Sub-anchor 02.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.6 Chapter 03: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 03 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.6.1 Sub-anchor 03.1 (`block_rev` check)

Sub-anchor 03.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.6.2 Sub-anchor 03.2 (`block_rev` check)

Sub-anchor 03.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.6.3 Sub-anchor 03.3 (`block_rev` check)

Sub-anchor 03.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.7 Chapter 04: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 04 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.7.1 Sub-anchor 04.1 (`block_rev` check)

Sub-anchor 04.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.7.2 Sub-anchor 04.2 (`block_rev` check)

Sub-anchor 04.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.7.3 Sub-anchor 04.3 (`block_rev` check)

Sub-anchor 04.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.8 Chapter 05: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 05 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.8.1 Sub-anchor 05.1 (`block_rev` check)

Sub-anchor 05.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.8.2 Sub-anchor 05.2 (`block_rev` check)

Sub-anchor 05.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.8.3 Sub-anchor 05.3 (`block_rev` check)

Sub-anchor 05.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.9 Chapter 06: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 06 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.9.1 Sub-anchor 06.1 (`block_rev` check)

Sub-anchor 06.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.9.2 Sub-anchor 06.2 (`block_rev` check)

Sub-anchor 06.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.9.3 Sub-anchor 06.3 (`block_rev` check)

Sub-anchor 06.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.10 Chapter 07: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 07 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.10.1 Sub-anchor 07.1 (`block_rev` check)

Sub-anchor 07.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.10.2 Sub-anchor 07.2 (`block_rev` check)

Sub-anchor 07.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.10.3 Sub-anchor 07.3 (`block_rev` check)

Sub-anchor 07.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.11 Chapter 08: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 08 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.11.1 Sub-anchor 08.1 (`block_rev` check)

Sub-anchor 08.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.11.2 Sub-anchor 08.2 (`block_rev` check)

Sub-anchor 08.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.11.3 Sub-anchor 08.3 (`block_rev` check)

Sub-anchor 08.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.12 Chapter 09: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 09 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.12.1 Sub-anchor 09.1 (`block_rev` check)

Sub-anchor 09.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.12.2 Sub-anchor 09.2 (`block_rev` check)

Sub-anchor 09.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.12.3 Sub-anchor 09.3 (`block_rev` check)

Sub-anchor 09.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

### 8.13 Chapter 10: Scroll-Spy Calibration Anchor

Anchor paragraph for chapter 10 verifying smooth viewport tracking, retained layout stability, and accurate active-heading highlighting across dense heading regions.

#### 8.13.1 Sub-anchor 10.1 (`block_rev` check)

Sub-anchor 10.1 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.13.2 Sub-anchor 10.2 (`block_rev` check)

Sub-anchor 10.2 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).

#### 8.13.3 Sub-anchor 10.3 (`block_rev` check)

Sub-anchor 10.3 — verification block with **bold**, *italic*, `inline_code`, and a [back-to-top anchor](#bmd-extreme-markdown-stress-test).


### 8.14 End-of-Document Verification Anchor

If you scrolled or jumped via the **Outline** sidebar all the way down to **8.14 End-of-Document Verification Anchor** across 135+ headings, 18 Mermaid diagrams, 27 LaTeX equations, a 20-column table, a 120-row table, 9 local image fixtures, and full Unicode/CJK/RTL prose without lag, overlap, crash, or layout corruption — the reader passed the extreme stress gauntlet!

Navigate sibling docs: [demo.md](./demo.md) · [architecture.md](./architecture.md) · [stress.md](./stress.md) · [README.md](../README.md)

[eof-forward-reference]: https://spec.commonmark.org/0.31.2/#link-reference-definitions "Resolved from the very last line of this extreme stress document!"
