# Implementation Tasks

Phased over 3–4 days. Each phase is independently runnable and testable.

---

## Phase 1 — Foundation (Day 1)

- [ ] 1.1 Initialise project structure
  - Create `src/policy_dq/` package with `__init__.py`
  - Create sub-packages: `parsers/`, `validators/`, `reporters/`, `rules/`, `mcp/` each with `__init__.py`
  - Create `tests/unit/` and `tests/integration/` directories with `__init__.py`
  - Create `sample_data/` and `sample_rules/` directories
  - Create `pyproject.toml` with project metadata, entry point `policy-dq = "policy_dq.cli:main"`, and dev dependencies (`pytest`, `pyyaml`, `ruff`)
  - Create placeholder `README.md`, `DECISIONS.md`, `KIRO_USAGE.md`

- [ ] 1.2 Implement `models.py`
  - `SeverityLevel` literal type (`"error"`, `"warning"`)
  - `Rule` dataclass: `field`, `rule_type`, `params`, `severity`
  - `RuleSet` dataclass: `source`, `rules`
  - `Violation` dataclass: `rule_type`, `field`, `row_index`, `message`, `severity`
  - `ValidationResult` dataclass: `dataset_path`, `rule_sources`, `total_rows`, `violations`, `timestamp`, `passed`
  - `PolicyDQError` exception class
  - Full type hints throughout

- [ ] 1.3 Implement `parsers/`
  - `csv_parser.py`: `parse_csv(path)` using `csv.DictReader`; raise `PolicyDQError` on duplicate headers
  - `json_parser.py`: `parse_json(path)` handling top-level array and single-key object wrapping
  - `parsers/__init__.py`: expose `parse_file(path)` dispatcher

- [ ] 1.4 Write unit tests for `parsers/` (`tests/unit/test_parsers.py`)
  - Valid CSV → correct list of dicts
  - Valid JSON array → correct list of dicts
  - Valid JSON object with single array field → unwrapped correctly
  - Missing file → `PolicyDQError`
  - Unsupported extension → `PolicyDQError`
  - Duplicate CSV headers → `PolicyDQError`
  - Malformed JSON → `PolicyDQError`

- [ ] 1.5 Implement `rules/loader.py`
  - `load_rule_file(path)` supporting YAML and JSON rule files
  - `load_rule_set_from_dict(data, source)` internal helper (reused by MCP client)
  - `merge_rule_sets(sets)` concatenation helper
  - Validate required rule fields; raise `PolicyDQError` on unknown type or missing field

- [ ] 1.6 Write unit tests for `rules/` (`tests/unit/test_rules.py`)
  - Load valid YAML rule file → correct `RuleSet`
  - Load valid JSON rule file → correct `RuleSet`
  - Unknown rule type → `PolicyDQError`
  - Missing `field` key → `PolicyDQError`
  - `merge_rule_sets` preserves order and all rules

---

## Phase 2 — Validation Engine (Day 2)

- [ ] 2.1 Implement `validators/`
  - `required.py`: `check_required(row, rule, idx) -> Violation | None`
  - `type_check.py`: `check_type(row, rule, idx) -> Violation | None` — supports `string`, `integer`, `float`, `boolean`, `date`
  - `regex_check.py`: `check_regex(row, rule, idx) -> Violation | None`
  - `range_check.py`: `check_range(row, rule, idx) -> Violation | None` — inclusive bounds
  - `unique_check.py`: `check_unique(dataset, rule) -> list[Violation]` — full dataset pass
  - `cross_field.py`: `check_cross_field(row, rule, idx) -> Violation | None` — supports `eq`, `ne`, `lt`, `lte`, `gt`, `gte`; numeric and lexicographic modes
  - `validators/__init__.py`: expose `validate(dataset, rule_set, dataset_path, severity_threshold) -> ValidationResult`; sort violations by row index

- [ ] 2.2 Write unit tests for each validator (`tests/unit/test_validators.py`)
  - `required`: missing field → violation; present field → no violation
  - `type`: valid and invalid values for each supported type (`string`, `integer`, `float`, `boolean`, `date`)
  - `regex`: matching value → no violation; non-matching → violation
  - `range`: in-range → no violation; below min → violation; above max → violation (inclusive bounds)
  - `unique`: all unique → no violations; duplicate values → violation per duplicate row
  - `cross_field`: each operator (`eq`, `ne`, `lt`, `lte`, `gt`, `gte`) — passing and failing cases
  - `cross_field`: missing field → violation with clear message
  - Violations are sorted by row index (deterministic ordering)
  - Severity threshold: `warning`-only violations with threshold `error` → `passed = True`

---

## Phase 3 — Reporting and CLI (Day 3)

- [ ] 3.1 Implement `reporters/`
  - `console.py`: `report_console(result)` — prints header and per-violation lines to stdout
  - `json_reporter.py`: `report_json(result, output_dir)` — serialises `ValidationResult` to `report.json` in `output_dir`
  - `markdown_reporter.py`: `report_markdown(result, output_dir)` — writes `report.md` with summary table and violations table
  - `reporters/__init__.py`: expose `dispatch_report(result, fmt, output_dir)` — always writes JSON + Markdown when `output_dir` is provided; raises `PolicyDQError` if `output_dir` does not exist

