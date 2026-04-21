"""JSON reporter — writes report.json to output_dir."""

from __future__ import annotations

import json
from pathlib import Path

from policy_dq import PolicyDQError
from policy_dq.models import ValidationResult


def report_json(result: ValidationResult, output_dir: str) -> None:
    """Serialise ValidationResult to report.json inside output_dir."""

    if not output_dir:
        raise PolicyDQError("Output directory must be provided for JSON report.")

    out_dir = Path(output_dir)

    if not out_dir.exists():
        raise PolicyDQError(f"Output directory does not exist: '{output_dir}'.")

    payload = {
        "dataset_path": result.dataset_path,
        "rule_sources": result.rule_sources,
        "total_rows": result.total_rows,
        "violation_count": len(result.violations),
        "error_count": result.error_count,
        "warning_count": result.warning_count,
        "quality_score": result.quality_score,
        "passed": result.passed,
        "timestamp": result.timestamp,
        "violations": [
            {
                "row_index": v.row_index + 1,
                "field": v.field,
                "rule_type": v.rule_type,
                "severity": v.severity,
                "message": v.message,
            }
            for v in result.violations
        ],
    }

    out_path = out_dir / "report.json"

    try:
        out_path.write_text(
            json.dumps(payload, indent=2, sort_keys=True),
            encoding="utf-8",
        )
    except OSError as exc:
        raise PolicyDQError(f"Failed to write JSON report: {exc}") from exc