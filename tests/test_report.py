"""tools/report.py with a stand-in for GitHub: when is an issue opened? Usage: python3 -m unittest tests/test_report.py"""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import report  # noqa: E402


def job(step: str, conclusion: str) -> dict:
    return {"name": "windows", "url": "https://example.invalid", "conclusion": conclusion, "steps": [{"name": step, "conclusion": conclusion}]}


class Report(unittest.TestCase):
    def opened(self, jobs: list[dict], issues: list[dict]) -> int:
        calls = []

        def gh(*args: str) -> str:
            calls.append(args[:2])
            return {"run": json.dumps({"jobs": jobs}), "issue": json.dumps(issues)}[args[0]]

        with mock.patch.object(report, "gh", gh), mock.patch.dict(os.environ, {"GITHUB_REPOSITORY": "a/b", "GITHUB_RUN_ID": "1"}):
            report.main()
        return calls.count(("issue", "create"))

    def test_when_an_issue_is_opened(self):
        bad, good = job(report.STEPS[0], "failure"), job(report.STEPS[1], "success")
        self.assertEqual(self.opened([good, bad, bad], []), 1)
        self.assertEqual(self.opened([bad], [{"number": 1, "title": "something else"}]), 1)
        self.assertEqual(self.opened([bad], [{"number": 1, "title": report.TITLE}]), 0)
        self.assertEqual(self.opened([good], []), 0)
        self.assertEqual(self.opened([job(report.STEPS[1], "failure")], []), 1)
        self.assertEqual(self.opened([good, {"name": "mac", "url": "", "conclusion": "skipped", "steps": []}], []), 1)

    def test_the_steps_have_these_names_in_the_workflow(self):
        workflow = (Path(report.__file__).parents[1] / ".github/workflows/try.yml").read_text(encoding="utf-8")
        for name in report.STEPS:
            self.assertIn(f"- name: {name}\n", workflow)

    def test_what_is_no_fault_of_a_page(self):
        self.assertEqual(self.opened([{"name": "mac", "url": "", "conclusion": "cancelled", "steps": []}, job("Set up job", "failure")], []), 0)


if __name__ == "__main__":
    unittest.main()
