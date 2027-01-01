---
name: codewarden
description: >-
  Use when setting up, upgrading, or auditing a project's linting, formatting,
  typechecking, Git hooks, CI merge gates, AI code review (OpenCodeReview ocr,
  CodeRabbit, optional Kodus AI), and token-saving AI dev stack (agy-fast, rtk,
  trace-mcp) across new Next.js/TypeScript apps, existing JavaScript/JSX repos,
  or Python projects.
---

# CodeWarden — Dev Quality Gate & AI Stack

Lean, zero-bloat quality and token-optimization workflow for Antigravity and
multi-agent repositories. Keep legacy JS history safe while enforcing fast gates
on new TypeScript and Python projects.

## 0. Locked Stack

| Layer | Locked Choice | Notes |
|---|---|---|
| **Agent & Shell (Global)** | `INK-Q/agy-fast` + `rtk-ai/rtk` | Installed once per machine; `rtk hook antigravity` cuts shell/test output 60-90%. |
| **Code Graph MCP (Global)** | `trace-mcp` (default 11-tool preset) | Never run 2 graph MCPs together. Keep `repomix` strictly for remote GitHub repos (zero conflict). |
| **New Next.js / TS** | `Biome` + `tsc --noEmit` | Use `templates/biome.json` (add `eslint` only if a framework plugin is strictly needed). |
| **Existing JS / JSX** | Existing `ESLint` (+ staged-only format) | No forced `tsc --noEmit`; auto-fix staged files only so legacy git history stays clean. |
| **Python (+ Shell)** | `Ruff` | Use `templates/ruff.toml`. Add `ShellCheck` in CI only if `.sh` files exist. |
| **Git Local Gate** | `husky` + `lint-staged` | `pre-commit`: staged files only. `pre-push`: `tsc --noEmit` (if TS) + `build` + `test`. |
| **Local Pre-PR AI Review** | `@alibaba-group/open-code-review` (`ocr`) | **Primary:** `ocr review --from main` (own API key). **Secondary:** `ocr delegate` (credit-saver). |
| **GitHub PR Bot & CI** | `CodeRabbit` + GitHub Actions | `templates/coderabbit.yaml` (`assertive` full power for public repos; `chill` + `auto_pause: 2` for private repos) + `templates/ci-node.yml` / `ci-python.yml`. Requires one-time `github.com/apps/coderabbitai` install. |
| **Optional Fallback Bot** | `Kodus AI` (`kodustech/kodus-ai`, Cloud BYOK) | Use for high-volume private repos (>50 PRs/mo) or custom `Kody Rules` (10 rules free). Cloud BYOK only — never local Docker on <16 GB RAM PCs. |

**Excluded (do not install):** `reviewdog`, `standard`, `rome/tools`, `alexgreensh/token-optimizer`, `colbymchenry/codegraph`, `codebase-memory-mcp`, `code-review-graph`, `oraios/serena`, `ast-grep`.

---

## 1. Machine Setup (Once per Workstation)

Check what is missing first:

```bash
node <skill-path>/scripts/doctor.mjs
```

1. **RTK:** install binary (`winget install rtk-ai.rtk` on Windows / `brew install rtk` on macOS), then run `rtk hook antigravity`.
2. **agy-fast:** install `INK-Q/agy-fast` rules into your global Antigravity config.
3. **trace-mcp:** `npm install -g trace-mcp`, register default `serve` (11 tools) in `~/.gemini/config/mcp_config.json`. On Windows, match drive-letter casing between `trace add` and your workspace path.
4. **OpenCodeReview:** `npm install -g @alibaba-group/open-code-review` (`ocr config` for `ocr review`, or use `ocr delegate`).
5. **GitHub Bots (One-Time App Install):** Authorize `github.com/apps/coderabbitai` on your GitHub account/repos so `.coderabbit.yaml` auto-runs on PRs. Optionally authorize Kodus Cloud BYOK for high-volume private repos.

---

## 2. Project Setup by Stack

Inspect `package.json`, `tsconfig.json`, and `pyproject.toml` before touching config.

### New Next.js / TypeScript
1. Run `trace add` in the project root.
2. Install `@biomejs/biome` and copy [templates/biome.json](./templates/biome.json) -> `biome.json`.
3. Keep `"strict": true` in `tsconfig.json` and `"typecheck": "tsc --noEmit"` in `package.json`.
4. Add `husky` + `lint-staged` (`pre-commit`: `biome check --write` on staged files; `pre-push`: `npm run typecheck && npm run build`).
5. Copy [templates/coderabbit.yaml](./templates/coderabbit.yaml) -> `.coderabbit.yaml` and [templates/ci-node.yml](./templates/ci-node.yml) -> `.github/workflows/ci.yml`.

### Existing JavaScript / JSX (No TypeScript)
1. Run `trace add` in the project root.
2. Keep existing `eslint`; do **not** run bulk format across untouched files and do **not** force `tsc`.
3. Add `husky` + `lint-staged` (`pre-commit`: `"*.{js,jsx}": ["eslint --fix"]` on staged files only; `pre-push`: `npm run lint && npm run build`).
4. Copy [templates/coderabbit.yaml](./templates/coderabbit.yaml) -> `.coderabbit.yaml` and [templates/ci-node.yml](./templates/ci-node.yml) -> `.github/workflows/ci.yml`.

### Python
1. Install `ruff` and copy [templates/ruff.toml](./templates/ruff.toml) if `pyproject.toml` has no `[tool.ruff]`.
2. Wire `pre-commit` / `husky` to run `ruff check --fix` and `ruff format` on staged `*.py` files.
3. Copy [templates/ci-python.yml](./templates/ci-python.yml) -> `.github/workflows/ci-python.yml` (add `shellcheck` only if `*.sh` exists).

---

## 3. Pre-PR Check

Before opening or merging a PR:
1. Run `ocr review --from main` (or `ocr delegate` to save API credits).
2. Let `husky` + CI verify lint, format, build, and tests.
3. Manually inspect auth, permissions/RBAC, payments, and DB migrations.
