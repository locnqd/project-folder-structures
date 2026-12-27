"""Open one issue when a command on a page failed in this run. Needs GH_TOKEN, GITHUB_REPOSITORY and GITHUB_RUN_ID.

A computer that GitHub could not start is not a fault of a page: only the steps in STEPS count. A job that was skipped counts too: on a Monday all are due.
"""

import json
import os
import subprocess

TITLE = "A command on a page fails"
STEPS = ("Run the pages", "Check the workflows")


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout


def main() -> None:
    repo, run = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"]
    jobs = json.loads(gh("run", "view", run, "--repo", repo, "--json", "jobs"))["jobs"]
    failed = [job for job in jobs if job["conclusion"] == "skipped" or any(step["name"] in STEPS and step["conclusion"] in ("failure", "timed_out", "cancelled") for step in job["steps"])]
    print(f"{len(jobs)} jobs, {len(failed)} with a page that fails, or skipped")
    if not failed:
        return
    is_open = [issue for issue in json.loads(gh("issue", "list", "--repo", repo, "--state", "open", "--search", f'"{TITLE}" in:title', "--limit", "100", "--json", "number,title")) if issue["title"] == TITLE]
    if is_open:
        print(f"issue {is_open[0]['number']} is still open, so no second one")
        return
    lines = ["The weekly run of the commands on the pages failed here, or was skipped:", "", *[f"- [{job['name']}]({job['url']})" for job in failed], "", "Look for `FAIL` in the log. Close this issue when the run passes again. While it is open, no second one is opened."]
    print(gh("issue", "create", "--repo", repo, "--title", TITLE, "--body", "\n".join(lines)))


if __name__ == "__main__":
    main()
