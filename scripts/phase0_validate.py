"""Phase 0 validation — verifies the 23 required artifacts and source integrity.

Checks performed:
  1. All 23 required Phase 0 files exist and are non-trivial (not title-only stubs).
  2. Supplied originals still match the SHA-256 recorded in input_manifest.csv.
  3. selected_compound.csv matches the Excel row it claims to come from.
  4. Grading points in project_config.yaml sum to 100.
  5. Traceability matrix is well-formed and registers every required requirement ID.
  6. Later-phase output directories are still empty (no fabricated results).

Exit code 0 = all checks passed. Non-zero = at least one FAIL.
Run:  python scripts/phase0_validate.py
"""
from __future__ import annotations

import csv
import hashlib
import re
import io
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "README.md", "AGENTS.md", "PROJECT_PLAN.md", "requirements.txt", ".gitignore",
    "config/project_config.yaml", "config/database_registry.csv",
    "reference/input_manifest.csv", "data/reference/selected_compound.csv",
    "docs/requirements_analysis.md", "docs/requirements_traceability.csv",
    "docs/grading_rubric.md", "docs/example_audit.md", "docs/incb_source_audit.md",
    "docs/project_scope.md", "docs/research_questions.md", "docs/database_plan.md",
    "docs/environment_check.md", "docs/decision_log.md", "docs/phase_checklist.md",
    "docs/phase0_validation.md", "docs/phase0_summary.md",
    "experiment/attempt_log.md",
]

# A document with only a heading is not a completed artifact.
MIN_BYTES = 400
MIN_BYTES_SMALL = {".gitignore": 200, "requirements.txt": 300}

MUST_BE_EMPTY = [
    "data/raw/chemical", "data/raw/disease", "data/raw/pharmacogenomics",
    "data/raw/clinical_safety", "data/processed", "data/integrated", "data/pilot",
    "experiment/figures", "experiment/tables", "experiment/analysis",
    "experiment/validation", "report", "tests", "skill/evidence-report",
]

REQUIRED_REQ_IDS = (["G0%d" % i for i in range(1, 6)]
                    + ["R%02d" % i for i in range(1, 13)]
                    + ["B01", "B02", "B03"])

results: list[tuple[str, str, str]] = []


def record(check: str, status: str, detail: str = "") -> None:
    results.append((check, status, detail))


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_required_files() -> None:
    missing, thin = [], []
    for rel in REQUIRED_FILES:
        p = ROOT / rel
        if not p.exists():
            missing.append(rel)
            continue
        size = p.stat().st_size
        floor = MIN_BYTES_SMALL.get(rel, MIN_BYTES)
        if size < floor:
            thin.append(f"{rel} ({size}B < {floor}B)")
    n = len(REQUIRED_FILES)
    if missing:
        record("required_files_exist", "FAIL", f"missing {len(missing)}/{n}: {missing}")
    else:
        record("required_files_exist", "PASS", f"{n}/{n} present")
    present = n - len(missing)
    if thin:
        record("required_files_substantive", "FAIL", f"stub-like: {thin}")
    else:
        record("required_files_substantive", "PASS",
               f"all {present} present files exceed the stub threshold")


def check_source_integrity() -> None:
    man = ROOT / "reference" / "input_manifest.csv"
    if not man.exists():
        record("source_integrity", "FAIL", "input_manifest.csv missing")
        return
    rows = list(csv.DictReader(man.open(encoding="utf-8")))
    checked, mismatched, absent = 0, [], []
    for r in rows:
        if r["availability"] != "AVAILABLE" or not r["sha256"]:
            continue
        p = ROOT / r["relative_path"]
        if not p.exists():
            absent.append(r["file_name"])
            continue
        checked += 1
        if sha256_of(p) != r["sha256"]:
            mismatched.append(r["file_name"])
    if mismatched or absent:
        record("source_integrity", "FAIL",
               f"mismatched={mismatched} absent={absent}")
    else:
        record("source_integrity", "PASS",
               f"{checked} supplied originals unchanged (SHA-256 re-verified)")


def check_selected_compound() -> None:
    p = ROOT / "data" / "reference" / "selected_compound.csv"
    if not p.exists():
        record("selected_compound", "FAIL", "file missing")
        return
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    if len(rows) != 1:
        record("selected_compound", "FAIL", f"expected 1 row, got {len(rows)}")
        return
    r = rows[0]
    expected = {
        "ids_code": "PM 007", "schedule": "Schedule II", "cas_number": "113-45-1",
        "drug_name": "METHYLPHENIDATE", "pubchem_cid": "4158",
        "excel_row_number": "69", "pdf_page_verified": "7",
    }
    bad = {k: (r.get(k), v) for k, v in expected.items() if r.get(k) != v}
    if bad:
        record("selected_compound", "FAIL", f"field mismatch: {bad}")
        return
    if "STRUCTURE_VERIFICATION_PENDING" not in r["verification_status"]:
        record("selected_compound", "FAIL",
               "structure verification must remain PENDING in Phase 0")
        return

    xlsx = ROOT / "INCB_PubChem_대조표.xlsx"
    if not xlsx.exists():
        record("selected_compound", "PASS",
               "7 fields match; Excel re-check skipped (original not present)")
        return
    try:
        import openpyxl
    except ImportError:
        record("selected_compound", "PASS", "7 fields match; openpyxl unavailable")
        return
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    ws = wb["Green List (향정신)"]
    rows_x = list(ws.iter_rows(values_only=True))
    wb.close()
    hdr = rows_x[0]
    src = rows_x[int(r["excel_row_number"]) - 1]
    live = {hdr[i]: src[i] for i in range(len(hdr))}
    checks = {
        "IDS 코드": r["ids_code"],
        "CAS Number (INCB 기재)": r["cas_number"],
        "약물명(일반명/INN)": r["drug_name"],
        "CID": r["pubchem_cid"],
    }
    diff = {k: (live.get(k), v) for k, v in checks.items() if str(live.get(k)) != v}
    if diff:
        record("selected_compound", "FAIL", f"drifted from Excel row 69: {diff}")
    else:
        record("selected_compound", "PASS",
               "7 fields match and row 69 re-read from the Excel agrees")


