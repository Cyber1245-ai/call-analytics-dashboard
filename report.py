#!/usr/bin/env python3
"""
call-analytics-dashboard
Generate call analytics reports from local CSV files or the Telnyx CDR API.

Usage:
    python report.py --input call_log.csv --output report.html
    python report.py --live --from 2025-01-01 --to 2025-01-31
    python report.py --input call_log.csv --format json --output stats.json
"""

import os
import json
import argparse
import tempfile
from datetime import datetime
from parser import parse_csv, parse_telnyx_cdr
from stats import compute_summary, calls_by_day, calls_by_hour
from charts import plot_calls_by_day, plot_status_breakdown, plot_calls_by_hour


def generate_html_report(summary: dict, chart_paths: dict, output_path: str):
    """Generate a self-contained HTML report."""
    import base64

    def img_tag(path: str) -> str:
        if not path or not os.path.exists(path):
            return ""
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f'<img src="data:image/png;base64,{data}" style="max-width:100%;margin:16px 0;">'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Call Analytics Report</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
         max-width: 960px; margin: 40px auto; padding: 0 20px; color: #222; }}
  h1 {{ color: #00C48C; }} h2 {{ color: #444; border-bottom: 1px solid #eee; padding-bottom: 8px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
  th, td {{ text-align: left; padding: 10px 14px; border-bottom: 1px solid #eee; }}
  th {{ background: #f5f5f5; font-weight: 600; }}
  .stat {{ display: inline-block; background: #f9f9f9; border: 1px solid #eee;
           border-radius: 8px; padding: 16px 24px; margin: 8px; min-width: 140px; }}
  .stat .value {{ font-size: 2em; font-weight: 700; color: #00C48C; }}
  .stat .label {{ font-size: 0.85em; color: #888; margin-top: 4px; }}
</style>
</head>
<body>
<h1>Call Analytics Report</h1>
<p>Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}</p>

<h2>Summary</h2>
<div>
  <div class="stat"><div class="value">{summary.get('total_calls', 0)}</div><div class="label">Total Calls</div></div>
  <div class="stat"><div class="value">{summary.get('answer_rate', 0)}%</div><div class="label">Answer Rate</div></div>
  <div class="stat"><div class="value">{summary.get('avg_duration_formatted', 'N/A')}</div><div class="label">Avg Duration</div></div>
  <div class="stat"><div class="value">{summary.get('peak_hour', 'N/A')}</div><div class="label">Peak Hour</div></div>
</div>

<h2>Status Breakdown</h2>
<table>
  <tr><th>Status</th><th>Count</th><th>%</th></tr>
  {''.join(f"<tr><td>{k}</td><td>{v}</td><td>{round(v/summary['total_calls']*100,1) if summary['total_calls'] else 0}%</td></tr>" for k, v in summary.get('status_breakdown', {}).items())}
</table>

<h2>Charts</h2>
{img_tag(chart_paths.get('by_day'))}
{img_tag(chart_paths.get('by_hour'))}
{img_tag(chart_paths.get('status'))}

</body></html>"""

    with open(output_path, "w") as f:
        f.write(html)
    print(f"HTML report saved to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Call analytics report generator")
    parser.add_argument("--input", help="Local call log CSV file")
    parser.add_argument("--live", action="store_true", help="Fetch live data from Telnyx CDR API")
    parser.add_argument("--from", dest="from_date", help="Start date (YYYY-MM-DD) for live fetch")
    parser.add_argument("--to", dest="to_date", help="End date (YYYY-MM-DD) for live fetch")
    parser.add_argument("--output", default="report.html", help="Output file path")
    parser.add_argument("--format", choices=["html", "json", "text"], default="html")
    args = parser.parse_args()

    # Load records
    if args.live:
        from telnyx_cdr import fetch_cdr
        raw = fetch_cdr(args.from_date, args.to_date)
        records = parse_telnyx_cdr(raw)
    elif args.input:
        records = parse_csv(args.input)
    else:
        parser.print_help()
        return

    summary = compute_summary(records)
    by_day = calls_by_day(records)
    by_hour = calls_by_hour(records)

    if args.format == "json":
        output = json.dumps({"summary": summary, "by_day": by_day}, indent=2)
        with open(args.output, "w") as f:
            f.write(output)
        print(f"JSON stats saved to {args.output}")

    elif args.format == "text":
        print("\n=== Call Analytics Report ===")
        for k, v in summary.items():
            print(f"  {k:<28} {v}")

    else:
        # Generate charts to temp files
        tmpdir = tempfile.mkdtemp()
        chart_paths = {
            "by_day": os.path.join(tmpdir, "by_day.png"),
            "by_hour": os.path.join(tmpdir, "by_hour.png"),
            "status": os.path.join(tmpdir, "status.png"),
        }
        if by_day:
            plot_calls_by_day(by_day, chart_paths["by_day"])
        if by_hour:
            plot_calls_by_hour(by_hour, chart_paths["by_hour"])
        if summary.get("status_breakdown"):
            plot_status_breakdown(summary["status_breakdown"], chart_paths["status"])

        generate_html_report(summary, chart_paths, args.output)


if __name__ == "__main__":
    main()
