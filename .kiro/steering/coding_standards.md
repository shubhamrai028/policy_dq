# Coding Standards — policy_dq

## Python Style

- Follow PEP 8 for all code.
- Use `snake_case` for functions, variables, and module names.
- Use `PascalCase` for classes and dataclasses.
- Use `UPPER_SNAKE_CASE` for module-level constants.
- Maximum line length: 100 characters.
- Use `from __future__ import annotations` at the top of every module.

---

## Type Hints

- Every function must have type hints on all parameters and return values.
- Use built-in generics (`list[dict]`, `dict[str, Any]`) — not `List`, `Dict` from `typing`.
- Use `X | None` instead of `Optional[X]`.
- Dataclass fields must be typed.

---

## Error Handling

- All user-facing errors must be raised as `PolicyDQError`.
- Never raise bare `Exception` or `ValueError` from public functions.
- Error messages must be descriptive: include the file path, field name,
  index, or value that caused the problem.
- Wrap third-party exceptions (e.g., `json.JSONDecodeError`, `urllib.error.URLError`)
  and re-raise as `PolicyDQError` with context.

---

## CLI Layer (`cli.py`)

- `cli.py` must contain **no business logic**.
- Allowed in CLI: argument parsing, calling `api.validate()`, calling
  `reporters.dispatch_report()`, printing errors to stderr, returning exit codes.
- Not allowed in CLI: file parsing, rule loading, validation logic, report formatting.

---

## Validators

- Each validator must be a **pure function**: given the same inputs, it always
  returns the same output with no side effects.
- Validators must not perform any I/O (no file reads, no network calls, no printing).
- Each validator file must contain exactly one public validator function.
- Validator functions must not raise exceptions for data violations — they return
  `list[Violation]`. Only configuration errors (bad rule params) may raise.

---

## API Layer (`api.py`)

- `api.py` must not print to stdout or stderr.
- `api.py` must not write files.
- All output is returned as a `ValidationResult` object.

---

## Functions

- Keep functions small and single-responsibility.
- A function that does more than one thing should be split.
- Prefer explicit over implicit — avoid magic, dynamic dispatch beyond
  what is already in the validator map.

---

## Imports

- No circular imports. Dependency direction: `cli` → `api` → `validators/parsers/rules/reporters` → `models`.
- `models.py` must not import from any other project module.
- Use absolute imports throughout.
