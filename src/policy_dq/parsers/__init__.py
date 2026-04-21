"""Parsers sub-package — exposes parse_file."""

from __future__ import annotations

from policy_dq import PolicyDQError  # noqa: F401


def parse_file(path: str) -> list[dict]:
    """Dispatch to csv or json parser based on file extension."""
    if path.endswith(".csv"):
        from policy_dq.parsers.csv_parser import parse_csv
        return parse_csv(path)
    elif path.endswith(".json"):
        from policy_dq.parsers.json_parser import parse_json
        return parse_json(path)
    else:
        raise PolicyDQError(f"Unsupported file format: '{path}'. Expected .csv or .json.")
