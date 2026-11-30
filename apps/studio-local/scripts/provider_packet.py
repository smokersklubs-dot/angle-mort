#!/usr/bin/env python3
"""Export local provider packets or inspect the optional official Higgsfield CLI.

No subcommand in this script creates a paid generation or uploads media.
"""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio.mcp_server import StudioClient
from studio.providers import HiggsfieldCLI, build_cli_generation_plan, write_shot_package


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    subs = parser.add_subparsers(dest="action", required=True)
    export = subs.add_parser("export", help="Write package.json, shot.json, camera.json and prompt.md")
    export.add_argument("--shot", required=True)
    export.add_argument("--out", required=True)
    subs.add_parser("status", help="Read account/workspace readiness; never print an auth token")
    subs.add_parser("catalog", help="Read the live provider model catalog")
    model = subs.add_parser("model", help="Read a live model schema")
    model.add_argument("model_id")
    plan = subs.add_parser("plan", help="Write documented argv for review; does not execute them")
    plan.add_argument("--shot", required=True)
    plan.add_argument("--model", required=True)
    plan.add_argument("--params", required=True, help="JSON file with model parameters")
    plan.add_argument("--media", required=True, help="JSON mapping media flags to vault asset IDs")
    plan.add_argument("--workspace", required=True)
    plan.add_argument("--out", required=True)
    args = parser.parse_args()
    if args.action in {"status", "catalog", "model"}:
        provider = HiggsfieldCLI()
        result = provider.model(args.model_id) if args.action == "model" else getattr(provider, args.action)()
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["ok"] else 2
    client = StudioClient(args.url)
    from urllib.parse import quote
    package = client.request("GET", "/api/package/" + quote(args.shot, safe=""))
    if args.action == "export":
        print(write_shot_package(package, args.out))
        return 0
    state = client.request("GET", "/api/state")
    if state["revision"] != package["revision"]:
        raise ValueError("Project changed while preparing the plan; retry at the new revision")
    result = build_cli_generation_plan(package, args.model,
        json.loads(Path(args.params).read_text()), json.loads(Path(args.media).read_text()),
        args.workspace, state["assets"])
    path = Path(args.out).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as target:
        json.dump(result, target, indent=2, ensure_ascii=False)
    print(path)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
