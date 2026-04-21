# 📊 Data Quality Report

## 🟢 Summary

- Dataset: `sample_data/sample.csv`
- Rows: 4
- Violations: 1
- Errors: 1
- Warnings: 0
- Score: **75.0%**
- Status: FAILED ❌
- Timestamp: 2026-04-21T08:21:15.604604+00:00

## 📈 Severity Breakdown

| Severity | Count |
|----------|------|
| Error    | 1 |
| Warning  | 0 |

## 🔍 Field Issues

| Field | Count |
|-------|------|
| email | 1 |

## 🚨 Violations

| Row | Field | Rule | Severity | Message |
|-----|------|------|----------|----------|
| 3 | email | regex | error | Field 'email' value 'invalid-email' does not match pattern '^[^@]+@[^@]+\.[^@]+$'. |