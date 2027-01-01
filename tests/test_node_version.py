# SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
# SPDX-License-Identifier: EUPL-1.2
"""Every workflow takes one exact Node.js release from ``.node-version``."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
SETUP = re.compile(r"^[^#\n]*uses:\s*['\"]?actions/setup-node@", re.MULTILINE)
# Only this spelling passes: the input must belong to the setup step itself.
FROM_FILE = re.compile(
    r"^( +)uses: actions/setup-node@[^\n]*\n\1with:\n\1  node-version-file: \.node-version$",
    re.MULTILINE,
)
OWN_VERSION = re.compile(r"^[^#\n]*\bnode-version['\"]?\s*:", re.MULTILINE)


def takes_version_from_file(workflow: str) -> bool:
    """Tell whether each Node.js setup of a workflow reads ``.node-version`` and nothing else."""
    setups = len(SETUP.findall(workflow))
    return setups == len(FROM_FILE.findall(workflow)) and not OWN_VERSION.search(workflow)


class NodeVersionTest(unittest.TestCase):
    """The version file and the workflows that read it."""

    def test_file_names_one_exact_release(self) -> None:
        """A range such as ``26`` would change the runtime without a commit."""
        text = (REPO_ROOT / ".node-version").read_text(encoding="utf-8")
        self.assertRegex(text, r"\A\d+\.\d+\.\d+\n\Z")

    def test_workflows_read_the_file(self) -> None:
        """At least one workflow sets up Node.js, and none names its own version."""
        folder = REPO_ROOT / ".github" / "workflows"
        texts = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.y*ml")}
        self.assertTrue(any(SETUP.search(text) for text in texts.values()))
        bad = sorted(name for name, text in texts.items() if not takes_version_from_file(text))
        self.assertEqual(bad, [])

    def test_new_release_is_tried(self) -> None:
        """A change of the file alone starts the release build, on a pull request and on main."""
        text = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        filters = re.findall(r"^    paths:\n((?:      - .*\n)+)", text, re.MULTILINE)
        self.assertEqual(len(filters), 2)
        for paths in filters:
            self.assertIn('- ".node-version"\n', paths)

    def test_other_ways_are_found(self) -> None:
        """A version in the workflow, no version and a mix of both are refused."""
        setup = "        uses: actions/setup-node@abc  # v7\n        with:\n"
        from_file = "          node-version-file: .node-version\n"
        self.assertTrue(takes_version_from_file(setup + from_file))
        self.assertTrue(takes_version_from_file("jobs: {}\n"))
        for own in ('          node-version: "26"\n', "          node-version: 26.15.1\n", ""):
            self.assertFalse(takes_version_from_file(setup + own), own)
            self.assertFalse(takes_version_from_file(setup + from_file + setup + own), own)
        elsewhere = setup.replace("with:", "env:") + from_file
        self.assertFalse(takes_version_from_file(elsewhere))


if __name__ == "__main__":
    unittest.main()
