# Architecture Decisions

## Sub-package layout vs flat modules
Chose sub-packages (`parsers/`, `validators/`, etc.) for explicit module boundaries and isolated unit tests.

## `urllib` vs `requests` for MCP
Using stdlib `urllib` — zero extra dependencies for a single GET request.

## Severity threshold
Default threshold is `error`; `warning`-only results exit with code `0`.

<!-- TODO: expand with scope choices and deferred items -->
