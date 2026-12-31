"""Minimal macOS process launcher prototype backed by stdlib ``subprocess``.

Security boundaries:
- Never uses ``shell=True``.
- Requires explicit executable allowlisting via resolved paths.
- Uses explicit argument arrays.
- Avoids logging environment values or full command-line arguments.
- Does not escalate privileges, restart children, or expose a signal API.

Note: macOS development runs under the calling user's UID and does not provide
future native Atlas OS capability-scoped process isolation.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

try:
    from launcher_contracts import (
        LaunchError,
        LaunchStatus,
        OutputMode,
        ProcessHandle,
        ProcessLaunchSpec,
        ProcessResult,
    )
except ImportError:  # pragma: no cover - supports direct importlib loading
    from .launcher_contracts import (
        LaunchError,
        LaunchStatus,
        OutputMode,
        ProcessHandle,
        ProcessLaunchSpec,
        ProcessResult,
    )

DEFAULT_ALLOWED_EXECUTABLES: frozenset[str] = frozenset(
    {str(Path(sys.executable).resolve())}
)


def _truncate_utf8(text: str | None, max_bytes: int) -> tuple[str | None, bool]:
    if text is None:
        return None, False
    encoded = text.encode("utf-8", errors="replace")
    if len(encoded) <= max_bytes:
        return text, False
    return encoded[:max_bytes].decode("utf-8", errors="ignore"), True


def _stream_target(mode: OutputMode) -> int | None:
    if mode == "capture":
        return subprocess.PIPE
    if mode == "discard":
        return subprocess.DEVNULL
    return None


class MacOSProcessHandle:
    """Wrapper around ``subprocess.Popen`` distinguishing handle from raw PID."""

    def __init__(
        self,
        proc: subprocess.Popen[str],
        executable: str,
        output_mode: OutputMode,
        max_output_bytes: int,
    ) -> None:
        self._proc = proc
        self._executable = executable
        self._output_mode = output_mode
        self._max_output_bytes = max_output_bytes
        self._cached_result: ProcessResult | None = None

    @property
    def pid(self) -> int:
        return self._proc.pid

    @property
    def executable(self) -> str:
        return self._executable

    def poll(self) -> LaunchStatus:
        """Non-blocking check of child state."""
        if self._cached_result is not None:
            return self._cached_result.status
        return "running" if self._proc.poll() is None else "exited"

    def wait(self, timeout: float | None = None) -> ProcessResult:
        """Wait for completion, draining pipes safely when capturing output."""
        if self._cached_result is not None:
            return self._cached_result

        if self._output_mode == "capture":
            return self._wait_with_capture(timeout)
        return self._wait_without_capture(timeout)

    def _wait_with_capture(self, timeout: float | None) -> ProcessResult:
        try:
            # communicate() drains stdout and stderr concurrently to avoid pipe deadlocks.
            stdout, stderr = self._proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            # Internal cleanup only: reap timed-out child so tests/callers do not leak it.
            self._proc.kill()
            stdout, stderr = self._proc.communicate()
            stdout, out_trunc = _truncate_utf8(stdout, self._max_output_bytes)
            stderr, err_trunc = _truncate_utf8(stderr, self._max_output_bytes)
            msg = f"Process exceeded timeout of {timeout}s and was cleaned up."
            if out_trunc or err_trunc:
                msg += " Output was truncated to configured limit."
            self._cached_result = ProcessResult(
                pid=self._proc.pid,
                executable=self._executable,
                status="timed_out",
                exit_code=self._proc.returncode,
                stdout=stdout,
                stderr=stderr,
                error=LaunchError(kind="timeout", message=msg, pid=self._proc.pid),
            )
            return self._cached_result

        stdout, out_trunc = _truncate_utf8(stdout, self._max_output_bytes)
        stderr, err_trunc = _truncate_utf8(stderr, self._max_output_bytes)
        error = None
        if out_trunc or err_trunc:
            error = LaunchError(
                kind="output_limit_exceeded",
                message=f"Captured output exceeded {self._max_output_bytes} bytes and was truncated.",
                pid=self._proc.pid,
            )

        self._cached_result = ProcessResult(
            pid=self._proc.pid,
            executable=self._executable,
            status="exited",
            exit_code=self._proc.returncode,
            stdout=stdout,
            stderr=stderr,
            error=error,
        )
        return self._cached_result

    def _wait_without_capture(self, timeout: float | None) -> ProcessResult:
        try:
            exit_code = self._proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            self._proc.kill()
            exit_code = self._proc.wait()
            self._cached_result = ProcessResult(
                pid=self._proc.pid,
                executable=self._executable,
                status="timed_out",
                exit_code=exit_code,
                stdout=None,
                stderr=None,
                error=LaunchError(
                    kind="timeout",
                    message=f"Process exceeded timeout of {timeout}s and was cleaned up.",
                    pid=self._proc.pid,
                ),
            )
            return self._cached_result

        self._cached_result = ProcessResult(
            pid=self._proc.pid,
            executable=self._executable,
            status="exited",
            exit_code=exit_code,
            stdout=None,
            stderr=None,
            error=None,
        )
        return self._cached_result


class MacOSProcessLauncher:
    """Controlled macOS process launcher with explicit executable allowlisting."""

    def __init__(
        self,
        *,
        allowed_executables: frozenset[str] | None = None,
    ) -> None:
        raw_allowlist = (
            DEFAULT_ALLOWED_EXECUTABLES
            if allowed_executables is None
            else allowed_executables
        )
        self._allowed_executables = frozenset(
            str(Path(exe).resolve()) for exe in raw_allowlist
        )

    def launch(self, spec: ProcessLaunchSpec) -> ProcessHandle | LaunchError:
        """Validate ``spec`` and spawn a child process without invoking a shell."""
        if not spec.executable or not isinstance(spec.executable, str):
            return LaunchError(
                kind="invalid_executable",
                message="Executable path must be a non-empty string.",
            )

        if any(not isinstance(arg, str) for arg in spec.args):
            return LaunchError(
                kind="invalid_args",
                message="All launch arguments must be strings.",
            )

        resolved_exe = Path(spec.executable).resolve()
        resolved_str = str(resolved_exe)

        if not resolved_exe.is_file() or not os.access(resolved_exe, os.X_OK):
            return LaunchError(
                kind="invalid_executable",
                message="Target executable does not exist or is not executable.",
            )

        if resolved_str not in self._allowed_executables:
            return LaunchError(
                kind="executable_not_allowed",
                message="Target executable is not in the launcher allowlist.",
            )

        cwd: str | None = None
        if spec.working_dir is not None:
            wd = Path(spec.working_dir)
            if not wd.is_dir():
                return LaunchError(
                    kind="invalid_workdir",
                    message="Working directory does not exist or is not a directory.",
                )
            cwd = str(wd)

        stream = _stream_target(spec.output_mode)
        argv = [resolved_str, *spec.args]

        try:
            proc = subprocess.Popen(
                argv,
                shell=False,
                cwd=cwd,
                env=spec.env,
                stdout=stream,
                stderr=stream,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except OSError as exc:
            return LaunchError(
                kind="spawn_failed",
                message=f"Failed to launch executable: {exc.strerror or type(exc).__name__}",
            )

        return MacOSProcessHandle(
            proc=proc,
            executable=resolved_str,
            output_mode=spec.output_mode,
            max_output_bytes=spec.max_output_bytes,
        )
