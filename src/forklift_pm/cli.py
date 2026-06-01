from __future__ import annotations

import argparse
import json
from pathlib import Path
import pandas as pd
from .simulator import SimulationConfig, generate_telemetry, generate_work_orders, generate_asset_profiles
from .models import train_classifier, train_rul_regressor, predict, top_feature_importance
from .prediction import score_dataframe, heuristic_prediction
from .metrics import maintenance_metrics, format_metrics
from .dashboard import generate_dashboard
from .rag import search_kb, format_results
from .agent_brief import build_brief
from .validate import validate_json_file
from .io import ensure_parent


def cmd_simulate(args: argparse.Namespace) -> None:
    config = SimulationConfig(assets=args.assets, days=args.days, events_per_day=args.events_per_day, seed=args.seed, site_id=args.site_id)
    telemetry = generate_telemetry(config)
    ensure_parent(args.output)
    telemetry.to_csv(args.output, index=False)
    if args.work_orders:
        work_orders = generate_work_orders(telemetry, seed=args.seed)
        ensure_parent(args.work_orders)
        work_orders.to_csv(args.work_orders, index=False)
    if args.asset_profiles:
        assets = generate_asset_profiles(config)
        ensure_parent(args.asset_profiles)
        assets.to_csv(args.asset_profiles, index=False)
    print(f"Generated {len(telemetry)} telemetry rows at {args.output}")


def cmd_train(args: argparse.Namespace) -> None:
    if args.kind == "classifier":
        metrics = train_classifier(args.input, args.model, target=args.target)
    else:
        metrics = train_rul_regressor(args.input, args.model, target=args.target)
    print(json.dumps(metrics, indent=2))
    if args.kind == "classifier":
        print("Top features:")
        for item in top_feature_importance(args.model, limit=10):
            print(f"  {item['feature']}: {item['importance']}")


def cmd_predict(args: argparse.Namespace) -> None:
    result = predict(args.input, args.model, args.output)
    print(f"Wrote {len(result)} predictions to {args.output}")


def cmd_score(args: argparse.Namespace) -> None:
    data = json.loads(Path(args.file).read_text(encoding="utf-8")) if args.file else json.loads(args.json)
    print(json.dumps(heuristic_prediction(data), indent=2))


def cmd_metrics(args: argparse.Namespace) -> None:
    print(format_metrics(maintenance_metrics(args.input)))


def cmd_dashboard(args: argparse.Namespace) -> None:
    generate_dashboard(args.input, args.output)
    print(f"Dashboard written to {args.output}")


def cmd_rag(args: argparse.Namespace) -> None:
    results = search_kb(args.query, kb_dir=args.kb_dir, limit=args.limit)
    print(format_results(results))


def cmd_brief(args: argparse.Namespace) -> None:
    brief = build_brief(args.input, args.equipment_id, kb_dir=args.kb_dir)
    ensure_parent(args.output)
    Path(args.output).write_text(brief, encoding="utf-8")
    print(f"Brief written to {args.output}")


def cmd_validate(args: argparse.Namespace) -> None:
    errors = validate_json_file(args.schema, args.file)
    if errors:
        print("Validation failed")
        for error in errors:
            print(error)
        raise SystemExit(1)
    print("Validation successful")


def cmd_heuristic_batch(args: argparse.Namespace) -> None:
    df = pd.read_csv(args.input)
    scored = score_dataframe(df)
    ensure_parent(args.output)
    scored.to_csv(args.output, index=False)
    print(f"Wrote {len(scored)} heuristic predictions to {args.output}")


def cmd_serve(args: argparse.Namespace) -> None:
    import uvicorn
    uvicorn.run("forklift_pm.api:app", host=args.host, port=args.port, reload=args.reload)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="forkliftpm", description="Forklift Maintenance Predictor Starter Kit")
    sub = parser.add_subparsers(required=True)

    simulate = sub.add_parser("simulate", help="Generate synthetic forklift telemetry")
    simulate.add_argument("--assets", type=int, default=20)
    simulate.add_argument("--days", type=int, default=20)
    simulate.add_argument("--events-per-day", type=int, default=3)
    simulate.add_argument("--seed", type=int, default=42)
    simulate.add_argument("--site-id", default="site-001")
    simulate.add_argument("--output", required=True)
    simulate.add_argument("--work-orders")
    simulate.add_argument("--asset-profiles")
    simulate.set_defaults(func=cmd_simulate)

    train = sub.add_parser("train", help="Train classifier or RUL model")
    train.add_argument("input")
    train.add_argument("--model", required=True)
    train.add_argument("--target", default="label_failure_7d")
    train.add_argument("--kind", choices=["classifier", "rul"], default="classifier")
    train.set_defaults(func=cmd_train)

    predict_cmd = sub.add_parser("predict", help="Generate predictions using a trained model")
    predict_cmd.add_argument("input")
    predict_cmd.add_argument("--model", required=True)
    predict_cmd.add_argument("--output", required=True)
    predict_cmd.set_defaults(func=cmd_predict)

    heuristic = sub.add_parser("heuristic", help="Generate predictions without training a model")
    heuristic.add_argument("input")
    heuristic.add_argument("--output", required=True)
    heuristic.set_defaults(func=cmd_heuristic_batch)

    score = sub.add_parser("score", help="Score a single telemetry row")
    group = score.add_mutually_exclusive_group(required=True)
    group.add_argument("--file")
    group.add_argument("--json")
    score.set_defaults(func=cmd_score)

    metrics_cmd = sub.add_parser("metrics", help="Summarize predictions")
    metrics_cmd.add_argument("input")
    metrics_cmd.set_defaults(func=cmd_metrics)

    dashboard = sub.add_parser("dashboard", help="Generate static HTML dashboard")
    dashboard.add_argument("input")
    dashboard.add_argument("--output", required=True)
    dashboard.set_defaults(func=cmd_dashboard)

    rag = sub.add_parser("rag", help="Search local maintenance knowledge base")
    rag.add_argument("query")
    rag.add_argument("--kb-dir", default="knowledge_base")
    rag.add_argument("--limit", type=int, default=3)
    rag.set_defaults(func=cmd_rag)

    brief = sub.add_parser("brief", help="Generate maintenance triage brief")
    brief.add_argument("input")
    brief.add_argument("--equipment-id", required=True)
    brief.add_argument("--output", required=True)
    brief.add_argument("--kb-dir", default="knowledge_base")
    brief.set_defaults(func=cmd_brief)

    validate = sub.add_parser("validate", help="Validate JSON or JSONL against a schema")
    validate.add_argument("--schema", required=True)
    validate.add_argument("--file", required=True)
    validate.set_defaults(func=cmd_validate)

    serve = sub.add_parser("serve", help="Run optional FastAPI server")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8080)
    serve.add_argument("--reload", action="store_true")
    serve.set_defaults(func=cmd_serve)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
