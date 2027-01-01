# SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
# SPDX-License-Identifier: EUPL-1.2
"""Every workflow takes one exact Node.js release from ``.node-version``."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
# The one allowed way to set up Node.js. Everything else that names the action or a version
# is refused, so no other spelling has to be known here.
SETUP = re.compile(
    r"^( +)uses: actions/setup-node@[^\n]*\n\1with:\n\1  node-version-file: \.node-version$",
    re.MULTILINE,
)
# A path filter may name the file, so that a new release starts the workflow.
PATH_ENTRY = re.compile(r'^ +- "\.node-version"$', re.MULTILINE)
OTHER = re.compile(r"setup-node|node-version", re.IGNORECASE)


def takes_version_from_file(workflow: str) -> bool:
    """Tell whether a workflow names Node.js only in setup steps that read ``.node-version``."""
    return not OTHER.search(PATH_ENTRY.sub("", SETUP.sub("", workflow)))


class NodeVersionTest(unittest.TestCase):
    """The version file and the workflows that read it."""

    def test_file_names_one_exact_release(self) -> None:
        """A range such as ``26`` would change the runtime without a commit."""
        text = (REPO_ROOT / ".node-version").read_text(encoding="utf-8")
        self.assertRegex(text, r"\A\d+\.\d+\.\d+\n\Z")

    def test_workflows_read_the_file(self) -> None:
        """Both workflows that run Node.js set it up, and no workflow names its own version."""
        folder = REPO_ROOT / ".github" / "workflows"
        texts = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.y*ml")}
        for name in ("drift.yml", "release-build.yml"):
            self.assertRegex(texts[name], SETUP)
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
        """Each fixture has one fault and is otherwise the allowed step."""
        allowed = (
            "        uses: actions/setup-node@abc  # v7\n"
            "        with:\n"
            "          node-version-file: .node-version\n"
        )
        self.assertTrue(takes_version_from_file(allowed))
        self.assertTrue(takes_version_from_file(allowed + "          cache: pnpm\n" + allowed))
        self.assertTrue(takes_version_from_file('    paths:\n      - ".node-version"\n'))
        faults = {
            "a version of its own": allowed.replace("-file: .node-version", ': "26"'),
            "a second version": allowed + '          node-version: "26"\n',
            "no version": allowed.replace("          node-version-file: .node-version\n", ""),
            "another file": allowed.replace(" .node-version", " .nvmrc"),
            "a longer file name": allowed.replace(" .node-version", " .node-version-old"),
            "an input of no step": allowed.replace("with:", "env:"),
            "a quoted key": allowed.replace("uses:", "'uses':").replace(" .node-version", " .nvmrc"),
            "a second step": allowed + '        uses: "actions/setup-node@abc"\n',
        }
        for name, workflow in faults.items():
            with self.subTest(name):
                self.assertFalse(takes_version_from_file(workflow))


if __name__ == "__main__":
    unittest.main()
