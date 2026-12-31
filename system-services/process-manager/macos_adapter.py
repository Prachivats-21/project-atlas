"""Read-only macOS Platform Adapter for process inspection.

Uses `/bin/ps` with fixed argv, ``shell=False``, explicit timeouts, and bounded
output size. Does not terminate processes, send signals, escalate privileges,
or restart services.
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from typing import Callable

try:
    from contracts import ProcessInfo, ProcessInspectionError
except ImportError:  # pragma: no cover - supports direct importlib loading
    from .contracts import ProcessInfo, ProcessInspectionError

PS_BINARY = "/bin/ps"
DEFAULT_TIMEOUT_SECONDS = 5.0
DEFAULT_MAX_OUTPUT_BYTES = 2_000_000


@dataclass(frozen=True, slots=True)
class CommandResult:
    """Minimal result wrapper for subprocess execution (testable seam)."""

    returncode: int
    stdout: str
    stderr: str


CommandRunner = Callable[[list[str], float], CommandResult]


def _default_runner(argv: list[str], timeout: float) -> CommandResult:
    completed = subprocess.run(
        argv,
        shell=False,
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return CommandResult(
        returncode=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )


def _is_permission_error(stderr: str) -> bool:
    lowered = stderr.lower()
    return "permission denied" in lowered or "operation not permitted" in lowered


def _parse_optional_int(raw: str) -> int | None:
    value = raw.strip()
    if not value or value == "-":
        return None
    try:
        return int(value)
    except ValueError:
        return None


def _parse_optional_float(raw: str) -> float | None:
    value = raw.strip()
    if not value or value == "-":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def _parse_optional_str(raw: str) -> str | None:
    value = raw.strip()
    if not value or value == "-":
        return None
    return value


def _parse_base_row(line: str) -> ProcessInfo | ProcessInspectionError:
    """Parse one line of ``ps -o pid=,ppid=,stat=,%cpu=,rss=,comm=``."""
    parts = line.strip().split(None, 5)
    if len(parts) < 2:
        return ProcessInspectionError(
            kind="parse_error",
            message=f"Malformed process row: {line!r}",
        )

    pid = _parse_optional_int(parts[0])
    if pid is None or pid < 0:
        return ProcessInspectionError(
            kind="parse_error",
            message=f"Invalid PID field in row: {line!r}",
        )

    ppid = _parse_optional_int(parts[1]) if len(parts) > 1 else None
    state = _parse_optional_str(parts[2]) if len(parts) > 2 else None
    cpu_percent = _parse_optional_float(parts[3]) if len(parts) > 3 else None
    memory_rss_kib = _parse_optional_int(parts[4]) if len(parts) > 4 else None
    name = _parse_optional_str(parts[5]) if len(parts) > 5 else None

    return ProcessInfo(
        pid=pid,
        ppid=ppid,
        name=name,
        command=None,
        state=state,
        cpu_percent=cpu_percent,
        memory_rss_kib=memory_rss_kib,
    )


def _parse_args_map(output: str) -> dict[int, str | None]:
    """Parse ``ps -axo pid=,args=`` output into a mapping of PID to command."""
    commands: dict[int, str | None] = {}
    for line in output.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(None, 1)
        pid = _parse_optional_int(parts[0])
        if pid is None:
            continue
        commands[pid] = _parse_optional_str(parts[1]) if len(parts) > 1 else None
    return commands


class MacOSProcessInspector:
    """Read-only macOS process inspector backed by ``/bin/ps``."""

    def __init__(
        self,
        *,
        runner: CommandRunner | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        max_output_bytes: int = DEFAULT_MAX_OUTPUT_BYTES,
    ) -> None:
        self._runner = runner or _default_runner
        self._timeout_seconds = timeout_seconds
        self._max_output_bytes = max_output_bytes

    def _run(
        self, argv: list[str], *, pid: int | None = None
    ) -> CommandResult | ProcessInspectionError:
        try:
            result = self._runner(argv, self._timeout_seconds)
        except subprocess.TimeoutExpired:
            return ProcessInspectionError(
                kind="timeout",
                message=f"Process inspection timed out after {self._timeout_seconds}s.",
                pid=pid,
            )
        except OSError as exc:
            return ProcessInspectionError(
                kind="command_failed",
                message=f"Failed to execute {argv[0]}: {exc}",
                pid=pid,
            )

        if len(result.stdout.encode("utf-8", errors="replace")) > self._max_output_bytes:
            return ProcessInspectionError(
                kind="output_limit_exceeded",
                message=f"Process inspection output exceeded {self._max_output_bytes} bytes.",
                pid=pid,
            )
        return result

    def list_processes(self) -> tuple[list[ProcessInfo], list[ProcessInspectionError]]:
        """List readable running processes on macOS."""
        base_result = self._run(
            [PS_BINARY, "-axo", "pid=,ppid=,stat=,%cpu=,rss=,comm="]
        )
        if isinstance(base_result, ProcessInspectionError):
            return [], [base_result]

        if base_result.returncode != 0:
            kind = "permission_denied" if _is_permission_error(base_result.stderr) else "command_failed"
            return [], [
                ProcessInspectionError(
                    kind=kind,
                    message=base_result.stderr.strip() or f"{PS_BINARY} exited with {base_result.returncode}.",
                )
            ]

        processes: list[ProcessInfo] = []
        errors: list[ProcessInspectionError] = []

        for line in base_result.stdout.splitlines():
            if not line.strip():
                continue
            parsed = _parse_base_row(line)
            if isinstance(parsed, ProcessInspectionError):
                errors.append(parsed)
            else:
                processes.append(parsed)

        # Best-effort second call for full command lines; missing entries stay None.
        args_result = self._run([PS_BINARY, "-axo", "pid=,args="])
        if isinstance(args_result, ProcessInspectionError):
            errors.append(args_result)
            return processes, errors

        if args_result.returncode != 0:
            kind = "permission_denied" if _is_permission_error(args_result.stderr) else "command_failed"
            errors.append(
                ProcessInspectionError(
                    kind=kind,
                    message=args_result.stderr.strip() or f"{PS_BINARY} args lookup failed.",
                )
            )
            return processes, errors

        commands = _parse_args_map(args_result.stdout)
        enriched = [
            ProcessInfo(
                pid=p.pid,
                ppid=p.ppid,
                name=p.name,
                command=commands.get(p.pid),
                state=p.state,
                cpu_percent=p.cpu_percent,
                memory_rss_kib=p.memory_rss_kib,
            )
            for p in processes
        ]
        return enriched, errors

    def inspect_process(self, pid: int) -> ProcessInfo | ProcessInspectionError:
        """Inspect a single process by positive integer PID."""
        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
            return ProcessInspectionError(
                kind="invalid_pid",
                message=f"PID must be a positive integer, got {pid!r}.",
                pid=pid if isinstance(pid, int) and not isinstance(pid, bool) else None,
            )

        base_result = self._run(
            [PS_BINARY, "-p", str(pid), "-o", "pid=,ppid=,stat=,%cpu=,rss=,comm="],
            pid=pid,
        )
        if isinstance(base_result, ProcessInspectionError):
            return base_result

        if base_result.returncode != 0 or not base_result.stdout.strip():
            if _is_permission_error(base_result.stderr):
                return ProcessInspectionError(
                    kind="permission_denied",
                    message=base_result.stderr.strip() or f"Permission denied inspecting PID {pid}.",
                    pid=pid,
                )
            return ProcessInspectionError(
                kind="not_found",
                message=f"Process {pid} was not found.",
                pid=pid,
            )

        first_line = next((ln for ln in base_result.stdout.splitlines() if ln.strip()), "")
        parsed = _parse_base_row(first_line)
        if isinstance(parsed, ProcessInspectionError):
            return ProcessInspectionError(kind=parsed.kind, message=parsed.message, pid=pid)

        # Fetch full command line separately; treat exit between calls as terminated.
        args_result = self._run([PS_BINARY, "-p", str(pid), "-o", "args="], pid=pid)
        if isinstance(args_result, ProcessInspectionError):
            return args_result

        if args_result.returncode != 0:
            if _is_permission_error(args_result.stderr):
                command = None
            else:
                return ProcessInspectionError(
                    kind="terminated",
                    message=f"Process {pid} terminated during inspection.",
                    pid=pid,
                )
        else:
            command = _parse_optional_str(args_result.stdout)

        return ProcessInfo(
            pid=parsed.pid,
            ppid=parsed.ppid,
            name=parsed.name,
            command=command,
            state=parsed.state,
            cpu_percent=parsed.cpu_percent,
            memory_rss_kib=parsed.memory_rss_kib,
        )