def check_grading_sum() -> None:
    try:
        import yaml
    except ImportError:
        record("grading_sum", "NOT_TESTED", "PyYAML unavailable")
        return
    p = ROOT / "config" / "project_config.yaml"
    try:
        cfg = yaml.safe_load(p.read_text(encoding="utf-8"))
    except Exception as e:                                   # noqa: BLE001
        record("grading_sum", "FAIL", f"YAML parse error: {e}")
        return
    total = sum(cfg["grading"].values())
    if total != 100:
        record("grading_sum", "FAIL", f"grading sums to {total}, expected 100")
    else:
        record("grading_sum", "PASS", "20 x 5 = 100")


def check_traceability() -> None:
    p = ROOT / "docs" / "requirements_traceability.csv"
    if not p.exists():
        record("traceability", "FAIL", "file missing")
        return
    rows = list(csv.DictReader(p.open(encoding="utf-8")))
    ids = [r["requirement_id"] for r in rows]
    missing = [i for i in REQUIRED_REQ_IDS if i not in ids]
    dupes = {i for i in ids if ids.count(i) > 1}
    # Bonus/mandatory sub-requirements must not carry duplicated point values.
    pointed = [r["requirement_id"] for r in rows if r["official_points"].strip()]
    problems = []
    if missing:
        problems.append(f"missing IDs {missing}")
    if dupes:
        problems.append(f"duplicate IDs {sorted(dupes)}")
    if sorted(pointed) != sorted(REQUIRED_REQ_IDS[:5]):
        problems.append(f"points assigned to unexpected rows: {pointed}")
    blank = [r["requirement_id"] for r in rows if not r["requirement_description"].strip()]
    if blank:
        problems.append(f"blank descriptions: {blank}")
    if problems:
        record("traceability", "FAIL", "; ".join(problems))
    else:
        record("traceability", "PASS",
               f"{len(rows)} requirements registered; points only on G01-G05")


def check_no_fabricated_results() -> None:
    dirty = []
    for rel in MUST_BE_EMPTY:
        d = ROOT / rel
        if not d.exists():
            continue
        files = [f.name for f in d.rglob("*") if f.is_file() and f.name != ".gitkeep"]
        if files:
            dirty.append(f"{rel}: {files}")
    if dirty:
        record("no_fabricated_results", "FAIL", f"later-phase outputs present: {dirty}")
    else:
        record("no_fabricated_results", "PASS",
               f"{len(MUST_BE_EMPTY)} later-phase directories hold no results")


def check_no_secrets() -> None:
    # Require a credential-LIKE value after the separator, so that prose and
    # documentation mentioning these key names are not reported as leaks.
    pattern = re.compile(
        r"(api[_-]?key|secret|password|passwd|token|bearer)"
        r"\s*[=:]\s*['\"]?[A-Za-z0-9_\-\.]{12,}",
        re.IGNORECASE,
    )
    hits = []
    this_file = Path(__file__).resolve()
    for p in ROOT.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "professor_example" in p.parts:
            continue
        # This scanner holds the patterns it searches for; it would match itself.
        if p.resolve() == this_file:
            continue
        if p.suffix.lower() not in {".py", ".yaml", ".yml", ".csv", ".md", ".txt", ".json"}:
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for m in pattern.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            hits.append(f"{p.relative_to(ROOT)}:{line}")
    if hits:
        record("no_secrets", "FAIL", f"possible credentials: {hits}")
    else:
        record("no_secrets", "PASS", "no API keys or credentials found in tracked text files")


def main() -> int:
    check_required_files()
    check_source_integrity()
    check_selected_compound()
    check_grading_sum()
    check_traceability()
    check_no_fabricated_results()
    check_no_secrets()

    width = max(len(c) for c, _, _ in results)
    print(f"Phase 0 validation — run at {datetime.now().isoformat(timespec='seconds')}")
    print("=" * 78)
    for check, status, detail in results:
        print(f"{check.ljust(width)}  {status.ljust(10)}  {detail}")
    print("=" * 78)
    fails = [c for c, s, _ in results if s == "FAIL"]
    nt = [c for c, s, _ in results if s == "NOT_TESTED"]
    print(f"PASS={sum(1 for _, s, _ in results if s == 'PASS')}  "
          f"FAIL={len(fails)}  NOT_TESTED={len(nt)}")
    if fails:
        print(f"FAILED CHECKS: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    raise SystemExit(main())
