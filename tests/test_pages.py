"""Check tools/build.py with kinds and sets that this collection does not have yet, and what no page may say."""

import itertools
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402

PATCHES = {(part, eco): (ROOT / build.patch_name(part, eco)).read_bytes() if build.sources(part, eco) else b"" for part in build.PARTS for eco in build.ecosystems_of(part)}
KIND = {"title": "A kind", "what": "", "choose": "", "ticked": [], "listed": []}


def page(kind: dict, name: str = "trial", **ecosystem) -> str:
    """The page of a kind that starts with one command."""
    start = {"trial": {"start": [{"say": "start:", "run": "npm start-it"}], **ecosystem}}
    with mock.patch.dict(build.KINDS, {"trial": KIND | kind}), mock.patch.dict(build.ECOSYSTEMS["python"], start), mock.patch.dict(build.ECOSYSTEMS["typescript"], start):
        return build.kind_page(name, build.pages_of("trial")[name], PATCHES).decode()


class Pages(unittest.TestCase):
    def well_formed(self, text: str) -> None:
        steps = [int(number) for number in re.findall(r"^## (\d+)\. ", text, re.M)]
        self.assertEqual(steps, list(range(1, len(steps) + 1)))
        self.assertNotIn("[[", text)
        self.assertNotIn("``", text.replace("```", ""))

    def test_a_kind_without_tests(self):
        text = page({"ticked": ["agents-file"]}, "trial-python")
        self.well_formed(text)
        self.assertNotIn("uv run pytest\n", text)
        self.assertIn("uv build\n", text)

    def test_a_kind_without_blanks_and_without_a_build(self):
        text = page({"ticked": ["gitignore"]}, "trial-typescript", check="")
        self.well_formed(text)
        self.assertNotIn("FILL_ME_IN", text)
        self.assertNotIn("npm run build\n", text)

    def test_a_kind_without_parts(self):
        text = page({}, "trial-python")
        self.well_formed(text)
        self.assertNotIn("apply", text)

    def test_a_kind_without_a_program(self):
        """Git alone is enough, and no command is there for a tool of a language."""
        for name in ("novel", "research", "collection"):
            [[_, components]] = build.pages_of(name).items()
            lines = [item.run for section in build.kind_sections(components, PATCHES) for item in section.items if isinstance(item, build.Do)]
            self.assertIn("git init", lines)
            self.assertEqual({line.split(" ")[0] for line in lines}, {"git", "mkdir", "cd"}, name)
            self.assertIn("stop after step 1:", build.kind_page(name, components, PATCHES).decode())
        self.assertNotIn("research", build.ecosystems_of("ci"))

    def test_a_kind_of_two_programs(self):
        text = page({"ticked": ["decisions"], "components": [
            {"ecosystem": "typescript", "start": "trial", "folder": "web", "ticked": ["agents-file", "first-test"], "listed": []},
            {"ecosystem": "python", "start": "trial", "folder": "api", "ticked": ["agents-file", "first-test"], "listed": ["env-example"]},
        ]})
        self.well_formed(text)
        for wanted in ("first-test=web", "first-test=api", " api/tests/test_package.py\n", "`first-test` in `web`"):
            self.assertIn(wanted, text)

    def test_two_programs_that_belong_together(self):
        """One AGENTS.md and one workflow at the top speak of both, each with its folder."""
        text = PATCHES["agents-file", "vite-fastapi"].decode()
        for wanted in ("| Test | `web/` | `npx vitest run` |", "| Test | `api/` | `uv run python -m pytest` |", "| Code | `api/main.py` |"):
            self.assertIn(f"+{wanted}\n", text)
        steps = re.findall(r"(?m)^\+      - ((?:if|run): .*(?:\n\+        .*)*)", PATCHES["ci", "vite-fastapi"].decode())
        self.assertGreater(len(steps), 5)
        for step in steps:
            self.assertTrue("working-directory: " in step or step.startswith("run: pipx "), step)

    def test_a_file_of_the_part_gets_the_folder_too(self):
        """In a folder, AGENTS.md is where the part put it, so no page may leave it without the folder."""
        for (part, eco), patch in PATCHES.items():
            if patch and "free" not in build.PARTS[part] and "AGENTS.md" in build.own_files(patch):
                text = (ROOT / build.page_name(part, eco)).read_text(encoding="utf-8")
                self.assertNotIn("or `AGENTS.md`", text, f"{part} {eco}")

    def test_a_row_that_only_one_part_needs(self):
        """AGENTS.md brings the rows about the types, so whoever does not take them is told to delete them."""
        [[_, components]] = build.pages_of("app-web-api").items()
        takes = {take.key: take for take in build.offered(components)}
        agents, types = takes["agents-file", "vite-fastapi"], takes["api-types", "vite-fastapi"]
        rows = [item for section in build.kind_sections(components, PATCHES) for item in section.items if isinstance(item, build.Edit) and item.drop and "npm run write" in item.drop[-1]]
        self.assertEqual([item.when for item in rows], [build.When(every=(agents,), none=(types,))])

    def test_a_step_names_all_that_it_needs(self):
        """The rows of several parts stand in one step. Whoever took none of them has to see that it is not for him."""
        agents, first, second = build.Take("agents-file", None), build.Take("docs-user", None), build.Take("docs-dev", None)
        self.assertEqual(str(build.When(every=(agents,), some=(first, second))), "Only with `agents-file`, and with `docs-user` or `docs-dev`: ")
        self.assertEqual(str(build.When(some=(first, second), none=(agents,))), "Only with `docs-user` or `docs-dev`, but without `agents-file`: ")
        self.assertEqual(str(build.When(every=(agents, first))), "Only with `agents-file` and `docs-user`: ")

    def test_one_place_for_each_test(self):
        """Whatever a reader takes, in any order, and removes again: one row of AGENTS.md says where a test goes."""
        for eco, whole, folder in (("nextjs", "nextjs", ""), ("fastapi", "vite-fastapi", "api")):
            table = [line for line in build.added(PATCHES["agents-file", whole], "AGENTS.md") if line.startswith("|")]
            table = [line for line in table if "test" in line.split("|")[1].lower() and "Goes in" not in line and "`npx " not in line and "`uv " not in line]
            table = [line for line in table if not folder or f"`{folder}/" in line]
            code = [line for line in build.added(PATCHES["agents-file", whole], "AGENTS.md") if line.startswith("| Code |") and (not folder or f"`{folder}/" in line)]
            changes = {part: build.shared(build.Take(part, eco, folder))[0] for part in ("code-by-feature", "tests-by-kind")}

            def right(rows: list[str]) -> None:
                for feature, size in itertools.product((True, False), ("one piece", "several pieces")):
                    names = [(line.split("|")[1], line.split("|")[2]) for line in rows if "test" in line.split("|")[1].lower()]
                    named = [place for name, place in names if "one feature" in name and feature]
                    rest = [place for name, place in names if "if no other row fits" in name and (size in name or "piece" not in name)]
                    self.assertEqual(len(named or rest), 1, (names, feature, size))
                    self.assertEqual(len(named) + len(rest), len(set(named + rest)), names)
                    self.assertFalse([name for name, _ in names if "one feature" not in name and "if no other row fits" not in name], names)

            for count in range(3):
                for order, back in itertools.product(itertools.permutations(changes, count), itertools.permutations(changes, count)):
                    if set(order) != set(back):
                        continue
                    rows = first = [*code, *table]
                    right(rows)
                    for part in order:
                        self.assertIn(changes[part]["replace"], rows)
                        rows = [new for line in rows for new in (changes[part]["add"].splitlines() if line == changes[part]["replace"] else [line])]
                        right(rows)
                    for part in back:
                        text = "\n".join(rows)
                        self.assertIn(changes[part]["add"], text)
                        rows = text.replace(changes[part]["add"], changes[part]["replace"]).splitlines()
                        right(rows)
                    self.assertEqual(rows, first)
        # Without tests, a reader deletes the command, never the place.
        drops = [line for components in build.pages_of_all().values() for section in build.kind_sections(components, PATCHES) for item in section.items if isinstance(item, build.Edit) for line in item.drop]
        self.assertTrue(drops)
        self.assertFalse([line for line in drops if "if no other row fits" in line])

    def test_every_row_and_step_of_a_part_goes_with_it(self):
        """Its page names a word, and that word finds all of its rows and steps, but none of another part."""
        for part, data in build.PARTS.items():
            for eco in build.ecosystems_of(part) if "named" in data else []:
                page = build.part_page("", "", [build.Take(part, eco)], PATCHES).decode().split("## Remove it again")[1]
                self.assertIn(f"with `{data['named']}`", page)
                for other in set(build.PARTS) - {part}:
                    lines = [line for item in build.asked(other, eco, "shared") if item.get("under") for line in item["add"].splitlines()] + [str(item) for item in build.asked(other, eco, "checks")]
                    self.assertNotIn(data["named"], "".join(lines))

    def test_a_row_that_takes_the_place_of_another(self):
        """The row stands in the AGENTS.md of the part "agents-file", and all pages name that file at the top."""
        for part in build.PARTS:
            for eco in build.ecosystems_of(part):
                folder = build.inside(eco) if "in" in build.ECOSYSTEMS.get(eco, {}) else ""
                for item, alone in zip(build.shared(build.Take(part, eco, folder)), build.shared(build.Take(part, eco))):
                    if item["under"] and item["replace"]:
                        whole = build.ECOSYSTEMS[eco].get("in", eco)
                        self.assertIn(f"\n+{item['replace']}\n", PATCHES["agents-file", whole].decode())
                        self.assertIn(alone["replace"], build.part_page("", "", [build.Take(part, eco)], PATCHES).decode().split("## Remove it again")[1])
        text = (ROOT / "kinds/app-web-api.md").read_text(encoding="utf-8")
        for part, places in {"code-folders": ("web", "api"), "code-by-feature": ("web", "api"), "code-ports-adapters": ("api",)}.items():
            for place in places:
                self.assertEqual(text.count(f"Only with `{part}` in `{place}` and `agents-file`: in `AGENTS.md`, put these rows in the place of the row"), 1)

    def test_ways_to_arrange_the_code_name_each_other(self):
        """Nobody finds out only later that there was another way, or that one is enough.

        Only a backend ticks one, and a service in Go, whose folders are those of the backend.
        """
        ways = [part for part in build.PARTS if build.PARTS[part].get("one_of") == "code"]
        self.assertGreater(len(ways), 2)
        for part in ways:
            for eco in build.ecosystems_of(part):
                text = (ROOT / build.page_name(part, eco)).read_text(encoding="utf-8")
                if sum(eco in build.ecosystems_of(other) for other in ways) > 1:  # else there is no other to name
                    self.assertIn("Take one of them, or none:", text)
                for other in ways:
                    named = eco in build.ecosystems_of(other) and sum(eco in build.ecosystems_of(one) for one in ways) > 1
                    self.assertEqual(f"is for {build.PARTS[other]['suits']}." in text, named, f"{part}, {eco}: {other}")
        for name, components in build.pages_of_all().items():
            ticked = {take.part for part in components for take in part.ticked} & set(ways)
            self.assertEqual(bool(ticked), name.startswith("backend-") or name == "service-go", name)
            offered = {take.part for take in build.offered(components)} & set(ways)
            text = (ROOT / f"kinds/{name}.md").read_text(encoding="utf-8")
            # one way, and it is ticked: there is no other to name
            self.assertEqual(text.count("Take one of them, or none:"), int(bool(offered) and not (ticked and len(offered) == 1)), name)

    def test_code_folders_pages_speak_only_of_their_own_ecosystem(self):
        for eco, forbidden in {
            "vite": ("Next.js", "FastAPI", "models.py"),
            "nextjs": ("FastAPI", "models.py"),
            "fastapi": ("Next.js", "src/app/", "`lib/`"),
        }.items():
            page = (ROOT / f"parts/code-folders/{eco}.md").read_text(encoding="utf-8")
            for word in forbidden:
                self.assertNotIn(word, page, f"{eco}.md mentions {word}")

    def test_a_project_alone_gets_its_own_paths(self):
        """web/ and api/ are folders of a project with several programs. Only the last section speaks of them."""
        for eco, folder in (("vite", "web"), ("fastapi", "api")):
            for part in [part for part in build.PARTS if eco in build.ecosystems_of(part) and [item for item in build.shared(build.Take(part, eco)) if item["under"]]]:
                alone, several = (ROOT / build.page_name(part, eco)).read_text(encoding="utf-8").split("## Several projects in one repository")
                self.assertNotIn(f"`{folder}/", alone, part)
                self.assertIn(f"write `{folder}/` before each file or folder in them", several, part)

    def test_no_folder_needs_a_setting_of_another_part(self):
        """Only the part "first-test" teaches Vitest the short way @/ of Next.js."""
        for part in ("code-folders", "code-by-feature"):
            self.assertNotIn("@/", PATCHES[part, "nextjs"].decode())

    def test_the_look_sees_a_link(self):
        """With --index, Git does not see that a folder is a link that it does not track, and overwrites files there. Without it, a wrong folder looks right."""
        for path in [*ROOT.glob("kinds/*.md"), *ROOT.glob("sets/*.md"), *ROOT.glob("parts/*/*.md")]:
            lines = [line.strip() for line in re.findall(r"(?m)^ *git .*--check .*$", path.read_text(encoding="utf-8").split("## Several projects")[0])]
            self.assertEqual([line.replace("--index --check", "--check --summary") for line in lines[::2]], lines[1::2], path)
            self.assertFalse([line for line in lines[1::2] if "--index" in line], path)

    def test_no_command_of_a_kind_goes_into_another_folder(self):
        """A reader who is in the wrong folder gets errors that no page explains, so all commands run in the top folder."""
        for name, components in build.pages_of_all().items():
            lines = [item.run for section in build.kind_sections(components, PATCHES) for item in section.items if isinstance(item, build.Do) and item.run.startswith("cd ")]
            self.assertEqual(lines, ["cd my-project"], name)

    def test_a_part_that_the_reader_adds_later(self):
        """The page of the kind only names it: no command, no blank and no row of it."""
        text = page({"ticked": ["gitignore", "agents-file"], "after": ["changelog"]}, "trial-typescript")
        self.well_formed(text)
        self.assertEqual(text.split("```", 2)[2].count("changelog"), 2, "its name and its page, below the tree")

    def test_every_program_that_starts_is_asked_and_stopped(self):
        for name, components in {**build.pages_of("app"), **build.pages_of("app-web-api")}.items():
            items = dict((section.key, section.items) for section in build.kind_sections(components, PATCHES))["check"]
            serves = [place for place, item in enumerate(items) if isinstance(item, build.Do) and item.serves]
            self.assertEqual(len(serves), len([part for part in components if part.start]), name)
            for place in serves:
                self.assertIsInstance(items[place + 1], build.Ask, name)
            self.assertIn("Ctrl and C", "".join(item for item in items[serves[-1]:] if isinstance(item, str)), name)

    def test_passed_is_never_all_that_the_reader_looks_for(self):
        """pytest, Vitest and Playwright print "1 passed" beside "1 failed" too."""
        tools = [eco["test_tool"] for eco in build.ECOSYSTEMS.values() if "test_tool" in eco]
        steps = [step for part in build.PARTS.values() for step in part.get("steps", [])]
        for item in [*tools, *steps]:
            if "passed" in (item.get("passed"), item.get("sees")):
                self.assertIn("without `failed` or `error`", item.get("last", ""), item)

    def test_another_way_is_named_before_the_command_that_it_changes(self):
        """Most starters stop in a folder that has a project already, so a reader in order would learn of it too late."""
        for name, components in build.pages_of("package").items():
            data = build.ECOSYSTEMS[components[0].eco]["package"]
            items = build.kind_sections(components, PATCHES)[0].items
            for way in [way for way in data.get("ways", []) if "swap" in way]:
                [said] = [number for number, item in enumerate(items) if isinstance(item, str) and way["say"] in item]
                [start] = [number for number, item in enumerate(items) if isinstance(item, build.Do) and way["swap"][0] in item.run]
                self.assertLess(said, start, name)

    def test_the_tree_has_every_file_with_the_box_of_its_part(self):
        """Of several ways to arrange the code, the tree shows one, and the page says so."""
        for name, components in build.pages_of_all().items():
            text = (ROOT / "kinds" / f"{name}.md").read_text(encoding="utf-8")
            lines = text.split("```text\n", 1)[1].split("```", 1)[0].splitlines()
            paths, above = {}, []
            for line in lines[1:]:
                path, _, sign = line.strip().partition("  ")
                depth = (len(line) - len(line.lstrip())) // 4 - 1
                above = [*above[:depth], path]
                paths["".join(above)] = sign.strip()
            ticked = {take for part in components for take in part.ticked}
            takes = [*build.offered(components), *build.added_after(components)]
            for take in [take for take in takes if PATCHES[take.key]]:  # the others bring no file
                box, hidden = f"[{'x' if take in ticked else ' '}] {take.part}", take not in build.in_place_of(takes)
                self.assertEqual(any(box in sign for sign in paths.values()), not hidden, f"{name}: {take}")
                for file in [] if hidden else build.files_of(take, PATCHES):
                    self.assertTrue([path for path, sign in paths.items() if sign == box and (path == file or (path.endswith("/") and file.startswith(path)))], f"{name}: {file}")
            self.assertEqual("The tree shows `code-folders`. The other" in text, any(take not in build.in_place_of(takes) for take in takes), name)

    def test_a_folder_with_one_thing_shares_its_line(self):
        lines = build.tree({"a/b/one.md": "[x] one", "c/two.md": "", "c/...": "", "d/": "", ".top": ""})
        self.assertEqual(lines, ["my-project/", "    a/b/one.md  [x] one", "    c/", "        two.md", "        ...", "    d/", "    .top"])

    def test_files_of_one_part_share_the_line_of_their_folder(self):
        """The folders stay, because they are what the reader looks for. A file of the starter or of another part keeps its own line."""
        lines = build.tree({"a/1": "[ ] a", "a/2": "[ ] a", "b/1": "[ ] a", "b/2": "[x] b", "c/1": "", "c/2": "", "d/x/1": "[ ] a", "d/y/1": "[ ] a"})
        self.assertEqual([" ".join(line.split()) for line in lines[1:]], ["a/ [ ] a", "b/", "1 [ ] a", "2 [x] b", "c/", "1", "2", "d/", "x/1 [ ] a", "y/1 [ ] a"])

    def test_the_front_page_has_every_part_once(self):
        found = re.findall(r"(?m)^\| \[`([^`]+)`\]\(parts/", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertEqual(sorted(found), sorted(build.PARTS))

    def test_what_the_tree_holds_back(self):
        for name, file, held in (("a/", "a/b/c", True), ("...", "x", True), ("...", "new/x", False), ("a/...", "a/x", True), ("a/...", "a/b/x", False), ("a/x", "a/x", True), ("a/x", "a/xy", False)):
            self.assertEqual(build.Place(name).holds(file), held, (name, file))

    def test_a_wrong_name_is_an_error(self):
        for where, data in ((build.KINDS, {"ticked": ["no-such-part"]}), (build.KINDS, {"components": [{"ecosystem": "vite", "after": ["no-such-part"]}]}), (build.SETS, {"parts": ["ci", "no-such-part"]})):
            with mock.patch.dict(where, {"trial": data}), self.assertRaisesRegex(build.Wrong, "trial.toml.*no-such-part"):
                build.check_names()
        with mock.patch.dict(build.KINDS, {"trial": KIND}), self.assertRaisesRegex(build.Wrong, "trial.toml gets no page"):
            build.check_names()

    def test_two_parts_with_the_same_file(self):
        programs = [{"ecosystem": eco, "start": "trial", "folder": eco, "ticked": ["ci"], "listed": []} for eco in ("python", "typescript")]
        with self.assertRaises(build.Wrong):
            page({"components": programs})

    def test_a_set_with_languages(self):
        with mock.patch.dict(build.SETS, {"trial": {"parts": ["first-test", "ci", "decisions"]}}):
            pages = build.set_pages("trial")
        self.assertEqual(sorted(pages), [f"trial-{eco}" for eco in sorted(build.ECOSYSTEMS) if eco in build.ecosystems_of("ci") and eco in build.ecosystems_of("first-test")])
        self.well_formed(build.part_page("A set", "", pages["trial-python"], PATCHES).decode())

    def test_a_page_that_installs_a_test_tool_names_the_file_that_changes(self):
        for part, eco in PATCHES:
            tool = build.ECOSYSTEMS.get(eco, {}).get("test_tool", {})
            if "add" in tool and tool["add"] in build.say(build.Take(part, eco), "needs"):
                [saved] = [item for item in build.part_sections([build.Take(part, eco)], PATCHES)[0].items if f"`{build.START}`" in item]
                self.assertIn(f"`{tool['manifest']}`", saved, f"{part}, {eco}")

    def test_no_page_and_no_part_throws_work_away(self):
        for path in [*ROOT.glob("*.md"), *ROOT.glob("kinds/*.md"), *ROOT.glob("sets/*.md"), *ROOT.glob("parts/**/*"), *ROOT.glob("parts/**/.*")]:
            if path.is_file() and "__pycache__" not in path.parts:
                found = re.search(r"branch -D|--force|reset --hard|git clean|checkout --|rm -r|[Dd]elete the (files|folder)", path.read_text(encoding="utf-8"))
                self.assertIsNone(found, path)

    def test_a_list_of_notes_is_not_taken_apart(self):
        for path in [*ROOT.glob("sets/*.md"), *ROOT.glob("kinds/*.md"), *ROOT.glob("parts/*/*.md")]:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"`.`, `.`, `.`", path)

    def test_no_page_takes_a_file_back_with_git(self):
        for path in [*ROOT.glob("sets/*.md"), *ROOT.glob("kinds/*.md"), *ROOT.glob("parts/*/*.md")]:
            if path.parent.name != "work-tracker":
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"git (restore|checkout)", path)

    def test_add_prints_the_row_that_the_pages_of_kinds_show(self):
        for part, data in build.PARTS.items():
            rows = [line for item in data.get("shared", []) if item["file"] == "AGENTS.md" for line in item["add"].splitlines()]
            if data.get("free", {}).get("row") and rows:
                self.assertEqual(build.free_rows(part, data["free"].get("was") or data["free"]["path"]), rows, part)  # as build.base

    def test_another_row_with_the_same_path_does_not_stand_for_a_row(self):
        row = "| The plan | `notes/` |"
        for text, wanted in ((f"{row}\n", True), ("| A chapter | `chapters/` |\n", False)):
            with mock.patch.object(build, "written_by_hand", return_value=text):
                self.assertEqual(build.brought_by_hand("novel", [row]), wanted)
        with mock.patch.object(build, "written_by_hand", return_value="| What we read | `notes/` |\n"), self.assertRaises(build.Wrong):
            build.brought_by_hand("novel", [row])
        # A second row, which the file rightly lacks, does not let the first one through.
        with mock.patch.object(build, "written_by_hand", return_value="| What we read | `notes/` |\n"), self.assertRaises(build.Wrong):
            build.brought_by_hand("novel", [row, "| A decision | `docs/decisions/` |"])

    def test_a_part_that_guards_a_secret_is_not_skipped(self):
        text = (ROOT / "parts/env-example/README.md").read_text(encoding="utf-8")
        [nothing] = [line for line in text.splitlines() if "`Nothing to add.`" in line]
        self.assertIn("Still do what they say about `.gitignore`", nothing)
        self.assertNotIn("skip all other steps", nothing)

    def test_a_page_warns_before_it_changes_or_chooses_a_file(self):
        """A file of the reader may stand where one of ours would go, and it may be a link."""
        for path in [*ROOT.glob("sets/*.md"), *ROOT.glob("kinds/*.md"), *ROOT.glob("parts/*/*.md")]:
            text = path.read_text(encoding="utf-8")
            changes = [found.start() for found in re.finditer(r"(?m)^ *git add |at the end of (the table|`)|in the place of|Replace each `FILL_ME_IN`", text)]
            added = re.search(r"(?m)^git -c alias\.part=.* part add ", text)
            if path.parent.name == "kinds":  # its folder was empty a minute ago
                self.assertFalse(build.EDITS in text or build.KEPT in text, path)
            elif re.search(r"(?m)^## \d+\. ", text):
                first = text.find("## Before you start")
                for said in [build.EDITS, *([build.KEPT] if added else [])]:
                    self.assertTrue(first < text.find(said) < min([at for at in changes if at > first] + [text.find("## 1. ")]), path)
                    self.assertNotRegex(text[first:text.find(said)], "`git add|ignore", path)

    def test_a_function_that_a_page_names_is_in_the_file(self):
        for eco, data in build.ECOSYSTEMS.items():
            for name in re.findall(r"function `(\w+)`|`(\w+)` function", data.get("example", {}).get("exists", "")):
                files = "".join(path.read_text(encoding="utf-8") for path, *_ in build.sources("example", eco).values())
                self.assertIn(f" {''.join(name)}(", files, eco)

    def test_the_checks_run_once_per_change(self):
        """Private repositories pay for the minutes: a push counts only on the main branch."""
        for eco in build.ecosystems_of("ci"):
            self.assertRegex(PATCHES["ci", eco].decode(), r"(?m)^\+  pull_request:\n\+  push:\n\+    branches: \[main, master\] #")

    def test_a_receipt_names_nothing_that_cannot_be_found(self):
        for patch in PATCHES.values():
            self.assertNotRegex(patch.decode(), r"(?m)^\+.*\b[0-9a-f]{40}\b")

    def test_before_you_start_names_lock_files_that_install_steps_change(self):
        """A loose lock file must be committed first if a step on the page rewrites and stages it."""
        for eco, wanted in (("nextjs", "package-lock.json"), ("vite-fastapi", "web/package-lock.json")):
            [before] = [item for item in build.part_sections([build.Take("e2e", eco)], PATCHES)[0].items if f"`{build.START}`" in item]
            self.assertIn(f"`{wanted}`", before)
        for eco, wanted in (("nextjs", "package-lock.json"), ("vite", "package-lock.json"), ("fastapi", "uv.lock")):
            [before] = [item for item in build.part_sections([build.Take("first-test", eco)], PATCHES)[0].items if f"`{build.START}`" in item]
            self.assertIn(f"`{wanted}`", before)

    def test_no_part_of_a_kind_brings_a_file_that_the_starter_writes(self):
        """A kind page says that a `keep` line at `look` means that the folder was not empty."""
        for name, components in build.pages_of_all().items():
            written = {f"{part.folder}/{file}".lstrip("/") for part in components if part.start for file in build.ECOSYSTEMS[part.eco][part.start].get("writes", [])}
            brought = {file for take in [*build.offered(components), *build.added_after(components)] for file in build.files_of(take, PATCHES)}
            self.assertEqual(written & brought, set(), name)

    def test_each_kind_page_looks_for_private_keys_before_the_first_commit(self):
        for name, components in build.pages_of_all().items():
            save = dict((section.key, section.items) for section in build.kind_sections(components, PATCHES))["save"]
            [check] = [item for item in save if isinstance(item, build.Do) and item.run.startswith("git check-ignore ")]
            self.assertEqual(check.prints[-2:], build.KEY_FILES, name)

    def test_each_kind_is_tried_on_each_system(self):
        """try.yml names the kinds of each job, so a new kind is not tried until it is in its lists.

        Linux with zsh runs only the apps. The choices run only on Linux, with bash.
        A word such as "1of3" gives a job one slice of its trials, so all slices have to be there.
        """
        workflow = (ROOT / ".github/workflows/try.yml").read_text(encoding="utf-8")
        tried: dict[tuple[str, str, str], set[str]] = {}
        slices: dict[tuple[str, str, str], list[str]] = {}
        for system, shell, what in re.findall(r'(?m)^ *- \{ os: (\w+)-latest, shell: (\w+), crlf: "\w+", what: ([^}]+) \}', workflow):
            words = what.split()
            cut = [word for word in words if re.fullmatch(r"\d+of\d+", word)]
            self.assertLessEqual(len(cut), 1, what)  # try_pages.py reads one
            slices.setdefault((system, shell, " ".join(word for word in words if word not in cut)), []).extend(cut or ["1of1"])
            for way in {"kinds", "choices"} & set(words):
                tried.setdefault((system, shell, way), set()).update(set(words) & set(build.KINDS) or set(build.KINDS))
            for word in {"shell", "parts", "pages", "cases"} & set(words):
                tried.setdefault((system, shell, "words"), set()).update({"pages", "cases"} if word == "parts" else {word})
        for job, found in slices.items():
            count = len(found)
            self.assertEqual(sorted(found), [f"{number}of{count}" for number in range(1, count + 1)], job)
        for job in [("ubuntu", "bash", "kinds"), ("ubuntu", "bash", "choices"), ("windows", "powershell", "kinds"), ("windows", "pwsh", "kinds"), ("macos", "zsh", "kinds")]:
            self.assertEqual(set(build.KINDS) - tried.get(job, set()), set(), job)
        for system, shell in [("ubuntu", "bash"), ("windows", "powershell"), ("windows", "pwsh"), ("macos", "zsh")]:
            self.assertEqual(tried.get((system, shell, "words")), {"shell", "pages", "cases"}, (system, shell))


if __name__ == "__main__":
    unittest.main()
