"""Console reporter — prints a human-readable summary to stdout."""

from __future__ import annotations

from policy_dq.models import ValidationResult
from collections import Counter

def report_console(result: ValidationResult) -> None:
    field_counts = Counter(v.field for v in result.violations)

    print("\n=== 📊 Data Quality Report ===")
    print(f"Dataset     : {result.dataset_path}")
    print(f"Rules       : {', '.join(result.rule_sources)}")
    print(f"Rows        : {result.total_rows}")
    print(f"Violations  : {len(result.violations)}")
    print(f"Errors      : {result.error_count}")
    print(f"Warnings    : {result.warning_count}")
    print(f"Score       : {result.quality_score}%")
    print(f"Status      : {'PASSED ✅' if result.passed else 'FAILED ❌'}")
    print(f"Timestamp   : {result.timestamp}")

    if not result.violations:
        print("\n✓ Dataset passed all rules.")
        return

    print("\n--- 🔍 Top Fields ---")
    for field, count in field_counts.most_common():
        print(f"{field:<10} : {count}")

    print("\n--- 🚨 Violations ---")
    for v in result.violations:
        row_label = f"row {v.row_index + 1}"
        print(f"[{row_label}] {v.field} | {v.rule_type} | {v.severity} → {v.message}")