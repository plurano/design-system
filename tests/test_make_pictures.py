"""Tests which kit tests the make targets run: ``LOOK_QUICK`` of the caller never reaches ``make test-pictures``."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
KIT_TESTS = "tools/look/test_kit.py"
STUB = '#!/bin/sh\nprintf \'%s|%s\\n\' "${LOOK_QUICK-}" "$*" >> "$UV_CALLS"\n'


class KitTestTargetsTest(unittest.TestCase):
    """Run the real recipes with a stand-in ``uv`` that notes ``LOOK_QUICK`` and its arguments."""

    def _kit_quick(self, *arguments: str, caller: str | None = None) -> list[str]:
        """Return the ``LOOK_QUICK`` value of every kit test run that make starts."""
        with tempfile.TemporaryDirectory() as raw:
            stub, calls = Path(raw) / "uv", Path(raw) / "calls"
            stub.write_text(STUB, encoding="utf-8")
            stub.chmod(0o755)
            env = {name: value for name, value in os.environ.items() if name not in ("LOOK_QUICK", "MAKEFLAGS")}
            env |= {"PATH": f"{raw}{os.pathsep}{env['PATH']}", "UV_CALLS": str(calls)}
            if caller is not None:
                env["LOOK_QUICK"] = caller
            subprocess.run(
                ["make", *arguments], cwd=REPO_ROOT, env=env, check=True, capture_output=True, timeout=30
            )
            lines = calls.read_text(encoding="utf-8").splitlines()
        return [line.split("|")[0] for line in lines if KIT_TESTS in line]

    def test_pictures_run_every_kit_test(self) -> None:
        """Positive test: without the variable all kit tests run."""
        self.assertEqual(self._kit_quick("test-pictures"), [""])

    def test_pictures_ignore_the_callers_quick_mode(self) -> None:
        """Negative test: neither the environment nor the make command line can skip the slow tests."""
        self.assertEqual(self._kit_quick("test-pictures", caller="1"), [""])
        self.assertEqual(self._kit_quick("test-pictures", "LOOK_QUICK=1"), [""])

    def test_quick_part_stays_quick(self) -> None:
        """Boundary test: ``make test`` still runs the quick part, whatever the caller sets."""
        self.assertEqual(self._kit_quick("--assume-old=test-tokens", "test", caller="0"), ["1"])


if __name__ == "__main__":
    unittest.main()
