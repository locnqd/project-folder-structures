"""Run the printed commands in a real shell, in throwaway folders. Usage: try_parts.py <shell> <autocrlf>"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHELL, CRLF = sys.argv[1], sys.argv[2]
CALL = [SHELL, "-NoProfile", "-Command"] if SHELL in ("powershell", "pwsh") else [SHELL, "-c"]
PARTS = {p.parent.name: p.parent / "files" for p in sorted((ROOT / "parts").glob("*/part.toml"))}
results: list[tuple[str, bool, str]] = []


def run(line: str, cwd: Path) -> tuple[int, str]:
    if SHELL in ("powershell", "pwsh"):
        line += "; exit $LASTEXITCODE"
    done = subprocess.run([*CALL, line], cwd=cwd, env=ENV, capture_output=True, text=True, timeout=120)
    return done.returncode, (done.stdout + done.stderr).strip()


def note(name: str, good: bool, detail: str = "") -> None:
    results.append((name, good, detail))
    print(f"{'ok  ' if good else 'FAIL'} {name}{'' if good else ': ' + detail[-400:]}")


def repository(name: str) -> Path:
    folder = BASE / name
    folder.mkdir()
    run("git init -q", folder)
    return folder


def names(folder: Path) -> set[str]:
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file() and ".git" not in p.relative_to(folder).parts}


with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
    BASE = Path(temporary).resolve()
    config = BASE / "gitconfig"
    config.write_text(f"[user]\n\tname = t\n\temail = t@example.invalid\n[core]\n\tautocrlf = {CRLF}\n[init]\n\tdefaultBranch = main\n[safe]\n\tdirectory = *\n")
    ENV = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
    code, out = run(f'git clone -q "{ROOT.as_posix()}" template-draft', BASE)
    note("clone", code == 0, out)
    for part, files in PARTS.items():
        patch = f"../template-draft/patches/{part}.patch"
        wanted = names(files) | {f".parts/{part}.toml"}
        repo = repository(f"new-{part}")
        code, out = run(f"git apply --check --summary {patch}", repo)
        note(f"{part}: preview writes nothing", code == 0 and not names(repo), out)
        code, out = run(f"git apply {patch}", repo)
        note(f"{part}: placed whole", code == 0 and names(repo) == wanted, out)
        same = all((repo / n).read_bytes().replace(b"\r\n", b"\n") == (files / n).read_bytes().replace(b"\r\n", b"\n") for n in names(files) if (repo / n).exists())
        note(f"{part}: same text", same)
        code, out = run("git status --short -uall", repo)
        note(f"{part}: status lists every file", code == 0 and len(out.splitlines()) == len(wanted), out)
        run("git add -A", repo)
        run("git commit -qm part", repo)
        code, out = run("git status --short", repo)
        note(f"{part}: clean after the commit", code == 0 and out == "", out)
        code, out = run(f"git apply -R {patch}", repo)
        note(f"{part}: taken out again", code == 0 and not names(repo), out)
        repo = repository(f"again-{part}")
        run(f"git apply {patch}", repo)
        first = sorted(names(files))[0]
        (repo / first).write_text("mine\n")
        before = names(repo)
        code, out = run(f"git apply {patch}", repo)
        note(f"{part}: existing file refused", code != 0 and (repo / first).read_text() == "mine\n", out)
        code, out = run(f"git apply -R {patch}", repo)
        note(f"{part}: edited part not taken out", code != 0 and names(repo) == before, out)
        repo = repository(f"mono-{part}")
        code, out = run(f"git apply --directory=packages/ui {patch}", repo)
        note(f"{part}: into packages/ui", code == 0 and names(repo) == {f"packages/ui/{n}" for n in wanted}, out)
        sub = repo / "docs"
        sub.mkdir()
        code, out = run(f"git apply ../{patch}", sub)
        print(f"info {part}: inside a subfolder: exit {code}, files there: {len(names(sub))}")
        repo = repository(f"newer-{part}")
        version = next(line for line in (ROOT / "patches" / f"{part}.patch").read_text(encoding="utf-8").splitlines() if line.startswith("+version")).split('"')[1]
        code, out = run(f"git -C ../template-draft diff --stat {version} HEAD:parts/{part}/files", repo)
        note(f"{part}: receipt compares with the newest", code == 0 and out == "", out)
    script = "scripts/check.sh"
    repo = repository("bit")
    run("git apply ../template-draft/patches/ci-python.patch", repo)
    run("git add -A", repo)
    code, out = run(f"git ls-files -s {script}", repo)
    print(f"info script mode after git add: {out.split()[0] if out else '-'}")

bad = [name for name, good, _ in results if not good]
print(f"{SHELL} autocrlf={CRLF}: {len(results) - len(bad)} of {len(results)} passed")
raise SystemExit(1 if bad else 0)
