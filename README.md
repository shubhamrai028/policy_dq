# policy_dq

A Python-based, policy-driven data quality validator for structured datasets.

---

## 1. Project Overview

`policy_dq` validates CSV and JSON datasets against configurable business and
data-quality rules. Rules are defined in local YAML/JSON files or fetched from
a remote MCP endpoint. Validation results are reported to the console, written
as JSON, or rendered as Markdown.

**Problem it solves:**
Data pipelines often ingest files with missing fields, incorrect types,
out-of-range values, or broken cross-field relationships. `policy_dq`
catches these issues early — before data reaches downstream systems —
using a declarative, rule-based approach.

**Key capabilities:**
- Validate CSV and JSON datasets with a single command
- Six rule types: required, type, regex, range, unique, cross-field
- Three output formats: console, JSON, Markdown
- Configurable severity threshold
- MCP support (remote rule fetching)
- Clean Python API (usable without CLI)

---

## Quick Start

```bash
python -m policy_dq.cli validate sample_data/sample.csv --rules sample_rules/sample.yaml
```

---

## 2. Architecture Overview

The system follows a pipeline architecture, where data flows through
independent, modular components.

```
CLI (cli.py)
    │  argument parsing only
    ▼
Python API (api.py)
    │  orchestration — no I/O, no printing
    ├──▶ Parsers       dataset file → list[dict]
    ├──▶ Rule Loader   rule file → RuleSet
    ├──▶ Validators    list[dict] + RuleSet → ValidationResult
    └──▶ Reporters     ValidationResult → console / JSON / Markdown
```

| Layer | Responsibility |
|---|---|
| CLI | Argument parsing, calls API, handles exit codes |
| API | Orchestrates full validation pipeline |
| Parsers | Read CSV/JSON → list[dict] |
| Rule Loader | Load + validate rule definitions |
| Validators | Apply rules → produce violations |
| Reporters | Generate output (console/files) |
| MCP Client | Fetch rules from remote server |

---

## 3. Features

- Rule-based validation — rules defined as YAML/JSON
- Six validators — required, type, regex, range, unique, cross-field
- Severity levels — `error` and `warning`
- Multiple outputs — console, `report.json`, `report.md`
- Deterministic results — sorted violations
- Modular architecture — easy to extend
- Spec-driven development — built using Kiro

---

## 4. Installation & Setup

Requirements: Python 3.11+

```bash
# Create virtual environment
python -m venv venv

# Activate
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -e .

# Set PYTHONPATH (required for src layout)
set PYTHONPATH=src           # Windows
# export PYTHONPATH=src      # Mac/Linux
```

---

## 5. Usage

### Validate dataset

```bash
python -m policy_dq.cli validate <input-file> --rules <rules-file>
```

### Examples

```bash
# Console output
python -m policy_dq.cli validate sample_data/sample.csv --rules sample_rules/sample.yaml

# Generate reports
python -m policy_dq.cli validate sample_data/sample.csv --rules sample_rules/sample.yaml --output-dir reports

# Use warning threshold
python -m policy_dq.cli validate sample_data/sample.csv --rules sample_rules/sample.yaml --severity-threshold warning
```

### Summarize report

```bash
python -m policy_dq.cli summarize reports/report.json
```

### Exit Codes

| Code | Meaning |
|---|---|
| `0` | Passed (no violations at threshold) |
| `1` | Failed or error occurred |

---

## 6. Example Input & Output

### Sample CSV

```
id,name,age,email
1,Alice,25,alice@example.com
2,Bob,17,bob@example.com
3,Charlie,30,invalid-email
3,David,40,david@example.com
```

### Sample Rules (YAML)

```yaml
rules:
  - field: id
    type: unique

  - field: age
    type: range
    min: 18
    max: 99

  - field: email
    type: regex
    pattern: '^[^@]+@[^@]+\.[^@]+'
```

### Console Output

```
=== Data Quality Report ===
Dataset     : sample_data/sample.csv
Rules       : sample_rules/sample.yaml
Rows        : 4
Violations  : 4
Status      : FAILED

[row 2] age | range | error → Field 'age' value 17.0 is out of range [18.0, 99.0].
[row 3] email | regex | error → Field 'email' value 'invalid-email' does not match pattern.
[row 3] id | unique | error → Field 'id' value '3' is not unique (appears 2 times).
[row 4] id | unique | error → Field 'id' value '3' is not unique (appears 2 times).
```

---

## 7. Project Structure

```
.
├── src/policy_dq/
│   ├── api.py
│   ├── cli.py
│   ├── models.py
│   ├── parsers/
│   ├── validators/
│   ├── reporters/
│   ├── rules/
│   └── mcp/
├── tests/
├── sample_data/
├── sample_rules/
├── .kiro/
├── README.md
├── DECISIONS.md
└── pyproject.toml
```

---

## 8. Testing

```bash
python -m pytest
```

Covers:

- Parsers (CSV + JSON)
- Rule loader validation
- Validators (edge cases)
- Integration flow

---

## 9. Design Principles

- **Separation of concerns** — no logic in CLI, no I/O in validators
- **Modularity** — easy to extend
- **Testability** — pure functions
- **Determinism** — consistent output

---

## 10. MCP Integration

MCP (Model Context Protocol) allows fetching rule definitions from a remote server.

- Rules are retrieved via HTTP
- Parsed using the same loader as local rules
- Treated as an additional rule source

---

## 11. Future Improvements

- CI/CD pipeline
- Performance optimization for large datasets
- Full MCP server integration
- Config file support

---

## 12. Assumptions & Limitations

- CSV must have headers
- JSON must be array or object with one array field
- Limited type support (string, int, float, boolean)
- No authentication for MCP (v1)
