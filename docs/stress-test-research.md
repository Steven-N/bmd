# Markdown Reader Stress-Test Research Report for `bmd`

**Date:** 2026-12-23  
**Scope:** Primary-source research evaluating the current [`examples/stress.md`](../examples/stress.md) benchmark/stress document against official specifications, reference parser pathological suites, graph-drawing & TeX typesetting literature, Unicode standards, and security advisories—producing an actionable blueprint for an absolute-limit stress suite.

---

## Executive Summary & Gap Audit of `examples/stress.md`

The current [`examples/stress.md`](../examples/stress.md) (15,506 bytes, 488 lines) is a clean, happy-path showcase rather than an adversarial or edge-case stress test. It contains:
- **6 Mermaid diagrams** — all valid `flowchart` blocks (`TB`/`TD`/`LR`), max 1 subgraph level, no `sequenceDiagram`, no `stateDiagram-v2`, no unsupported/malformed blocks, no crossing-minimization stress.
- **10 display LaTeX equations** (`$$...$$` and `` ```math ``) — textbook-clean single-line/2×2 expressions with no deep nesting, no `aligned`/`bmatrix`/`array`, no overflow-width formulas, no inline `$...$`, and no malformed TeX error recovery.
- **9 fenced code blocks** — clean 15–40 line snippets across 9 languages, no unclosed/nested/tilde fences, no minified 500+ char lines, no CRLF/tabs/Unicode/empty info strings.
- **1 GFM table** (24 rows × 6 columns) — tidy ASCII cells with zero escaped pipes, zero code-span pipes, zero mismatched column counts, and zero wide/tall overflow.
- **Prose & Outline** — ASCII-only prose, 1 single-depth blockquote, 1 shallow 3-level list with 6 task items, 31 headings (H1–H3 only, no H4–H6, no duplicate titles), zero images/SVG, zero security payloads, and zero CommonMark/GFM edge cases.

### High-Impact Gaps Discovered (Directly Verified Against `bmd` Source & Binary)

Inspecting `bmd` source ([`doc.blood`](../doc.blood), [`gui.blood`](../gui.blood), [`media.blood`](../media.blood), [`mermaid_layout.blood`](../mermaid_layout.blood), [`files.blood`](../files.blood)) and running read-only stdin probes against `./bmd` (`-t`, `--html`, `--mermaid`) surfaced concrete behaviors a real stress suite must exercise:

| Area | Blind Spot in `examples/stress.md` | Verified `bmd` Behavior / Exposure |
| --- | --- | --- |
| **Inline Styling & Tables (GUI)** | No verification of inline bold/italic/code/strike/links in GUI or inside table cells | [`doc.blood:328-386,535-626`](../doc.blood) strips inline styling to plain text (`runs` stays empty); [`gui.blood:1160`](../gui.blood) uses uniform `1fr` columns and ignores `TableCell.align` |
| **Ref-Link Amplification** | No link reference definitions at all | `[a]: <1KB URL>` + `[a] ` × 2,000 (~9 KB input) expands to **2.08 MB** HTML in `--html` mode (quadratic `O(M·K)` output bomb) |
| **Modern GitHub Extensions** | No Alerts, Footnotes, YAML frontmatter, inline math, or definition lists | `./bmd --html` parses `[^1]: Footnote` as a **Link Reference** (`<a href="Footnote">^1</a>`), parses YAML `---` frontmatter as `<hr>` + Setext `<h2>`, renders `> [!WARNING]` as plain blockquote, and ignores inline `$...$` (even though [`examples/architecture.md:30`](../examples/architecture.md) uses it) |
| **Display Math Heuristic** | Only uses clean `$$...$$` and `` ```math `` | [`doc.blood:182`](../doc.blood) treats single-dollar multiline paragraphs (`$\n...\n$`) as display math; [`gui.blood:1016`](../gui.blood) draws fixed-width math boxes with **no horizontal clamping/scrolling**, so wide equations overflow the `840 pt` column |
| **Mermaid Coverage** | Only 6 simple flowcharts | [`mermaid_layout.blood`](../mermaid_layout.blood) implements `sequenceDiagram`, `stateDiagram-v2`, compound Sugiyama, 14 shapes, `&` fan-out, and fallbacks—none tested in `stress.md`; `sequenceDiagram` uses a single-slot `act_start` (`line 3399`, not a stack) and silently drops `autonumber`/`rect`; `stateDiagram-v2` silently skips `note`, `--` concurrency, and `<<fork>>`/`<<join>>`/`<<choice>>` |
| **Blockquotes, Lists & Headings (GUI)** | Depth-1 quote, H1–H3 only, no ordered lists | [`gui.blood:1620`](../gui.blood) collapses nested blockquotes (`quote_depth > 1`) into a single rail; [`gui.blood:1605`](../gui.blood) clamps H6 to H5; [`gui.blood:1540`](../gui.blood) gives ordered list numbers a fixed `24 pt` width (9-digit CommonMark `123456789.` overflows) |
| **Images, Links & Security** | Zero images, zero adversarial links | [`doc.blood:590`](../doc.blood) drops inline images, multi-image lines, and linked images `[![alt](img)](url)` in GUI mode; [`media.blood:50`](../media.blood) checks lowercase `http://`/`https://`/`data:` only; [`media.blood:63`](../media.blood) and [`files.blood:130`](../files.blood) allow absolute paths and `../` traversal outside the workspace root. Conversely, `bmd --html` already neutralizes `<script>`, `<img onerror>`, `javascript:` / `&#106;avascript:`, and `bmd -t` already strips raw ESC, `&#27;` entity ESC, OSC 8, and C1 `U+009B` |
| **Unicode & Typography** | 100% ASCII prose + `·`, `ö` | `bmd -t` handles UAX #11 CJK double-width, ZWJ emoji clusters, flag pairs, and combining marks accurately in ANSI tables, but GUI/terminal wrapping under RTL/Bidi, Trojan Source (`U+202E`), Kinsoku punctuation, Indic/Thai shaping, VS15/VS16, zero-width chars, and 200-char unbreakable tokens is completely untested |
| **Code Blocks & Scale** | 9 short snippets, 15 KB total | [`gui.blood:1068`](../gui.blood) sets `clip_children: true` with no horizontal scroll, silently clipping 500+ char lines; `examples/stress.md` has ~31 headings vs. 100+ needed for outline scroll & scroll-spy stress |

---

## 1. CommonMark 0.31.2 Specification & Pathological Parser Tests

**Primary Sources:**
- CommonMark Spec 0.31.2: <https://spec.commonmark.org/0.31.2/> (`commonmark/commonmark-spec` tag `0.31.2`, `spec.txt`, 652 conformance examples across §1–§7)
- Reference C parser pathological suite: `commonmark/cmark` [`test/pathological_tests.py`](https://github.com/commonmark/cmark/blob/master/test/pathological_tests.py)
- GitHub GFM fork pathological suite: `github/cmark-gfm` [`test/pathological_tests.py`](https://github.com/github/cmark-gfm/blob/master/test/pathological_tests.py)
- Parser algorithmic-complexity advisories: GitHub Security Advisories `GHSA-29g3-96g3-jg6c` (CVE-2023-22483, CVE-2023-22484, CVE-2023-22486), `GHSA-66g8-4hjf-77xh` (CVE-2023-24824), CVE-2023-26485, `GHSA-w4qg-3vf7-m9x5` (CVE-2023-37463), `comrak` CVE-2023-28626 (`GHSL-2023-047`), and `markdown-it` / `pulldown-cmark` DoS regressions.

### 1.1 Exact Pathological / Algorithmic-Complexity Inputs (`cmark` & `cmark-gfm`)

Both reference suites enforce a hard **5-second timeout** (`TIMEOUT = 5`) per case to catch $O(n^2)$ / $O(2^n)$ backtracking, stack overflows, and hash-table collisions:

| # | Test Name | Exact Pattern (`cmark` / `cmark-gfm` scale) | Failure Mode Targeted |
| --- | --- | --- | --- |
| 1 | `nested strong emph` | `("*a **a " * 32500) + "b" + (" a** a*" * 32500)` (`65000` in `cmark-gfm`) | Delimiter stack depth, recursive AST/renderer stack overflow |
| 2 | `many emph closers with no openers` | `"a_ " * 32500` (`65000`) | $O(n^2)$ backward delimiter-stack scan |
| 3 | `many emph openers with no closers` | `"_a " * 32500` (`65000`) | Unmatched opener accumulation |
| 4 | `many link closers with no openers` | `"a]" * 32500` (`65000`) | Bracket stack linear rescan per `]` |
| 5 | `many link openers with no closers` | `"[a" * 32500` (`65000`) | Unbounded bracket stack growth |
| 6 | `mismatched openers and closers` | `"*a_ " * 25000` (`50000`) | Cross-delimiter bottom-pointer invalidation |
| 7 | `issue #389` | `"*a " * 20000 + "_a*_ " * 20000` | Interleaved `*`/`_` delimiter cache thrashing (`cmark` #389) |
| 8 | `openers and closers multiple of 3` | `"a**b" + ("c* " * 25000)` (`50000`) | CommonMark §6.2 Rule-of-3 modulo-3 opener skipping |
| 9 | `link openers and emph closers` | `"[ a_" * 25000` (`50000`) | Combined bracket + emphasis stack interaction |
| 10 | `pattern [ (]( repeated` | `"[ (](" * 40000` (`80000`) | Speculative inline link destination parsing |
| 11 | `pattern ![[]() repeated` | `"![[]()" * 160000` | Nested image/link deactivation pass |
| 12 | `hard link/emph case` | `"**x [a*b**c*](d)"` | Correctness trap: outer `**` must not match inside link text |
| 13 | `nested brackets` | `"[" * 25000 + "a" + "]" * 25000` (`50000`) | Recursive bracket resolution & stack exhaustion |
| 14 | `nested block quotes` | `"> " * 25000 + "a"` (`50000`) | Block container nesting depth / recursive rendering stack overflow |
| 15 | `deeply nested lists` | `"".join("  " * x + "* a\n" for x in range(500))` (`1000` in `cmark-gfm`) | Nested `<ul><li>` tree depth & indentation calculation |
| 16 | `U+0000 in input` | `"abc\u0000de\u0000"` | CommonMark §2.3 NUL replacement (`U+FFFD`) & C-string truncation |
| 17 | `backticks` | `"".join("e" + "`" * x for x in range(1, 2500))` (`5000`) | $O(n^2)$ forward search for matching backtick run lengths |
| 18 | `unclosed links A` | `"[a](<b" * 30000` | Unterminated angle-bracket destination scan |
| 19 | `unclosed links B` | `"[a](b" * 30000` | Unterminated bare destination scan |
| 20 | `unclosed <!--` | `"</" + "<!--" * 300000` | $O(n^2)$ forward search for `-->` HTML comment closer |
| 21 | `empty lines in deeply nested lists` | `"- " * 30000 + "x" + "\n" * 30000` | `cmark` block-stack teardown per blank line (CVE-2023-24824 class) |
| 22 | `empty lines in deeply nested lists in blockquote` | `"> " + "- " * 30000 + "x\n" + ">\n" * 30000` | Combined blockquote + list stack re-traversal |
| 23 | `emph in deep blockquote` | `">" * 100000 + "a*" * 100000` | Deep container + inline emphasis stress |
| 24 | `reference collisions` | 25,000 (`50,000`) link-ref keys colliding to bucket 0 (`sdbm` hash) + lookup | Hash-flooding $O(n^2)$ refmap lookup |
| 25 | `nested inlines` (`cmark` roundtrip) | `"*" * 20000 + "a" + "*" * 20000` | Delimiter run splitting & writer performance |
| 26 | `nested smart quotes` (`--smart`, #521) | `("'x " * 60000) + ("'\"x" * 60000)` & `('"x ' * 60000) + ('"_x' * 60000)` | Smart-punctuation delimiter stack quadratic blowup |
| 27 | `tables` (`cmark-gfm` only) | `"aaa\rbbb\n-\v\n" * 30000` | CR/VT line-ending + GFM table header backtrack |

**Additional Real-World DoS & Amplification Vectors Beyond `pathological_tests.py`:**
- **Reference-Link Output Amplification ("Markdown Billion Laughs"):** Defining `[a]: https://example.com/<1KB>` and repeating `[a] ` $N$ times produces $O(K \cdot N)$ HTML/DOM bytes from $O(K + N)$ input. Verified on `./bmd --html`: 9 KB input expanded to 2.08 MB output in 6.4 ms; at 10 KB × 50,000 refs, unguarded renderers allocate 500 MB+!
- **CVE-2023-26485 / CVE-2023-37463 / `markdown-it` Unclosed Reference Def:** Huge runs of `_` underscores, repeated pipe-heavy table lines (`|` × 10,000), repeated footnote markers `[^1]:`, and unclosed multi-line link reference labels/titles (`[label\n` + 50,000 lines without `]`).

### 1.2 CommonMark 0.31.2 Edge Cases That Break Partial/Naive Viewers

| Spec Section | Exact Conformance Trap & Spec Example(s) | Why Readers Break |
| --- | --- | --- |
| **§2.2 Tabs** | Tabs expand to 4-column tab stops (not literal 4 spaces) in structural indentation | Misaligns nested lists and indented code blocks |
| **§2.3 & §2.5 Insecure Chars & Entities** | Raw `U+0000` and `&#0;` **must** become `U+FFFD` (replacement character, Ex 26); HTML5 named entities (`&HilbertSpace;`, `&ClockwiseContourIntegral;`, `&ngE;`, Ex 25); hex `&#X22;`/`&#xcab;` (Ex 27); invalid/missing `;` stay literal (`&copy`, `&#87654321;`, `&MadeUpEntity;`, Ex 28–30); entities ignored in code spans/blocks | Partial entity tables miss HTML5 math/combining entities; naive decoders corrupt `&#0;` or fail to leave `&copy` literal |
| **§2.4 Backslash Escapes** | All 32 ASCII punctuation chars escapable (`\!\"\#...`); backslash before letters/non-ASCII stays literal (`\→\A\a`, Ex 13) | Regex parsers over-strip backslashes inside prose or LaTeX-like text |
| **§4.1 vs. §4.3 Thematic Breaks vs. Setext Headings** | `---` under a paragraph is Setext `<h2>` (Ex 80, 83), while `--- -` is `<hr>` (Ex 88); `> Foo\n---` and `- Foo\n---` are `<hr>` (Ex 92, 94); `    Foo\n---` is indented code + `<hr>` (Ex 85); `Foo\n    ---` (4 spaces) is paragraph (Ex 87); multi-line Setext headings (Ex 81) | Confusing YAML `---`, `<hr>`, and Setext `<h2>` is one of the #1 Markdown parser bugs |
| **§4.4–4.5 Indented vs. Fenced Code** | Backtick `` ``` `` and tilde `~~~` fences cannot cross-close (Ex 122–123); 4/5+ fence wraps 3-backtick Markdown (Ex 124–125); backtick info string forbids backticks, while tilde info string allows them (`~~~ aa ``` ~~~`, Ex 146); closing fence indented 0–3 spaces strips opening fence's leading indent (Ex 131–136); unclosed fence runs to EOF | Naive regex splits on the first `` ``` ``, shattering nested Markdown tutorials |
| **§4.6–4.7 HTML Blocks & Ref Defs** | 7 HTML block start/end rules; reference labels fold Unicode case & collapse internal whitespace; **first definition wins**; unused ref defs produce no output | Duplicate ref definitions or indented ref defs inside lists (Ex 317) silently leak or flip URLs |
| **§5.1 Blockquotes** | Lazy continuation lines (`> bar\nbaz`, Ex 232–233), deep nesting (`> > > >`), empty quote lines (Ex 240–242), interrupting quotes with `<hr>` (Ex 234) | Readers lose nesting depth (`bmd` `gui.blood:1620` draws only 1 rail!) or break lazy paragraphs |
| **§5.2–5.3 Lists & List Items** | Ordered list start `0.` (Ex 267), `003.` (Ex 268), max 9 digits `123456789.` vs. 10-digit non-list `1234567890.` (Ex 265–266); changing `-` to `+` or `.` to `)` starts a new list (Ex 301–302); non-`1.` cannot interrupt a paragraph (`14.` Ex 304 vs. `1.` Ex 305); **tight vs. loose lists** & multi-paragraph list items (Ex 306–317) | Ordered marker column widths clip (`bmd` fixed `24 pt`), tight/loose spacing collapses, or second paragraphs inside list items lose indentation |
| **§6.1 Code Spans** | Multi-backtick delimiters (`` ``foo`bar`` ``, Ex 339); line endings convert to spaces (Ex 335); single leading+trailing space stripped **only if** both ends are spaces and content is not all spaces (`` ` `` ` `` → ``` `` ``` Ex 330, `` `  ``  ` `` → `` `` `` Ex 331, `` `  ` `` stays two spaces Ex 334); backslashes are **not** escapes inside code spans (`` `foo\`bar` ``, Ex 338) | Naive code-span regex fails on `` `foo\`bar` `` and double-backtick space stripping |
| **§6.2 Emphasis & Strong** | 17 formal rules + left/right-flanking delimiter runs: intraword `foo*bar*` italicizes (Ex 355–356) while `foo_bar_` stays literal (Ex 360); punctuation adjacency (`a*"foo"*` Ex 352, `*$*alpha.` Ex 354); triple `***strong emph***`, `***strong** in emph*` (Ex 413), `*foo **bar***` (Ex 414), `*foo __bar *baz bim__ bam*` (Ex 470) | Snake_case identifiers (`my_var_name`) get mangled into italics; Rule-of-3 mismatches corrupt nested bold+italic |
| **§6.3–6.4 Links & Images** | Angle-bracket destinations with spaces `[link](</my uri>)` (Ex 489) and `)` inside `[a](<b)c>)` (Ex 492); balanced nested parens `[link](foo(and(bar)))` (Ex 496) vs. unbalanced (Ex 497); 3 title quote styles `"t"`, `'t'`, `(t)` (Ex 505); no links inside links; **images inside links** `[![moon](moon.jpg)](/uri)` (Ex 517); nested images in alt `![foo ![bar](/url)](/url2)` (Ex 574) | Wikipedia URLs with parens (`https://en.wikipedia.org/wiki/Markdown_(markup)`) truncate at the first `)`; badge images `[![CI](badge.svg)](url)` vanish (observed in `bmd` GUI!) |
| **§6.5–6.6 Autolinks vs. Raw HTML** | `<http://foo.bar.baz>` (Ex 594), `<localhost:5001/foo>` (Ex 601), email autolinks vs. `<a href="...">` raw HTML tags (Ex 613–615) | Generic type syntax like `Vec<Option<T>>` outside backticks gets swallowed as invalid HTML |
| **§6.7–6.8 Hard vs. Soft Line Breaks** | 2+ trailing spaces (Ex 633, 635) vs. trailing `\` (Ex 634); leading spaces on next line stripped; **no** hard break at end of paragraph/heading (`### foo\` stays literal, Ex 644–647) or inside code spans | Terminal/GUI renderers often miss `\` hard breaks or drop trailing-space line breaks |

---

## 2. GitHub Flavored Markdown (GFM 0.29-gfm) & Modern Extensions

**Primary Sources:**
- GFM Spec `0.29-gfm`: <https://github.github.com/gfm/> (`github/cmark-gfm` [`test/spec.txt`](https://github.com/github/cmark-gfm/blob/master/test/spec.txt) and [`test/extensions.txt`](https://github.com/github/cmark-gfm/blob/master/test/extensions.txt))
- GitHub Alerts docs: <https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#alerts>
- GitHub Math docs: <https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions>

### 2.1 Official GFM 0.29-gfm Extensions (All 5 Spec Extensions)

1. **Tables (§4.10, `cmark-gfm` `extensions.txt`):**
   - **Escaped pipes & code-span pipes:** `\|` inserts a literal `|`. Crucially, in GFM 0.29-gfm, cell splitting happens *before* inline parsing, so even inside a code span a literal pipe must be written `` `\|` `` (spec Example 200: `` | b `\|` az | `` → `<td>b <code>|</code> az</td>`), while `\\` before `|` escapes the backslash (`extensions.txt`).
   - **Mismatched column counts:** Header and delimiter column counts **must** match or the block is not a table; shorter body rows are padded with empty cells; excess body cells beyond the header count are **silently truncated**.
   - **Lax outer pipes & empty/sequential cells:** `abc | def` (no leading/trailing pipes), `| d || e |` (empty middle cell), `| x |\n| - |` (header-only table with zero body rows), trailing spaces after closing `|`, and table interrupting a paragraph without a blank line.
   - **Cell inline content & layout stress:** Bold/italic/strike/code/links/reference links/inline math inside cells (block elements are disallowed inside cells), **wide tables (20+ columns)**, **tall tables (100+ rows)**, and **200-char unbreakable tokens inside cells** (testing equal-`1fr` crush in `bmd` GUI and column-width overflow in `bmd -t`).
2. **Task List Items (§5.3, `extensions.txt`):**
   - Valid markers: `[ ]`, `[x]`, `[X]` at the start of the first paragraph of a list item, followed by **at least one whitespace character**.
   - Nesting & containers: Deeply nested task trees (2-space and 4-space indents), ordered task lists (`1. [x] ...`), tasks inside blockquotes (`> - [ ] ...`).
   - False positives: `- [x]no-space`, `- [@] invalid`, `- [] empty`, bare `[x] in paragraph` must **not** render checkboxes.
   - **Interactive toggle stress (`bmd`-specific):** `toggle_task_checkbox_in_source` ([`doc.blood:445`](../doc.blood)) mutates the source byte offset directly; test tasks preceded by multi-byte UTF-8 (emoji/CJK), CRLF line endings, and `[X]` uppercase markers.
3. **Strikethrough (§6.5, `extensions.txt`):**
   - `~one~` (single tilde) and `~~two~~` (double tilde) both produce `<del>`, whereas `~~~three~~~` and `~~~~~five~~~~~` do **not**, and mismatched `~foo~~` must not close.
   - Regression vector from `cmark-gfm/test/extensions.txt`: **200 consecutive tildes** (`~` × 200) historically overflowed `cmark-gfm`'s 100-byte delimiter stack buffer in `inlines.c`.
4. **Extended Autolinks (§6.9, `extensions.txt`):**
   - Triggered only at start-of-line or after whitespace / `*`, `_`, `~`, `(`.
   - Recognizes `www.<valid-domain>`, `http://`, `https://`, bare emails (`a.w@b.c`), `mailto:`, `xmpp:`.
   - **Domain & trailing-punctuation rules:** Underscores are **forbidden** in the last two domain segments (`www.xxx.yyy._zzz` and `www.xxx._yyy.zzz` must not link, while `www._xxx.yyy.zzz` does); trailing `?`, `!`, `.`, `,`, `:`, `*`, `_`, `~` are stripped; trailing `)` is stripped only when parentheses are unbalanced (`(www.google.com/search?q=Markup+(business))` keeps inner `)` and drops outer `)`); Unicode/emoji domains (`http://🍄.ga/`); crash regression `(_A_@_.A`; interop inside strikethrough `~~www.google.com~~` and tables.
5. **Disallowed Raw HTML / `tagfilter` (§6.11):**
   - Exactly **9 HTML tags** (case-insensitive) must have their leading `<` replaced with `&lt;`: `<title>`, `<textarea>`, `<style>`, `<xmp>`, `<iframe>`, `<noembed>`, `<noframes>`, `<script>`, `<plaintext>`.
   - Valid multiline HTML comments (`<!-- ... -->`, `<!---->`, `<!--- ... -->`) remain intact while malformed `<!-` / `<!` are escaped.

### 2.2 Modern GitHub & Ecosystem Extensions Readers Encounter in the Wild

| Extension | Canonical Syntax & Edge Cases | Real-World Reader Stress / Observed `bmd` Behavior |
| --- | --- | --- |
| **GitHub Alerts (Callouts)** | `> [!NOTE]`, `> [!TIP]`, `> [!IMPORTANT]`, `> [!WARNING]`, `> [!CAUTION]` (uppercase on first line of blockquote); test lowercase `[!note]` (non-alert), multi-paragraph alerts, alerts containing code/lists, nested alerts | Readers without Alert support should gracefully fall back to styled blockquotes without losing content (`bmd` currently renders literal `[!WARNING]`) |
| **Footnotes (`cmark-gfm` `extensions.txt`)** | Inline `[^1]`, multi-word `[^long-note]`, undefined `[^missing]`, multi-block definitions (blockquote + 8-space indented code + paragraphs), multiple backrefs to the same footnote, unused footnote definitions, XSS payload in footnote label (`[^"><script>alert(1)</script>]`) | **Critical trap verified in `bmd`:** CommonMark parsers without Footnotes treat `[^1]: Text` as a **Link Reference Definition**, turning `Ref[^1]` into `<a href="Text">^1</a>`! |
| **YAML Frontmatter** | `---\ntitle: ...\ntags: [a, b]\n---\n` at byte 0 (and `...` closer, plus non-top `---` rules) | **Critical trap verified in `bmd`:** Without frontmatter stripping, `---\ntitle: Test\n---` renders as `<hr>` followed by Setext `<h2>title: Test</h2>`! |
| **Inline Math (`$...$`) vs. Currency** | `$x^2 + y^2$`, GitHub's backtick-escaped `` $`a_1 + a_2`$ ``, vs. literal currency `"Items cost $5 and $10"`, `"Save $100 today"`, `"\\$5"` | Naive `$`-scanners turn `"between $5 and $10"` into garbled math; conversely, `bmd` ignores `$...$` entirely AND [`doc.blood:182`](../doc.blood) can misclassify a paragraph starting with `$\n` and ending with `\n$` as display math |
| **Definition Lists** | PHP Markdown Extra / Pandoc syntax (`Term\n: Definition 1\n: Definition 2`, multi-paragraph definitions) | Tests clean degradation when unsupported vs. structured rendering when supported |

---

## 3. Mermaid Diagram Stress & Layered Graph Layout Edge Cases

**Primary Sources:**
- Mermaid official documentation: [Flowcharts](https://mermaid.js.org/syntax/flowchart.html), [Sequence Diagrams](https://mermaid.js.org/syntax/sequenceDiagram.html), [State Diagrams](https://mermaid.js.org/syntax/stateDiagram.html), [Syntax Index](https://mermaid.js.org/intro/)
- Layered & compound graph-drawing papers:
  - K. Sugiyama, S. Tagawa, and M. Toda, *"Methods for Visual Understanding of Hierarchical System Structures,"* IEEE Trans. Systems, Man, and Cybernetics, vol. 11, no. 2, pp. 109–125, 1981.
  - E. R. Gansner, E. Koutsofios, S. C. North, and K.-P. Vo, *"A Technique for Drawing Directed Graphs,"* IEEE Trans. Software Engineering, vol. 19, no. 3, pp. 214–230, 1993 (<https://graphviz.org/documentation/TSE93.pdf>).
  - K. Sugiyama and K. Misue, *"Visualization of Structural Information: Automatic Drawing of Compound Digraphs,"* IEEE Trans. Systems, Man, and Cybernetics, vol. 21, no. 4, pp. 876–892, 1991.
  - G. Sander, *"Layout of Compound Directed Graphs,"* Technical Report A/03/96, Universität des Saarlandes, 1996.

### 3.1 Diagram-Type Coverage & Graceful Fallback Matrix

- **Natively supported in `bmd` ([`mermaid_layout.blood:3776-3840`](../mermaid_layout.blood)):** `flowchart` (`TB`/`TD`/`BT`/`LR`/`RL`), `graph`, `sequenceDiagram`, `stateDiagram` / `stateDiagram-v2`.
- **Unsupported diagram types (must render clean non-crashing fallback cards):** `erDiagram`, `classDiagram`, `gantt`, `pie`, `gitGraph`, `mindmap`, `timeline` (plus newer Mermaid v11 types like `sankey-beta`, `quadrantChart`, `xychart-beta`, `block-beta`).
- **Error & boundary blocks:** Empty / whitespace-only ```` ```mermaid ```` fence, comment-only (`%% only comment`), malformed syntax (`flowchart TD\n A[Unclosed`), and limit-exceeded huge graph (e.g., 120+ nodes / 300+ edges to probe `mermaid.Limits {}` caps without crashing or freezing).

### 3.2 Flowchart Stress Cases (Mapped to Sugiyama/Compound Phases)

1. **Nested Subgraphs & Compound Hierarchy (Sugiyama & Misue 1991; Sander 1996):**
   - **3–4+ level deeply nested subgraphs** (`L1 → L2 → L3 → L4`) with both sibling subgraphs and cross-subgraph edges spanning different nesting depths (testing LCA branching & subgraph overlap separation `mmd_separate_subgraphs`).
   - **Edges directly to/from subgraph IDs** (`SubA --> SubB`, `NodeX --> SubA`, `SubB --> NodeY`).
   - **Subgraph `direction` overrides** (e.g., `direction LR` inside a `flowchart TB`), quoted subgraph titles with special characters, and the classic **`end` keyword trap** (Mermaid issue #1444: lowercase `end` closes a subgraph while `End`/`END` is a node).
2. **Cycle Breaking & Graph Topology (Sugiyama 1981 Phase 1; Gansner et al. 1993):**
   - Strongly connected components with multiple nested feedback cycles, mutual 2-cycles (`A --> B` & `B --> A`), **self-loops** (`A -->|retry| A`), **parallel multi-edges** between the same pair of nodes with distinct styles and labels (`A -->|e1| B`, `A -.->|e2| B`, `A ==>|e3| B`), and **disconnected components** (isolated node + separate mini-DAG + cyclic island in one diagram).
3. **Crossing Minimization & Bus Routing Stress (Sugiyama 1981 Phase 3):**
   - **Complete bipartite graphs $K_{4,4}$ (16 edges) and $K_{5,5}$ (25 edges):** Guaranteed unavoidable crossings (Zarankiewicz lower bound $\text{cr}(K_{5,5}) = 16$); brutal test of barycenter sweeps, orthogonal bus lane assignment (`mmd_assign_gap_lanes`), port sorting, and non-overlapping edge-label pill placement.
   - **High fan-in / fan-out star hub:** 1 central router fanning out to 10–12 targets and converging back into 1 sink (testing port distribution along a single node face and wide-aspect scaling to `max_pt = 780.0`).
4. **Complete Edge, Chaining & Node-Shape Coverage:**
   - **All 14 classic shapes** in one diagram: `A[Rect]`, `B(Round)`, `C([Stadium])`, `D[[Subroutine]]`, `E[(Database)]`, `F((Circle))`, `G(((Double Circle)))`, `H>Flag/Asymmetric]`, `I{Diamond}`, `J{{Hexagon}}`, `K[/Parallelogram/]`, `L[\Parallelogram Alt\]`, `M[/Trapezoid\]`, `N[\Trapezoid Alt/]`.
   - **All edge types & shorthands:** `-->`, `---`, `-.->`, `==>`, `<-->`, `o--o`, `x--x`, variable minimum rank length (`---->`, `====>`), chained multi-hop (`A --> B --> C --> D`), and **`&` fan-out** (`A & B --> C & D`).
   - **Metadata, styling & labels:** YAML frontmatter (`---\ntitle: ...\n---`), `%%` comments, `classDef`/`class`/`:::`/`style`/`linkStyle`, `<br/>` multiline node & edge labels, quoted punctuation (`"a[0] -> (x|y) & {z}"`), very long labels (80+ chars testing word-wrap inside diamonds/hexagons), and Unicode/CJK/emoji labels (`"日本語ノード 🚀"`).

### 3.3 `sequenceDiagram` Stress Cases

- **Wide participant scale:** 8–12 participants mixing `actor` (stick figure) and `participant` with long `as` aliases (testing horizontal gap expansion & viewport downscaling).
- **Nested control frames:** `alt`/`else`, `opt`, `loop`, `par`/`and`, `critical`/`option`, `break`, and `rect rgb(...)` nested 3 levels deep (testing frame nesting offset & divider positioning; note `bmd` currently handles `alt`/`else`/`opt`/`loop`/`par`/`and`/`critical` and skips `rect`/`break`/`option`).
- **Stacked activations (`+`/`-` & `activate`/`deactivate`):** Nested re-entrant activation (`A->>+B`, `B->>+B`, `B-->>-B`, `B-->>-A`) — directly exposes [`mermaid_layout.blood:3399`](../mermaid_layout.blood), which stores a single `Option<f32>` per participant rather than an activation stack!
- **All 8 arrow heads & notes:** `->`, `-->`, `->>`, `-->>`, `-x`, `--x`, `-)`, `--)` + self-messages (`A->>A`), `Note left of`, `Note right of`, `Note over A,C` (spanning non-adjacent lifelines), `autonumber`, long message labels (80+ chars), and Unicode/CJK labels.

### 3.4 `stateDiagram-v2` Stress Cases

- **Multi-level composite states (2–3 levels):** Nested `state Outer { state Inner { ... } }` with `[*]` start/end states **both outside and inside** composite states, plus external transitions targeting the composite state ID itself (testing `bmd`'s shadow-node collapse logic in [`mermaid_layout.blood:3059-3144`](../mermaid_layout.blood)).
- **Concurrent regions & pseudostates:** `--` orthogonal region separator inside composite states, `state fork_state <<fork>>`, `<<join>>`, `<<choice>>`, `note right of ... end note`, `direction LR`, state aliases (`state "Long Description" as S1`), multi-line `S1 : detail` descriptions, cycles, and self-transitions.

---

## 4. LaTeX / TeX Math Typesetting Stress Tests

**Primary Sources:**
- Donald E. Knuth, *The TeXbook* (Addison-Wesley, 1984), **Appendix G: Generating Boxes from Formulas** (Rules 1–21, math styles $D/D'/T/T'/S/S'/SS/SS'$).
- KaTeX official visual regression & parser suites: `KaTeX/KaTeX` [`test/screenshotter/ss_data.yaml`](https://github.com/KaTeX/KaTeX/blob/main/test/screenshotter/ss_data.yaml) and [`test/katex-spec.ts`](https://github.com/KaTeX/KaTeX/blob/main/test/katex-spec.ts).
- MathJax v3/v4 TeX test suite: [`mathjax/MathJax-src`](https://github.com/mathjax/MathJax-src) (`testsuite/`).

### 4.1 Appendix G & KaTeX/MathJax Stress Matrix

| Category | Appendix G Rule / Reference | Concrete Stress Expressions | Layout Failure Mode Tested |
| --- | --- | --- | --- |
| **Deep Continued Fractions** | Rule 15 (fractions & style stepping $D \to T \to S \to SS$) | `a_0 + \frac{1}{a_1 + \frac{1}{a_2 + \frac{1}{a_3 + \frac{1}{a_4 + \frac{1}{a_5}}}}}` & `\dfrac{\frac{a}{b}}{\frac{c}{d}}` | Fraction bar alignment on math axis, minimum bar clearance, clamping at `scriptscriptstyle` |
| **Nested Radicals & Nth Roots** | Rule 11 (surd height/depth, clearance $\psi$, excess splitting) | `\sqrt{1 + \sqrt{2 + \sqrt{3 + \sqrt[n]{4 + \frac{x^2}{y^2}}}}}` | Radical vinculum overlap, root index placement, tall-fraction radicand sizing |
| **Stacked Sub/Superscripts** | Rule 18 (italic correction, 4× rule-thickness separation, `\scriptspace`) | `x_{a_{b_c}}^{d^{e^f}}`, `\omega^8_{888}`, `{}_a^b X_c^d`, `R^{\mu\nu}_{\ \ \rho\sigma}` (KaTeX `SupSubHorizSpacing`) | Vertical collision between tall subscripts and low superscripts; empty-nucleus prescripts |
| **Multi-Line & Matrix Environments** | KaTeX `Align`, `Aligned`, `Arrays`, `ArrayMode`, `Cases` | `aligned`, `align`, `gathered`, `cases`, `pmatrix`, `bmatrix`, `Bmatrix`, `vmatrix`, `Vmatrix`, `array` (`{l|c:r}`), and the 4×4 partial-derivative Hessian matrix (`\frac{\partial^2 f}{\partial x_i \partial x_j}` with `\cdots`, `\vdots`, `\ddots`) | Baseline alignment across `&` columns, stretchy bracket height matching multi-row matrices, nested matrices |
| **Big Operators & Complex Limits** | Rule 13 / 13a–13b (vertical axis centering & italic-correction shift) | `\sum_{i=1}^{n} \prod_{j=1}^{m}`, `\oint_S`, `\iint_D`, `\iiint_V`, `\lim_{x \to 0^+}`, `\bigcup_{k=1}^{\infty}`, `\bigcap_{\alpha \in I}`, `\sum_{\substack{0 \le i \le m \\ 0 < j < n}} \binom{m}{i}` | Limit centering above/below vs. side `\nolimits`, stacked `\substack` multi-line subscripts, binomial `\binom`/`\dbinom` |
| **Stretchy Delimiters** | Rule 19 (`\left...\middle|...\right` & `\big`/`\Big`/`\bigg`/`\Bigg`) | `\left\{ \frac{x^2}{y^2} \;\middle|\; x \in \left[0, \frac{1}{2}\right) \right.\quad \Bigl(\bigl[\dots\bigr]\Bigr)` | Asymmetric heights, `\middle|` sizing, null delimiter `\right.` |
| **Accents & Over/Under Decorations** | Rule 12 & KaTeX `Accents`, `HorizontalBraces`, `ExtensibleArrows` | `\hat{x}, \tilde{y}, \bar{z}, \vec{v}, \dot{q}, \ddot{q}, \overline{A \cup B}, \underline{x+y}`, `\overbrace{\oint_S \vec{E}\cdot\hat{n}\,dA}^{\text{flux}} = \underbrace{\frac{q_{\text{enc}}}{\varepsilon_0}}_{\text{charge}}`, `\xrightarrow[n \to \infty]{a.s.}` | Accent centering over wide/italic nuclei, extensible arrows/braces matching content width |
| **Math Fonts & Unicode** | KaTeX `MathBb`..`MathTt`, `GreekUnicode` | `\mathbf{A}, \mathbb{R}^n, \mathcal{L}, \mathfrak{g}, \mathrm{d}x, \mathsf{T}, \mathtt{0xFF}, \text{for all } x \in \mathbb{Z}` | Font family switching inside math mode; upright text spacing |
| **Wide Horizontal Overflow** | Real-world Taylor/polynomial expansion | 12-term displayed equation exceeding `1,200 pt` width | **Directly tests `bmd` [`gui.blood:1016`](../gui.blood):** fixed `box_w` overflows `840 pt` column without downscaling or horizontal scroll |
| **Malformed LaTeX Recovery** | KaTeX `UnsupportedCmds` & `katex-spec.ts` | Unbalanced `\frac{a}{b`, missing `\right` (`\left( x`), unknown `\totallyfakecommand{1}`, double superscript `x^a^b`, unclosed `\begin{pmatrix} a & b`, empty `$$$$` | Must never panic/hang; must render structured `.Failed` diagnostic card |
| **Inline `$` vs. Currency** | GitHub Math spec | `"Price rose from $5 to $10 (net +$5)"` vs. `"Euler: $e^{i\pi}+1=0$"` vs. `` $`a_1 + b_2`$ `` vs. multiline `$\nnot math\n$` | Catches currency false positives and `bmd` [`doc.blood:182`](../doc.blood) single-`$` multiline heuristic |

---

## 5. Typography, Unicode, i18n & Terminal/GUI Layout Stress

**Primary Sources:**
- **UAX #9:** *Unicode Bidirectional Algorithm* (Unicode 18.0.0) — <https://www.unicode.org/reports/tr9/>
- **UAX #11:** *East Asian Width* (Unicode 18.0.0) — <https://www.unicode.org/reports/tr11/>
- **UAX #14:** *Unicode Line Breaking Algorithm* (Unicode 18.0.0) — <https://www.unicode.org/reports/tr14/>
- **UAX #29:** *Unicode Text Segmentation* (Unicode 18.0.0) — <https://www.unicode.org/reports/tr29/>
- **W3C JLREQ:** *Requirements for Japanese Text Layout* (JIS X 4051 Kinsoku Shori) — <https://www.w3.org/TR/jlreq/>
- **UTS #39** (*Unicode Security Mechanisms*) & **CVE-2021-42574** ("Trojan Source", N. Boucher & R. Anderson, 2021) — <https://www.unicode.org/reports/tr39/>, <https://trojansource.codes/>

### Concrete Internationalization & Shaping Test Vectors

1. **East Asian Width & Kinsoku Line Breaking (UAX #11, UAX #14, W3C JLREQ):**
   - Fullwidth (`F`), Wide (`W`), Halfwidth (`H`, e.g., halfwidth Katakana `ﾊﾝｶｸ`), Narrow (`Na`), and Ambiguous (`A`, e.g., `±`, `§`, `…`, `—`, `☆`, box-drawing `─│┌┐`) characters mixed with Latin/ASCII in paragraphs, headings, and **GFM tables**.
   - **Kinsoku Shori** prohibition tests: Japanese/Chinese paragraphs with dense closing punctuation (`。`, `、`, `」`, `）`, `』`) and opening brackets (`「`, `（`) plus unbreakable runs (`……`, `——`) across varying wrap widths (40 / 60 / 88 cols and narrow GUI resizes).
2. **Bidirectional (Bidi) Text & Trojan Source (UAX #9, CVE-2021-42574):**
   - Pure RTL paragraphs in **Arabic** (`مرحبا بالعالم — اختبار عرض النص العربي مع الأرقام 12345`) and **Hebrew** (`שלום עולם — בדיקת טקסט עברי עם סוגריים (בדיקה)`).
   - Mixed LTR+RTL sentences with **mirrored brackets** (`English (عربي [123]) back to LTR`), URLs embedded inside RTL prose, and inline code spans inside RTL sentences.
   - **Directional Isolates** (`U+2066` LRI, `U+2067` RLI, `U+2068` FSI, `U+2069` PDI) and **Trojan Source** explicit overrides (`U+202E` RLO + `U+202C` PDF) inside prose and code blocks (placed in the programmatic/security suite so git diff/editor alerts stay intentional and documented).
3. **Extended Grapheme Clusters & Complex Scripts (UAX #29):**
   - **Emoji ZWJ sequences:** Family `👨‍👩‍👧‍👦` (7 code points, 1 grapheme, 2 terminal cells), Technologist with Fitzpatrick skin tone `👩🏽‍💻`, Rainbow flag `🏳️‍🌈`, Keycap `1️⃣`.
   - **Regional Indicator flag pairs:** `🇺🇸`, `🇯🇵`, `🇬🇧`, `🇺🇳` (each 2 code points → 1 cluster; naive character-level wrapping splits flags into gibberish indicators).
   - **Variation Selectors:** Text presentation `U+FE0E` (VS15: `♠︎`, `☺︎`, `▶︎`) vs. Emoji presentation `U+FE0F` (VS16: `♠️`, `☺️`, `▶️`).
   - **Combining Diacritical Marks & Normalization:** Precomposed NFC (`é` = `U+00E9`) vs. decomposed NFD (`e` + `U+0301`), multi-accent Vietnamese (`tiếng Việt`), and controlled stacked combining marks / Zalgo-lite (`a\u0300\u0301\u0302\u0303\u0304`) testing vertical line-height clipping and zero-width accounting.
   - **Complex Shaping & Dictionary Line-Breaking:** **Devanagari** conjuncts/ligatures & vowel matras (`नमस्ते दुनिया — क्षत्रिय, प्रज्ञा, श्री`), **Thai** space-less script (`ภาษาไทยไม่มีช่องว่างระหว่างคำจึงต้องอาศัยการตัดคำที่ถูกต้อง`).
4. **Invisible / Zero-Width Characters & Unbreakable Tokens:**
   - `U+200B` (ZWSP), `U+200C` (ZWNJ, critical in Persian/Indic), `U+200D` (ZWJ), `U+00A0` (NBSP — must NOT break or strip in CommonMark code spans, Ex 333–334), `U+00AD` (soft hyphen), and `U+FEFF` (UTF-8 BOM at file start & mid-stream).
   - **200+ character unbreakable tokens:** Long URL (`https://example.com/a/b/...` 240 chars), SHA-256 hex digest, and a 200-char CamelCase identifier inside paragraphs, blockquotes, list items, and GFM table cells (testing line-wrap overflow, horizontal scrollbar, and `gui.blood` grid crush).

---

## 6. Syntax Highlighting, Media/Images, Links, Security & Scale/Interactive Performance

**Primary Sources:**
- CommonMark 0.31.2 §4.5 (Fenced code blocks) & §2.2 (Tabs)
- OWASP XSS Filter Evasion Cheat Sheet: <https://cheatsheetseries.owasp.org/cheatsheets/XSS_Filter_Evasion_Cheat_Sheet.html>
- ECMA-48 (*Control Functions for Coded Character Sets*, 5th ed.) & OSC 8 Hyperlinks in Terminal Emulators (<https://gist.github.com/egmontkob/eb114294efbcd5adb1944c9f3cb5feda>); CWE-150 (*Improper Neutralization of Escape, Meta, or Control Sequences*).

### 6.1 Syntax Highlighting & Code Block Edge Cases

- **Fence mechanics:** 4-backtick and 5-backtick fences wrapping 3-backtick Markdown (including nested Mermaid/Rust blocks); tilde fences `~~~python`; indented (4-space) code blocks; **unclosed fence at EOF** (programmatic test so it doesn't swallow the rest of a showcase doc); empty code block (```` ```\n``` ````).
- **Info-string edge cases:** Empty info string, unknown language (`cobol`, `nonexistent-lang`), uppercase/mixed case (`RUST`, `TypeScript`), brace/comma attributes (`rust,no_run`, `python {linenos=true}` — exercising `info_first_word_bounds` in [`doc.blood:130`](../doc.blood)).
- **Lexer stress across all 9 `bmd`-supported languages** (`blood`, `rust`, `python`, `typescript`/`javascript`, `c`, `sql`, `sh`, `json`, `diff`) + unsupported (`go`, `yaml`, `html`):
  - **500–1,000+ char single line** (minified JSON/JS — testing [`gui.blood:1068`](../gui.blood) `clip_children: true` clipping & terminal wrap).
  - Multi-line block comments (`/* ... */`, nested `/* /* */ */` in Rust/Blood), triple-quoted strings (`"""..."""`), raw strings (`r#"..."#`), tricky escape sequences (`"a\\\"b"`, `'\\''`), regex literals in JS/TS (`/a\/b/g` vs. division `a / b / c`), Unicode & emoji inside strings/comments, mixed **CRLF (`\r\n`) vs. LF (`\n`)**, and hard tabs (`\t`).

### 6.2 Images & SVG Edge Cases

- **Format matrix (small committed local fixtures in `examples/assets/`):** Valid local PNG, JPEG, WebP, GIF, and SVG (testing `viewBox`, `<path>`, `<polygon>`, `<text>`, transforms, gradients).
- **Geometry & aspect-ratio stress:** Tiny `4×4` pixel icon (exposes [`gui.blood:1103`](../gui.blood) clamping `disp_w` to `32 pt` without preserving aspect ratio), ultra-wide `1200×24` banner, and ultra-tall `24×1200` vertical strip.
- **Error & offline-policy paths:** Missing local file (`./assets/does-not-exist.png`), corrupt/truncated `.png` and malformed `.svg` XML, and remote URLs (`http://`, `https://`, uppercase **`HTTPS://`** and **`DATA:image/png;base64,...`** — directly probing case-sensitive `is_remote_url` in [`media.blood:50`](../media.blood)!).
- **Markdown image contexts:** Block image with alt text, block image with empty alt, **inline image mid-paragraph**, **multiple images on one line**, and **badge/linked image** `[![Build](assets/badge.svg)](./demo.md)` (exposes [`doc.blood:590`](../doc.blood) sole-image filter!).

### 6.3 Security & Adversarial Inputs

1. **XSS & HTML Sanitization (`--html` mode & browser-based readers):**
   - `<script>alert(1)</script>`, `<img src=x onerror=alert(1)>`, `<svg onload=alert(1)>`, `<iframe src="javascript:alert(1)">`, `<textarea>`, `<style>body{display:none}</style>`, `<xmp>`.
   - URI-scheme evasion: `[a](javascript:alert(1))`, `[b](JAVASCRIPT:alert(1))`, `[c](&#106;avascript:alert(1))`, `[d](data:text/html,<script>alert(1)</script>)`, `[e](vbscript:msgbox(1))`.
   - Local SVG containing embedded `<script>` / `onload` (verifying `pkg/svg` static rasterizer never executes scripts).
2. **Path Traversal (Local File Disclosure / Arbitrary Open):**
   - `[escape](../../../../etc/passwd)`, `[escape-md](../../../../tmp/outside.md)`, `![abs](/etc/hosts)`, `![rel](../../../../etc/hosts)`.
   - **Finding in `bmd`:** [`files.blood:130-134`](../files.blood) and [`media.blood:63-69`](../media.blood) allow absolute paths and `../` traversal outside `base_dir`/workspace root (worth asserting policy in tests!).
3. **Terminal ANSI / ECMA-48 Escape Injection (`-t` mode):**
   - Raw CSI SGR (`\x1b[31mFAKE_ERROR\x1b[0m`), screen-clear (`\x1b[2J\x1b[H`), **HTML-entity-encoded ESC** (`&#27;[32m` / `&#x1b;]0;PWNED\x07`, CWE-150), **OSC 8 hyperlinks** (`\x1b]8;;file:///etc/passwd\x07Click\x1b]8;;\x07`), **OSC 52 clipboard write**, and **8-bit C1 CSI** (`\u009b31m`).
   - *Verified positive finding:* `./bmd -t` already strips raw CSI, `&#27;` entity CSI, OSC 8, and C1 `U+009B`! Regression-testing all four guarantees this security property never regresses.

### 6.4 Scale, Outline & Interactive GUI/CLI Stress

- **Heading hierarchy & Outline stress:** All 6 levels `H1`–`H6` (testing [`gui.blood:1605`](../gui.blood) H5/H6 distinction), **100+ headings** (forcing scrollable Outline sidebar + scroll-spy traversal under rapid wheel scroll), **duplicate heading titles** (`### Summary` repeated 5× across sections to test slug deduplication & exact block-index jump), headings containing inline code/entities/Unicode/very long titles (80+ chars in the `256 pt` sidebar).
- **Scale tiers (latency & peak RSS scaling):**
  - **Tier 1 (~15 KB):** Baseline [`examples/stress.md`](../examples/stress.md) (preserved for benchmark continuity).
  - **Tier 2 (~80–120 KB):** Comprehensive extreme stress document (every feature + edge case + 100+ headings + 15+ Mermaid + 25+ LaTeX + 100-row & 20-col tables).
  - **Tier 3 (~500 KB):** Large engineering spec / multi-chapter RFC.
  - **Tier 4 (~2 MB):** Mega-document stress verifying linear $O(n)$ parse/render time, bounded RSS, and GUI `ui.Scene` capacity growth (note [`gui.blood:1752`](../gui.blood) initializes `capacity: 512u64`).
- **Interactive GUI invariants:** Rapid Dark/Light theme toggle (`t` × 50 verifying flat RSS and zero texture leaks), rapid window resize (`640×420` min size ↔ `2560×1440` ultrawide), sidebar collapse/expand reflow (`s`), live reload under atomic save-and-rename, and interactive task-list toggle persistence on UTF-8 files.

---

## 7. Recommended Architecture for the Next-Generation Stress Suite

Do **not** cram raw `U+0000` NUL bytes, 300,000-byte single-line DoS bombs, or raw `\x1b` control bytes into a single human-browsable `.md` file—editors, git hooks, and terminals mangle binary control bytes, and 200 KB single-line bombs drown out visual inspection. Instead, split into **three clean, complementary layers**:

1. **Extreme Stress Document — `examples/stress-extreme.md` ( ~80–110 KB, 100+ headings) + tiny `examples/assets/` fixtures:**
   - **Section 1: CommonMark 0.31.2 Edge-Case Gauntlet** (all 32 escapes, HTML5 entities & `&#0;`, Setext vs. `<hr>`, 4/5-backtick & tilde nested fences, lazy blockquotes, deep 6-level blockquotes, tight/loose/9-digit ordered lists, code-span backtick/space-stripping, intraword `_` vs. `*` & Rule-of-3 emphasis, angle-bracket/nested-paren/title links, `[![img](src)](url)`, autolinks vs. generics `Vec<Option<T>>`, 2-space vs. `\` hard breaks).
   - **Section 2: GFM 0.29-gfm & Modern GitHub Extensions** (escaped/code-span pipes, mismatched/pipe-less/empty-cell tables, 20-column wide table, 100-row tall table, 200-char unbreakable cell token; nested/false-positive/UTF-8 task lists; `~`/`~~`/`~~~` strikethrough; extended autolinks with parens/underscores/emoji domains; all 9 `tagfilter` tags; all 5 GitHub Alerts; multi-block & multi-backref Footnotes; inline `$...$` vs. currency `$5 and $10`; definition lists).
   - **Section 3: Mermaid Layout Stress (15+ diagrams)** — 4-level nested subgraphs, subgraph-to-subgraph edges, all 14 shapes, `&` fan-out & chained edges, bidirectional/circle/cross/parallel multi-edges + self-loops + disconnected islands, $K_{5,5}$ bipartite crossing stress, 12-way star hub, `classDef`/`style`/YAML frontmatter/CJK+emoji+`<br/>` labels, 10-participant `sequenceDiagram` with 3-level nested `alt`/`loop`/`par`/`opt`/`critical`/`rect` + nested activations + `autonumber` + spanning notes, 3-level composite `stateDiagram-v2` with internal/external `[*]`, `--` concurrency, `<<fork>>`/`<<join>>`/`<<choice>>`, plus `erDiagram`/`pie`/`gantt`/empty/syntax-error fallback cards.
   - **Section 4: LaTeX Appendix G Stress (25+ equations)** — 6-level continued fraction, 4-level nested radical + `\sqrt[n]{}`, stacked sub/superscripts & prescripts, `aligned`/`align`/`gathered`/`cases`, 4×4 Hessian `pmatrix`/`bmatrix`/`vmatrix`/`Vmatrix`/`array`, `\oint`/`\iint`/`\iiint`/`\bigcup`/`\substack`/`\binom`, stretchy `\left...\middle|...\right` & `\Bigl`/`\Biggl`, accents + `\overbrace`/`\underbrace`/`\xrightarrow`, all font families `\mathbb`/`\mathcal`/`\mathfrak`/`\mathsf`/`\mathtt`, a 1,400 pt wide horizontal-overflow equation, and 4 deliberately malformed LaTeX error-recovery blocks.
   - **Section 5: Unicode, Typography & i18n Gauntlet** — CJK mixed prose + Kinsoku punctuation + halfwidth/fullwidth/ambiguous-width table, Arabic & Hebrew RTL + mixed LTR/RTL mirrored brackets + directional isolates (`U+2066`–`U+2069`), ZWJ families/skin tones/flags/VS15 vs. VS16/NFC vs. NFD/Zalgo-lite, Devanagari & Thai shaping, ZWSP/ZWNJ/NBSP/soft-hyphen, and 200+ char unbreakable URL/hash/identifier tokens.
   - **Section 6: Code Highlighting, Media/SVG & Benign Security Probes** — All 9 supported + 3 unsupported languages, 4/5-backtick nested Markdown, tilde fence, empty/unknown/attribute info strings, 600-char minified JSON line, multiline comments/strings/escapes/Unicode/tabs, local PNG/SVG/tiny/extreme-aspect/missing/corrupt/remote (`https://`, `HTTPS://`, `data:`)/inline/linked image tests, OWASP XSS strings & `javascript:`/`&#106;avascript:` links, `&#27;` entity escape probe, and relative `../` traversal link.
   - **Section 7: Deep Outline & Scroll-Spy Stress** — Full `H1`–`H6` ladder, 5× duplicate heading titles, long headings, and dense sections pushing total headings past **100** so Outline scrolling and scroll-spy are thoroughly stressed.

2. **Programmatic Pathological & Security Harness (in `bmd_tests.blood` + optional `bench/pathological.py`):**
   - Runs all 27 `cmark`/`cmark-gfm` `pathological_tests.py` generators (with strict 5 s timeout), reference-link output amplification bomb, raw `U+0000` NUL, raw `\x1b` CSI/OSC 8/OSC 52/C1 escape injection, Trojan Source `U+202E` RLO, unclosed EOF code fence, and YAML frontmatter at byte 0.

3. **Tiered Scale Benchmarks (extending `bench/bench.py` & `bench.blood`):**
   - Keep [`examples/stress.md`](../examples/stress.md) as the 15 KB historical baseline, and add **100 KB (`stress-extreme.md`)**, **500 KB**, and **2 MB** tiers measuring parse, `-t`, `--html`, headless GUI first-draw, scroll-redraw, theme-toggle RSS delta, and scroll-spy across 100+ headings.

---

## Primary Source Index

1. CommonMark Specification 0.31.2 — <https://spec.commonmark.org/0.31.2/> (`commonmark/commonmark-spec` `0.31.2/spec.txt`)
2. `commonmark/cmark` pathological suite — <https://github.com/commonmark/cmark/blob/master/test/pathological_tests.py>
3. GitHub Flavored Markdown Spec `0.29-gfm` — <https://github.github.com/gfm/> (`github/cmark-gfm` `test/spec.txt`, `test/extensions.txt`, `test/pathological_tests.py`)
4. GitHub Security Advisories for `cmark-gfm` — `GHSA-29g3-96g3-jg6c`, `GHSA-66g8-4hjf-77xh`, `GHSA-w4qg-3vf7-m9x5` (CVE-2023-22483/22484/22486/24824/26485/37463); `comrak` CVE-2023-28626
5. GitHub Docs — [Alerts](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#alerts) & [Writing Mathematical Expressions](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/writing-mathematical-expressions)
6. Mermaid Official Syntax Docs — [Flowchart](https://mermaid.js.org/syntax/flowchart.html), [Sequence Diagram](https://mermaid.js.org/syntax/sequenceDiagram.html), [State Diagram](https://mermaid.js.org/syntax/stateDiagram.html)
7. Layered & Compound Graph Layout Literature — Sugiyama, Tagawa & Toda (IEEE Trans. SMC 1981); Sugiyama & Misue (IEEE Trans. SMC 1991); Gansner, Koutsofios, North & Vo (IEEE Trans. SE 1993); Sander (Universität des Saarlandes TR A/03/96, 1996)
8. Knuth, *The TeXbook* (1984), Appendix G (*Generating Boxes from Formulas*); `KaTeX/KaTeX` [`test/screenshotter/ss_data.yaml`](https://github.com/KaTeX/KaTeX/blob/main/test/screenshotter/ss_data.yaml) & [`test/katex-spec.ts`](https://github.com/KaTeX/KaTeX/blob/main/test/katex-spec.ts); [`mathjax/MathJax-src`](https://github.com/mathjax/MathJax-src)
9. Unicode Standard Annexes (Unicode 18.0.0) — [UAX #9](https://www.unicode.org/reports/tr9/), [UAX #11](https://www.unicode.org/reports/tr11/), [UAX #14](https://www.unicode.org/reports/tr14/), [UAX #29](https://www.unicode.org/reports/tr29/), [UTS #39](https://www.unicode.org/reports/tr39/); W3C [JLREQ](https://www.w3.org/TR/jlreq/); Boucher & Anderson, *Trojan Source* (CVE-2021-42574)
10. OWASP [XSS Filter Evasion Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/XSS_Filter_Evasion_Cheat_Sheet.html); ECMA-48 & OSC 8 Hyperlink Spec; CWE-150
11. `bmd` Source Code — [`examples/stress.md`](../examples/stress.md), [`doc.blood`](../doc.blood), [`gui.blood`](../gui.blood), [`media.blood`](../media.blood), [`mermaid_layout.blood`](../mermaid_layout.blood), [`files.blood`](../files.blood), [`bmd_tests.blood`](../bmd_tests.blood), [`bench/bench.py`](../bench/bench.py)
