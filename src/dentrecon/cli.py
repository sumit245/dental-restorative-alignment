"""Command-line entry point: ``dentrecon ingest``, ``demo`` and ``serve``."""

from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path

from dentrecon.agents.alpha import AlphaAgent


def _ingest(args: argparse.Namespace) -> int:
    meta = {"units": args.units} if args.units else {}
    result = AlphaAgent().run(
        args.case_id or str(uuid.uuid4()),
        {"scan_files": [str(p) for p in args.files], "scanner_metadata": meta},
    )
    summary = result.summary()
    summary["quality_score"] = result.payload.get("quality_score")
    summary["integrity"] = [s["integrity"] for s in result.payload.get("scans", [])]
    print(json.dumps(summary, indent=2, default=str))
    return 0 if result.status.allows_continuation else 1


def _demo(args: argparse.Namespace) -> int:
    """End-to-end smoke run on a synthetic mesh. Shows which agents are live vs pending."""
    import trimesh

    from dentrecon.agents.epsilon import evaluate
    from dentrecon.agents.zeta import Pipeline
    from dentrecon.core.audit import AuditLog
    from dentrecon.mesh.io import load_mesh

    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)
    scan = out_dir / "synthetic_scan.stl"
    trimesh.creation.icosphere(subdivisions=3, radius=5.0).export(scan)
    print(f"Synthetic scan (placeholder, not dental anatomy): {scan}\n")

    audit = AuditLog(out_dir / "audit.jsonl")
    case_id = f"demo-{uuid.uuid4().hex[:8]}"
    run = Pipeline(audit).run(
        case_id, {"scan_files": [str(scan)], "scanner_metadata": {"units": "mm"}}
    )

    print(f"Case {case_id}")
    print(f"{'agent':<24}{'status':<14}{'ms':>6}  note")
    for agent in Pipeline(audit).agents:
        result = run.results.get(agent.agent_id)
        if result is None:
            print(f"{agent.agent_id:<24}{'not reached':<14}{'':>6}")
            continue
        note = (result.errors or result.warnings or ("",))[0]
        print(f"{agent.agent_id:<24}{result.status:<14}{result.processing_time_ms:>6}  {note}")

    alpha = run.results["alpha-preprocessing"]
    if "quality_score" in alpha.payload:
        print(f"\nAlpha quality score: {alpha.payload['quality_score']}/100")
    print(f"Pipeline halted at: {run.halted_at or '— (completed)'}")
    print(f"Audit chain valid: {audit.verify()}  ({audit.path})")

    print("\nSafety gates on the same mesh (Epsilon, confidence=0.99):")
    outcome = evaluate(load_mesh(scan).mesh, 0.99)
    for gate in outcome.gates:
        mark = {True: "PASS", False: "FAIL", None: "UNKNOWN"}[gate.passed]
        print(f"  {gate.name:<24}{mark:<9}{gate.detail}")
    print(f"  overall: {outcome.overall_status} (fails closed until all gates implemented)")
    return 0


def _serve(args: argparse.Namespace) -> int:
    import uvicorn

    uvicorn.run(
        "dentrecon.api.app:create_app",
        factory=True,
        host=args.host,
        port=args.port,
        reload=args.reload,
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="dentrecon")
    sub = parser.add_subparsers(dest="cmd", required=True)

    ingest = sub.add_parser("ingest", help="run Agent Alpha on scan files")
    ingest.add_argument("files", nargs="+", type=Path)
    ingest.add_argument("--units", help="source units (mm, cm, m, um)")
    ingest.add_argument("--case-id")
    ingest.set_defaults(func=_ingest)

    demo = sub.add_parser("demo", help="end-to-end smoke run on a synthetic mesh")
    demo.add_argument("--out", type=Path, default=Path("var/demo"))
    demo.set_defaults(func=_demo)

    serve = sub.add_parser("serve", help="start the REST API")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.add_argument("--reload", action="store_true")
    serve.set_defaults(func=_serve)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
