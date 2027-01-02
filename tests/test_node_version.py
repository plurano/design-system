# SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
# SPDX-License-Identifier: EUPL-1.2
"""Every workflow takes one exact Node.js release from ``.node-version``."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
# The one allowed way to set up Node.js: the whole step, up to the next one, and nothing else
# in it. Everything else that names the action or a version is refused, so no other spelling
# and no extra key such as ``if:`` has to be known here.
SETUP = re.compile(
    r"^      - name: Set up Node\.js\n"
    r"(?:        #.*\n)*"
    r"        uses: actions/setup-node@\S+(?:  #.*)?\n"
    r"        with:\n"
    r"          node-version-file: \.node-version\n"
    r"(?=(?: *(?:#.*)?\n)*(?:      - |\Z))",
    re.MULTILINE,
)
# A path filter may name the file, so that a new release starts the workflow.
PATH_ENTRY = re.compile(r'^ +- "\.node-version"$', re.MULTILINE)
OTHER = re.compile(r"setup-node|node-version", re.IGNORECASE)
# A command that runs Node.js itself or through another tool.
COMMAND = re.compile(r"^(?! *(?:#|- name:)).*\b(?:node|npm|npx|pnpm|corepack|make) ", re.MULTILINE)

ALLOWED = """\
      - name: Set up Node.js
        # pinned
        uses: actions/setup-node@abc  # v7
        with:
          node-version-file: .node-version
"""


def takes_version_from_file(workflow: str) -> bool:
    """Tell whether a workflow names Node.js only in setup steps that read ``.node-version``."""
    return not OTHER.search(PATH_ENTRY.sub("", SETUP.sub("", workflow)))


def sets_up_node_first(workflow: str) -> bool:
    """Tell whether the setup step stands before the Node.js commands of every job.

    Each job has a machine of its own, so the setup of another job does not count.
    """
    _, *jobs = re.split(r"^  [\w-]+:.*\n", workflow.partition("\njobs:\n")[2], flags=re.MULTILINE)
    found = False
    for job in jobs:
        command = COMMAND.search(job)
        if command:
            found = True
            step = SETUP.search(job)
            if not step or step.start() > command.start():
                return False
    return found


class NodeVersionTest(unittest.TestCase):
    """The version file and the workflows that read it."""

    def test_file_names_one_exact_release(self) -> None:
        """A range such as ``26`` would change the runtime without a commit."""
        text = (REPO_ROOT / ".node-version").read_text(encoding="utf-8")
        self.assertRegex(text, r"\A\d+\.\d+\.\d+\n\Z")

    def test_workflows_read_the_file(self) -> None:
        """Both workflows that run Node.js set it up first, and none names its own version."""
        folder = REPO_ROOT / ".github" / "workflows"
        texts = {p.name: p.read_text(encoding="utf-8") for p in folder.glob("*.y*ml")}
        for name in ("drift.yml", "release-build.yml"):
            self.assertTrue(sets_up_node_first(texts[name]), name)
        bad = sorted(name for name, text in texts.items() if not takes_version_from_file(text))
        self.assertEqual(bad, [])

    def test_new_release_is_tried(self) -> None:
        """A change of the file alone starts the release build, on a pull request and on main."""
        text = (REPO_ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
        filters = re.findall(r"^    paths:\n((?:      - .*\n)+)", text, re.MULTILINE)
        self.assertEqual(len(filters), 2)
        for paths in filters:
            self.assertIn('- ".node-version"\n', paths)

    def test_late_setup_is_found(self) -> None:
        """A command before the setup would use the version that the runner happens to have."""
        start = "on: push\njobs:\n  one:\n    steps:\n"
        for command in ("run: pnpm install", "run: |\n          node x.mjs", "run: make test"):
            step = f"      - name: Check\n        {command}\n"
            second = "  two:\n    steps:\n"
            with self.subTest(command):
                self.assertTrue(sets_up_node_first(start + ALLOWED + step))
                self.assertTrue(sets_up_node_first(start + ALLOWED + step + second + ALLOWED + step))
                self.assertFalse(sets_up_node_first(start + step + ALLOWED))
                self.assertFalse(sets_up_node_first(start + step))
                self.assertFalse(sets_up_node_first(start + ALLOWED + step + second + step))
                self.assertFalse(sets_up_node_first(start + step + second + ALLOWED + step))
                self.assertFalse(sets_up_node_first(start + ALLOWED + second + step))
        self.assertFalse(sets_up_node_first(start + ALLOWED))

    def test_other_ways_are_found(self) -> None:
        """Each fixture has one fault and is otherwise the allowed step."""
        after = "\n      # A comment\n      - name: Check\n        run: pnpm install\n"
        self.assertTrue(takes_version_from_file(ALLOWED))
        self.assertTrue(takes_version_from_file(ALLOWED + after + ALLOWED))
        self.assertTrue(takes_version_from_file('    paths:\n      - ".node-version"\n'))
        version = "          node-version-file: .node-version\n"
        faults = {
            "a version of its own": ALLOWED.replace("-file: .node-version", ': "26"'),
            "a second version": ALLOWED + '          node-version: "26"\n',
            "no version": ALLOWED.replace(version, ""),
            "another file": ALLOWED.replace(" .node-version", " .nvmrc"),
            "a longer file name": ALLOWED.replace(" .node-version", " .node-version-old"),
            "an input of no step": ALLOWED.replace("with:", "env:"),
            "a quoted key": ALLOWED.replace("uses:", "'uses':"),
            "a second step": ALLOWED + '      - uses: "actions/setup-node@abc"\n',
            "a condition first": ALLOWED.replace("        uses:", "        if: false\n        uses:"),
            "a condition last": ALLOWED + "        if: false\n",
            "a condition after a comment": ALLOWED + "\n      # A comment\n        if: false\n",
            "another input": ALLOWED + "          check-latest: true\n",
        }
        for name, workflow in faults.items():
            with self.subTest(name):
                self.assertFalse(takes_version_from_file(workflow + after))


if __name__ == "__main__":
    unittest.main()
