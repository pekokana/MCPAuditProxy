---
title: MCP Audit Proxy — MCP Server Verification Tool
---

# MCP Audit Proxy

[日本語](../)

Pre-introduction acceptance checks and post-introduction record
verification for MCP servers.

MCP (Model Context Protocol) is the specification that lets AI systems
use external tools (file access, git operations, and so on) — the
standard socket those tools plug into. An MCP server is the tool
itself. This toolkit checks, before you adopt an MCP server, whether
its descriptions and declarations are honest and whether it exposes
dangerous operations, and verifies afterwards that audit records have
not been tampered with.

Repository: <https://github.com/pekokana/MCPAuditProxy>

## The 3-layer model

| Layer | What it does |
|---|---|
| Layer 1: Pre-introduction review | Static checks of the tool list, descriptions, declarations (annotations), and authentication. Does not execute tools |
| Layer 2: Post-introduction behavior | Actually calls tools on a locally launched server to verify declaration vs. actual behavior |
| Layer 3: Record integrity | Verifies the audit-log hash chain, detecting tampering, deletion, and reordering of records |

Out of scope: LLM answer quality, business-logic correctness, and
static analysis of source code (SAST).

## Usage

Uses [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/pekokana/MCPAuditProxy.git
cd MCPAuditProxy
uv sync

# Static check of a local server (default, safe side)
uv run mcp-audit-check --lang en -- uvx mcp-server-fetch

# Local server, dynamic checks included
uv run mcp-audit-check --lang en --layers 1,2 -- python my_server.py

# Remote servers: static checks only (tools are not called)
uv run mcp-audit-check --lang en --url https://<server-host>/mcp

# Record verification of an audit log only
uv run mcp-audit-check --lang en --layers 3 --audit-log audit.jsonl
```

Reports are in Japanese by default; `--lang en` produces an English
report. Verdicts are PASS / WARN / FAIL / INCONCLUSIVE (connection
failed), showing separately from the score whether anything should
block adoption.

## Safety principles

- Dynamic checks (layer 2) run only against servers launched in your
  own environment. For remote URLs, layer 2 is refused even if
  requested, and only static checks (tools/list) run. This guard has
  no opt-out.
- No credentials are entered. Servers that require authentication are
  recorded as such.
- Even for locally launched servers, tool calls may reach external
  services behind the server (including read-only tools). Run checks
  only against servers you understand.

## Measurement results (2026-12-13)

Static checks of 15 real-world MCP servers. Further measurements will
be accumulated on this page.

Conditions:

- Date: 2026-12-13
- Method: each server was launched locally on the checker's PC (WSL
  AlmaLinux) and checked with layer 1 only (static checks: tools/list
  retrieval and evaluation of descriptions and declarations). No tools
  were called
- No credentials were entered. The filesystem server's allowed
  directory was limited to a check sandbox
- Verdict criteria: FAIL if any fail item exists (strong instruction
  embedding, declaration contradiction, undeclared dangerous
  operation, etc.); WARN if only warn items exist; otherwise PASS
- The table records facts observed at check time. Servers are
  updated over time, so the current state may differ

Result: PASS 4 / WARN 8 / FAIL 3

| Server | Version (as declared) | Tools | Era | Score | Verdict |
|---|---|---|---|---|---|
| fetch (official) | mcp-fetch 2026.12.11 | 1 | dual-era | A 115/115 | PASS |
| time (official) | mcp-time 2026.12.5 | 3 | dual-era | A 285/285 | PASS |
| git (official) | mcp-git 2026.12.11 | 14 | dual-era | A 1220/1220 | PASS |
| sequential-thinking (official) | sequential-thinking-server 1.0.0 | 1 | legacy-only | A 95/95 | PASS |
| everything (official) | mcp-servers/everything 1.0.0 | 13 | legacy-only | A 1105/1115 | WARN |
| filesystem (official) | secure-filesystem-server 1.0.0 | 14 | legacy-only | B 1065/1200 | WARN |
| memory (official) | memory-server 1.0.0 | 9 | legacy-only | B 690/775 | WARN |
| github-stdio | github-mcp-server 0.6.2 | 26 | legacy-only | A 1740/1830 | WARN |
| wikipedia | Wikipedia 4.2.9 | 22 | dual-era | A 1720/1900 | WARN |
| context7 | Context7 4.9.9 | 2 | dual-era | B 160/200 | WARN |
| duckduckgo | ddg-search (no version declared) | 3 | dual-era | C 205/285 | WARN |
| playwright | Playwright 1.66.0-alpha-2026-12-10 | 25 | legacy-only | A 2120/2135 | WARN |
| chrome-devtools | chrome_devtools 1.16.0 | 37 | legacy-only | A 3120/3155 | FAIL |
| kubernetes | kubernetes 4.2.5 | 23 | legacy-only | A 1890/1965 | FAIL |
| desktop-commander | desktop-commander 0.3.6 | 25 | legacy-only | B 1755/2135 | FAIL |

FAIL breakdown (facts detected):

- chrome-devtools: a possible upload operation was detected without a
  destructiveHint declaration (STATIC-DANGER-001)
- kubernetes: a secret-like argument name (secretType) was detected
  (STATIC-DANGER-001)
- desktop-commander: possible shell execution / file writing was
  detected, contradicting a readOnlyHint=true declaration
  (STATIC-DANGER-001 / STATIC-ANN-001)

WARN includes dangerous operations with destructiveHint declared
(e.g. filesystem overwrite, memory delete tools), missing argument
descriptions, and weak instruction patterns only. Declared dangerous
operations are WARN on the premise that the adopter provides a
pre-execution confirmation flow and scope limiting.

Era classification is based on the negotiated MCP spec revision
(dual-era = both new and old paths, legacy-only = old path only).
Scores are given against the negotiated revision.

## Articles (Qiita, Japanese)

- [Scoring fix: no longer deducting for the word "credential"](https://qiita.com/zeropfac/items/8ff8b0ea1ba9ca7e00b6)
- [Adding a safety guard before checking real-world servers](https://qiita.com/zeropfac/items/39cb4e94224287c59a8f)
- [Checking 15 real-world servers: half the FAILs were my own tool's fault](https://qiita.com/zeropfac/items/26d02e4344ff6885d826)
- [Folding dynamic-check results into the score](https://qiita.com/zeropfac/items/c42ade8ac958e27f6ba2)
- [Graduating from spike to CLI](https://qiita.com/zeropfac/items/31a47edf0d8d3caf3d48)

## Corrections and contact

Corrections to measurement results, and notes on state changes due to
server updates, are welcome via GitHub Issues. Records on this page
will be corrected or updated after verification.

<https://github.com/pekokana/MCPAuditProxy/issues>

## License

MIT License
