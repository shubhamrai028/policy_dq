# Design Document

## Overview

`policy_dq` is a Python CLI tool and library for validating structured data files against configurable policies. It is structured as a `src`-layout package with sub-packages that map directly to system responsibilities: parsing datasets, defining models, loading rules, running validators, fetching rules from MCP, and generating reports. The CLI is a thin layer over a clean Python API. Business logic lives entirely in the API layer.

---

## Architecture

```
policy_dq/
  src/policy_dq/
    __init__.py
    cli.py            # CLI entry points only — no business logic
    models.py         # Shared dataclasses: Rule, RuleSet, Violation, ValidationResult
    parsers/
      __init__.py
      csv_parser.py
      json_parser.py
    validators/
      __init__.py
      required.py
      type_check.py
      regex_check.py
      range_check.py
      unique_check.py
      cross_field.py
    reporters/
      __init__.py
      console.py
      json_reporter.py
      markdown_reporter.py
    rules/
      __init__.py
      loader.py         # load_rule_file, load_rule_set_from_dict, merge_rule_sets
    mcp/
      __init__.py
      client.py         # fetch_rule_set via HTTP GET
  tests/
    unit/
    integration/
  sample_data/
    valid_customers.csv
    invalid_customers.csv
    valid_orders.json
  sample_rules/
    customers.yaml
    orders.yaml
    mcp_example.yaml    # Example of MCP-backed rule definition
  .kiro/
    specs/
    steering/
    hooks/
  README.md
  DECISIONS.md
  KIRO_USAGE.md
  pyproject.toml
```

---

## Module Designs

### 1. `models.py`

**Responsibility:** Define all shared data structures used across the system. No logic lives here.

**Data model:**

```
SeverityLevel = Literal["error", "warning"]

Rule
  field: str                    # field name (or first field for cross_field)
  rule_type: Literal["required", "type", "regex", "range", "unique", "cross_field"]
  params: dict[str, Any]        # type-specific parameters (pattern, min, max, etc.)
  severity: SeverityLevel       # default: "error"

RuleSet
  source: str                   # file path or MCP policy name
  rules: list[Rule]

Violation
  rule_type: str
  field: str
  row_index: int                # 0-based; -1 for dataset-level violations
  message: str
  severity: SeverityLevel

ValidationResult
  dataset_path: str
  rule_sources: list[str]
  total_rows: int
  violations: list[Violation]
  timestamp: str                # ISO 8601
  passed: bool                  # True if no violations at or above threshold
```

---

### 2. `parsers/`

**Responsibility:** Read a file from disk and return `list[dict[str, Any]]`.

**Key functions (exposed via `parsers/__init__.py`):**
- `parse_file(path: str) -> list[dict]` — dispatches to `csv_parser` or `json_parser` based on file extension.

**`csv_parser.py`:**
- `parse_csv(path: str) -> list[dict]` — uses `csv.DictReader`; raises `PolicyDQError` on duplicate headers.

**`json_parser.py`:**
- `parse_json(path: str) -> list[dict]` — handles top-level array or single-key object wrapping an array.

**Error handling:** All errors raised as `PolicyDQError` (subclasses `ValueError`) with a human-readable message.

---

### 3. `rules/`

**Responsibility:** Load and merge Rule_Sets from local YAML/JSON files.

**`loader.py` key functions:**
- `load_rule_file(path: str) -> RuleSet` — reads YAML or JSON, validates schema, returns a `RuleSet`.
- `load_rule_set_from_dict(data: dict, source: str) -> RuleSet` — internal helper shared with MCP client.
- `merge_rule_sets(sets: list[RuleSet]) -> RuleSet` — concatenates rules; source becomes a comma-joined list.

**Rule file schema (YAML example):**

```yaml
rules:
  - field: email
    type: regex
    pattern: "^[\\w.+-]+@[\\w-]+\\.[\\w.]+$"
    severity: error

  - field: age
    type: range
    min: 18
    max: 99
    severity: error

  - field: customer_id
    type: unique
    severity: error

  - fields: [start_date, end_date]
    type: cross_field
    operator: lte
    severity: warning
```

