"""Unit tests for the read-only macOS process inspector prototype.

Tests do not depend on arbitrary existing system processes; they use a mock
``CommandRunner`` for deterministic edge-case coverage plus one self-PID check.
"""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

_COMPONENT_DIR = Path(__file__).resolve().parent.parent / "system-services" / "process-manager"
if str(_COMPONENT_DIR) not in sys.path:
    sys.path.insert(0, str(_COMPONENT_DIR))

from contracts import ProcessInfo, ProcessInspectionError  # noqa: E402
from macos_adapter import CommandResult, MacOSProcessInspector  # noqa: E402


class ProcessInspectorTests(unittest.TestCase):
    def test_inspect_valid_pid_mocked(self) -> None:
        responses = [
            CommandResult(0, "1234 100 Ss 1.5 4096 /usr/bin/python3\n", ""),
            CommandResult(0, "/usr/bin/python3 -m http.server\n", ""),
        ]
        inspector = MacOSProcessInspector(runner=lambda _argv, _t: responses.pop(0))

        result = inspector.inspect_process(1234)

        self.assertIsInstance(result, ProcessInfo)
        assert isinstance(result, ProcessInfo)
        self.assertEqual(result.pid, 1234)
        self.assertEqual(result.ppid, 100)
        self.assertEqual(result.state, "Ss")
        self.assertEqual(result.cpu_percent, 1.5)
        self.assertEqual(result.memory_rss_kib, 4096)
        self.assertEqual(result.name, "/usr/bin/python3")
        self.assertEqual(result.command, "/usr/bin/python3 -m http.server")

    def test_inspect_self_pid_live(self) -> None:
        inspector = MacOSProcessInspector()
        result = inspector.inspect_process(os.getpid())

        self.assertIsInstance(result, ProcessInfo)
        assert isinstance(result, ProcessInfo)
        self.assertEqual(result.pid, os.getpid())
        self.assertIsNotNone(result.ppid)
        self.assertIsNotNone(result.name)

    def test_inspect_nonexistent_pid(self) -> None:
        inspector = MacOSProcessInspector(
            runner=lambda _argv, _t: CommandResult(1, "", "")
        )
        result = inspector.inspect_process(999999)

        self.assertIsInstance(result, ProcessInspectionError)
        assert isinstance(result, ProcessInspectionError)
        self.assertEqual(result.kind, "not_found")
        self.assertEqual(result.pid, 999999)

    def test_inspect_invalid_pid(self) -> None:
        inspector = MacOSProcessInspector(
            runner=lambda _argv, _t: (_ for _ in ()).throw(AssertionError("should not run"))
        )
        for bad_pid in (0, -5, True):
            result = inspector.inspect_process(bad_pid)  # type: ignore[arg-type]
            self.assertIsInstance(result, ProcessInspectionError)
            assert isinstance(result, ProcessInspectionError)
            self.assertEqual(result.kind, "invalid_pid")

    def test_inspect_inaccessible_process(self) -> None:
        inspector = MacOSProcessInspector(
            runner=lambda _argv, _t: CommandResult(1, "", "ps: Operation not permitted\n")
        )
        result = inspector.inspect_process(42)

        self.assertIsInstance(result, ProcessInspectionError)
        assert isinstance(result, ProcessInspectionError)
        self.assertEqual(result.kind, "permission_denied")
        self.assertEqual(result.pid, 42)

    def test_inspect_process_terminated_during_inspection(self) -> None:
        responses = [
            CommandResult(0, "555 1 R 0.2 1024 worker\n", ""),
            CommandResult(1, "", ""),  # exited before args lookup
        ]
        inspector = MacOSProcessInspector(runner=lambda _argv, _t: responses.pop(0))

        result = inspector.inspect_process(555)

        self.assertIsInstance(result, ProcessInspectionError)
        assert isinstance(result, ProcessInspectionError)
        self.assertEqual(result.kind, "terminated")
        self.assertEqual(result.pid, 555)

    def test_inspect_missing_optional_fields(self) -> None:
        responses = [
            CommandResult(0, "777 - - - - \n", ""),
            CommandResult(0, "   \n", ""),
        ]
        inspector = MacOSProcessInspector(runner=lambda _argv, _t: responses.pop(0))

        result = inspector.inspect_process(777)

        self.assertIsInstance(result, ProcessInfo)
        assert isinstance(result, ProcessInfo)
        self.assertEqual(result.pid, 777)
        self.assertIsNone(result.ppid)
        self.assertIsNone(result.state)
        self.assertIsNone(result.cpu_percent)
        self.assertIsNone(result.memory_rss_kib)
        self.assertIsNone(result.name)
        self.assertIsNone(result.command)

    def test_inspect_timeout(self) -> None:
        def _timeout(_argv: list[str], _t: float) -> CommandResult:
            raise subprocess.TimeoutExpired(cmd="/bin/ps", timeout=0.1)

        inspector = MacOSProcessInspector(runner=_timeout, timeout_seconds=0.1)
        result = inspector.inspect_process(123)

        self.assertIsInstance(result, ProcessInspectionError)
        assert isinstance(result, ProcessInspectionError)
        self.assertEqual(result.kind, "timeout")

    def test_list_processes_preserves_spaces_and_handles_missing_args(self) -> None:
        responses = [
            CommandResult(
                0,
                "10 1 Ss 0.0 2048 My Helper App\n20 1 R 2.5 - daemon\n",
                "",
            ),
            CommandResult(0, "10 /Applications/My Helper App --flag\n", ""),
        ]
        inspector = MacOSProcessInspector(runner=lambda _argv, _t: responses.pop(0))

        processes, errors = inspector.list_processes()

        self.assertEqual(errors, [])
        self.assertEqual(len(processes), 2)
        self.assertEqual(processes[0].name, "My Helper App")
        self.assertEqual(processes[0].command, "/Applications/My Helper App --flag")
        self.assertEqual(processes[1].pid, 20)
        self.assertIsNone(processes[1].memory_rss_kib)
        self.assertIsNone(processes[1].command)

    def test_output_limit_exceeded(self) -> None:
        inspector = MacOSProcessInspector(
            runner=lambda _argv, _t: CommandResult(0, "x" * 200, ""),
            max_output_bytes=50,
        )
        result = inspector.inspect_process(123)

        self.assertIsInstance(result, ProcessInspectionError)
        assert isinstance(result, ProcessInspectionError)
        self.assertEqual(result.kind, "output_limit_exceeded")


if __name__ == "__main__":
    unittest.main()
