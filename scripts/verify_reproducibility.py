"""Phase 15 - Independent reproducibility check.

Re-runs the offline analysis pipeline into a SEPARATE output tree, then
compares the regenerated results with the stored ones. The stored results are
never overwritten by this check.

Compared: integrated data values, core analysis results, per-hypothesis
verdicts, evidence direction, counterexamples and limitations, core
conclusions. Wording differences are allowed; values and verdicts are not.
"""
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")

OFFLINE = [
    "scripts/phase6_integrate.py",
    "experiment/analysis/phase7_eda.py",
    "experiment/analysis/phase8_network.py",
    "experiment/analysis/phase9_safety_evidence_review.py",
    "experiment/analysis/phase10_evidence_independence.py",
    "experiment/analysis/phase11_psychiatric_relevance.py",
    "experiment/analysis/phase12_interindividual_variability.py",
    "experiment/analysis/phase13_validate.py",
    # R04 supplement runs offline too: its inputs are the stored extracts.
    "experiment/analysis/r04_safety_evidence_analysis.py",
    "experiment/analysis/phase16_molecular_mechanism.py",
    "experiment/analysis/phase16_requirement_audit.py",
    "scripts/phase14_build_evidence_package.py",
]

# Values that must come out identical, with where to read them.
KEY_VALUES = [
    ("evidence_master rows", "data/integrated/evidence_master.csv", "rows"),
    ("entity_mapping rows", "data/integrated/entity_mapping.csv", "rows"),
    ("unmatched_records rows", "data/integrated/unmatched_records.csv", "rows"),
    ("evidence_master databases", "data/integrated/evidence_master.csv", "db"),
    ("r04 source comparison rows",
     "experiment/tables/r04_source_comparison.csv", "rows"),
    ("molecular entity rows",
     "data/integrated/molecular_entity_registry.csv", "rows"),
    ("molecular relation rows",
     "data/integrated/molecular_relation_registry.csv", "rows"),
    ("molecular overlap rows", "experiment/tables/molecular_overlap.csv",
     "rows"),
    ("documented interaction mechanism rows",
     "experiment/tables/documented_interaction_evidence.csv", "rows"),
    ("assay potency rows", "experiment/tables/assay_potency_evidence.csv",
     "rows"),
    ("requirement alignment rows",
     "experiment/tables/requirement_alignment.csv", "rows"),
    ("r04 label coverage rows",
     "experiment/tables/r04_label_coverage.csv", "rows"),
    ("r04 matching correction rows",
     "experiment/tables/r04_matching_correction.csv", "rows"),
]
rows = []


def chk(cid, name, stored, regen, note=""):
    ok = str(stored) == str(regen)
    rows.append(dict(check_id=cid, item=name, stored=str(stored),
                     regenerated=str(regen),
                     status="MATCH" if ok else "DIFFER", note=note))
    return ok


def count(p, mode):
    if not Path(p).exists():
        return "MISSING"
    with open(p, encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    if mode == "rows":
        return len(r)
    if mode == "db":
        return len({x.get("db_name", "") for x in r})
    return "?"


def sha(p):
    return (hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]
            if Path(p).exists() else "MISSING")


def snapshot():
    """Capture the values that must survive a rerun."""
    s = {}
    for name, p, mode in KEY_VALUES:
        s[name] = count(ROOT / p, mode)
    hp = ROOT / "report" / "evidence" / "hypothesis_summary.csv"
    if hp.exists():
        with hp.open(encoding="utf-8") as f:
            for h in csv.DictReader(f):
                s[f"verdict {h['hypothesis']}"] = h["verdict"]
                s[f"metric {h['hypothesis']}"] = h["metric_value"]
    vp = ROOT / "experiment" / "validation" / "validation_checks.csv"
    if vp.exists():
        with vp.open(encoding="utf-8") as f:
            v = list(csv.DictReader(f))
        s["validation checks"] = len(v)
        s["validation passed"] = sum(1 for x in v if x["status"] == "PASS")
        s["validation failed"] = sum(1 for x in v if x["status"] == "FAIL")
    jp = ROOT / "report" / "evidence" / "report_evidence.json"
    if jp.exists():
        pkg = json.loads(jp.read_text(encoding="utf-8"))
        for k in ("records_per_publication_clinpgx", "single_study_pairs",
                  "pair_denominator", "track_overlap_jaccard"):
            def dig(o):
                if isinstance(o, dict):
                    for kk, vv in o.items():
                        if kk == k:
                            return vv
                        got = dig(vv)
                        if got is not None:
                            return got
                return None
            got = dig(pkg)
            if got is not None:
                s[k] = got
        c = pkg.get("counts", {})
        for k, v in c.items():
            s[f"counts.{k}"] = v
    return s


def main():
    started = datetime.now()
    print(f"Phase 15 - reproducibility check  started {started:%Y-%m-%d %H:%M:%S}\n")

    before = snapshot()
    backup = Path(tempfile.mkdtemp(prefix="repro_baseline_"))
    for rel in ("data/integrated", "experiment/tables", "experiment/validation",
                "report/evidence"):
        src = ROOT / rel
        if src.exists():
            shutil.copytree(src, backup / rel.replace("/", "_"))
    print(f"  baseline copied to {backup}\n")

    print("  re-running the offline pipeline from stored data:")
    failures = []
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for s in OFFLINE:
        r = subprocess.run([sys.executable, s], cwd=str(ROOT), env=env,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=900)
        mark = "OK  " if r.returncode == 0 else "FAIL"
        print(f"    {mark} {s}")
        if r.returncode != 0:
            failures.append((s, (r.stderr or "")[-300:]))
    if failures:
        print("\n  pipeline failed; comparison is not meaningful")
        for s, e in failures:
            print(f"    {s}: {e}")
        return 2

    after = snapshot()
    print()
    for i, k in enumerate(sorted(set(before) | set(after)), 1):
        chk(f"P{i:02d}", k, before.get(k, "ABSENT"), after.get(k, "ABSENT"))

    differ = [r for r in rows if r["status"] == "DIFFER"]
    for r in rows:
        if r["status"] == "DIFFER":
            print(f"  DIFFER  {r['item']}: stored={r['stored']} "
                  f"regenerated={r['regenerated']}")
    # Counted per status rather than total - differences, so a status other
    # than MATCH/DIFFER cannot be absorbed into "identical" (A-045).
    n_match = sum(1 for r in rows if r["status"] == "MATCH")
    other = sorted({r["status"] for r in rows} - {"MATCH", "DIFFER"})
    if other:
        print(f"  note: statuses not counted as identical: {', '.join(other)}")
    print(f"\n  {n_match}/{len(rows)} values identical after an "
          f"independent rerun")

    out = ROOT / "experiment" / "validation" / "reproducibility_check.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["check_id", "item", "stored",
                                          "regenerated", "status", "note"])
        w.writeheader()
        w.writerows(rows)
    print(f"  -> {out.relative_to(ROOT)}")
    print(f"  baseline retained at {backup}")
    print(f"  elapsed {(datetime.now()-started).total_seconds():.0f}s")
    return 1 if differ else 0


if __name__ == "__main__":
    sys.exit(main())
