import argparse
import html
import json
from pathlib import Path


def load_results(path):
    with Path(path).open(encoding="utf-8") as results_file:
        return json.load(results_file)


def build_html(results):
    functional = results["functional"]
    performance = results["performance"]
    quarantine = results["quarantine"]
    quarantine_rows = "\n".join(
        f"<tr><td>{html.escape(item.get('match', ''))}</td><td>{html.escape(item.get('reason', ''))}</td><td>{html.escape(item.get('ticket', ''))}</td></tr>"
        for item in quarantine
    )
    if not quarantine_rows:
        quarantine_rows = "<tr><td colspan=\"3\">No quarantined tests</td></tr>"
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>SDET Test Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; }}
    table {{ border-collapse: collapse; width: 100%; margin-bottom: 24px; }}
    th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    th {{ background: #f4f4f4; }}
  </style>
</head>
<body>
  <h1>SDET Test Report</h1>
  <h2>Functional</h2>
  <table>
    <tr><th>Tests</th><th>Failures</th><th>Errors</th><th>Skipped</th></tr>
    <tr><td>{functional.get('tests')}</td><td>{functional.get('failures')}</td><td>{functional.get('errors')}</td><td>{functional.get('skipped')}</td></tr>
  </table>
  <h2>Performance</h2>
  <table>
    <tr><th>p95</th><th>Average</th><th>Failed rate</th></tr>
    <tr><td>{performance.get('p95')}</td><td>{performance.get('avg')}</td><td>{performance.get('failed_rate')}</td></tr>
  </table>
  <h2>Quarantine</h2>
  <table>
    <tr><th>Test</th><th>Reason</th><th>Ticket</th></tr>
    {quarantine_rows}
  </table>
</body>
</html>
"""


def parse_args():
    parser = argparse.ArgumentParser(description="Generate static SDET HTML dashboard.")
    parser.add_argument("--input", default="reports/aggregated_results.json")
    parser.add_argument("--output", default="reports/sdet-dashboard.html")
    return parser.parse_args()


def main():
    args = parse_args()
    results = load_results(args.input)
    html_output = build_html(results)
    with Path(args.output).open("w", encoding="utf-8") as output_file:
        output_file.write(html_output)
    print(f"Dashboard saved: {args.output}")


if __name__ == "__main__":
    main()
