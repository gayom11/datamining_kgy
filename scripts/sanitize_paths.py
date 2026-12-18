"""Replace machine-specific absolute paths with placeholders.

The repository is intended for submission, so the owner's Windows username and
institution name must not travel inside documentation or logs. Analysis outputs
are not touched: only documentation and run logs are rewritten.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")

HOME = str(Path.home())                       # C:\Users\<user>
PROJ = str(ROOT)

SUBS = [
    (PROJ, "<PROJECT_ROOT>"),
    (PROJ.replace("\\", "/"), "<PROJECT_ROOT>"),
    (str(Path(sys.executable).parent), "<PYTHON_HOME>"),
    (str(Path(sys.executable).parent).replace("\\", "/"), "<PYTHON_HOME>"),
    (HOME, "<USER_HOME>"),
    (HOME.replace("\\", "/"), "<USER_HOME>"),
    (HOME.replace("C:\\", "/c/").replace("\\", "/"), "<USER_HOME>"),
]
# Any residual occurrence of the institution or account name.
RESIDUAL = [
    (re.compile(r"OneDrive - [^\\/\"'`|\s]+"), "OneDrive - <ORGANISATION>"),
    (re.compile(r"바탕 화면"), "<DESKTOP>"),
    (re.compile(re.escape(Path.home().name)), "<USER>"),
]

TARGETS = ["docs/*.md", "docs/*.csv", "*.md", "config/*.yaml",
           "experiment/*.md", "report/evidence/*.md", "skill/**/*.md",
           "requirements.txt"]


def main():
    changed = []
    for pat in TARGETS:
        for p in ROOT.glob(pat):
            if not p.is_file():
                continue
            try:
                orig = p.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            t = orig
            for a, b in SUBS:
                if a and a in t:
                    t = t.replace(a, b)
            for rx, b in RESIDUAL:
                t = rx.sub(b, t)
            if t != orig:
                p.write_text(t, encoding="utf-8")
                changed.append(str(p.relative_to(ROOT)))
    for c in changed:
        print(f"  sanitised  {c}")
    print(f"\n  {len(changed)} file(s) rewritten")

    # Report anything still exposing the account or institution.
    leaks = []
    # Compiled caches and downloaded payloads are not submitted; __pycache__ is
    # gitignored and embeds build paths that no rewrite can reach.
    skip = ("data/cache/", "data/raw/", ".git/", "report/sections/",
            "__pycache__/")
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT).as_posix()
        if (not p.is_file() or rel.startswith(skip) or "__pycache__/" in rel
                or p.suffix in (".png", ".pdf", ".xlsx", ".docx", ".pyc")):
            continue
        try:
            t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        # Both checkers carry the detection pattern itself.
        # These three carry the detection pattern itself.
        if p.name in ("sanitize_paths.py", "check_submission.py",
                      "build_report.py"):
            continue
        # The replacement text itself contains "OneDrive - ", and notes that
        # explain the placeholder mention the bare prefix; matching either
        # would make the sanitiser report its own output forever. Only a real
        # name after the prefix counts.
        if Path.home().name in t or re.search(r"OneDrive - (?!<)[^\s`,)\\/]", t):
            leaks.append(rel)
    if leaks:
        print("\n  REMAINING EXPOSURE:")
        for l in leaks:
            print(f"    {l}")
    else:
        print("  no remaining username or institution exposure in tracked files")
    return 1 if leaks else 0


if __name__ == "__main__":
    sys.exit(main())
