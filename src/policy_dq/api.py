"""Python API — orchestrates the full validation pipeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from policy_dq import PolicyDQError
from policy_dq.models import SeverityLevel, ValidationResult
from policy_dq.parsers.csv_parser import parse_csv
from policy_dq.parsers.json_parser import parse_json
from policy_dq.rules.loader import load_rule_file, merge_rule_sets
from policy_dq.validators import validate as run_validation
from policy_dq.mcp.client import fetch_rule_set


@dataclass
class ValidationConfig:
    severity_threshold: SeverityLevel = "error"
    mcp_server_url: str | None = None
    mcp_policy_name: str | None = None
    mcp_timeout: int = 10


def _parse_dataset(dataset_path: str) -> list[dict]:
    """Detect file type and parse dataset."""
    path = Path(dataset_path)

    if not path.exists():
        raise PolicyDQError(f"Dataset file not found: '{dataset_path}'.")

    if path.suffix == ".csv":
        return parse_csv(dataset_path)

    if path.suffix == ".json":
        return parse_json(dataset_path)

    raise PolicyDQError(
        f"Unsupported dataset format '{path.suffix}'. Only .csv and .json are supported."
    )


def validate(
    dataset_path: str,
    rule_sources: list[str],
    config: ValidationConfig | None = None,
) -> ValidationResult:
    """Validate a dataset against rule sources (local + MCP)."""

    cfg = config or ValidationConfig()

    if not rule_sources and not cfg.mcp_server_url:
        raise PolicyDQError("At least one rule source (local or MCP) must be provided.")

    # Step 1: Parse dataset
    records = _parse_dataset(dataset_path)

    # Step 2: Load local rule sets
    rule_sets = [load_rule_file(src) for src in rule_sources]

    # Step 3: Load MCP rule set (if configured)
    if cfg.mcp_server_url:
        if not cfg.mcp_policy_name:
            raise PolicyDQError("mcp_policy_name must be provided when using MCP.")

        mcp_rules = fetch_rule_set(
            server_url=cfg.mcp_server_url,
            policy_name=cfg.mcp_policy_name,
            timeout=cfg.mcp_timeout,
        )
        rule_sets.append(mcp_rules)

    # Step 4: Merge rule sets
    merged_rule_set = merge_rule_sets(rule_sets)

    # Step 5: Run validation
    result = run_validation(
        records=records,
        rule_set=merged_rule_set,
        dataset_path=dataset_path,
        severity_threshold=cfg.severity_threshold,
    )

    return result