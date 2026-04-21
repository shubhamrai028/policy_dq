# Requirements Document

## Introduction

`policy_dq` is a Python data-quality tool that validates structured data files (CSV and JSON) against configurable business and data-quality policies. Rules can be loaded from local YAML/JSON files or fetched via MCP (Model Context Protocol). Validation results are reported to the console, as JSON, or as Markdown. The tool exposes a Python API and a CLI with two commands: `validate` and `summarize`.

---

## Glossary

- **Dataset**: A CSV or JSON file submitted for validation.
- **Rule**: A single validation constraint (required, type, regex, range, uniqueness, cross-field).
- **Rule_Set**: An ordered collection of Rules that applies to one Dataset.
- **Violation**: A record of a single failed Rule, including field name, row reference, and message.
- **Severity**: A level assigned to a Violation (e.g., `error`, `warning`) that determines exit behavior.
- **Report**: The structured output produced after all Rules have been evaluated.
- **Reporter**: The component that formats a Report for a specific output target (console, JSON, Markdown).
- **MCP_Client**: The component that retrieves Rule_Sets from a remote MCP server.
- **CLI**: The command-line interface exposing the `validate` and `summarize` commands.
- **Parser**: The component that reads a Dataset file and produces an in-memory record collection.
- **Python API**: The public programmatic interface to the validation pipeline, usable from tests and other modules independently of the CLI.

---

## Requirements

### Requirement 1: Dataset Parsing

**User Story:** As a data engineer, I want to load CSV and JSON datasets into a uniform in-memory structure, so that validation rules can be applied consistently regardless of file format.

#### Acceptance Criteria

1. WHEN a valid CSV file path is provided, THE Parser SHALL read the file and produce a list of row dictionaries keyed by column header.
2. WHEN a valid JSON file path is provided and the top-level value is an array, THE Parser SHALL produce a list of record dictionaries.
3. WHEN a valid JSON file path is provided and the top-level value is an object with a single array field, THE Parser SHALL unwrap that array and produce a list of record dictionaries.
4. IF a file path does not exist or cannot be read, THEN THE Parser SHALL raise a descriptive error identifying the missing path.
5. IF a file extension is not `.csv` or `.json`, THEN THE Parser SHALL raise a descriptive error stating the unsupported format.
6. IF a CSV file contains duplicate column headers, THEN THE Parser SHALL raise a descriptive error listing the duplicate names.
7. IF a JSON file is syntactically invalid, THEN THE Parser SHALL raise a descriptive error with the parse failure detail.

---

### Requirement 2: Rule Loading

**User Story:** As a data engineer, I want to load validation rules from a local YAML or JSON file, so that I can version-control and reuse rule definitions across datasets.

#### Acceptance Criteria

1. WHEN a local rule file path is provided, THE Rule_Loader SHALL parse the file and produce a Rule_Set.
2. THE Rule_Loader SHALL support rule types: `required`, `type`, `regex`, `range`, `unique`, and `cross_field`.
3. IF a rule file contains an unrecognised rule type, THEN THE Rule_Loader SHALL raise a descriptive error naming the unknown type.
4. IF a rule file is missing a required field (e.g., `field` or `type`), THEN THE Rule_Loader SHALL raise a descriptive error identifying the incomplete rule.
5. THE Rule_Loader SHALL support loading multiple rule files and merging the resulting Rule_Sets in the order provided.

---

### Requirement 3: MCP Rule Retrieval

**User Story:** As a data engineer, I want to fetch validation rules from an MCP server, so that centrally managed policies are applied without manual file distribution.

#### Acceptance Criteria

1. WHEN an MCP source identifier is provided, THE MCP_Client SHALL retrieve the corresponding Rule_Set from the MCP server.
2. WHEN the MCP server returns a valid rule payload, THE MCP_Client SHALL parse it into a Rule_Set using the same schema as local rule files.
3. IF the MCP server is unreachable, THEN THE MCP_Client SHALL raise a descriptive error including the server URL and the connection failure reason.
4. IF the MCP server returns an HTTP error status, THEN THE MCP_Client SHALL raise a descriptive error including the status code and response body.
5. WHERE an MCP timeout value is configured, THE MCP_Client SHALL apply that timeout to the connection and read phases of the request.
6. THE MCP integration SHALL fetch rules by sending an HTTP GET request to a remote endpoint and parsing the response as a Rule_Set.

---

### Requirement 4: Field Validation

**User Story:** As a data engineer, I want to validate individual fields against type, format, and presence rules, so that data quality issues are detected at the field level.

#### Acceptance Criteria

1. WHEN a `required` rule is evaluated and the field value is absent or empty, THE Validator SHALL produce a Violation for that row.
2. WHEN a `type` rule is evaluated, THE Validator SHALL check that the field value is coercible to the declared type (`string`, `integer`, `float`, `boolean`, `date`).
3. WHEN a `regex` rule is evaluated, THE Validator SHALL check that the field value matches the provided regular expression pattern (e.g., email format).
4. WHEN a `range` rule is evaluated, THE Validator SHALL check that the numeric field value falls within the declared `min` and `max` bounds inclusive (e.g., age between 18 and 99).
5. WHEN a `unique` rule is evaluated across the full Dataset, THE Validator SHALL produce a Violation for every row whose field value appears more than once (e.g., customer_id must be unique).
6. IF a field referenced by a rule does not exist in a row, THEN THE Validator SHALL produce a Violation noting the missing field unless the rule type is `required` (which already covers absence).

