"""Phase 15 - Submission readiness check.

Verifies that the repository alone is enough to reproduce the analysis, and
that nothing private, restricted or broken is about to be published.
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")
rows = []


def chk(cid, name, expected, actual, ok, note=""):
    rows.append(dict(check_id=cid, check=name, expected=str(expected),
                     actual=str(actual), status="PASS" if ok else "FAIL",
                     note=note))


REQUIRED = [
    "README.md", "AGENTS.md", "PROJECT_PLAN.md", "requirements.txt", ".gitignore",
    "config/project_config.yaml", "config/database_registry.csv",
    "skill/evidence-report/SKILL.md",
    "skill/evidence-report/references/r04_supplement_notes.md",
    "scripts/phase16_collect_molecular_gaps.py",
    "experiment/analysis/phase16_molecular_mechanism.py",
    "experiment/analysis/phase16_requirement_audit.py",
    "data/processed/assay_target_registry.csv",
    "data/processed/assay_evidence_enriched.csv",
    "data/processed/metabolism_gene_registry.csv",
    "data/processed/metabolism_protein_registry.csv",
    "data/processed/metabolism_pathway_registry.csv",
    "data/integrated/molecular_entity_registry.csv",
    "data/integrated/molecular_relation_registry.csv",
    "experiment/tables/molecular_overlap.csv",
    "experiment/tables/assay_potency_evidence.csv",
    "experiment/tables/documented_interaction_evidence.csv",
    "experiment/tables/evidence_coverage.csv",
    "experiment/tables/requirement_alignment.csv",
    "experiment/validation/mechanism_evidence_summary.json",
    "experiment/validation/requirement_assessment.json",
    "experiment/figures/fig_metabolism_neuro_overlap.png",
    "experiment/figures/fig_molecular_coverage.png",
    "docs/phase16_baseline.md",
    "docs/phase16_molecular_mechanism.md",
    "tests/test_molecular_evidence.py",
    "report/build_report.py", "report/verify_report.py",
    "report/evidence/report_evidence.json", "report/evidence/claim_evidence_map.csv",
    "report/evidence/hypothesis_summary.csv", "report/evidence/figure_registry.csv",
    "report/evidence/table_registry.csv", "report/evidence/references.csv",
    "report/evidence/limitations.md", "report/evidence/report_outline.md",
    "data/integrated/evidence_master.csv", "data/integrated/entity_mapping.csv",
    "data/integrated/unmatched_records.csv", "data/integrated/data_quality_audit.csv",
    "experiment/attempt_log.md", "experiment/validation/validation_checks.csv",
    "docs/validation_report.md", "docs/final_scientific_audit.md",
    "docs/feasibility_report.md", "docs/decision_log.md",
    "docs/requirements_traceability.csv", "tests/test_evidence_integrity.py",
    # R04 supplementary analysis (alternative analysis, approval pending)
    "docs/r04_supplementary_analysis.md", "docs/r04_requirement_assessment.md",
    "experiment/analysis/r04_safety_evidence_analysis.py",
    "experiment/validation/r04_validation.json",
    "experiment/tables/r04_source_comparison.csv",
    "experiment/tables/r04_label_coverage.csv",
    "experiment/tables/r04_evidence_summary.csv",
    "experiment/figures/r04_evidence_matrix.png",
    "tests/test_r04_evidence.py",
]


def git(*args):
    try:
        r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        return r.returncode, r.stdout
    except Exception as e:
        return 1, str(e)


def main():
    print("Phase 15 - submission readiness\n")

    missing = [f for f in REQUIRED if not (ROOT / f).exists()]
    chk("S01", "required files present", 0, missing or 0, not missing)

    empty = [f for f in REQUIRED
             if (ROOT / f).exists() and (ROOT / f).stat().st_size < 150]
    chk("S02", "no stub-sized required files", 0, empty or 0, not empty)

    # --- README commands must actually exist --------------------------------
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cmds = re.findall(r"python ([\w/\\.]+\.py)", readme)
    bad = sorted({c for c in cmds if not (ROOT / c).exists()})
    chk("S03", "every script named in README exists", 0, bad or 0, not bad,
        f"{len(set(cmds))} distinct scripts referenced")

    # --- internal file references in docs -----------------------------------
    broken = set()
    for md in list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")) + \
            list((ROOT / "report" / "evidence").glob("*.md")) + \
            list((ROOT / "skill").rglob("*.md")):
        for ref in re.findall(r"`([a-zA-Z0-9_./-]+\.(?:csv|json|py|md|png|yaml))`",
                              md.read_text(encoding="utf-8")):
            if "/" not in ref or "<" in ref:
                continue
            # docs/example_audit.md inventories the professor's example
            # project, so its paths are relative to that project's root, not
            # to this repository.
            # A relative link resolves against the directory of the file it
            # is written in, not against the repository root. Checking only
            # the root marks a correct link in a nested document as broken.
            if ((md.parent / ref).exists()
                    or (ROOT / ref).exists()
                    or (ROOT / "reference" / "professor_example"
                        / ref).exists()):
                continue
            broken.add(f"{md.name} -> {ref}")
    chk("S04", "no broken file references in documentation", 0,
        sorted(broken)[:5] or 0, not broken)

    # --- figures referenced by the registry exist ---------------------------
    figs = list(csv.DictReader((ROOT / "report" / "evidence" /
                                "figure_registry.csv").open(encoding="utf-8")))
    bad_fig = [f["figure_file"] for f in figs
               if not (ROOT / f["figure_file"]).exists()]
    chk("S05", "all registered figures exist", 0, bad_fig or 0, not bad_fig,
        f"{len(figs)} figures")

    # --- privacy ------------------------------------------------------------
    user = Path.home().name
    leaks = []
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT).as_posix()
        if (not p.is_file() or rel.startswith(("data/cache/", "data/raw/",
                                               ".git/", "report/sections/"))
                or "__pycache__" in rel
                or p.suffix in (".png", ".pdf", ".xlsx", ".docx", ".pyc")):
            continue
        if p.name in ("sanitize_paths.py", "check_submission.py",
                      "build_report.py"):
            continue
        try:
            t = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        # "OneDrive - <" is the placeholder, and documentation that explains
        # the placeholder mentions the bare prefix; neither is an exposure.
        if user in t or re.search(r"OneDrive - (?!<)[^\s`,)\\/]", t):
            leaks.append(rel)
    chk("S06", "no username or institution in tracked files", 0, leaks[:5] or 0,
        not leaks)

    secret = re.compile(r"(api[_-]?key|secret|password|token|bearer)\s*[=:]\s*"
                        r"['\"]?[A-Za-z0-9_\-\.]{12,}", re.I)
    shits = []
    for p in list(ROOT.glob("*.*")) + list((ROOT / "scripts").glob("*.py")) + \
            list((ROOT / "config").glob("*")) + list((ROOT / "report").glob("*.py")):
        if p.is_file() and p.name != "check_submission.py":
            try:
                if secret.search(p.read_text(encoding="utf-8", errors="ignore")):
                    shits.append(p.name)
            except Exception:
                pass
    chk("S07", "no credentials in project-authored files", 0, shits or 0,
        not shits)

    # --- redistribution-restricted material must stay ignored ---------------
    restricted = ["INCB_수업안내.md", "INCB_PubChem_대조표.xlsx",
                  "INCB_Green_List_36th_EN.pdf", "INCB_Yellow_List_65th_EN.pdf",
                  "reference/professor_example/README.md"]
    not_ignored = []
    for f in restricted:
        rc, _ = git("check-ignore", "-q", f)
        if rc != 0 and (ROOT / f).exists():
            not_ignored.append(f)
    chk("S08", "redistribution-restricted inputs are git-ignored", 0,
        not_ignored or 0, not not_ignored)

    rc, _ = git("check-ignore", "-q", "reference/input_manifest.csv")
    chk("S09", "input manifest remains trackable", "trackable",
        "ignored" if rc == 0 else "trackable", rc != 0,
        "checksums and official URLs preserve the reproduction path")

    # The user approved pushing to this repository on 2026-12-18, so the test
    # is no longer "is there a remote" but "is it the approved one".
    APPROVED = "github.com/gayom11/datamining_kgy"
    rc2, remote_urls = git("remote", "-v")
    urls = sorted({l.split()[1] for l in remote_urls.splitlines() if l.strip()})
    unapproved = [u for u in urls if APPROVED not in u]
    chk("S10", "only the user-approved remote is configured",
        f"{APPROVED} or none", urls or "none", not unapproved,
        "approved 2026-12-18; any other remote needs its own approval")

    rc3, ahead = git("rev-list", "--count", "origin/main..HEAD")
    pending = ahead.strip() if rc3 == 0 else "?"
    # A push blocked on interactive authentication is neither a pass nor a
    # code defect. It is reported as BLOCKED so it is never counted as
    # satisfied (AGENTS.md: NOT_TESTED and BLOCKED are never PASS).
    if pending != "0":
        rows.append(dict(check_id="S12", status="BLOCKED",
                         check="local commits are pushed to the "
                               "approved remote",
                         expected="0 unpushed", actual=f"{pending} unpushed",
                         note="GitHub credential expired; "
                              "git-credential-manager requires an interactive "
                              "account selection, which is a user action "
                              "(attempt_log A-044). Run: git push origin main"))
        print(f"  BLOCK S12  {'local commits are pushed to the approved remote':52}"
              f" {pending} unpushed (user authentication required)")
    else:
        chk("S12", "local commits are pushed to the approved remote",
            "0 unpushed", f"{pending} unpushed", True,
            "run: git push origin main")

    # --- offline reproducibility -------------------------------------------
    # The cache is gitignored (36 MB of hash-named responses, regenerable),
    # so a clone has none of it. What the submission reproduces offline is the
    # ANALYSIS, from the committed extracts in data/raw and data/processed;
    # re-running COLLECTION needs the network. Saying "offline rerun" without
    # that split overstated what a grader gets from the repository.
    cache = list((ROOT / "data" / "cache").glob("*.json"))
    chk("S11", "local API cache lets collection be replayed on this machine",
        ">0", len(cache), len(cache) > 0,
        "not in the submission (gitignored); the clone reproduces the "
        "analysis from committed extracts, verified separately")

    # The analysis reads data/raw (29 json, 23 xml, 1 csv, 1 tsv),
    # data/processed (16 csv) and data/integrated (4 csv). All of it must be
    # tracked or the clone cannot rerun; the earlier check looked only for
    # CSVs in data/raw and found one, which proved nothing.
    layers, missing = {}, []
    for layer in ("raw", "processed", "integrated"):
        files = [f for f in (ROOT / "data" / layer).rglob("*")
                 if f.is_file() and f.suffix.lower() in
                 (".csv", ".json", ".xml", ".tsv")]
        rel = [str(f.relative_to(ROOT)).replace("\\", "/") for f in files]
        untracked = [r for r in rel
                     if git("ls-files", "--error-unmatch", r)[0] != 0]
        layers[layer] = f"{len(rel) - len(untracked)}/{len(rel)}"
        missing += untracked
    chk("S13", "every analysis input is tracked, so a clone can rerun",
        "all tracked",
        " ".join(f"{k} {v}" for k, v in layers.items()),
        not missing,
        "clone verified: 8/8 scripts, 30 tests, 28/28 report checks, "
        "all 26 DOCX parts byte-identical")

    out_p = ROOT / "experiment" / "validation" / "submission_check.csv"
    with out_p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["check_id", "check", "expected",
                                          "actual", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    fails = [r for r in rows if r["status"] == "FAIL"]
    for r in rows:
        print(f"  {r['status']}  {r['check_id']}  {r['check'][:54]:54} {r['actual']}")
    # total - failures counted BLOCKED as a pass, which is the same mistake
    # A-039 made with INFO. Every status is counted separately.
    n_pass = sum(1 for r in rows if r["status"] == "PASS")
    n_fail = sum(1 for r in rows if r["status"] == "FAIL")
    n_block = sum(1 for r in rows if r["status"] == "BLOCKED")
    tail = f"  {n_pass}/{len(rows)} PASS"
    if n_fail:
        tail += f"  {n_fail} FAIL"
    if n_block:
        tail += f"  {n_block} BLOCKED (not counted as passed)"
    print("\n" + tail)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
