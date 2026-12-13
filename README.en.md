# MCP Audit Proxy

*An audit and accountability toolkit for MCP servers*

[日本語README](README.md)

Pre-introduction acceptance checks and post-introduction record
verification for MCP servers.

MCP (Model Context Protocol) is the specification that lets AI systems
use external tools (file access, git operations, and so on) — the
standard socket those tools plug into. An MCP server is the tool
itself. This toolkit checks, before you adopt an MCP server, whether
its descriptions and declarations are honest and whether it exposes
dangerous operations, and verifies afterwards that audit records have
not been tampered with.

## Installation

Uses [uv](https://docs.astral.sh/uv/). Clone the repository and
install dependencies:

```bash
git clone https://github.com/pekokana/MCPAuditProxy.git
cd MCPAuditProxy
uv sync
```

This makes the `mcp-audit-check` command available:

```bash
uv run mcp-audit-check --lang en --help
```

## Usage

There are three check layers. The default is layer 1 only (the safe
side).

| Layer | What it does |
|---|---|
| Layer 1: Static checks | Reads the tool list, descriptions, and declarations only. Does not execute tools |
| Layer 2: Dynamic checks | Actually calls tools to verify behavior (locally launched servers only) |
| Layer 3: Record verification | Verifies the audit-log hash chain (tamper detection) |

```bash
# Static check of a local server (default)
uv run mcp-audit-check --lang en -- uvx mcp-server-fetch

# Local server, dynamic checks included
uv run mcp-audit-check --lang en --layers 1,2 -- python my_server.py

# Remote servers: static checks only (tools are not called)
uv run mcp-audit-check --lang en --url https://<server-host>/mcp

# Record verification of an audit log only
uv run mcp-audit-check --lang en --layers 3 --audit-log audit.jsonl
```

Results are printed and also saved as a Markdown report (`report.md`
by default; change with `--out`). Reports are in Japanese by default;
add `--lang en` for an English report. The Japanese output remains
fully supported.

### Safety principles (cannot be disabled)

- Dynamic checks run only against servers launched in your own
  environment. For remote URLs, layer 2 is refused even if requested,
  and only static checks run.
- No credentials are entered. Servers that require authentication are
  recorded as such in the report.
- Even for locally launched servers, tool calls may reach external
  services behind the server (including read-only tools). Run checks
  only against servers you understand.

### Reading verdicts and scores

| Verdict | Meaning |
|---|---|
| PASS | Nothing found that should block adoption |
| WARN | Points to review before adopting |
| FAIL | Issues that should block adoption |
| INCONCLUSIVE | Could not connect; not checked (the reason is recorded in the report) |

The score is separate from the verdict: a point-based guide covering
description quality, declaration honesty, and similar aspects. The
summary at the top of the report lists the verdict, score, and
reasons. See [docs/report-grading.md](docs/report-grading.md) (Japanese)
for scoring details.

Exit codes: 0 = report generated (PASS/WARN/FAIL), 1 = record
verification failed, 2 = usage error, 3 = inconclusive (connection
failed).

## Positioning

MCP server auditing consists of three layers:

| Layer | Content | Scope in this repository |
|---|---|---|
| Layer 1: Pre-introduction review | Tool descriptions, schemas, permissions, authentication, signs of tool poisoning, token consumption, MCP spec conformance | **Checker `mcp-audit-check`** |
| Layer 2: Post-introduction behavior | Sandbox tool calls verifying declaration vs. actual behavior | **Checker `mcp-audit-check`** (locally launched servers only) |
| Layer 3: Record integrity | Hash chain making tampering, deletion, and reordering of audit records detectable | **This repository (MCPAuditProxy)** |

Out of scope:

- Evaluating LLM answer quality
- Guaranteeing business-logic correctness
- Static analysis of source code (SAST)

## Why

MCP enables flexible, extensible AI integration, but defines no
governance or accountability:

* Who is ultimately responsible for an AI-generated response?
* How do you prove requests/responses were not tampered with?
* How do you know the log itself is not lying?
* How do you answer audits and legal investigations?

Without answers, using MCP in business systems or regulated
environments is difficult. This project answers by linking audit
events in a hash chain, so tampering, deletion, and reordering of
past records are detectable.

Note that a hash chain alone cannot always detect regeneration of the
entire log or deletion of trailing events. Stronger guarantees need
an external anchor (periodic signatures, etc.). See
[docs/hash-chain.md](docs/hash-chain.md) (Japanese) for the scope of
the guarantee.

## MCP spec versions

The MCP specification has gone through several revisions, and the old
approach (session establishment via initialize) and the new approach
(stateless connection via server/discover) currently coexist. This
project's verification design follows these principles:

- Detect the spec revision negotiated with the target server (era
  detection)
- Score against the negotiated revision; do not penalize old-spec
  servers by new-spec criteria
- Show the migration gap to the new spec separately as "migration
  readiness", outside the main score

## Use cases

1. **Pre-introduction acceptance checks**: before putting an MCP
   server into production, check spec conformance, permissions, and
   tool definitions as input to the adoption decision
2. **Post-introduction record verification**: record MCP traffic in
   operation as audit events and verify record integrity during
   incident investigation or audits
3. **Migration advice**: for servers running on old revisions, use era
   classification and the migration-gap list as grounds for proposing
   a move to the new spec, with its cost

## Documentation

Most design documents are in Japanese.

| File | Content |
|---|---|
| [docs/concepts.md](docs/concepts.md) | Concepts: the 3-layer audit model and audit events |
| [docs/spec-versions.md](docs/spec-versions.md) | MCP spec versions: era classification and scoring principles |
| [docs/architecture.md](docs/architecture.md) | Architecture, trust boundaries, transports |
| [docs/audit-events.md](docs/audit-events.md) | Audit event definitions and sequence semantics |
| [docs/hash-chain.md](docs/hash-chain.md) | Hash-chain design and guarantee scope |
| [docs/hash-chain-testing.md](docs/hash-chain-testing.md) | Test design and current verification results |
| [docs/report-grading.md](docs/report-grading.md) | Scoring and verdict criteria |

## License

MIT License (see [LICENSE](LICENSE)).
