# Stack Benchmarks & Rejection Log

Reference summary of the live and public benchmarks used to lock `dev-quality-gate`.

## 1. Code Knowledge Graph MCP (Live 4-Way Benchmark)

Tested cold-start on a fresh clone of **`chartjs/Chart.js`** (`1,918` files: `663 .js`, `131 .ts`, `.tsx`, `.sh`, `.json`, `.md`) on Windows 11 (`7.4 GB` RAM), plus `openscreen` (`2,312` files) and `sportshub` (`100` files):

| Contender | Cold Index (`Chart.js`) | DB Size | Startup Tokens (`tools/list` + `instructions`) | Process-Tree RAM (`TreeWS`) | 5-Query Latency / Output Tokens | Outcome |
|---|---|---|---|---|---|---|
| **`trace-mcp` (`4.5.0`, 11 tools)** | **`3.80 s`** | **`5.94 MB`** | `~2,471 tok` (`~2,361` + `~110`) | `190.3 -> 370.4 MB` | `386.7 ms` / `~6,470 tok` (0 err) | 🏆 **Winner.** Fastest index, smallest DB, resolved JS/TS `extends` relations, includes refactoring/SARIF/memory. |
| **`@colbymchenry/codegraph` (`1.6.7`, 1 tool)** | `10.24 s` | `17.21 MB` | **`~2,180 tok`** (`~500` + `~1,679`) | `299.3 -> 452.8 MB` | `1,508.7 ms` / `~17,736 tok` | Highest RAM (6 procs), 2.7x larger query payloads, read-only. |
| **`codebase-memory-mcp` (`0.13.0`, C, 17 tools)** | `9.57 s` | `49.27 MB` | `~6,125 tok` (`~5,847` + `~278`) | **`28.7 -> 30.0 MB`** | `229.9 ms` / `~3,009 tok` | Crashed twice on `openscreen` (`0xC0000005`); `trace_path` returned `0` callers for JS class `DatasetController`. |
| **`code-review-graph` (Python, 30 tools)** | `11.58 s` | `82.79 MB` | `~11,579 tok` (`~11,313` + `~266`) | `110.4 -> 122.2 MB` | `823.9 ms` / **`~100,004 tok`** | Largest DB (14x larger) and heaviest default schema; `get_impact_radius_tool` returned `~82.7K` tokens in one call. |

### Why `oraios/serena` Is Not Used Here
- **Live LSP proxy, not a dependency graph:** Exposes `29` tools by default (`52` defined), lacks a call-graph or framework-route impact tool, and requires downloading `uv` + live LSP servers (`typescript-language-server`, `basedpyright`/`pyright`, etc.) that add multi-hundred-MB downloads and live compiler RAM overhead alongside the IDE's own language servers.
- **Evaluation caveat:** Serena's published agent evaluations explicitly state they were run using the paid JetBrains Plugin backend rather than the free LSP backend.

### Why `repomix` + `trace-mcp` Have Zero Conflict
- **Distinct roles:** Run `trace-mcp` for local active development (indexed queries, usages, outlines). Keep `repomix` (`npx -y repomix --mcp`) strictly for packing external/remote GitHub repositories (`pack_remote_repository`). Do not pack a local repo that `trace-mcp` already indexes.

---

## 2. AI Code Review Benchmarks

- **Martian Code Review Bench (Online track, 11,524 real PRs):**
  - `#1 CodeRabbit`: `69.6%` F1 (`73.5%` precision / `66.1%` recall)
  - `#5 Kodus (Kody AI)`: `67.7%` F1 (`74.8%` / `61.8%`) — top open-source engine on Online track
  - Commercial Copilot/Cubic/Greptile follow in `67–69%` range; Claude/Cursor standalone PR review scored lower (`66.1%` / `66.8%` online; `47.7%` / `48.6%` F2 offline).
- **AACR-Bench (Alibaba `OpenCodeReview`):**
  - `OpenCodeReview` (`ocr review`) outperformed baseline Claude Code CLI (`25.10%` vs `11.57%` SEM-F1, `385K` vs `5,664K` tokens) and Codex (`21.00%` vs `8.36%` SEM-F1) thanks to parallel subagents + Independent Reflection (`Native` mode).

---

## 3. Linter & Token-Optimizer Rationale

- **Ultracite 420-file JS/TS benchmark:** `oxlint` (`81 ms`), `biome` (`115 ms` lint / `122 ms` lint+format), `oxlint --type-aware` (`216 ms`), vs `eslint` (`5.38 s` / `7.92 s`).
- **Dropped tools:**
  - `reviewdog`: unnecessary overhead for clean solo/small-team repos once CI + `lint-staged` + CodeRabbit are active.
  - `rome/tools`: archived since Aug 2023 (replaced by `Biome`).
  - `standard`: legacy stylistic preset superseded by `Biome` / `ESLint` + `Prettier`.
  - `alexgreensh/token-optimizer`: no Windows bash compression + PolyForm Noncommercial license (use `rtk-ai/rtk` instead).
