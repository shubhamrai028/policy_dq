"""Reporters sub-package — exposes dispatch_report()."""

from __future__ import annotations

from pathlib import Path

from policy_dq import PolicyDQError
from policy_dq.models import ValidationResult
from policy_dq.reporters.console import report_console
from policy_dq.reporters.json_reporter import report_json
from policy_dq.reporters.markdown_reporter import report_markdown
from policy_dq.reporters.html_reporter import report_html


def dispatch_report(result, fmt, output_dir):
    """
    Behavior:
    - fmt controls console output ONLY
    - output_dir controls file outputs (JSON + Markdown)
    """

    # Console
    if fmt == "console":
        report_console(result)

    # Files
    if output_dir:
        out = Path(output_dir)
        if not out.exists():
            raise PolicyDQError(f"Output directory does not exist: '{output_dir}'.")

        report_json(result, output_dir)
        report_markdown(result, output_dir)
        report_html(result, output_dir)