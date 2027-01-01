#!/usr/bin/env node
/**
 * Environment doctor for dev-quality-gate.
 * Checks global CLIs, Antigravity MCP config (trace-mcp vs repomix), and local project gates.
 */
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";

const isWin = process.platform === "win32";

function which(cmd) {
  try {
    const tool = isWin ? "where.exe" : "which";
    const out = execFileSync(tool, [cmd], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] });
    return out.split(/\r?\n/)[0]?.trim() || null;
  } catch {
    return null;
  }
}

function checkCmd(name, label, required = true) {
  const found = which(name);
  const tag = found ? "OK     " : required ? "MISSING" : "OPT    ";
  console.log(`[${tag}] ${label.padEnd(26)} ${found || "(not in PATH)"}`);
  return Boolean(found);
}

console.log("=== Global Toolchain Check ===");
checkCmd("git", "Git", true);
checkCmd("node", "Node.js", true);
checkCmd("trace-mcp", "trace-mcp (Layer C)", true);
checkCmd("rtk", "rtk-ai/rtk (Layer A)", true);
checkCmd("ocr", "OpenCodeReview CLI", true);
checkCmd("ruff", "Ruff (Python lint)", false);
checkCmd("shellcheck", "ShellCheck (.sh lint)", false);
checkCmd("sg", "ast-grep (codemods)", false);

const mcpPath = path.join(os.homedir(), ".gemini", "config", "mcp_config.json");
console.log("\n=== Antigravity MCP Config ===");
if (fs.existsSync(mcpPath)) {
  try {
    const cfg = JSON.parse(fs.readFileSync(mcpPath, "utf8"));
    const servers = Object.keys(cfg.mcpServers || {});
    const hasTrace = servers.includes("trace") || servers.includes("trace-mcp");
    const hasRepomix = servers.includes("repomix");
    const graphPeers = ["codegraph", "code-review-graph", "codebase-memory-mcp", "serena"].filter((k) =>
      servers.includes(k),
    );
    console.log(`[${hasTrace ? "OK     " : "MISSING"}] trace-mcp registered in mcp_config.json`);
    console.log(`[${hasRepomix ? "INFO   " : "INFO   "}] repomix registered: ${hasRepomix ? "yes (keep for remote repos only)" : "no"}`);
    if (graphPeers.length > 0) {
      console.log(`[WARN   ] Competing graph/LSP MCP(s) active alongside trace-mcp: ${graphPeers.join(", ")}`);
    } else {
      console.log("[OK     ] No competing graph/LSP MCP conflict detected");
    }
  } catch (err) {
    console.log(`[WARN   ] Could not parse ${mcpPath}: ${err.message}`);
  }
} else {
  console.log(`[INFO   ] No ${mcpPath} found (using another IDE/CLI client?)`);
}

const cwd = process.cwd();
console.log(`\n=== Current Project Check (${cwd}) ===`);
const hasPkg = fs.existsSync(path.join(cwd, "package.json"));
const hasTs = fs.existsSync(path.join(cwd, "tsconfig.json"));
const hasPy = fs.existsSync(path.join(cwd, "pyproject.toml")) || fs.existsSync(path.join(cwd, "requirements.txt"));
const hasHusky = fs.existsSync(path.join(cwd, ".husky"));
const hasCodeRabbit = fs.existsSync(path.join(cwd, ".coderabbit.yaml"));
const hasCi = fs.existsSync(path.join(cwd, ".github", "workflows"));

console.log(`Detected stack : ${[hasPkg && (hasTs ? "TypeScript/Node" : "JavaScript/Node"), hasPy && "Python"].filter(Boolean).join(" + ") || "none"}`);
console.log(`[${hasHusky ? "OK     " : "MISSING"}] .husky/ git hooks`);
console.log(`[${hasCodeRabbit ? "OK     " : "MISSING"}] .coderabbit.yaml`);
console.log(`[${hasCi ? "OK     " : "MISSING"}] .github/workflows/`);
