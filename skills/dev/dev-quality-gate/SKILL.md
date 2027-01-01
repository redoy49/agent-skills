---
name: dev-quality-gate
description: >-
  Use when setting up, upgrading, or auditing a project's linting, formatting,
  typechecking, Git hooks, CI merge gates, AI code review (OpenCodeReview ocr,
  CodeRabbit, Kodus), and token-saving AI dev stack (agy-fast, rtk, trace-mcp)
  across new Next.js/TypeScript apps, existing JavaScript/JSX repos, Python, or
  Shell projects.
---

# Dev Quality Gate & AI Workflow Stack

Benchmark-backed, zero-bloat quality and token-optimization setup for Antigravity
and multi-agent repositories. Keep legacy JS repos safe while giving new
Next.js/TS and Python projects fast, automated gates.

## 0. Locked Stack Summary

| Layer | Locked Choice | Notes |
|---|---|---|
| **Agent & Shell (Global)** | `INK-Q/agy-fast` + `rtk-ai/rtk` | Installed once per machine; `rtk hook antigravity` compresses shell/build/test output 60-90%. |
| **Code Graph MCP (Global)** | `trace-mcp` (default 11-tool preset) | Never run 2 graph MCPs together. Keep `repomix` only for remote GitHub repo inspection (zero conflict). |
| **JS/TS Lint & Format** | **New TS/Next.js:** `Biome` **or** `Oxlint --type-aware` + `Prettier` + `ESLint` (+ `tsc --noEmit`) | **Existing JS/JSX:** Keep existing `ESLint` (or migrate cautiously); no forced `tsc`; auto-fix staged files only. |
| **Python & Shell** | `Ruff` (Python), `ShellCheck` (only if `.sh` exists) | Optional `ast-grep` (`sg`) for large structural codemods. |
| **Git Local Gate** | `husky` + `lint-staged` | `pre-commit`: lint/format staged files. `pre-push`: `tsc --noEmit` (if TS) + `build` + `test`. |
| **Local Pre-PR AI Review** | `@alibaba-group/open-code-review` (`ocr`) | **Primary:** `ocr review --from main` (own API key, Parallel SubAgents + Reflection). **Secondary:** `ocr delegate` (credit-saver). |
| **GitHub PR Bot (1/repo)** | `CodeRabbit` (or `Kodus Cloud BYOK`) | Use `templates/coderabbit.yaml` (`quiet` profile). Use Kodus Cloud BYOK (no Docker) for 50+ PR/mo or custom rules. |
| **CI Merge Gate** | GitHub Actions (`templates/ci-node.yml` / `ci-python.yml`) | Runs install -> lint -> format check -> typecheck -> build -> test. |
| **Human Final Check** | Manual review required | Auth, permissions/RBAC, payments/billing, DB migrations. |

**Explicitly excluded (do not install):** `reviewdog`, `standard`, `rome/tools` (archived), `alexgreensh/token-optimizer`, `@colbymchenry/codegraph`, `codebase-memory-mcp`, `code-review-graph`, `oraios/serena`. See [references/stack-benchmarks.md](./references/stack-benchmarks.md) for measured data.

---

## 1. Machine Setup (Once per Workstation)

Run [scripts/doctor.mjs](./scripts/doctor.mjs) first to see what is already active:

```bash
node <skill-path>/scripts/doctor.mjs
```

Install any missing global tools cleanly:

1. **RTK (`rtk-ai/rtk`)**: install binary (`winget install rtk-ai.rtk` on Windows or `brew install rtk` on macOS), then wire hook: `rtk hook antigravity` (or `rtk init -g`).
2. **agy-fast (`INK-Q/agy-fast`)**: install its Antigravity rules into your global/project agent rules so `read_file` batching and prompt cache alignment apply across sessions.
3. **trace-mcp**: `npm install -g trace-mcp`, register in `~/.gemini/config/mcp_config.json` with its default `serve` preset (11 tools, never `--preset full`). On Windows, use consistent drive-letter casing between `trace add <dir>` and your IDE workspace path.
4. **OpenCodeReview (`ocr`)**: `npm install -g @alibaba-group/open-code-review`. Configure your provider key (`ocr config`) for `ocr review`, or keep `ocr delegate` ready for subscription-backed local review.

---

## 2. Project Bootstrap Decision Tree

Inspect `package.json`, `tsconfig.json`, `pyproject.toml`, and existing linter configs first — never overwrite working conventions silently.

### Case A: New Next.js / TypeScript Project
1. Run `trace add` in the project root.
2. Choose lint/format path:
   - **Fast single-tool default:** install `@biomejs/biome` and copy [templates/biome.json](./templates/biome.json) to `biome.json`.
   - **Deep React/Next.js plugin rules needed:** install `oxlint` (`--type-aware`) + `prettier` + `eslint` (`eslint-plugin-oxlint` if combining).
3. Ensure `"strict": true` in `tsconfig.json` and `"typecheck": "tsc --noEmit"` in `package.json`.
4. Install `husky` + `lint-staged`:
   - `pre-commit`: `npx lint-staged` (`biome check --write` or `oxlint` + `eslint --fix` + `prettier --write` on staged files only).
   - `pre-push`: `npm run typecheck && npm run build`.
5. Copy [templates/coderabbit.yaml](./templates/coderabbit.yaml) -> `.coderabbit.yaml` and [templates/ci-node.yml](./templates/ci-node.yml) -> `.github/workflows/ci.yml`.

### Case B: Existing JavaScript / JSX Project (No TypeScript)
Protect git history — **never run bulk formatting across untouched files** and do not force `tsc`.
1. Run `trace add` in the project root.
2. Keep the existing `eslint` setup (`npm run lint`). Optionally add `prettier` or `oxlint` alongside it.
3. Add `husky` + `lint-staged` scoped strictly to **staged files**:
   - `pre-commit`: run `eslint --fix` (+ `prettier --write` if added) only on `*.{js,jsx,mjs,cjs}`.
   - `pre-push`: `npm run lint && npm run build`.
4. Copy [templates/coderabbit.yaml](./templates/coderabbit.yaml) -> `.coderabbit.yaml` and [templates/ci-node.yml](./templates/ci-node.yml) -> `.github/workflows/ci.yml` (skipping `typecheck` if absent).

### Case C: Python (+ Optional Shell Scripts)
1. Install `ruff` (`pip install ruff` or `uv tool install ruff`) and copy [templates/ruff.toml](./templates/ruff.toml) if `pyproject.toml` lacks `[tool.ruff]`.
2. Wire `pre-commit` / `husky` to run `ruff check --fix` and `ruff format` on staged `*.py` files.
3. If the repo contains `*.sh` scripts, run `shellcheck` in CI before merge.
4. Copy [templates/ci-python.yml](./templates/ci-python.yml) -> `.github/workflows/ci-python.yml`.

---

## 3. Pre-PR Daily Workflow & Verification

Before pushing a branch or opening a PR:
1. Run local review:
   - **High-precision (own API key):** `ocr review --from main`
   - **No extra API spend:** `ocr delegate`
2. Fix any critical issues, stage changes, and let `husky` + `lint-staged` validate the commit cleanly.
3. Verify CI (`lint`, `format:check`, `typecheck` if TS, `build`, `test`) passes green before merging, and inspect auth, permissions, payments, and DB migrations manually.
