# SPDX-FileCopyrightText: 2026 lusoris <lusoris@pm.me>
# SPDX-License-Identifier: EUPL-1.2
"""Every workflow takes one exact Node.js release from ``.node-version``."""

from __future__ import annotations

from pathlib import Path
import re
import unittest

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO_ROOT / ".github" / "workflows"
# A command that runs Node.js itself or through another tool.
COMMAND = re.compile(r"\b(?:node|npm|npx|pnpm|corepack|make)\b")


def load(text: str) -> dict:
    """Parse a workflow; every value stays text, so ``on`` and ``26`` keep their spelling."""
    return yaml.load(text, Loader=yaml.BaseLoader)  # builds only str, list and dict


def is_allowed_setup(step: dict) -> bool:
    """Tell whether a step sets up Node.js from the file and has no other key, such as ``if``."""
    return set(step) == {"name", "uses", "with"} and step["with"] == {
        "node-version-file": ".node-version"
    }


def is_allowed_checkout(step: dict) -> bool:
    """Tell whether a step checks out the tested commit: an input such as ``ref`` is refused."""
    return set(step) == {"name", "uses", "with"} and step["with"] == {
        "persist-credentials": "false"
    }


def problems(workflow: dict) -> list[str]:
    """Name each job that checks out, sets up or runs in another way than the allowed one.

    Each job has a machine of its own, so the setup step of another job does not count.
    """
    found = []
    for name, job in workflow["jobs"].items():
        present = ready = False
        for step in job.get("steps", []):
            uses = step.get("uses", "").lower()
            if "actions/checkout" in uses:
                present = is_allowed_checkout(step)
                if not present:
                    found.append(f"{name}: another checkout")
            if "setup-node" in uses:
                ready = present and is_allowed_setup(step)
                if not ready:
                    found.append(f"{name}: another setup or no checkout before it")
            elif COMMAND.search(step.get("run", "")) and not ready:
                found.append(f"{name}: a command without the setup before it")
    return found


class NodeVersionTest(unittest.TestCase):
    """The version file and the workflows that read it."""

    def test_file_names_one_exact_release(self) -> None:
        """A range such as ``26`` would change the runtime without a commit."""
        text = (REPO_ROOT / ".node-version").read_text(encoding="utf-8")
        self.assertRegex(text, r"\A\d+\.\d+\.\d+\n\Z")

    def test_workflows_read_the_file(self) -> None:
        """Each job of each workflow that runs Node.js sets it up from the file first."""
        files = sorted(WORKFLOWS.glob("*.y*ml"))
        self.assertTrue(files)
        for file in files:
            with self.subTest(file.name):
                self.assertEqual(problems(load(file.read_text(encoding="utf-8"))), [])

    def test_new_release_is_tried(self) -> None:
        """A change of the file alone starts the release build, on a pull request and on main.

        The events and the trial job are compared as a whole: a change of either is decided here.
        """
        release = load((WORKFLOWS / "release.yml").read_text(encoding="utf-8"))
        paths = ["tokens/**", ".github/workflows/release*.yml", "Makefile", ".node-version"]
        types = ["opened", "synchronize", "reopened", "ready_for_review"]
        self.assertEqual(
            release["on"],
            {
                "push": {"branches": ["main"], "tags": ["v*"], "paths": paths},
                "workflow_dispatch": "",
                "pull_request": {"types": types, "paths": paths},
            },
        )
        tag = "github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')"
        self.assertEqual(
            release["jobs"]["dry-run"],
            {
                "name": "Try the release build",
                "if": f"${{{{ !({tag}) }}}}",
                "permissions": {"contents": "read"},
                "uses": "./.github/workflows/release-build.yml",
            },
        )
        build = load((WORKFLOWS / "release-build.yml").read_text(encoding="utf-8"))["jobs"]["build"]
        self.assertNotIn("if", build)
        name = "Lint, build and test the tokens"
        self.assertIn({"name": name, "run": "make test-tokens"}, build["steps"])

    def test_other_ways_are_found(self) -> None:
        """Each fixture has one fault and is otherwise the allowed job."""
        setup = {
            "name": "Set up Node.js",
            "uses": "actions/setup-node@abc",
            "with": {"node-version-file": ".node-version"},
        }
        checkout = {
            "name": "Check out repository",
            "uses": "actions/checkout@abc",
            "with": {"persist-credentials": "false"},
        }
        check = {"run": "cd tokens\npnpm install"}
        good = {"steps": [checkout, setup, check]}
        jobs = {"a": good, "b": {"steps": [{"run": "echo"}]}, "c": {}}
        self.assertEqual(problems({"jobs": jobs}), [])
        inputs = setup["with"]
        other = {**checkout, "with": {**checkout["with"], "ref": "main"}}
        faults = {
            "another commit": [other, setup, check],
            "no checkout": [setup, check],
            "a late checkout": [setup, checkout, check],
            "no setup": [checkout, check],
            "a late setup": [checkout, check, setup],
            "a condition": [checkout, {**setup, "if": "false"}, check],
            "a version of its own": [checkout, {**setup, "with": {"node-version": "26"}}, check],
            "a second version": [
                checkout,
                {**setup, "with": {**inputs, "node-version": "26"}},
                check,
            ],
            "another file": [
                checkout,
                {**setup, "with": {"node-version-file": ".nvmrc"}},
                check,
            ],
            "no version": [checkout, {key: setup[key] for key in ("name", "uses")}, check],
            "a second setup": [
                checkout,
                setup,
                {**setup, "with": {"node-version": "26"}},
                check,
            ],
        }
        for name, steps in faults.items():
            with self.subTest(name):
                self.assertNotEqual(problems({"jobs": {"a": {"steps": steps}}}), [])
                self.assertNotEqual(problems({"jobs": {"a": good, "b": {"steps": steps}}}), [])

    def test_spelling_does_not_matter(self) -> None:
        """Quoted keys and the short form of YAML are read like any other."""
        text = """
        "on": push
        jobs:
          "one": {steps: [{"uses": "actions/setup-node@abc", with: {"node-version": 26}}]}
          'two':
            steps:
              - "run": node --version
        """
        found = problems(load(text))
        self.assertEqual(
            found,
            [
                "one: another setup or no checkout before it",
                "two: a command without the setup before it",
            ],
        )


if __name__ == "__main__":
    unittest.main()
