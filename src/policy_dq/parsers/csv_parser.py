"""CSV parser."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from policy_dq import PolicyDQError


def parse_csv(path: str) -> list[dict]:
    """Read a CSV file and return a list of row dicts keyed by column header.

    Raises:
        PolicyDQError: If the file does not exist, cannot be read,
                       or contains duplicate column headers.
    """
    file = Path(path)
    if not file.exists():
        raise PolicyDQError(f"File not found: '{path}'.")

    try:
        with file.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)

            if reader.fieldnames is None:
                raise PolicyDQError(f"CSV file is empty or has no headers: '{path}'.")

            headers = list(reader.fieldnames)
            duplicates = sorted(h for h, n in Counter(headers).items() if n > 1)
            if duplicates:
                raise PolicyDQError(
                    f"Duplicate column headers in '{path}': {duplicates}."
                )

            return list(reader)

    except (OSError, UnicodeDecodeError) as exc:
        raise PolicyDQError(f"Cannot read file '{path}': {exc}") from exc
