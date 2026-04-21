from pathlib import Path
from collections import Counter
from policy_dq.models import ValidationResult


def report_html(result: ValidationResult, output_dir: str) -> None:
    field_counts = Counter(v.field for v in result.violations)

    total = result.total_rows

    error_rows = len({v.row_index for v in result.violations if v.severity == "error"})
    warning_rows = len({v.row_index for v in result.violations if v.severity == "warning"})
    affected_rows = len({v.row_index for v in result.violations})

    clean_rows = total - affected_rows

    # ✅ Chart logic (correct distribution)
    if total == 0:
        labels = ["No Data"]
        data = [1]
        colors = ["#95a5a6"]

    elif clean_rows == total:
        labels = ["Clean"]
        data = [1]
        colors = ["#2ecc71"]

    elif error_rows == total:
        labels = ["Errors"]
        data = [1]
        colors = ["#e74c3c"]

    else:
        labels = ["Clean", "Errors", "Warnings"]
        data = [clean_rows, error_rows, warning_rows]
        colors = ["#2ecc71", "#e74c3c", "#f39c12"]

    # ✅ Score color
    if result.quality_score == 100:
        score_color = "#2ecc71"
    elif result.quality_score > 70:
        score_color = "#e67e22"
    else:
        score_color = "#e74c3c"

    html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Data Quality Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

    <style>
        body {{
            font-family: 'Segoe UI', Arial;
            margin: 0;
            background: #f5f7fb;
        }}

        .container {{
            max-width: 1100px;
            margin: auto;
            padding: 20px;
        }}

        h1 {{
            margin-bottom: 20px;
        }}

        .grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 15px;
            margin-bottom: 25px;
        }}

        .card {{
            background: white;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.05);
            text-align: center;
        }}

        .status {{
            font-weight: bold;
            color: {"#2ecc71" if result.passed else "#e74c3c"};
        }}

        .big {{
            font-size: 22px;
            font-weight: bold;
        }}

        .chart-container {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 6px rgba(0,0,0,0.05);
            margin-bottom: 25px;
            display: flex;
            flex-direction: column;
            align-items: center;
        }}

        canvas {{
            max-width: 280px !important;
            max-height: 280px !important;
        }}

        .perfect {{
            margin-top: 10px;
            color: #2ecc71;
            font-weight: bold;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 2px 6px rgba(0,0,0,0.05);
        }}

        th, td {{
            padding: 10px;
            border-bottom: 1px solid #eee;
            text-align: left;
        }}

        th {{
            background: #fafafa;
        }}

        tr:hover {{
            background: #f9f9f9;
        }}

        .badge-error {{
            color: white;
            background: #e74c3c;
            padding: 4px 8px;
            border-radius: 6px;
        }}

        .badge-warning {{
            color: white;
            background: #f39c12;
            padding: 4px 8px;
            border-radius: 6px;
        }}
    </style>
</head>

<body>

<div class="container">

    <h1>📊 Data Quality Dashboard</h1>

    <!-- Summary Cards -->
    <div class="grid">
        <div class="card">
            <div>Status</div>
            <div class="big status">
                {"PASSED" if result.passed else "FAILED"}
            </div>
        </div>

        <div class="card">
            <div>Score</div>
            <div class="big" style="color:{score_color}">
                {result.quality_score}%
            </div>
        </div>

        <div class="card">
            <div>Rows</div>
            <div class="big">{result.total_rows}</div>
        </div>

        <div class="card">
            <div>Violations</div>
            <div class="big">{len(result.violations)}</div>
        </div>
    </div>

    <!-- Chart -->
    <div class="chart-container">
        <canvas id="chart"></canvas>
        {"<div class='perfect'>✅ Perfect dataset — no issues found</div>" if clean_rows == total else ""}
    </div>

    <!-- Field Issues -->
    <h2>🔍 Field Issues</h2>
    <table>
        <tr><th>Field</th><th>Count</th></tr>
        {''.join(f"<tr><td>{f}</td><td>{c}</td></tr>" for f, c in field_counts.items())}
    </table>

    <br>

    <!-- Violations -->
    <h2>🚨 Violations</h2>
    <table>
        <tr>
            <th>Row</th>
            <th>Field</th>
            <th>Rule</th>
            <th>Severity</th>
            <th>Message</th>
        </tr>

        {''.join(
            f"<tr>"
            f"<td>{v.row_index}</td>"
            f"<td>{v.field}</td>"
            f"<td>{v.rule_type}</td>"
            f"<td>{'<span class=\"badge-error\">🔴 Error</span>' if v.severity=='error' else '<span class=\"badge-warning\">🟡 Warning</span>'}</td>"
            f"<td>{v.message}</td>"
            f"</tr>"
            for v in result.violations
        )}
    </table>

</div>

<script>
new Chart(document.getElementById('chart'), {{
    type: 'doughnut',
    data: {{
        labels: {labels},
        datasets: [{{
            data: {data},
            backgroundColor: {colors}
        }}]
    }},
    options: {{
        plugins: {{
            legend: {{
                position: 'bottom'
            }}
        }}
    }}
}});
</script>

</body>
</html>
"""

    Path(output_dir, "report.html").write_text(html, encoding="utf-8")