"""Platform-neutral contracts for controlled child-process launching.

This module belongs to the System Interface layer (`system-services/`).
It must not import macOS-, Linux-, or kernel-specific APIs.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

OutputMode = Literal["capture", "discard", "inherit"]

LaunchStatus = Literal["running", "exited", "timed_out", "failed"]

LaunchErrorKind = Literal[
    "executable_not_allowed",
    "invalid_executable",
    "invalid_workdir",
    "invalid_args",
    "spawn_failed",
    "timeout",
    "already_terminated",
    "output_limit_exceeded",
]


@dataclass(frozen=True, slots=True)
class ProcessLaunchSpec:
    """Platform-neutral specification for launching a permitted executable."""

    executable: str
    args: tuple[str, ...] = ()
    working_dir: str | None = None
    env: dict[str, str] | None = None
    output_mode: OutputMode = "capture"
    max_output_bytes: int = 1_000_000


@dataclass(frozen=True, slots=True)
class LaunchError:
    """Structured error returned when launching or waiting fails.

    Messages intentionally avoid sensitive environment values or full CLI args.
    """

    kind: LaunchErrorKind
    message: str
    pid: int | None = None


@dataclass(frozen=True, slots=True)
class ProcessResult:
    """Structured snapshot/outcome for a launched child process."""

    pid: int
    executable: str
    status: LaunchStatus
    exit_code: int | None = None
    stdout: str | None = None
    stderr: str | None = None
    error: LaunchError | None = None


class ProcessHandle(Protocol):
    """Handle wrapping a live or completed child process."""

    @property
    def pid(self) -> int: ...

    @property
    def executable(self) -> str: ...

    def poll(self) -> LaunchStatus:
        """Check whether the child is still running without blocking."""
        ...

    def wait(self, timeout: float | None = None) -> ProcessResult:
        """Wait for completion, collect output safely, and return exit status."""
        ...


class ProcessLauncher(Protocol):
    """Interface for launching allowlisted executables without a shell."""

    def launch(self, spec: ProcessLaunchSpec) -> ProcessHandle | LaunchError:
        """Validate ``spec`` and launch the child process."""
        ...
