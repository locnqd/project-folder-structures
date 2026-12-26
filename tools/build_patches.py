"""Write patches/<part>.patch from parts/<part>/files. With --check, fail if one is out of date."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/nguyenquocduyloc/template-draft"


def git(*args: str, cwd: Path, env: dict[str, str]) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True).stdout


def build(part: str) -> bytes:
    """Place the files and a receipt in an empty repository and return the difference."""
    files = ROOT / "parts" / part / "files"
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        config = work.parent / f"{work.name}.config"
        config.write_text("[core]\n\tautocrlf = false\n\tsafecrlf = false\n", encoding="utf-8")
        env = {**os.environ, "GIT_CONFIG_GLOBAL": str(config), "GIT_CONFIG_NOSYSTEM": "1"}
        try:
            git("init", "-q", cwd=work, env=env)
            listed = git("ls-files", "-s", "-z", "--", f"parts/{part}/files", cwd=ROOT, env=os.environ.copy())
            modes = {}
            for line in listed.decode().split("\0"):
                if line:
                    meta, path = line.split("\t", 1)
                    modes[path.removeprefix(f"parts/{part}/files/")] = meta.split()[0]
            for name, mode in modes.items():
                blob = git("hash-object", "-w", "--no-filters", str(files / name), cwd=work, env=env).decode().strip()
                git("update-index", "--add", "--cacheinfo", f"{mode},{blob},{name}", cwd=work, env=env)
            tree = git("write-tree", cwd=work, env=env).decode().strip()
            receipt = work / "receipt"
            lines = [f'part = "{part}"', f'source = "{SOURCE}"', f'version = "{tree}"', "files = ["]
            lines += [f'    "{name}",' for name in sorted(modes)] + ["]", ""]
            receipt.write_bytes("\n".join(lines).encode())
            blob = git("hash-object", "-w", "--no-filters", str(receipt), cwd=work, env=env).decode().strip()
            git("update-index", "--add", "--cacheinfo", f"100644,{blob},.parts/{part}.toml", cwd=work, env=env)
            return git("diff", "--cached", "--binary", "--no-ext-diff", "--no-color", "--default-prefix", cwd=work, env=env)
        finally:
            config.unlink()


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale = []
    parts = sorted(path.parent.name for path in (ROOT / "parts").glob("*/part.toml"))
    for part in parts:
        target = ROOT / "patches" / f"{part}.patch"
        text = build(part)
        if target.exists() and target.read_bytes() == text:
            continue
        stale.append(part)
        if not check:
            target.write_bytes(text)
    known = {f"{part}.patch" for part in parts}
    extra = sorted(path.name for path in (ROOT / "patches").glob("*.patch") if path.name not in known)
    print(f"{len(parts)} parts, {len(stale)} {'out of date' if check else 'written'}: {', '.join(stale) or '-'}")
    if extra:
        print(f"patches without a part: {', '.join(extra)}")
    return 1 if extra or (check and stale) else 0


if __name__ == "__main__":
    raise SystemExit(main())
