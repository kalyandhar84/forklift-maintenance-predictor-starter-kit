from __future__ import annotations

from pathlib import Path
import html
import pandas as pd
from .io import ensure_parent


def _bar(label: str, value: int, max_value: int) -> str:
    width = 0 if max_value <= 0 else int(value / max_value * 100)
    return f"<div class='bar-row'><span>{html.escape(label)}</span><div class='bar'><div style='width:{width}%'></div></div><strong>{value}</strong></div>"


def generate_dashboard(predictions_csv: str | Path, output_html: str | Path) -> None:
    df = pd.read_csv(predictions_csv)
    risk_counts = df["risk_level"].value_counts().to_dict() if "risk_level" in df else {}
    subsystem_counts = df["primary_subsystem"].value_counts().to_dict() if "primary_subsystem" in df else {}
    max_risk_count = max(risk_counts.values()) if risk_counts else 1
    max_subsystem_count = max(subsystem_counts.values()) if subsystem_counts else 1
    latest = df.sort_values("event_time") if "event_time" in df else df
    latest = latest.groupby("equipment_id", as_index=False).tail(1) if "equipment_id" in latest else latest
    top = latest.sort_values("risk_score", ascending=False).head(15) if "risk_score" in latest else latest.head(15)
    table_rows = []
    for _, row in top.iterrows():
        table_rows.append("<tr>" + "".join([
            f"<td>{html.escape(str(row.get('equipment_id', '')))}</td>",
            f"<td>{html.escape(str(row.get('risk_level', '')))}</td>",
            f"<td>{html.escape(str(row.get('risk_score', '')))}</td>",
            f"<td>{html.escape(str(row.get('primary_subsystem', '')))}</td>",
            f"<td>{html.escape(str(row.get('remaining_useful_hours_est', '')))}</td>",
            f"<td>{html.escape(str(row.get('recommended_action', '')))[:240]}</td>"
        ]) + "</tr>")
    avg_score = round(float(pd.to_numeric(df.get("risk_score", pd.Series([0])), errors="coerce").mean()), 3)
    high_risk = int((pd.to_numeric(latest.get("risk_score", pd.Series(dtype=float)), errors="coerce") >= 0.68).sum()) if "risk_score" in latest else 0
    html_doc = f"""
<!doctype html>
<html lang='en'>
<head>
<meta charset='utf-8'>
<title>Forklift Maintenance Predictor Dashboard</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 0; background: #f6f8fb; color: #172033; }}
header {{ background: #172033; color: white; padding: 28px 36px; }}
main {{ padding: 28px 36px; }}
.card-grid {{ display: grid; grid-template-columns: repeat(4, minmax(160px, 1fr)); gap: 16px; margin-bottom: 24px; }}
.card {{ background: white; border-radius: 14px; padding: 18px; box-shadow: 0 2px 12px rgba(0,0,0,.08); }}
.card .value {{ font-size: 34px; font-weight: bold; margin-top: 8px; }}
.panel {{ background: white; border-radius: 14px; padding: 20px; box-shadow: 0 2px 12px rgba(0,0,0,.08); margin-bottom: 24px; }}
.bar-row {{ display: grid; grid-template-columns: 180px 1fr 60px; gap: 12px; align-items: center; margin: 10px 0; }}
.bar {{ height: 18px; background: #e9edf5; border-radius: 8px; overflow: hidden; }}
.bar div {{ height: 18px; background: #3b82f6; }}
table {{ border-collapse: collapse; width: 100%; font-size: 14px; }}
th, td {{ border-bottom: 1px solid #e5e7eb; padding: 10px; text-align: left; vertical-align: top; }}
th {{ background: #f3f4f6; }}
.badge {{ display: inline-block; padding: 4px 10px; background: #e0f2fe; border-radius: 999px; color: #075985; }}
</style>
</head>
<body>
<header>
<h1>Forklift Maintenance Predictor Dashboard</h1>
<p>Explainable maintenance risk for material handling fleets</p>
</header>
<main>
<section class='card-grid'>
<div class='card'><div>Total rows</div><div class='value'>{len(df)}</div></div>
<div class='card'><div>Assets</div><div class='value'>{latest['equipment_id'].nunique() if 'equipment_id' in latest else 0}</div></div>
<div class='card'><div>Latest high risk assets</div><div class='value'>{high_risk}</div></div>
<div class='card'><div>Average risk score</div><div class='value'>{avg_score}</div></div>
</section>
<section class='panel'>
<h2>Risk level distribution</h2>
{''.join(_bar(str(k), int(v), max_risk_count) for k, v in risk_counts.items())}
</section>
<section class='panel'>
<h2>Primary subsystem distribution</h2>
{''.join(_bar(str(k), int(v), max_subsystem_count) for k, v in subsystem_counts.items())}
</section>
<section class='panel'>
<h2>Top assets to review</h2>
<table>
<thead><tr><th>Asset</th><th>Risk level</th><th>Risk score</th><th>Subsystem</th><th>RUL hours</th><th>Recommended action</th></tr></thead>
<tbody>{''.join(table_rows)}</tbody>
</table>
</section>
<section class='panel'>
<h2>How to use this report</h2>
<p>This dashboard is a local starter report. Use it to review risk ranking, align with work orders, and validate whether the synthetic model shape matches your real fleet patterns.</p>
<p><span class='badge'>Decision support only</span></p>
</section>
</main>
</body>
</html>
"""
    ensure_parent(output_html)
    Path(output_html).write_text(html_doc, encoding="utf-8")
