from __future__ import annotations

import argparse
import json
from typing import Sequence

from .registry import SOURCE_REGISTRY
from .service import build_dashboard_payload, fetch_all_sources, fetch_source, list_sources


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PigCode collector command line")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("list", help="List supported sources")

    fetch_parser = subparsers.add_parser("fetch", help="Fetch source content")
    fetch_parser.add_argument(
        "--source",
        choices=sorted(SOURCE_REGISTRY.keys()),
        help="Fetch one source only",
    )
    fetch_parser.add_argument(
        "--all",
        action="store_true",
        help="Fetch all sources",
    )
    fetch_parser.add_argument(
        "--pretty",
        action="store_true",
        help="Format JSON output",
    )
    fetch_parser.add_argument(
        "--refresh",
        action="store_true",
        help="Ignore cache and refresh from network",
    )

    serve_parser = subparsers.add_parser("serve", help="Run the web dashboard")
    serve_parser.add_argument("--host", default="127.0.0.1", help="Bind host")
    serve_parser.add_argument("--port", type=int, default=8000, help="Bind port")
    serve_parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto reload for development",
    )

    return parser


def _to_json(data: object, pretty: bool) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2 if pretty else None)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        args = parser.parse_args(["fetch", "--all", "--pretty"])

    if args.command == "list":
        print(_to_json(list_sources(), pretty=True))
        return 0

    if args.command == "fetch":
        if args.source:
            payload = fetch_source(args.source, force_refresh=args.refresh).to_dict()
        else:
            payload = build_dashboard_payload(
                selected_source="all",
                force_refresh=args.refresh,
            )
        print(_to_json(payload, pretty=args.pretty))
        return 0

    if args.command == "serve":
        import uvicorn

        uvicorn.run(
            "pigcode_collector.app:create_app",
            factory=True,
            host=args.host,
            port=args.port,
            reload=args.reload,
        )
        return 0

    parser.print_help()
    return 1
