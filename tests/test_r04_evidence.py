"""Tests for the R04 supplementary evidence-provenance analysis.

These assert on the ACTUAL produced files. They are written to fail when a
number drifts, not to manufacture a PASS.
"""
import csv
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TAB = ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"
VAL = ROOT / "experiment" / "validation" / "r04_validation.json"
SRC = ROOT / "experiment" / "analysis" / "r04_safety_evidence_analysis.py"


def load(name):
    with (TAB / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def val():
    assert VAL.exists(), "run experiment/analysis/r04_safety_evidence_analysis.py"
    return json.loads(VAL.read_text(encoding="utf-8"))


# --------------------------------------------------------------------- #
#  Safety scope - these must stay zero or the analysis left its remit    #
# --------------------------------------------------------------------- #
def test_no_new_combinations_proposed(val):
    assert val["new_combinations_proposed"] == 0


def test_no_hazard_ranking_produced(val):
    assert val["hazard_rankings_produced"] == 0


def test_no_dose_conditions_explored(val):
    assert val["dose_conditions_explored"] == 0


def test_no_patient_level_linkage(val):
    assert val["patient_level_linkage_performed"] is False


def test_interaction_topic_set_is_closed_to_label_statements():
    """Every class examined must be one the labels actually state."""
    rows = load("r04_source_comparison.csv")
    assert rows, "no source comparison rows"
    assert all(r["stated_in_label"] == "YES" for r in rows), \
        "a class not stated in any label was carried into the results"


def test_no_ranking_column_in_any_r04_table():
    """A rank/score/priority column would be outside the declared scope."""
    banned = re.compile(r"rank|score|priority|severity|hazard|risk_level",
                        re.I)
    for f in TAB.glob("r04_*.csv"):
        with f.open(encoding="utf-8") as fh:
            header = next(csv.reader(fh))
        bad = [c for c in header if banned.search(c)]
        assert not bad, f"{f.name} has scope-violating column(s): {bad}"


# --------------------------------------------------------------------- #
#  Existing results must be preserved                                    #
# --------------------------------------------------------------------- #
def test_hypothesis_verdicts_not_modified(val):
    assert val["hypothesis_verdicts_modified"] is False


def test_phase9_outputs_not_overwritten():
    """The Phase 9 table must still hold its original directness values."""
    old = {r["topic"]: r["evidence_directness"]
           for r in load("table_safety_evidence.csv")}
    corr = load("r04_matching_correction.csv")
    assert corr, "no correction rows"
    for r in corr:
        assert old[r["topic"]] == r["phase9_directness"], \
            f"Phase 9 output for {r['topic']} was overwritten"


def test_matching_correction_changed_counts_but_no_classification():
    corr = load("r04_matching_correction.csv")
    assert sum(int(r["false_positives"]) for r in corr) > 0, \
        "the substring defect should still be measurable"
    changed = [r["topic"] for r in corr if r["directness_changed"] == "YES"]
    assert not changed, \
        f"correction changed a directness classification: {changed}"


def test_word_start_matcher_rejects_known_false_positives():
    import sys
    sys.path.insert(0, str(SRC.parent))
    from r04_safety_evidence_analysis import word_start
    # the defects that motivated the fix
    assert not word_start("tic", "Pharmacogenetic biomarkers in ADHD")
    assert not word_start("cyp", "The prescriber's guide to tranylcypromine")
    # legitimate stem matches must survive
    assert word_start("epilep", "Seizures in epilepsy patients")
    assert word_start("tic", "Tic disorders and stimulant treatment")


# --------------------------------------------------------------------- #
#  Traceability of every reported number                                 #
# --------------------------------------------------------------------- #
def test_label_counts_trace_to_named_products():
    """label_products in the summary must equal the per-product coverage."""
    cov = load("r04_label_coverage.csv")
    per_class = {}
    for r in cov:
        if r["interaction_classes"] == "NONE":
            continue
        for c in r["interaction_classes"].split(";"):
            per_class[c] = per_class.get(c, 0) + 1
    for r in load("r04_source_comparison.csv"):
        c = r["interaction_class"]
        assert int(r["label_products"]) == per_class.get(c, 0), \
            f"{c}: summary says {r['label_products']} labels, " \
            f"coverage table names {per_class.get(c, 0)}"


def test_every_label_row_has_a_resolvable_source_url():
    for r in load("r04_label_coverage.csv"):
        assert r["setid"] and r["setid"] in r["source_url"], \
            f"unresolvable source for {r['setid']}"


def test_example_pmids_exist_in_the_corpus():
    known = set()
    with (ROOT / "data" / "processed" / "study_metadata.csv").open(
            encoding="utf-8") as f:
        for r in csv.DictReader(f):
            known.add(r["pmid"])
    for r in load("r04_source_comparison.csv"):
        for p in r["example_primary_pmid"].split(";"):
            if p and p != "NA":
                assert p in known, f"PMID {p} is not in the collected corpus"


def test_primary_match_count_implies_an_example_pmid():
    for r in load("r04_source_comparison.csv"):
        if int(r["primary_title_matches"]) > 0:
            assert r["example_primary_pmid"] != "NA", \
                f"{r['interaction_class']} reports matches but names none"


# --------------------------------------------------------------------- #
#  Missingness is reported, not hidden                                   #
# --------------------------------------------------------------------- #
def test_classes_without_primary_literature_are_reported(val):
    rows = load("r04_source_comparison.csv")
    none = [r for r in rows if int(r["primary_title_matches"]) == 0]
    assert len(none) == val["classes_label_only"], \
        "label-only classes were dropped from the table"
    assert none, "a result of zero label-only classes needs re-checking"


def test_robustness_scenarios_state_a_denominator():
    for r in load("r04_evidence_robustness.csv"):
        assert r["denominator"], f"{r['scenario']} has no denominator"
        assert r["interpretation"], f"{r['scenario']} has no interpretation"


def test_pgx_missingness_columns_are_present_and_consistent():
    for r in load("r04_pgx_study_characteristics.csv"):
        n = int(r["annotations"])
        assert int(r["cohort_size_reported"]) + int(r["cohort_size_missing"]) == n
        assert int(r["ancestry_reported"]) + int(r["ancestry_missing"]) == n
        assert int(r["unique_pmids"]) <= n


def test_mediator_gaps_are_recorded_not_dropped(val):
    rows = load("r04_mediator_representation.csv")
    absent = [r["gene_symbol"] for r in rows
              if r["representation"] == "PGX_ONLY_NOT_IN_INTEGRATED_TABLE"]
    assert absent == val["mediators_absent_from_integrated_table"]


# --------------------------------------------------------------------- #
#  Artifacts and status                                                  #
# --------------------------------------------------------------------- #
def test_all_declared_figures_exist_and_are_not_empty(val):
    for f in val["figures"]:
        p = FIG / f
        assert p.exists(), f"missing figure {f}"
        assert p.stat().st_size > 20_000, f"{f} is suspiciously small"


def test_all_declared_tables_exist_and_have_rows(val):
    for t in val["tables"]:
        rows = load(t)
        assert rows, f"{t} has no data rows"


def test_r04_is_not_marked_satisfied(val):
    assert val["r04_status"] == \
        "ALTERNATIVE_ANALYSIS_COMPLETED - INSTRUCTOR_APPROVAL_PENDING"
    assert "SATISFIED" not in val["r04_status"].replace(
        "ALTERNATIVE_ANALYSIS_COMPLETED", "")


def test_traceability_row_matches_validation_status(val):
    with (ROOT / "docs" / "requirements_traceability.csv").open(
            encoding="utf-8") as f:
        row = next(r for r in csv.DictReader(f)
                   if r["requirement_id"] == "R04")
    assert row["current_status"] == val["r04_status"]


def test_analysis_is_labelled_post_hoc(val):
    assert "post-hoc" in val["analysis_type"]
