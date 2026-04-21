from collections import Counter
from pathlib import Path
from policy_dq.models import ValidationResult

def report_markdown(result: ValidationResult, output_dir: str) -> None:
    field_counts = Counter(v.field for v in result.violations)

    lines = [
        "# 📊 Data Quality Report",
        "",
        "## 🟢 Summary",
        "",
        f"- Dataset: `{result.dataset_path}`",
        f"- Rows: {result.total_rows}",
        f"- Violations: {len(result.violations)}",
        f"- Errors: {result.error_count}",
        f"- Warnings: {result.warning_count}",
        f"- Score: **{result.quality_score}%**",
        f"- Status: {'PASSED ✅' if result.passed else 'FAILED ❌'}",
        f"- Timestamp: {result.timestamp}",
        "",
        "## 📈 Severity Breakdown",
        "",
        "| Severity | Count |",
        "|----------|------|",
        f"| Error    | {result.error_count} |",
        f"| Warning  | {result.warning_count} |",
        "",
        "## 🔍 Field Issues",
        "",
        "| Field | Count |",
        "|-------|------|",
    ]

    for f, c in field_counts.items():
        lines.append(f"| {f} | {c} |")

    lines += [
        "",
        "## 🚨 Violations",
        "",
        "| Row | Field | Rule | Severity | Message |",
        "|-----|------|------|----------|----------|",
    ]

    for v in result.violations:
        lines.append(
            f"| {v.row_index+1} | {v.field} | {v.rule_type} | {v.severity} | {v.message} |"
        )

    Path(output_dir, "report.md").write_text("\n".join(lines), encoding="utf-8")