- [ ] 3.2 Write unit tests for `reporters/` (`tests/unit/test_reporters.py`)
  - Console output contains dataset name, row count, violation count
  - JSON report is valid JSON; `violation_count` equals `len(violations)`
  - Markdown report contains summary table and violations table
  - Zero violations → report states dataset passed
  - Missing output directory → `PolicyDQError`
  - Identical inputs produce identical output (determinism)

- [ ] 3.3 Implement `cli.py`
  - `main()` entry point with `argparse` subcommands; no business logic
  - `validate` subcommand: positional `<input-file>`, `--rules` (repeatable), `--mcp`, `--output-dir`, `--severity-threshold`
  - `summarize` subcommand: positional `<report.json>`, `--format`
  - Delegate to Python API (`validators.validate`, `reporters.dispatch_report`)
  - Exit code `0` for pass, `1` for violations at threshold or errors

- [ ] 3.4 Write unit tests for `cli.py` (`tests/unit/test_cli.py`)
  - `validate` missing input file → non-zero exit, usage message
  - `validate` missing rule source → non-zero exit, usage message
  - `summarize` with invalid JSON report → non-zero exit, error message

- [ ] 3.5 Add sample data and sample rules
  - `sample_data/valid_customers.csv` — clean dataset that passes all rules
  - `sample_data/invalid_customers.csv` — dataset with known violations (missing required field, bad email, out-of-range age, duplicate customer_id)
  - `sample_data/valid_orders.json` — clean JSON dataset
  - `sample_rules/customers.yaml` — rules for customers dataset (required, regex, range, unique)
  - `sample_rules/orders.yaml` — rules for orders dataset (required, type, cross_field)
  - `sample_rules/mcp_example.yaml` — example of the rule payload format returned by an MCP endpoint

---

## Phase 4 — MCP Integration, Kiro Artefacts, and Documentation (Day 4)

- [ ] 4.1 Implement `mcp/client.py`
  - `fetch_rule_set(server_url, policy_name, timeout=10)` using `urllib`
  - GET `{server_url}/policies/{policy_name}` with `Accept: application/json`
  - Parse response body via `rules.loader.load_rule_set_from_dict`
  - Raise `PolicyDQError` on connection error or non-2xx status

- [ ] 4.2 Write unit tests for `mcp/` (`tests/unit/test_mcp.py`)
  - Successful fetch → correct `RuleSet` (use `unittest.mock` to mock `urllib`)
  - Unreachable server → `PolicyDQError` with URL in message
  - HTTP 404 response → `PolicyDQError` with status code in message

- [ ] 4.3 Wire `--mcp` flag into `cli.py`
  - Parse `--mcp POLICY` argument
  - Call `mcp.client.fetch_rule_set` and append result to rule set list before merge

- [ ] 4.4 Write integration tests (`tests/integration/`)
  - `test_validate_valid.py`: CLI `validate` with valid CSV + local rules → exit code 0, correct console output
  - `test_validate_invalid.py`: CLI `validate` with invalid CSV + local rules → exit code 1, violations in output
  - `test_reports.py`: CLI `validate` with `--output-dir` → `report.json` and `report.md` written correctly
  - `test_json_report.py`: JSON report structure is valid and complete
  - `test_markdown_report.py`: Markdown report contains expected sections
  - `test_rules_loading.py`: loading rules from local YAML file works end-to-end
  - `test_mcp_flow.py`: mocked MCP-backed rule loading works end-to-end (use `unittest.mock`)

- [ ] 4.5 Create Kiro steering files (`.kiro/steering/`)
  - `product.md`: product purpose, target user, primary use case, success criteria
  - `tech.md`: Python version, tooling choice (uv/poetry/pip), linting (`ruff`), testing (`pytest`), typing expectations
  - `structure.md`: folder structure, module boundaries, naming rules, test layout expectations
  - `quality.md`: code quality standards, error handling conventions, determinism requirements, separation of concerns

- [ ] 4.6 Create Kiro hooks (`.kiro/hooks/`)
  - `run-tests.json`: `postTaskExecution` → run `pytest tests/` after each task completes
  - `lint-on-save.json`: `fileEdited` on `*.py` → run `ruff check` on edited file
  - `remind-tests.json`: `postTaskExecution` → remind agent to add tests if implementation task has no corresponding test

- [ ] 4.7 Write documentation
  - `README.md`: project overview, setup instructions, CLI usage with examples, how to run tests, MCP setup and configuration, assumptions and limitations
  - `DECISIONS.md`: sub-package vs flat layout tradeoff, `urllib` vs `requests`, severity threshold design, scope choices, deferred items
  - `KIRO_USAGE.md`: how the feature spec was used, steering files created and why, hooks created and why, MCP integration approach, where Kiro accelerated development, where Kiro output was corrected
