# Validation Rules Steering — policy_dq

## Rule Structure

Every rule must be a dictionary with the following fields:

| Field | Required | Description |
|---|---|---|
| `field` | Yes (most types) | The dataset column this rule applies to |
| `type` | Yes | The rule type (see supported types below) |
| `severity` | No | `error` (default) or `warning` |
| additional params | Varies | Type-specific fields (see per-type requirements) |

---

## Supported Rule Types

### `required`
Field must exist in the row and must not be empty or whitespace-only.

Required params: none beyond `field`.

```yaml
- field: email
  type: required
```

---

### `type`
Field value must be coercible to the declared `data_type`.

Supported values for `data_type`: `string`, `integer`, `float`, `boolean`.

```yaml
- field: age
  type: type
  data_type: integer
```

---

### `regex`
Field value must fully match the declared `pattern`.

```yaml
- field: email
  type: regex
  pattern: "^[\\w.+-]+@[\\w-]+\\.[\\w.]+$"
```

---

### `range`
Numeric field value must fall within `[min, max]` inclusive.
Both `min` and `max` are required. `min` must not exceed `max`.

```yaml
- field: age
  type: range
  min: 18
  max: 99
```

---

### `unique`
Field values must be unique across the entire dataset.
Violations are produced for every row that contains a duplicate value.

```yaml
- field: customer_id
  type: unique
```

---

### `cross_field`
Compares the value of `field` against `compare_to` using `operator`.

Supported operators: `eq`, `ne`, `lt`, `lte`, `gt`, `gte`.

Comparison is numeric if both values are coercible to float; otherwise lexicographic.

```yaml
- field: start_date
  type: cross_field
  operator: lte
  compare_to: end_date
```

---

## Validation Behaviour

- Rules are evaluated in the order they appear in the rule file.
- Each rule produces zero or more `Violation` objects.
- A missing field is only reported by the `required` validator.
  All other validators skip rows where the field is absent.
- Violations include: `field`, `rule_type`, `row_index` (0-based), `message`, `severity`.
- `row_index` is `-1` for dataset-level violations (not currently used).
- Violations are sorted by `row_index` for deterministic output.

---

## Severity Handling

- Each rule carries a `severity`: `error` (default) or `warning`.
- The CLI accepts `--severity-threshold` (`error` or `warning`, default `error`).
- `passed = True` when no violation has a severity at or above the threshold.
- With threshold `error`: warning-only results still produce `passed = True`.
- With threshold `warning`: any violation causes `passed = False`.
- Severity is included in all report formats (console, JSON, Markdown).

---

## Rule File Format

Rule files may be YAML (`.yaml`, `.yml`) or JSON (`.json`).
The top-level key must be `rules` and its value must be a list.

```yaml
rules:
  - field: customer_id
    type: required
    severity: error

  - field: age
    type: range
    min: 18
    max: 99
    severity: warning
```

Multiple rule files may be provided; they are merged in the order given.
MCP-sourced rules are appended after all local rule files.
