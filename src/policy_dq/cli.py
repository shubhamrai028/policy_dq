"""CLI entry point — argument parsing only, no business logic."""

from __future__ import annotations

import argparse
import json
import sys

from policy_dq import PolicyDQError


def _cmd_validate(args: argparse.Namespace) -> int:
    from policy_dq.api import ValidationConfig, validate
    from policy_dq.reporters import dispatch_report

    # ✅ Allow either rules OR MCP
    if not args.rules and not args.mcp:
        print(
            "error: at least one --rules file or --mcp server URL must be provided.",
            file=sys.stderr,
        )
        return 1

    try:
        config = ValidationConfig(
            severity_threshold=args.severity_threshold,
            mcp_server_url=args.mcp_server_url,
            mcp_policy_name=args.mcp_policy,
        )
        result = validate(
            dataset_path=args.input_file,
            rule_sources=args.rules or [],
            config=config,
        )

        dispatch_report(
            result,
            fmt=args.format,
            output_dir=args.output_dir,
        )

        return 0 if result.passed else 1

    except PolicyDQError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _cmd_summarize(args: argparse.Namespace) -> int:
    from policy_dq.reporters import dispatch_report
    from policy_dq.models import ValidationResult, Violation

    try:
        with open(args.report, encoding="utf-8") as f:
            raw = json.load(f)

        violations = [Violation(**v) for v in raw.get("violations", [])]

        result = ValidationResult(
            dataset_path=raw.get("dataset_path", ""),
            rule_sources=raw.get("rule_sources", []),
            total_rows=raw.get("total_rows", 0),
            violations=violations,
            timestamp=raw.get("timestamp", ""),
            passed=raw.get("passed", True),
        )

        dispatch_report(result, fmt=args.format, output_dir=None)
        return 0

    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"error: cannot read report '{args.report}': {exc}", file=sys.stderr)
        return 1


def main() -> None:
    parser = argparse.ArgumentParser(prog="policy-dq")
    sub = parser.add_subparsers(dest="command", required=True)

    # validate
    val = sub.add_parser("validate", help="Validate a dataset against rules.")
    val.add_argument("input_file", help="Path to CSV or JSON dataset.")
    val.add_argument("--rules", action="append", metavar="FILE", help="Local rule file (repeatable).")
    val.add_argument("--mcp", metavar="URL", help="MCP server base URL.")
    val.add_argument("--output-dir", dest="output_dir", help="Directory for JSON/Markdown reports.")
    val.add_argument("--format", default="console", choices=["console", "json", "markdown"])
    val.add_argument("--severity-threshold", default="error", choices=["error", "warning"])
    val.add_argument("--mcp-server-url", help="MCP server base URL")
    val.add_argument("--mcp-policy", help="MCP policy name")

    # summarize
    summ = sub.add_parser("summarize", help="Display a previously generated JSON report.")
    summ.add_argument("report", help="Path to report.json.")
    summ.add_argument("--format", default="console", choices=["console", "json"])

    args = parser.parse_args()

    if args.command == "validate":
        sys.exit(_cmd_validate(args))
    elif args.command == "summarize":
        sys.exit(_cmd_summarize(args))


if __name__ == "__main__":
    main()