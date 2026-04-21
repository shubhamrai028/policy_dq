"""Shared data models for policy_dq."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal
from typing import List


SeverityLevel = Literal["error", "warning"]


@dataclass
class Rule:
    field: str
    rule_type: Literal["required", "type", "regex", "range", "unique", "cross_field"]
    params: dict[str, Any] = field(default_factory=dict)
    severity: SeverityLevel = "error"


@dataclass
class RuleSet:
    source: str
    rules: list[Rule] = field(default_factory=list)


@dataclass
class Violation:
    rule_type: str
    field: str
    row_index: int  # 0-based; -1 for dataset-level
    message: str
    severity: SeverityLevel = "error"


@dataclass
class ValidationResult:
    dataset_path: str
    rule_sources: list[str]
    total_rows: int
    violations: list
    timestamp: str
    passed: bool

    # ✅ ADD THESE HELPERS
    @property
    def error_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for v in self.violations if v.severity == "warning")

    @property
    def quality_score(self) -> float:
        if self.total_rows == 0:
            return 100.0
        affected_rows = len({v.row_index for v in self.violations})
        return round((1 - affected_rows / self.total_rows) * 100, 2)

@dataclass
class ValidationConfig:
    severity_threshold: SeverityLevel = "error"
    mcp_server_url: str | None = None
    mcp_policy_name: str | None = None 
    mcp_timeout: int = 10
