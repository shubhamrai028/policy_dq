"""JSON parser."""

from __future__ import annotations

import json
from pathlib import Path

from policy_dq import PolicyDQError


def parse_json(path: str) -> list[dict]:
    """Read a JSON file and return a list of record dicts.

    Supports:
      - Top-level array:                  [{...}, {...}]
      - Object with a single array field: {"records": [{...}, {...}]}

    Raises:
        PolicyDQError: If the file does not exist, is invalid JSON,
                       or has an unsupported structure.
    """
    file = Path(path)
    if not file.exists():
        raise PolicyDQError(f"File not found: '{path}'.")

    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise PolicyDQError(f"Invalid JSON in '{path}': {exc}") from exc
    except (OSError, UnicodeDecodeError) as exc:
        raise PolicyDQError(f"Cannot read file '{path}': {exc}") from exc

    if isinstance(data, list):
        return _validate_records(data, path)

    if isinstance(data, dict):
        array_fields = [k for k, v in data.items() if isinstance(v, list)]
        if len(array_fields) == 1:
            return _validate_records(data[array_fields[0]], path)
        raise PolicyDQError(
            f"Unsupported JSON structure in '{path}': expected a top-level array "
            f"or an object with exactly one array field, "
            f"found {len(array_fields)} array field(s)."
        )

    raise PolicyDQError(
        f"Unsupported JSON structure in '{path}': "
        f"expected an array or object, got {type(data).__name__}."
    )


def _validate_records(records: list, path: str) -> list[dict]:
    """Ensure every element in the list is a dict."""
    for idx, item in enumerate(records):
        if not isinstance(item, dict):
            raise PolicyDQError(
                f"Invalid JSON in '{path}': expected all elements to be objects, "
                f"but element at index {idx} is {type(item).__name__}."
            )
    return records
