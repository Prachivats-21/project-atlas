"""Minimal CLI for the read-only macOS process inspector prototype."""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from pathlib import Path

_DIR = Path(__file__).resolve().parent
if str(_DIR) not in sys.path:
    sys.path.insert(0, str(_DIR))

from contracts import ProcessInfo, ProcessInspectionError  # noqa: E402
from macos_adapter import MacOSProcessInspector  # noqa: E402


def _format_process(proc: ProcessInfo) -> str:
    cpu = f"{proc.cpu_percent:.1f}%" if proc.cpu_percent is not None else "n/a"
    mem = f"{proc.memory_rss_kib} KiB" if proc.memory_rss_kib is not None else "n/a"
    ppid = str(proc.ppid) if proc.ppid is not None else "n/a"
    state = proc.state or "n/a"
    name = proc.name or "n/a"
    command = proc.command or "n/a"
    return (
        f"PID={proc.pid} PPID={ppid} STATE={state} CPU={cpu} MEM={mem} "
        f"NAME={name} CMD={command}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only macOS process inspector prototype for Project Atlas."
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    list_parser = subparsers.add_parser("list", help="List running processes.")
    list_parser.add_argument(
        "--limit", type=int, default=20, help="Maximum processes to print (default: 20)."
    )

    inspect_parser = subparsers.add_parser("inspect", help="Inspect a process by PID.")
    inspect_parser.add_argument("pid", type=int, help="Positive integer process ID.")

    args = parser.parse_args(argv)
    inspector = MacOSProcessInspector()

    if args.subcommand == "list":
        processes, errors = inspector.list_processes()
        if args.limit is not None and args.limit >= 0:
            processes = processes[: args.limit]
        if args.json:
            print(
                json.dumps(
                    {
                        "processes": [dataclasses.asdict(p) for p in processes],
                        "errors": [dataclasses.asdict(e) for e in errors],
                    },
                    indent=2,
                )
            )
        else:
            for proc in processes:
                print(_format_process(proc))
            for err in errors:
                print(f"ERROR [{err.kind}]: {err.message}", file=sys.stderr)
        return 0 if processes or not errors else 1

    result = inspector.inspect_process(args.pid)
    if args.json:
        payload = (
            {"error": dataclasses.asdict(result)}
            if isinstance(result, ProcessInspectionError)
            else {"process": dataclasses.asdict(result)}
        )
        print(json.dumps(payload, indent=2))
    elif isinstance(result, ProcessInspectionError):
        print(f"ERROR [{result.kind}] (pid={result.pid}): {result.message}", file=sys.stderr)
    else:
        print(_format_process(result))
    return 1 if isinstance(result, ProcessInspectionError) else 0


if __name__ == "__main__":
    raise SystemExit(main())