---

### 4. `validators/`

**Responsibility:** Apply a `RuleSet` to a parsed dataset and return a `ValidationResult`.

**Public API (exposed via `validators/__init__.py`):**
- `validate(dataset: list[dict], rule_set: RuleSet, dataset_path: str, severity_threshold: SeverityLevel = "error") -> ValidationResult`

**Per-module validator functions:**

| Module | Function | Scope |
|---|---|---|
| `required.py` | `check_required(row, rule, idx)` | per-row |
| `type_check.py` | `check_type(row, rule, idx)` | per-row |
| `regex_check.py` | `check_regex(row, rule, idx)` | per-row |
| `range_check.py` | `check_range(row, rule, idx)` | per-row |
| `unique_check.py` | `check_unique(dataset, rule)` | full dataset |
| `cross_field.py` | `check_cross_field(row, rule, idx)` | per-row |

The `validate` function iterates rows once for per-row rules, then runs `check_unique` as a second pass. Results are sorted by row index for deterministic ordering.

---

### 5. `reporters/`

**Responsibility:** Format a `ValidationResult` into console output, a JSON file, or a Markdown file.

**Public API (exposed via `reporters/__init__.py`):**
- `dispatch_report(result: ValidationResult, fmt: str, output_dir: str | None) -> None`

**`console.py`:**
- `report_console(result: ValidationResult) -> None` — prints to stdout.

**`json_reporter.py`:**
- `report_json(result: ValidationResult, output_dir: str) -> None` — writes `report.json` to `output_dir`.

**`markdown_reporter.py`:**
- `report_markdown(result: ValidationResult, output_dir: str) -> None` — writes `report.md` to `output_dir`.

**Console output structure:**

```
Dataset    : customers.csv
Rules      : sample_rules/customers.yaml
Rows       : 1200
Violations : 3

  [row 4]  age — range violation: value 200 exceeds max 99
  [row 11] email — regex violation: value "notanemail" does not match pattern
  [row 42] customer_id — unique violation: value "C001" appears 2 times
```

---

### 6. `mcp/`

**Responsibility:** Retrieve a `RuleSet` from an MCP server.

**`client.py` key function:**
- `fetch_rule_set(server_url: str, policy_name: str, timeout: int = 10) -> RuleSet`

**Request pattern:**

```
GET {server_url}/policies/{policy_name}
Accept: application/json
```

The response body is passed to `rules.loader.load_rule_set_from_dict()`, so MCP and local rules share the same parsing logic.

**Error handling:** Network errors and non-2xx responses raise `PolicyDQError` with the URL and failure detail.

---

### 7. `cli.py`

**Responsibility:** Parse CLI arguments and delegate to the Python API. No business logic.

**Entry point (`pyproject.toml`):**

```toml
[project.scripts]
policy-dq = "policy_dq.cli:main"
```

**`validate` command:**

```
policy-dq validate <input-file> --rules <rules-file> [--rules <rules-file> ...] --output-dir <path>
```

| Argument | Description |
|---|---|
| `<input-file>` | Positional — path to CSV or JSON file |
| `--rules FILE` | Local rule file (repeatable) |
| `--mcp POLICY` | MCP policy name to fetch rules from |
| `--output-dir DIR` | Directory for JSON and Markdown report output |
| `--severity-threshold` | `error` \| `warning` (default: `error`) |

**`summarize` command:**

```
policy-dq summarize <report.json>
```

| Argument | Description |
|---|---|
| `<report.json>` | Positional — path to a previously generated JSON report |
| `--format` | `console` \| `json` (default: `console`) |

**Exit codes:** `0` = pass (no violations at or above threshold), `1` = violations found or error.

---

## Validation Flow

