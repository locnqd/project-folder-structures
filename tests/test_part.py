"""Tries part.sh in real repositories, with core.autocrlf off and on. It makes its own collection and patches."""

import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROW = "| A choice that somebody will question later | `{}/`, see its README |"
HEAD = f"row: {ROW}\nalso: doc/adr docs/adr adr\nsource: https://example.invalid/collection\n"
FILES = {"README.md": "# Decisions\n", "template.md": "Name, date, reason.\n", "old/one.md": "One.\n"}
ADDED = ["docs/decisions/README.md", "docs/decisions/old/one.md", "docs/decisions/template.md"]


class Autocrlf(unittest.TestCase):
    crlf = "false"

    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name).resolve()
        config = self.dir / "config"
        config.write_text(f"[user]\n\tname = t\n\temail = t@example.invalid\n[init]\n\tdefaultBranch = main\n[core]\n\tautocrlf = {self.crlf}\n", encoding="utf-8")
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
        self.collection = self.dir / "project-folder-structures"
        self.collection.mkdir()
        shutil.copy(os.environ.get("PART_SH", ROOT / "part.sh"), self.collection / "part.sh")
        self.patch("sample", FILES, HEAD)
        self.project = self.repo("project")

    # --- helpers

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.project, env=self.env, check=True, capture_output=True, text=True).stdout

    def write(self, name, text="mine\n", cwd=None):
        path = (cwd or self.project) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def repo(self, name):
        folder = self.dir / name
        folder.mkdir(parents=True)
        self.git("init", "-q", cwd=folder)
        return folder

    def patch(self, part, files, head=""):
        made = self.repo(f"made-{part}")
        for name, text in files.items():
            (made / name).parent.mkdir(parents=True, exist_ok=True)
            (made / name).write_bytes(text.encode())
        self.git("-c", "core.autocrlf=false", "add", ".", cwd=made)
        difference = self.git("diff", "--cached", "--default-prefix", "--no-color", cwd=made)
        target = self.collection / "patches" / f"{part}.patch"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((head + difference).encode())

    def part(self, *args, cwd=None, script="../project-folder-structures/part.sh"):
        """The line that a page prints. Here a part and its path may stand as two words."""
        if len(args) == 3 and args[1] in ("sample", "content", "bare", "top", "choices", "notes", "../sample", "nothing") and "=" not in args[2]:
            args = (args[0], f"{args[1]}={args[2]}")
        return subprocess.run(["git", "-c", f"alias.part=!sh {script}", "part", *args], cwd=cwd or self.project, env=self.env, capture_output=True, text=True, timeout=60)

    def ok(self, *args, **how):
        done = self.part(*args, **how)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def stops(self, words, *args, **how):
        """It ends with one plain sentence, and the project is as before."""
        folder = how.get("cwd") or self.project
        before = self.state(folder)
        done = self.part(*args, **how)
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn(words, done.stderr)
        self.assertEqual(self.state(folder), before)
        return done

    def state(self, folder):
        found = {}
        for top, folders, files in os.walk(folder):
            folders[:] = [name for name in folders if name != ".git"]
            for name in [*folders, *files]:
                path = Path(top) / name
                found[path.relative_to(folder).as_posix()] = path.read_bytes() if path.is_file() else None
        listed = subprocess.run(["git", "ls-files", "-s"], cwd=folder, env=self.env, capture_output=True, text=True).stdout
        return found, listed

    def staged(self):
        return self.git("diff", "--cached", "--name-only").split()

    def note(self, name="sample.docs.decisions"):
        return tomllib.loads((self.project / ".parts" / f"{name}.toml").read_text(encoding="utf-8"))

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "c")

    def link(self, target, name):
        try:
            os.symlink(target, self.project / name, target_is_directory=target.is_dir())
        except OSError:
            self.skipTest("this computer allows no links")

    # --- look and add

    def test_look_changes_nothing(self):
        before = self.state(self.project)
        out = self.ok("look", "sample", "docs/decisions")
        self.assertEqual(out.splitlines(), ["sample at docs/decisions", *[f"  add {name}" for name in ADDED],
                                            'Put this row into the table "Where new things go" in AGENTS.md:', ROW.format("docs/decisions"), "Nothing was changed."])
        self.assertEqual(self.state(self.project), before)

    def test_add_in_a_repository_without_a_commit(self):
        out = self.ok("add", "sample", "docs/decisions")
        self.assertIn("Added. The note is .parts/sample.docs.decisions.toml.", out)
        self.assertEqual(self.staged(), [".parts/sample.docs.decisions.toml", *ADDED])
        note = self.note()
        self.assertEqual((note["part"], note["path"], note["source"]), ("sample", "docs/decisions", "https://example.invalid/collection"))
        self.assertEqual(note["files"], {name: self.git("rev-parse", f":docs/decisions/{name}").strip() for name in FILES})
        self.assertEqual(self.git("diff", "--name-only"), "")  # an unchanged file counts as unchanged

    def test_add_prints_no_warning(self):
        self.assertEqual(self.part("add", "sample", "docs/decisions").stderr, "")  # not about line endings either

    def test_a_slash_at_the_end(self):
        self.ok("add", "sample", "docs/decisions/")
        self.assertEqual(self.note()["path"], "docs/decisions")

    def test_other_changes_of_the_reader_stay_as_they_are(self):
        self.write("code.txt", "1\n")
        self.commit()
        self.write("code.txt", "2\n")
        self.git("add", "code.txt")
        self.write("code.txt", "3\n")
        self.write("loose.txt")
        self.ok("add", "sample", "docs/decisions")
        self.ok("remove", "sample", "docs/decisions")
        self.assertEqual(self.git("status", "--porcelain").splitlines(), ["MM code.txt", "?? loose.txt"])

    def test_a_file_of_the_reader_is_left(self):
        self.write("docs/decisions/template.md")
        out = self.ok("add", "sample", "docs/decisions")
        self.assertIn("keep docs/decisions/template.md: you have a file of that name", out)
        self.assertEqual((self.project / "docs/decisions/template.md").read_text(), "mine\n")
        self.assertNotIn("template.md", self.note()["files"])
        self.assertNotIn("docs/decisions/template.md", self.staged())

    def test_a_link_of_a_files_name_is_left(self):
        self.write("kept.md")
        (self.project / "docs/decisions").mkdir(parents=True)
        self.link(self.dir / "nowhere.md", "docs/decisions/template.md")
        self.assertIn("keep docs/decisions/template.md", self.ok("add", "sample", "docs/decisions"))
        self.assertFalse((self.dir / "nowhere.md").exists())

    def test_a_file_that_only_git_still_has_is_left(self):
        self.write("docs/decisions/template.md")
        self.git("add", ".")
        (self.project / "docs/decisions/template.md").unlink()
        self.assertIn("keep docs/decisions/template.md", self.ok("add", "sample", "docs/decisions"))
        self.assertFalse((self.project / "docs/decisions/template.md").exists())

    def test_our_readme_stays_out_of_a_folder_with_other_files(self):
        self.write("docs/decisions/0001.md")
        out = self.ok("add", "sample", "docs/decisions")
        self.assertIn("leave out docs/decisions/README.md: the folder holds other files already", out)
        self.assertFalse((self.project / "docs/decisions/README.md").exists())
        self.assertTrue((self.project / "docs/decisions/old/one.md").exists())

    def test_a_readme_that_is_content_comes_along(self):
        self.patch("content", FILES, "readme: yes\n")
        self.write("notes/other.md")
        self.assertIn("add notes/README.md", self.ok("add", "content", "notes"))

    def test_a_name_with_other_capitals_is_left(self):
        self.write("docs/decisions/readme.md")
        out = self.ok("add", "sample", "docs/decisions")
        self.assertIn("keep docs/decisions/README.md: your file has other capitals in its name", out)
        self.assertEqual(sorted(os.listdir(self.project / "docs/decisions")), ["old", "readme.md", "template.md"])
        self.assertEqual((self.project / "docs/decisions/readme.md").read_text(), "mine\n")

    def test_nothing_to_add_writes_no_note(self):
        for name in ADDED:
            self.write(name)
        self.assertIn("Nothing to add.", self.ok("add", "sample", "docs/decisions"))
        self.assertFalse((self.project / ".parts").exists())

    def test_reminds_of_a_usual_other_folder(self):
        self.write("doc/adr/1.md")
        for mode in ("look", "add"):
            self.assertIn("You have `doc/adr/` already.", self.ok(mode, "sample", "docs/decisions"))

    def test_does_not_remind_of_the_chosen_folder(self):
        self.write("doc/adr/1.md")
        self.assertNotIn("already. Is that", self.ok("look", "sample", "doc/adr"))

    def test_no_row_when_agents_md_has_it(self):
        self.write("AGENTS.md", ROW.format("docs/decisions") + "\n")
        self.assertNotIn("Put this row", self.ok("add", "sample", "docs/decisions"))
        self.assertEqual((self.project / "AGENTS.md").read_text(), ROW.format("docs/decisions") + "\n")

    def test_a_longer_path_in_agents_md_is_not_this_one(self):
        self.write("AGENTS.md", "`old-docs/decisions/` and `docsXdecisions/`\n")
        self.assertIn("Put this row", self.ok("look", "sample", "docs/decisions"))

    def test_a_dot_in_the_path_is_only_a_dot(self):
        self.write("AGENTS.md", "`axb/`\n")
        self.assertIn("Put this row", self.ok("look", "sample", "a.b"))

    def test_agents_md_is_never_changed(self):
        self.write("AGENTS.md", "# About\n")
        self.ok("add", "sample", "docs/decisions")
        self.ok("remove", "sample", "docs/decisions")
        self.assertEqual((self.project / "AGENTS.md").read_text(), "# About\n")

    def test_add_twice(self):
        self.ok("add", "sample", "docs/decisions")
        self.stops("`sample` was added at `docs/decisions` before.", "add", "sample", "docs/decisions")
        self.commit()
        (self.project / ".parts/sample.docs.decisions.toml").unlink()
        self.stops("was added at `docs/decisions` before.", "add", "sample", "docs/decisions")

    def test_the_same_part_at_two_paths(self):
        self.ok("add", "sample", "a/decisions")
        self.ok("add", "sample", "b/decisions")
        self.ok("remove", "sample", "a/decisions")
        self.assertFalse((self.project / "a").exists())
        self.assertTrue((self.project / "b/decisions/template.md").exists())

    def test_two_paths_with_one_note_name(self):
        self.ok("add", "sample", "a/b")
        for mode in ("look", "add", "remove"):
            self.stops("`.parts/sample.a.b.toml` is the note for `a/b`, so `a.b` cannot have one.", mode, "sample", "a.b")

    def test_nothing_stays_when_the_note_cannot_be_written(self):
        self.write(".gitattributes", "*.toml filter=no\n")
        self.git("config", "filter.no.clean", "false")
        self.git("config", "filter.no.required", "true")
        self.write("docs/mine.md")
        self.git("add", "docs")
        before = self.state(self.project)
        done = self.part("add", "sample", "docs/decisions")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("nothing was added", done.stderr)
        self.assertNotIn("left over", done.stderr)
        self.assertEqual(self.state(self.project)[1], before[1])
        self.assertEqual([name for name, data in self.state(self.project)[0].items() if data is not None], [".gitattributes", "docs/mine.md"])

    @unittest.skipIf(sys.platform == "win32", "Git for Windows finds its own `rm` first")
    def test_nothing_stays_when_rm_fails_too(self):
        self.write(".gitattributes", "*.toml filter=no\n")
        self.git("config", "filter.no.clean", "false")
        self.git("config", "filter.no.required", "true")
        self.write("bin/rm", "#!/bin/sh\nexit 1\n", cwd=self.dir)
        (self.dir / "bin/rm").chmod(0o755)
        self.env["PATH"] = f"{self.dir / 'bin'}{os.pathsep}{self.env['PATH']}"
        done = self.part("add", "sample", "docs/decisions")
        self.assertIn("nothing was added. Delete `.parts/sample.docs.decisions.toml`, which is left over.", done.stderr)
        self.assertEqual(self.staged(), [])
        left = [name for name, data in self.state(self.project)[0].items() if data is not None]
        self.assertEqual(left, [".gitattributes", ".parts/sample.docs.decisions.toml"])

    def test_the_top_folder_only_for_a_part_that_allows_it(self):
        self.patch("bare", {"README.md": "x\n"})
        self.stops("This part needs a folder of its own.", "add", "bare", ".")
        self.patch("top", {"notes.md": "x\n", "README.md": "y\n"}, "top: yes\nrow: | Notes | `{}/notes.md` |\n")
        out = self.ok("add", "top", ".")
        self.assertIn("add notes.md", out)
        self.assertIn("| Notes | `notes.md` |", out)
        self.assertEqual(self.note("top.top")["path"], ".")
        self.ok("remove", "top", ".")
        self.assertEqual(self.staged(), [])

    def test_a_collection_in_another_place_with_a_space(self):
        self.write(".gitattributes", (ROOT / ".gitattributes").read_text(encoding="utf-8"), cwd=self.collection)
        self.git("init", "-q", cwd=self.collection)
        self.git("add", ".", cwd=self.collection)
        self.git("commit", "-qm", "c", cwd=self.collection)
        clone = self.dir / "far away" / "copy"
        self.git("clone", "-q", str(self.collection), str(clone))
        self.assertNotIn(b"\r", (clone / "part.sh").read_bytes())
        self.ok("add", "sample", "docs/decisions", script=f'"{(clone / "part.sh").as_posix()}"')
        self.assertEqual(self.note()["commit"], self.git("rev-parse", "HEAD", cwd=clone).strip())

    def test_a_linked_worktree(self):
        self.write("a")
        self.commit()
        self.git("init", "-q", cwd=self.collection)
        self.git("add", ".", cwd=self.collection)
        self.git("commit", "-qm", "c", cwd=self.collection)
        other = self.dir / "other"
        self.git("worktree", "add", "-q", str(other))
        self.ok("add", "sample", "docs/decisions", cwd=other)
        note = tomllib.loads((other / ".parts/sample.docs.decisions.toml").read_text(encoding="utf-8"))
        self.assertEqual(note["commit"], self.git("rev-parse", "HEAD", cwd=self.collection).strip())
        self.ok("remove", "sample", "docs/decisions", cwd=other)
        self.assertFalse((other / "docs").exists())

    # --- remove

    def test_remove(self):
        self.ok("add", "sample", "docs/decisions")
        self.write("docs/decisions/mine.md")
        self.write("AGENTS.md", ROW.format("docs/decisions") + "\n")
        out = self.ok("remove", "sample", "docs/decisions")
        for name in ADDED:
            self.assertIn(f"removed: {name}", out)
        self.assertIn("AGENTS.md still names it.", out)
        self.assertEqual(sorted(self.state(self.project)[0]), ["AGENTS.md", "docs", "docs/decisions", "docs/decisions/mine.md"])
        self.assertEqual(self.staged(), [])

    def test_remove_after_a_commit_and_a_fresh_clone(self):
        self.ok("add", "sample", "docs/decisions")
        self.commit()
        self.git("clone", "-q", str(self.project), str(self.dir / "clone"))
        clone = self.dir / "clone"
        self.assertEqual(b"\r\n" in (clone / "docs/decisions/template.md").read_bytes(), self.crlf == "true")
        out = self.ok("remove", "sample", "docs/decisions", cwd=clone)
        self.assertNotIn("kept", out)
        self.assertFalse((clone / "docs").exists())
        self.assertFalse((clone / ".parts").exists())

    def test_remove_a_part_that_left_the_collection(self):
        self.ok("add", "sample", "docs/decisions")
        (self.collection / "patches/sample.patch").unlink()
        self.stops("There is no part `sample`.", "look", "sample", "docs/decisions")
        self.stops("There is no part `../sample`.", "remove", "../sample", "docs/decisions")
        self.assertIn("removed: docs/decisions/template.md", self.ok("remove", "sample", "docs/decisions"))
        self.assertEqual(self.staged(), [])

    def test_remove_keeps_a_changed_file(self):
        self.ok("add", "sample", "docs/decisions")
        self.write("docs/decisions/template.md")
        out = self.ok("remove", "sample", "docs/decisions")
        self.assertIn("kept, because you changed it or took it out of Git: docs/decisions/template.md", out)
        self.assertNotIn("still names it", out)
        self.assertEqual((self.project / "docs/decisions/template.md").read_text(), "mine\n")

    def test_remove_keeps_a_change_that_is_only_staged(self):
        self.ok("add", "sample", "docs/decisions")
        path = self.project / "docs/decisions/template.md"
        was = path.read_bytes()
        self.write("docs/decisions/template.md")
        self.git("add", ".")
        path.write_bytes(was)
        self.assertIn("kept", self.ok("remove", "sample", "docs/decisions"))
        self.assertEqual(self.git("show", ":docs/decisions/template.md"), "mine\n")

    def test_remove_keeps_a_file_taken_out_of_git(self):
        self.ok("add", "sample", "docs/decisions")
        self.git("rm", "-q", "--cached", "docs/decisions/template.md")
        self.assertIn("kept", self.ok("remove", "sample", "docs/decisions"))
        self.assertTrue((self.project / "docs/decisions/template.md").exists())

    def test_remove_says_what_is_gone_already(self):
        self.ok("add", "sample", "docs/decisions")
        (self.project / "docs/decisions/template.md").unlink()
        self.assertIn("gone already: docs/decisions/template.md", self.ok("remove", "sample", "docs/decisions"))

    def test_remove_after_the_folder_was_renamed(self):
        self.ok("add", "sample", "docs/decisions")
        (self.project / "docs/decisions").rename(self.project / "docs/adr")
        self.stops("None of its files is at `docs/decisions`.", "remove", "sample", "docs/decisions")

    def test_remove_without_a_note(self):
        self.stops("No note says that `sample` is at `docs/decisions`.", "remove", "sample", "docs/decisions")

    def test_remove_does_not_leave_the_folder(self):
        self.ok("add", "sample", "docs/decisions")
        note = self.project / ".parts/sample.docs.decisions.toml"
        self.write("docs/mine.md", "x\n")
        blob = self.git("hash-object", "docs/mine.md").strip()
        self.git("add", "docs/mine.md")
        note.write_text(note.read_text() + f'"../mine.md" = "{blob}"\n')
        done = self.part("remove", "sample", "docs/decisions")
        self.assertIn("which is outside the folder", done.stderr)
        self.assertTrue((self.project / "docs/mine.md").exists())
        for name in ADDED:
            self.assertTrue((self.project / name).exists(), name)  # the bad line is last, and nothing went before it
        self.assertNotIn("removed", done.stdout)

    def test_remove_follows_no_link(self):
        self.ok("add", "sample", "docs/decisions")
        outside = self.dir / "outside"
        (self.project / "docs/decisions/old").rename(outside)
        self.link(outside, "docs/decisions/old")
        done = self.part("remove", "sample", "docs/decisions")
        self.assertIn("`docs/decisions/old` is a link to another place.", done.stderr)
        self.assertTrue((outside / "one.md").exists())
        self.assertTrue((self.project / "docs/decisions/README.md").exists())  # it stands before old/ in the note

    def test_remove_with_a_note_that_git_does_not_hold(self):
        self.ok("add", "sample", "docs/decisions")
        self.git("rm", "-q", "--cached", ".parts/sample.docs.decisions.toml")
        self.ok("remove", "sample", "docs/decisions")
        self.assertFalse((self.project / ".parts/sample.docs.decisions.toml").exists())
        self.assertEqual(self.staged(), [])

    def test_remove_says_nothing_is_removed_when_git_cannot(self):
        self.ok("add", "sample", "docs/decisions")
        (self.project / ".git/index.lock").write_bytes(b"")
        done = self.stops("Git could not take the files out.", "remove", "sample", "docs/decisions")
        self.assertNotIn("removed", done.stdout)

    def test_a_note_that_is_a_link(self):
        (self.project / ".parts").mkdir()
        self.link(self.dir / "outside.toml", ".parts/sample.d.toml")  # it leads to nothing
        for mode in ("look", "add", "remove"):
            self.stops("`.parts/sample.d.toml` is a link to another place.", mode, "sample", "d")
        self.assertFalse((self.dir / "outside.toml").exists())

    def test_another_repository_in_the_environment(self):
        other = self.repo("other")
        self.env["GIT_DIR"] = "../other/.git"
        self.env["GIT_INDEX_FILE"] = str(other / ".git/index")
        self.ok("add", "sample", "docs/decisions")
        del self.env["GIT_DIR"], self.env["GIT_INDEX_FILE"]
        self.assertEqual(self.staged(), [".parts/sample.docs.decisions.toml", *ADDED])
        self.assertEqual(self.git("ls-files", cwd=other), "")

    def test_a_name_that_only_looks_like_ds_store(self):
        self.write("docs/decisions/xDS_Store")
        self.assertIn("leave out docs/decisions/README.md", self.ok("look", "sample", "docs/decisions"))

    def test_a_sparse_checkout_stops(self):
        words = "Git shows only some of the folders here. Run `git sparse-checkout disable` first"
        self.ok("add", "sample", "docs/decisions")
        self.commit()
        self.git("sparse-checkout", "set", "--cone", ".parts")
        for args in (["look", "sample", "other"], ["add", "sample", "other"], ["remove", "sample", "docs/decisions"]):
            self.stops(words, *args)
        self.git("sparse-checkout", "disable")
        self.ok("remove", "sample", "docs/decisions")

    def test_a_linked_worktree_with_its_own_sparse_checkout_stops(self):
        self.write("a")
        self.commit()
        other = self.dir / "other"
        self.git("worktree", "add", "-q", str(other))
        self.git("sparse-checkout", "set", "--cone", ".parts", cwd=other)
        self.stops("Git shows only some of the folders here.", "add", "sample", "docs/decisions", cwd=other)
        self.ok("add", "sample", "docs/decisions")

    @unittest.skipIf(sys.platform == "win32" or os.geteuid() == 0, "Windows and root write into every folder")
    def test_a_folder_that_cannot_be_written_to(self):
        folder = self.project / "docs/decisions"
        (folder / "old").mkdir(parents=True)
        folder.chmod(0o555)
        self.addCleanup(folder.chmod, 0o755)
        self.stops("a folder that you cannot open and write to", "add", "sample", "docs/decisions")
        self.assertEqual([path.name for path in folder.iterdir()], ["old"])
        folder.chmod(0o755)
        (folder / "old").rmdir()
        self.ok("add", "sample", "docs/decisions")
        (folder / "old").chmod(0o555)
        self.addCleanup((folder / "old").chmod, 0o755)
        done = self.stops("`docs/decisions/old` is a file, or a folder that you cannot open and write to.", "remove", "sample", "docs/decisions")
        self.assertNotIn("removed", done.stdout)
        for name in [*ADDED, ".parts/sample.docs.decisions.toml"]:
            self.assertTrue((self.project / name).exists(), name)

    @unittest.skipIf(sys.platform == "win32" or os.geteuid() == 0, "Windows and root enter every folder")
    def test_a_folder_that_cannot_be_entered(self):
        self.ok("add", "sample", "docs/decisions")
        folder = self.project / "docs/decisions"
        folder.chmod(0o600)
        self.addCleanup(folder.chmod, 0o755)
        done = self.part("remove", "sample", "docs/decisions")
        folder.chmod(0o755)
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn("a folder that you cannot open and write to", done.stderr)
        self.assertNotIn("gone already", done.stdout)
        for name in [*ADDED, ".parts/sample.docs.decisions.toml"]:
            self.assertTrue((self.project / name).exists(), name)

    def test_a_path_too_long_for_the_name_of_the_note(self):
        path = "/".join(["0" * 125] * 2)  # the note would be `sample.<251 bytes>.toml`
        self.write("docs/mine.md")
        for mode in ("look", "add"):
            self.stops("This path is too long", mode, "sample=" + path)

    def test_remove_with_a_hash_that_is_none(self):
        self.ok("add", "sample", "docs/decisions")
        note = self.project / ".parts/sample.docs.decisions.toml"
        good = note.read_text(encoding="utf-8")
        line = good.rstrip().splitlines()[-1]
        for hash in ("", "0" * 39, "0" * 41, "g" * 40, "A" * 40):
            with self.subTest(hash=hash):
                note.write_text(good.replace(line, f'{line.split(" = ")[0]} = "{hash}"'), encoding="utf-8")
                self.stops("is damaged", "remove", "sample", "docs/decisions")

    def test_remove_with_a_damaged_line_in_the_note(self):
        self.ok("add", "sample", "docs/decisions")
        note = self.project / ".parts/sample.docs.decisions.toml"
        note.write_bytes(note.read_bytes().rstrip()[:-1])  # the last line loses its closing quote
        done = self.stops("in `.parts/sample.docs.decisions.toml` is damaged", "remove", "sample", "docs/decisions")
        self.assertNotIn("removed", done.stdout)
        for name in [*ADDED, ".parts/sample.docs.decisions.toml"]:
            self.assertTrue((self.project / name).exists(), name)

    def test_check_of_a_part_that_left_the_collection(self):
        self.ok("add", "sample", "docs/decisions")
        (self.dir / "project-folder-structures/patches/sample.patch").unlink()
        self.assertEqual(self.ok("check").splitlines(), ["sample at docs/decisions: this part is no longer in the collection, so its row cannot be shown."])

    # --- check

    def test_check(self):
        self.assertIn("Nothing to check", self.ok("check"))
        self.write(".parts/old.toml", 'part = "sample"\nfiles = [\n    "a",\n]\n')  # the note of a page
        self.assertIn("Nothing to check", self.ok("check"))
        self.ok("add", "sample", "docs/decisions")
        done = self.part("check")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout.splitlines(), ["AGENTS.md does not contain `docs/decisions/`, written with these marks. Put in this row, or write the path that way in your own text:", ROW.format("docs/decisions")])
        self.assertEqual(done.stderr, "")
        self.write("AGENTS.md", ROW.format("docs/decisions") + "\n")
        self.assertEqual(self.ok("check").splitlines(), ["AGENTS.md contains the paths of sample at docs/decisions."])

    # --- several parts with one command

    def two(self):
        self.patch("first", {"a.md": "a\n", "same.txt": "first\n"}, "path: one\n")
        self.patch("second", {"b.md": "b\n", "same.txt": "second\n"}, "path: one\n")
        self.patch("language/third", {"c.md": "c\n"}, "path: .\ntop: yes\n")

    def test_several_parts_go_to_their_usual_paths_or_to_the_written_one(self):
        self.two()
        out = self.ok("add", "first", "second=two", "language/third")
        self.assertEqual(self.staged(), [".parts/first.one.toml", ".parts/language.third.top.toml", ".parts/second.two.toml", "c.md", "one/a.md", "one/same.txt", "two/b.md", "two/same.txt"])
        self.assertEqual((out.count("Now run `git commit`."), out.splitlines()[-1]), (1, "Now run `git commit`."))
        self.assertEqual(self.note("language.third.top")["part"], "language/third")
        self.commit()
        out = self.ok("remove", "first", "second=two", "language/third")
        self.assertEqual(sorted(self.staged()), [".parts/first.one.toml", ".parts/language.third.top.toml", ".parts/second.two.toml", "c.md", "one/a.md", "one/same.txt", "two/b.md", "two/same.txt"])

    def test_a_file_that_two_parts_bring_is_the_first_ones(self):
        self.two()
        said = "keep one/same.txt: an earlier part of this command brings it"
        looked = self.ok("look", "first", "second")
        self.assertIn(said, looked)
        self.assertEqual(looked.count("Nothing was changed."), 1)
        self.assertEqual(self.staged(), [])
        self.assertIn(said, self.ok("add", "first", "second"))
        self.assertEqual((self.project / "one/same.txt").read_text(), "first\n")
        self.assertNotIn("same.txt", self.note("second.one")["files"])

    def test_a_readme_of_ours_is_not_left_out_because_of_an_earlier_part(self):
        self.patch("pages", {"note.md": "n\n", "sub/x.md": "x\n"}, "path: one\n")
        self.patch("folder", {"README.md": "r\n"}, "path: one\n")
        for mode in ("look", "add"):
            self.assertIn("add one/README.md", self.ok(mode, "pages", "folder"))
        self.assertTrue((self.project / "one/README.md").exists())
        self.write("two/mine.md")
        self.assertIn("leave out two/README.md", self.ok("look", "pages=two", "folder=two"))

    def test_our_noted_files_do_not_make_a_folder_the_readers(self):
        self.patch("log", {"docs/dev/releasing.md": "r\n"}, "path: .\ntop: yes\n")
        self.patch("dev", {"docs/dev/README.md": "d\n"}, "path: .\ntop: yes\n")
        for first, second in (("log", "dev"), ("dev", "log")):
            with self.subTest(first=first):
                self.ok("add", first)
                self.commit()
                self.assertIn("add docs/dev/", self.ok("add", second))
                self.commit()
                self.assertTrue((self.project / "docs/dev/README.md").exists() and (self.project / "docs/dev/releasing.md").exists())
                self.ok("remove", first, second)
                self.commit()
        self.ok("add", "log")
        self.commit()
        for mine in ("docs/dev/mine.md", "docs/dev/deeper/mine.md"):  # beside ours, and in a folder of its own
            self.write(mine)
            self.assertIn("leave out docs/dev/README.md: the folder holds other files already", self.ok("look", "dev"))
            (self.project / mine).unlink()

    def test_a_noted_file_of_a_folder_path_counts_too(self):
        self.patch("log", {"releasing.md": "r\n"})
        self.patch("dev", {"README.md": "d\n"})
        self.ok("add", "log=docs/dev")
        self.assertIn("add docs/dev/README.md", self.ok("add", "dev=docs/dev"))

    def test_one_stop_stops_all_before_anything_is_written(self):
        self.two()
        for mode in ("add", "remove"):
            if mode == "remove":
                self.ok("add", "first")
            done = self.stops("There is no part `nothing`", mode, "first", "nothing", "language/third")
            self.assertIn("stop: nothing was changed, for none of the parts.", done.stderr)
        done = self.stops("You wrote `second` twice for `one`.", "add", "second", "second=one")
        self.stops("would give the same note, `.parts/second.a.b.toml`", "add", "second=a/b", "second=a.b")

    def test_a_folder_and_one_in_it_are_two_paths(self):
        self.two()
        self.ok("add", "second=doc/sub", "second=doc")
        self.assertTrue((self.project / "doc" / "sub").is_dir())

    def test_other_capitals_stop_and_name_the_right_spelling(self):
        self.two()
        self.ok("add", "second=docs/dev")
        self.commit()
        for mode in ("look", "add", "remove"):
            self.stops("the note of `second=docs/dev`" if mode == "remove" else "have no capitals: write `second`", mode, "SECOND=docs/dev")
            self.stops("the note of `second=docs/dev`", mode, "second=Docs/dev")

    def test_an_earlier_version_wrote_a_note_with_capitals(self):
        self.two()
        self.ok("add", "second=docs/dev")
        os.replace(self.project / ".parts" / "second.docs.dev.toml", self.project / ".parts" / "old")
        old = self.project / ".parts" / "SECOND.docs.dev.toml"
        os.replace(self.project / ".parts" / "old", old)
        old.write_bytes(old.read_bytes().replace(b'part = "second"', b'part = "SECOND"'))
        self.commit()
        self.stops("the note of `SECOND=docs/dev`", "remove", "second=docs/dev")
        self.ok("remove", "SECOND=docs/dev")
        self.assertFalse(old.exists() or (self.project / "docs" / "dev" / "b.md").exists())

    def test_the_look_sees_the_folders_of_an_earlier_word(self):
        self.two()
        for mode in ("add", "look"):
            done = self.part(mode, "first=docs/dev", "second=Docs/adr")
            self.assertNotEqual(done.returncode, 0, done.stdout)
            self.assertIn("An earlier part of this command makes `docs`, with other capitals than `Docs`.", done.stderr)
            self.assertFalse((self.project / "docs").exists())

    def test_the_look_sees_a_file_of_an_earlier_word(self):
        self.two()
        done = self.part("look", "first=docs/dev", "second=docs/dev/a.md")
        self.assertNotEqual(done.returncode, 0, done.stdout)
        self.assertIn("makes the file `docs/dev/a.md`", done.stderr)

    def test_look_goes_through_all_parts(self):
        self.two()
        done = self.part("look", "nothing", "first", "second=no!", "language/third")
        self.assertNotEqual(done.returncode, 0)
        for words in ("first at one", "language/third at the top folder"):
            self.assertIn(words, done.stdout)
        for words in ("There is no part `nothing`.", "Write the path like"):
            self.assertIn(words, done.stderr)

    def test_a_failure_after_the_first_part_says_which_are_in(self):
        self.two()
        script = self.collection / "part.sh"
        script.write_text(script.read_text(encoding="utf-8").replace('git apply --index --whitespace=nowarn "$@" "$patch" ||', '{ [ "$part" != second ] && git apply --index --whitespace=nowarn "$@" "$patch"; } ||'), encoding="utf-8", newline="")
        done = self.part("add", "first", "second", "language/third")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("stop: done before this one: first", done.stderr)
        self.assertEqual(self.staged(), [".parts/first.one.toml", "one/a.md", "one/same.txt"])

    # --- the rule of `check`: exact text of the names that a row printed, and nothing else

    def says(self, row, code):
        with self.subTest(row=row):
            self.write("AGENTS.md", row + "\n")
            done = self.part("check")
            self.assertEqual(done.returncode, code, done.stdout + done.stderr)

    def test_check_looks_for_the_exact_name(self):
        self.patch("choices", {"README.md": "a\n"}, f"row: {ROW}\n")
        self.ok("add", "choices", "docs/adr")
        for row in ("`docs/adr/`", "our choices are in `docs/adr/`.", "| x | `docs/adr/`, see it |", "Never use `docs/adr/`"):
            self.says(row, 0)
        for row in ("docs/adr/", "`docs/adr`", "(./docs/adr)", "(docs/adr/)", "`./docs/adr/`", "[all](docs/adr/README.md)", "`docs/adr/sub/`", "`docs/adr-old/`",
                    "`old/docs/adr/`", "see docs/adr.", "with its results", "`docs/`"):
            self.says(row, 1)
        done = self.part("check")
        self.assertEqual(done.stdout.splitlines(), ["AGENTS.md does not contain `docs/adr/`, written with these marks. Put in this row, or write the path that way in your own text:", ROW.format("docs/adr")])

    def test_check_tries_each_row_and_two_paths(self):
        rows = ["| Found | `{}/findings.md` |", "| Read | `{}/sources.md` or `{}/notes/` |", "| Answer | `{}/README.md`. It agrees with `findings.md` |"]
        self.patch("notes", {"README.md": "a\n", "findings.md": "b\n"}, "".join(f"row: {row}\n" for row in rows) + "top: yes\nreadme: yes\n")
        top = [row.replace("{}/", "") for row in rows]
        out = self.ok("add", "notes", ".")
        self.assertIn("\n".join(["Put these rows into the table \"Where new things go\" in AGENTS.md:", *top]), out)
        for row in ("findings.md.bak `findings.md.bak`", "`sources.md5`", "`research/findings.md`", "see findings.md", "[Findings](./findings.md)", "`README.md`"):
            self.says(row, 1)
        self.says("`findings.md` `sources.md` `notes/` `README.md`", 0)
        self.says("`findings.md` `sources.md` `README.md`", 1)  # each name of a row, not one of them
        self.assertEqual(self.part("check").stdout.splitlines(), ["AGENTS.md does not contain `notes/`, written with these marks. Put in this row, or write the path that way in your own text:", top[1]])
        self.says("`findings.md` `README.md`", 1)
        self.assertIn("AGENTS.md does not contain `sources.md` or `notes/`, written with these marks. Put in this row, or write the paths that way", self.part("check").stdout)
        self.says("`findings.md` `sources.md` `notes/`", 1)  # README.md is a name like any other
        self.write("AGENTS.md", "`research/findings.md` `research/README.md`\n")
        out = self.ok("add", "notes", "research")
        self.assertIn("Put this row into", out)  # only the row that is not there
        self.assertIn("| Read | `research/sources.md`", out)
        self.assertNotIn("| Found |", out)
        self.ok("add", "notes", "research/sub")
        for row in ("`research/sub/findings.md`", "`research/AI/findings.md`", "`docs/research/readme-old.txt`", "`old-research/findings.md`", "`research/`", "research/sources.md"):
            self.write("AGENTS.md", row + "\n")
            self.assertNotIn("contains the paths of notes at research.\n", self.part("check").stdout, row)

    def test_remove_says_when_a_name_is_left(self):
        said = "AGENTS.md still names it."
        self.write("AGENTS.md", "`docs/decisions/old/` and docs/decisions/\n")
        self.ok("add", "sample", "docs/decisions")
        self.assertNotIn(said, self.ok("remove", "sample", "docs/decisions"))
        self.write("AGENTS.md", "`docs/decisions/`\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "out")
        self.ok("add", "sample", "docs/decisions")
        self.assertIn(said, self.ok("remove", "sample", "docs/decisions"))
        self.git("commit", "-qm", "out again", "--allow-empty")
        self.ok("add", "sample", "docs/decisions")
        (self.dir / "project-folder-structures/patches/sample.patch").unlink()  # no row any more: the folders of the note
        self.write("AGENTS.md", "`docs/decisions/old/`\n")
        self.assertIn(said, self.ok("remove", "sample", "docs/decisions"))
        self.patch("notes", {"findings.md": "b\n"}, "row: | Answer | `{}/README.md` |\ntop: yes\n")  # that name alone says little
        self.write("AGENTS.md", "`README.md`\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "notes")
        self.ok("add", "notes", ".")
        self.assertNotIn(said, self.ok("remove", "notes", "."))

    # --- stops

    def test_no_git_repository(self):
        folder = self.dir / "plain"
        folder.mkdir()
        self.env["GIT_CEILING_DIRECTORIES"] = str(self.dir)
        done = self.part("add", "sample", "docs", cwd=folder)
        self.assertIn("This is not a Git repository.", done.stderr)
        self.assertEqual(os.listdir(folder), [])

    def test_below_the_top_folder(self):
        (self.project / "below").mkdir()
        for args in (["add", "sample", "docs"], ["check"]):
            done = self.part(*args, cwd=self.project / "below")
            self.assertIn("Go to the top folder of your project", done.stderr)
        self.assertEqual(os.listdir(self.project / "below"), [])

    def test_wrong_words(self):
        self.stops("Write look, add, remove or check", "ad", "sample", "docs")
        self.stops("Write look, add, remove or check")
        self.stops("Write the parts after `add`", "add")
        self.stops("A path goes right behind its part", "add", "sample", "docs/decisions", "more")
        self.stops("Write a path after `sample=`", "add", "sample=")
        self.stops("There is no part `nothing`.", "add", "nothing", "docs")
        shutil.copy(self.collection / "patches/sample.patch", self.collection / "patches/outside.patch")
        self.stops("There is no part `../outside`.", "add", "../outside", "docs")

    def test_paths_that_are_not_plain(self):
        for path in ("/docs", "C:/docs", "a\\b", "..", "a/../b", "../a", "./docs", "a/./b", "a//b", "docs//", "-docs", "a b", "a*", "a?", "a[1]", "docs.", "a./b", "~a", "é"):
            with self.subTest(path=path):
                self.stops("Write the path like `docs/decisions`", "add", "sample=" + path)

    def test_git_folder(self):
        for path in (".git", ".GIT/x", "a/.Git"):
            with self.subTest(path=path):
                self.stops("`.git` belongs to Git.", "add", "sample=" + path)

    def test_a_link_in_the_path(self):
        (self.dir / "outside").mkdir()
        self.link(self.dir / "outside", "docs")
        self.stops("`docs` is a link to another place.", "add", "sample", "docs/decisions")
        self.assertEqual(os.listdir(self.dir / "outside"), [])

    def test_a_link_inside_the_part(self):
        (self.dir / "outside").mkdir()
        (self.project / "docs").mkdir()
        self.link(self.dir / "outside", "docs/old")
        self.stops("`docs/old` is a link to another place.", "add", "sample", "docs")
        self.assertEqual(os.listdir(self.dir / "outside"), [])

    @unittest.skipUnless(sys.platform == "win32", "only Windows has junctions")
    def test_a_junction_in_the_path(self):
        import _winapi
        (self.dir / "outside").mkdir()
        _winapi.CreateJunction(str(self.dir / "outside"), str(self.project / "docs"))
        self.stops("`docs` is a link to another place.", "add", "sample", "docs/decisions")
        self.assertEqual(os.listdir(self.dir / "outside"), [])

    def test_a_link_as_parts_folder(self):
        (self.dir / "outside").mkdir()
        self.link(self.dir / "outside", ".parts")
        self.stops("`.parts` is a link to another place.", "add", "sample", "docs")

    def test_a_file_in_the_path(self):
        self.write("docs")
        self.stops("`docs` is a file, ", "add", "sample", "docs/decisions")

    def test_a_file_that_git_holds_in_the_path(self):
        self.write("docs")
        self.git("add", "docs")
        (self.project / "docs").unlink()
        for mode in ("look", "add"):
            self.stops("`docs` is a repository of its own, or a file that Git holds.", mode, "sample", "docs/decisions")

    def test_a_repository_of_its_own(self):
        self.repo("project/sub")
        self.stops("`sub` is a repository of its own", "add", "sample", "sub/docs")

    def test_a_submodule_that_is_not_there(self):
        self.git("commit", "-qm", "c", "--allow-empty")
        self.git("update-index", "--add", "--cacheinfo", f"160000,{self.git('rev-parse', 'HEAD').strip()},sub")
        (self.project / "sub").mkdir()
        self.stops("`sub` is a repository of its own", "add", "sample", "sub")

    def test_other_capitals_in_the_path(self):
        self.write("Docs/mine.md")
        self.stops("A name like `docs` is there with other capitals.", "add", "sample", "docs/decisions")

    def test_an_ignored_folder(self):
        self.write(".gitignore", "docs/\n")
        for mode in ("look", "add"):
            self.stops("Git ignores `docs/decisions/README.md`", mode, "sample", "docs/decisions")

    def test_one_ignored_file(self):
        self.write(".gitignore", "template.md\n")
        self.stops("Git ignores `docs/decisions/template.md`", "add", "sample", "docs/decisions")

    def test_a_name_of_ours_that_git_ignores_is_added_all_the_same(self):
        self.patch("fixed", {".env.example": "X=\n"}, "path: .\ntop: yes\nignored: add\n")
        self.write(".gitignore", ".env*\n")
        self.assertIn("your .gitignore ignores .env.example", self.ok("look", "fixed"))
        self.ok("add", "fixed")
        self.assertIn(".env.example", self.git("ls-files"))

    def test_remove_leaves_what_the_patch_says_stays(self):
        self.patch("fixed", {"pkg/README.md": "r\n", "pkg/__init__.py": ""}, "path: .\ntop: yes\nstay: __init__.py\n")
        self.ok("add", "fixed")
        self.assertIn("kept, because your own code may need it: pkg/__init__.py", self.ok("remove", "fixed"))
        self.assertTrue((self.project / "pkg/__init__.py").exists())
        self.assertFalse((self.project / "pkg/README.md").exists())
        self.assertFalse((self.project / ".parts/fixed.top.toml").exists())

    def test_an_ignored_note(self):
        self.write(".gitignore", ".parts/\n")
        for mode in ("look", "add"):
            self.stops("Git ignores `.parts/sample.docs.decisions.toml`", mode, "sample", "docs/decisions")

    def test_look_refuses_what_git_refuses(self):
        patch = self.collection / "patches/sample.patch"
        patch.write_bytes(patch.read_bytes().replace(b"@@ -0,0 +1 @@", b"@@ -0,0 +1,9 @@", 1))
        for mode in ("look", "add"):
            self.stops("Git cannot add these files here.", mode, "sample", "docs/decisions")

    def test_a_locked_index(self):
        (self.project / ".git/index.lock").write_bytes(b"")
        self.stops("Git could not add the files.", "add", "sample", "docs/decisions")


class AutocrlfOn(Autocrlf):
    crlf = "true"


if __name__ == "__main__":
    unittest.main()
