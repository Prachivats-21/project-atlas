"""Platform-neutral contracts for read-only process inspection.

This module belongs to the System Interface layer (`system-services/`).
It must not import macOS-, Linux-, or kernel-specific APIs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

ErrorKind = Literal[
    "invalid_pid",
    "not_found",
    "permission_denied",
    "terminated",
    "timeout",
    "output_limit_exceeded",
    "command_failed",
    "parse_error",
]


@dataclass(frozen=True, slots=True)
class ProcessInfo:
    """Read-only snapshot of a single running process."""

    pid: int
    ppid: int | None
    name: str | None
    command: str | None
    state: str | None
    cpu_percent: float | None
    memory_rss_kib: int | None


@dataclass(frozen=True, slots=True)
class ProcessInspectionError:
    """Structured error returned when inspection cannot complete cleanly."""

    kind: ErrorKind
    message: str
    pid: int | None = None


class ProcessInspector(Protocol):
    """Read-only interface for inspecting processes on the host platform."""

    def list_processes(self) -> tuple[list[ProcessInfo], list[ProcessInspectionError]]:
        """Return snapshots for readable processes plus any non-fatal errors."""
        ...

    def inspect_process(self, pid: int) -> ProcessInfo | ProcessInspectionError:
        """Return a snapshot for ``pid`` or a structured error."""
        ...
