# Architecture Steering — policy_dq

## Overview

`policy_dq` is a Python CLI tool and library for validating structured datasets
against configurable policy rules. It is designed as a layered system where each
layer has a single, well-defined responsibility.

---

## Layer Diagram

```
CLI (cli.py)
    │  argument parsing only
    ▼
Python API (api.py)
    │  orchestration only — no I/O, no printing
    ├──▶ Parsers      → dataset file → list[dict]
    ├──▶ Rule Loader  → rule file / MCP → RuleSet
    ├──▶ Validators   → list[dict] + RuleSet → ValidationResult
    └──▶ Reporters    → ValidationResult → console / JSON / Markdown
```

---

## Separation of Concerns

### CLI (`cli.py`)
- Parses command-line arguments using `argparse`.
- Calls `api.validate()` or reads a report file for `summarize`.
- Handles exit codes.
- Contains **no business logic**.

### API (`api.py`)
- Single entry point for programmatic use.
- Orchestrates: parse → load rules → merge → validate → return result.
- Does **not** print or write files.
- Usable from tests and other modules without going through the CLI.

### Parsers (`parsers/`)
- Responsible only for reading a file and returning `list[dict]`.
- One module per format: `csv_parser.py`, `json_parser.py`.
- Raises `PolicyDQError` on any I/O or structural problem.

### Rule Loader (`rules/loader.py`)
- Loads and validates rule definitions from YAML or JSON files.
- Exposes `load_rule_set_from_dict` as a shared helper used by both
  the file loader and the MCP client — no duplication.
- Raises `PolicyDQError` on unknown rule types or missing required fields.

### Validators (`validators/`)
- One module per rule type: `required`, `type`, `regex`, `range`,
  `unique`, `cross_field`.
- Each exposes `validate_<type>(records, rule) -> list[Violation]`.
- The engine (`validators/__init__.py`) dispatches to the correct
  validator via a lookup map and collects all violations.
- Validators are **pure functions** — no I/O, no side effects.

### Reporters (`reporters/`)
- One module per output format: `console.py`, `json_reporter.py`,
  `markdown_reporter.py`.
- `dispatch_report()` routes to the correct reporter(s).
- Reporters receive a `ValidationResult` and produce output only —
  they do not re-run validation.

### MCP Client (`mcp/client.py`)
- Fetches a rule payload from a remote HTTP endpoint using `urllib`.
- Parses the response via `load_rule_set_from_dict` — same schema as
  local rule files, no separate parser needed.
- Treated as an alternative rule source; the rest of the pipeline is
  unaware of where rules came from.

---

## `src/` Layout

The package lives under `src/policy_dq/` rather than at the root.
This prevents the local source tree from being implicitly importable
without installation, which avoids a class of import bugs where tests
pass locally but fail in CI because they import the uninstalled source
instead of the installed package.

---

## Rule-Based Validation Design

Rules are data, not code. A rule is a small dict-like object with:
- `field` — which column to check
- `rule_type` — which validator to invoke
- `params` — type-specific configuration (pattern, min/max, etc.)
- `severity` — `error` or `warning`

The validator engine iterates rules, dispatches each to its validator,
and collects `Violation` objects. The `passed` flag on `ValidationResult`
is computed from whether any violation meets or exceeds the configured
severity threshold. This means the same dataset can pass or fail
depending on the threshold, without re-running validation.

---

## MCP Integration

MCP is treated as a **rule source**, not a special integration path.
The client fetches a JSON payload from a remote endpoint and passes it
to the same `load_rule_set_from_dict` function used for local files.
The resulting `RuleSet` is merged with any local rule sets before
validation runs. The rest of the pipeline has no knowledge of MCP.

---

## Key Design Principles

- **Modularity** — each sub-package has one responsibility; adding a
  new validator or reporter format requires one new file.
- **Testability** — validators are pure functions; parsers and loaders
  take file paths; the API is callable without the CLI.
- **Determinism** — violations are sorted by row index; identical
  inputs always produce identical output.
- **No leaking abstractions** — business logic does not live in the
  CLI; I/O does not live in validators.