---

### Requirement 5: Cross-Field Validation

**User Story:** As a data engineer, I want to validate relationships between two fields in the same row, so that logical consistency constraints are enforced.

#### Acceptance Criteria

1. WHEN a `cross_field` rule is evaluated, THE Validator SHALL compare the values of two named fields within the same row using the declared operator (`eq`, `ne`, `lt`, `lte`, `gt`, `gte`) — for example, `end_date >= start_date`.
2. IF either field named in a `cross_field` rule is absent from a row, THEN THE Validator SHALL produce a Violation noting which field is missing.
3. THE Validator SHALL support numeric and lexicographic comparison for `cross_field` rules, selecting the comparison mode based on whether both values are coercible to float.

---

### Requirement 6: Severity Threshold and Exit Behavior

**User Story:** As a data engineer, I want the CLI to exit with a non-zero status code when validation failures exceed a configurable severity threshold, so that I can integrate the tool into CI pipelines.

#### Acceptance Criteria

1. WHEN the `validate` command completes, THE CLI SHALL exit with code `0` if no Violations at or above the configured severity threshold are found.
2. WHEN the `validate` command completes and one or more Violations at or above the configured severity threshold exist, THE CLI SHALL exit with code `1`.
3. THE system SHALL support at least two severity levels: `error` and `warning`.
4. THE default severity threshold SHALL be `error`, meaning only `error`-level Violations trigger a non-zero exit.
5. WHEN a severity threshold is configured, THE Reporter SHALL include severity information in all output formats.

---

### Requirement 7: Report Generation

**User Story:** As a data engineer, I want validation results formatted as console output, JSON, or Markdown, so that I can review results interactively or integrate them into pipelines.

#### Acceptance Criteria

1. WHEN the `console` output format is selected, THE Reporter SHALL print a human-readable summary including total rows checked, total violations, and a per-violation breakdown to stdout.
2. WHEN the `json` output format is selected, THE Reporter SHALL write a JSON object containing dataset metadata, summary counts, and the full list of Violations to the specified output directory.
3. WHEN the `markdown` output format is selected, THE Reporter SHALL write a Markdown document with a summary table and a violations table to the specified output directory.
4. IF an output directory is provided and does not exist, THEN THE Reporter SHALL raise a descriptive error before attempting to write.
5. THE Reporter SHALL include in every Report: dataset file name, rule source(s), total rows, violation count, and timestamp (ISO 8601).
6. WHEN zero Violations are found, THE Reporter SHALL produce a Report explicitly stating that the dataset passed all rules.
7. THE Reporter SHALL produce deterministic output — identical inputs SHALL always produce identical reports.

---

### Requirement 8: Python API

**User Story:** As a developer, I want a Python API that exposes the validation pipeline, so that I can use it from tests and other modules without going through the CLI.

#### Acceptance Criteria

1. THE Python API SHALL expose a `validate` function that accepts a dataset path, a list of rule sources, and optional configuration, and returns a `ValidationResult`.
2. THE Python API SHALL be importable and usable independently of the CLI layer.
3. ALL business logic SHALL reside in the API layer; the CLI SHALL only handle argument parsing and output dispatch.
4. THE Python API SHALL be fully type-hinted.

---

### Requirement 9: CLI — `validate` Command

**User Story:** As a data engineer, I want a `validate` CLI command, so that I can run data-quality checks from the terminal or a CI pipeline.

#### Acceptance Criteria

1. WHEN the `validate` command is invoked with an input file and at least one rule source, THE CLI SHALL execute the full validation pipeline and produce a Report.
2. THE CLI `validate` command SHALL accept the input file as a positional argument.
3. THE CLI `validate` command SHALL accept `--rules` as a path to a local rule file (repeatable for multiple files).
4. THE CLI `validate` command SHALL accept `--output-dir` as the path to the directory where JSON and Markdown reports are written.
5. THE CLI `validate` command SHALL accept an MCP source identifier as a rule source option.
6. IF the `validate` command is invoked without an input file or without any rule source, THEN THE CLI SHALL print a usage error and exit with a non-zero status code.
7. THE CLI SHALL exit with code `1` when Violations at or above the severity threshold are found, and `0` otherwise.

---

### Requirement 10: CLI — `summarize` Command

**User Story:** As a data engineer, I want a `summarize` CLI command, so that I can read and display a previously generated JSON report.

#### Acceptance Criteria

1. WHEN the `summarize` command is invoked with a path to a JSON report file, THE CLI SHALL print a human-readable summary of that report to stdout.
2. IF the report file cannot be read or is not valid JSON, THEN THE CLI SHALL print a descriptive error and exit with a non-zero status code.
3. THE CLI SHALL accept `--format` with values `console` or `json` (default: `console`) for the `summarize` command.