```
1. CLI parses arguments; delegates to Python API
2. Parser reads input file → list[dict]
3. Rule_Loader reads each --rules file → list[RuleSet]
   (if --mcp provided) MCP_Client fetches RuleSet → appended to list
4. Rule_Sets are merged into a single RuleSet
5. Validator iterates dataset rows:
   a. Per-row rules (required, type, regex, range, cross_field) evaluated for each row
   b. Unique rule evaluated across all rows as a second pass
   c. Violations sorted by row index for deterministic output
6. ValidationResult assembled (violations, counts, passed flag, timestamp)
7. Reporter formats and writes output to --output-dir (JSON + Markdown) and/or stdout
8. CLI exits with code 0 (no violations at threshold) or 1 (violations found or error)
```

---

## Report Generation Flow

```
1. dispatch_report(result, fmt, output_dir) called
2. If fmt includes "console":
   - Print header (dataset, rules, row count, violation count)
   - Print each Violation as an indented line
3. If output_dir is provided:
   - Serialise ValidationResult to report.json in output_dir
   - Write report.md (summary table + violations table) to output_dir
4. If output_dir does not exist → raise PolicyDQError before writing
```

---

## MCP Integration Approach

The integration is intentionally minimal:

- One HTTP GET per invocation — no persistent connection, no streaming.
- The MCP server is treated as a read-only rule repository. `policy_dq` never writes to it.
- The response schema is identical to local rule files, so no separate MCP-specific parser is needed.
- Rules are fetched via a single HTTP GET to `{server_url}/policies/{policy_name}` — no templates, no prompt generation.
- A configurable timeout (default 10 s) prevents the CLI from hanging on slow servers.
- Setup instructions for running the MCP flow are documented in `README.md`.

---

## Design Tradeoff: Flat module vs Sub-package layout

**Decision:** Use sub-packages (`parsers/`, `validators/`, `reporters/`, `rules/`, `mcp/`) instead of flat modules (`parsers.py`, `validators.py`, etc.).

**Rationale:**
- Each validator type (required, type, regex, range, unique, cross_field) is independently testable in its own file, making unit tests easier to locate and run in isolation.
- The sub-package layout matches the assignment's required project structure and makes module boundaries explicit.
- Adding a new validator or reporter format requires creating one new file, not modifying a large existing one.

**Accepted downside:** More files and `__init__.py` boilerplate compared to a flat layout. For a 3–4 day project this is a minor cost, mitigated by keeping each module small and focused.

---

## Kiro Artefacts

The repository must include the following Kiro artefacts as part of the deliverable:

### Steering Files (`.kiro/steering/`)

| File | Contents |
|---|---|
| `product.md` | Product purpose, target user, primary use case, success criteria |
| `tech.md` | Python version, tooling choice, linting/formatting, testing tools, typing expectations |
| `structure.md` | Folder structure, module boundaries, naming rules, test layout |
| `quality.md` | Code quality standards, error handling conventions, determinism requirements |

### Hooks (`.kiro/hooks/`)

At least 3 hooks must be configured:

| Hook | Trigger | Action |
|---|---|---|
| Run tests after task | `postTaskExecution` | `pytest tests/` |
| Lint check after file edit | `fileEdited` on `*.py` | `ruff check` |
| Warn on missing tests | `postTaskExecution` | Remind agent to add tests if none were written |

### Documentation Files

| File | Contents |
|---|---|
| `README.md` | Project overview, setup, CLI usage, test instructions, MCP setup, examples, assumptions |
| `DECISIONS.md` | Architecture decisions, tradeoffs, scope choices, deferred items |
| `KIRO_USAGE.md` | How the spec was used, steering files rationale, hooks rationale, MCP integration, where Kiro helped |

---

## Correctness Properties

The following properties guide testing. Property-based tests (e.g., Hypothesis) are a nice-to-have.

1. **Idempotence (Validator):** Running `validate` twice on the same dataset with the same `RuleSet` produces identical `ValidationResult` objects.
2. **Determinism (Reporter):** Identical inputs always produce identical report output (violations sorted by row index).
3. **Invariant (Reporter — JSON):** The `violation_count` field in the JSON report always equals `len(violations)`.
4. **Error condition (Rule_Loader):** Any rule file with an unknown `type` value always raises `PolicyDQError`.
5. **Threshold invariant:** When severity threshold is `error`, `warning`-only results always produce exit code `0`.
