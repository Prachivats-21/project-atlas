"""Unit tests for the minimal macOS process launcher prototype.

All child processes are harmless, short-lived invocations of ``sys.executable``.
No test depends on arbitrary existing system processes.
"""

from __future__ import annotations

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

_COMPONENT_DIR = Path(__file__).resolve().parent.parent / "system-services" / "process-manager"
if str(_COMPONENT_DIR) not in sys.path:
    sys.path.insert(0, str(_COMPONENT_DIR))

from launcher_contracts import LaunchError, ProcessLaunchSpec, ProcessResult  # noqa: E402
from macos_launcher import MacOSProcessHandle, MacOSProcessLauncher  # noqa: E402


class ProcessLauncherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.launcher = MacOSProcessLauncher()

    def test_launch_and_valid_pid_and_exit_zero(self) -> None:
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", "print('hello-atlas')"),
        )
        handle = self.launcher.launch(spec)

        self.assertIsInstance(handle, MacOSProcessHandle)
        assert isinstance(handle, MacOSProcessHandle)
        self.assertIsInstance(handle.pid, int)
        self.assertGreater(handle.pid, 0)

        result = handle.wait(timeout=5.0)
        self.assertIsInstance(result, ProcessResult)
        self.assertEqual(result.status, "exited")
        self.assertEqual(result.exit_code, 0)
        self.assertEqual((result.stdout or "").strip(), "hello-atlas")
        self.assertEqual(result.stderr, "")
        self.assertIsNone(result.error)

    def test_child_still_running_then_exits(self) -> None:
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", "import time; time.sleep(0.3)"),
            output_mode="discard",
        )
        handle = self.launcher.launch(spec)
        assert isinstance(handle, MacOSProcessHandle)

        self.assertEqual(handle.poll(), "running")
        result = handle.wait(timeout=5.0)
        self.assertEqual(result.status, "exited")
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(handle.poll(), "exited")

    def test_child_nonzero_exit_code(self) -> None:
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", "import sys; sys.exit(7)"),
        )
        handle = self.launcher.launch(spec)
        assert isinstance(handle, MacOSProcessHandle)

        result = handle.wait(timeout=5.0)
        self.assertEqual(result.status, "exited")
        self.assertEqual(result.exit_code, 7)

    def test_invalid_executable_rejected(self) -> None:
        spec = ProcessLaunchSpec(executable="/nonexistent/path/to/binary")
        result = self.launcher.launch(spec)

        self.assertIsInstance(result, LaunchError)
        assert isinstance(result, LaunchError)
        self.assertEqual(result.kind, "invalid_executable")

    def test_disallowed_executable_rejected(self) -> None:
        # /bin/echo exists on macOS but is intentionally outside the default allowlist.
        spec = ProcessLaunchSpec(executable="/bin/echo", args=("hi",))
        result = self.launcher.launch(spec)

        self.assertIsInstance(result, LaunchError)
        assert isinstance(result, LaunchError)
        self.assertEqual(result.kind, "executable_not_allowed")

    def test_invalid_working_directory_rejected(self) -> None:
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", "pass"),
            working_dir="/nonexistent/atlas/workdir",
        )
        result = self.launcher.launch(spec)

        self.assertIsInstance(result, LaunchError)
        assert isinstance(result, LaunchError)
        self.assertEqual(result.kind, "invalid_workdir")

    def test_child_exits_before_poll(self) -> None:
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", "pass"),
            output_mode="discard",
        )
        handle = self.launcher.launch(spec)
        assert isinstance(handle, MacOSProcessHandle)

        # Wait briefly so the short-lived child terminates before poll() is called.
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline and handle.poll() == "running":
            time.sleep(0.02)

        self.assertEqual(handle.poll(), "exited")
        result = handle.wait(timeout=5.0)
        self.assertEqual(result.status, "exited")
        self.assertEqual(result.exit_code, 0)

    def test_output_collection_stdout_stderr_and_large_pipe_no_deadlock(self) -> None:
        # Emit >128 KiB on both stdout and stderr to exceed typical OS pipe buffers.
        script = (
            "import sys; "
            "sys.stdout.write('O' * 150000); sys.stdout.flush(); "
            "sys.stderr.write('E' * 150000); sys.stderr.flush()"
        )
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", script),
            max_output_bytes=200_000,
        )
        handle = self.launcher.launch(spec)
        assert isinstance(handle, MacOSProcessHandle)

        result = handle.wait(timeout=5.0)
        self.assertEqual(result.status, "exited")
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(len(result.stdout or ""), 150_000)
        self.assertEqual(len(result.stderr or ""), 150_000)
        self.assertIsNone(result.error)

    def test_explicit_env_and_workdir(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            spec = ProcessLaunchSpec(
                executable=sys.executable,
                args=(
                    "-c",
                    "import os; print(os.getcwd()); print(os.environ.get('ATLAS_TEST_VAR', ''))",
                ),
                working_dir=tmpdir,
                env={"ATLAS_TEST_VAR": "ok"},
            )
            handle = self.launcher.launch(spec)
            assert isinstance(handle, MacOSProcessHandle)
            result = handle.wait(timeout=5.0)

        self.assertEqual(result.status, "exited")
        self.assertEqual(result.exit_code, 0)
        lines = (result.stdout or "").strip().splitlines()
        self.assertEqual(os.path.realpath(lines[0]), os.path.realpath(tmpdir))
        self.assertEqual(lines[1], "ok")

    def test_timeout_cleans_up_child(self) -> None:
        spec = ProcessLaunchSpec(
            executable=sys.executable,
            args=("-c", "import time; time.sleep(30)"),
            output_mode="capture",
        )
        handle = self.launcher.launch(spec)
        assert isinstance(handle, MacOSProcessHandle)

        result = handle.wait(timeout=0.2)
        self.assertEqual(result.status, "timed_out")
        self.assertIsNotNone(result.error)
        assert result.error is not None
        self.assertEqual(result.error.kind, "timeout")
        # Child must already be reaped/terminated; poll() must not report running.
        self.assertEqual(handle.poll(), "timed_out")
        with self.assertRaises(ProcessLookupError):
            os.kill(handle.pid, 0)


if __name__ == "__main__":
    unittest.main()
