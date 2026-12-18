"""Integrity tests for the collected and integrated evidence.

These assert properties that must hold for the analysis to mean anything.
They are deliberately few: each one can fail for a real reason.
"""
import csv
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
INT = ROOT / "data" / "integrated"
TAB = ROOT / "experiment" / "tables"


def _summary(rel):
    """Read one of the phase summary JSON files."""
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def load(p):
    with Path(p).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def master():
    return load(INT / "evidence_master.csv")


# --------------------------------------------------------------------------- #
#  provenance                                                                  #
# --------------------------------------------------------------------------- #
def test_every_evidence_row_has_provenance(master):
    bad = [r["evidence_id"] for r in master
           if not (r["db_name"] and r["source_url"] and r["retrieved"])]
    assert not bad, f"{len(bad)} rows without provenance, e.g. {bad[:5]}"


def test_retrieval_dates_are_iso(master):
    bad = {r["retrieved"] for r in master
           if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["retrieved"])}
    assert not bad, f"non-ISO retrieval dates: {bad}"


def test_source_urls_are_https(master):
    bad = [r["source_url"] for r in master
           if not r["source_url"].startswith("https://")]
    assert not bad, f"{len(bad)} non-https source URLs"


# --------------------------------------------------------------------------- #
#  the distinctions the whole study rests on                                   #
# --------------------------------------------------------------------------- #
def test_records_and_publications_are_counted_separately():
    dedup = load(TAB / "table_evidence_deduplication.csv")
    combined = next(r for r in dedup if r["scope"].startswith("ALL ClinPGx"))
    assert int(combined["db_records"]) != int(combined["unique_pmids"]), (
        "if these were equal the duplication audit would be vacuous")
    assert float(combined["records_per_pmid"]) == pytest.approx(
        int(combined["db_records"]) / int(combined["unique_pmids"]), rel=1e-3)


def test_negative_findings_are_retained():
    sp = load(PROC / "pgx_study_parameters.csv")
    null = [r for r in sp if r["significance"] == "no"]
    assert null, "non-significant findings must not be filtered out"
    # They should not be a rounding error either.
    assert len(null) / len(sp) > 0.1


def test_missing_values_are_labelled_not_imputed():
    studies = load(PROC / "study_metadata.csv")
    for s in studies:
        v = s["sample_size"]
        assert v == "NOT_REPORTED_IN_ABSTRACT" or v.isdigit(), v
    sp = load(PROC / "pgx_study_parameters.csv")
    for r in sp:
        v = r["n_subjects"]
        assert v == "NOT_REPORTED_IN_SOURCE" or v.isdigit(), v
        assert v != "0", "a zero cohort size would be an imputed value"


def test_observed_and_inferred_relations_are_distinguished(master):
    classes = {r["relation_class"] for r in master}
    assert "OBSERVED" in classes
    assert classes <= {"OBSERVED", "INFERRED", "PREDICTED"}, classes


# --------------------------------------------------------------------------- #
#  identifiers                                                                 #
# --------------------------------------------------------------------------- #
def test_identifier_formats():
    for p in load(PROC / "protein_annotations.csv"):
        assert re.fullmatch(r"[A-NR-Z][0-9][A-Z0-9]{3}[0-9]|[OPQ][0-9][A-Z0-9]{3}[0-9]"
                            r"|[A-Z0-9]{10}", p["uniprot_acc"]), p["uniprot_acc"]
    for v in load(PROC / "variant_annotations.csv"):
        assert re.fullmatch(r"rs\d+", v["variant_rsid"]), v["variant_rsid"]
    for s in load(PROC / "study_metadata.csv"):
        assert s["pmid"].isdigit(), s["pmid"]


def test_unmatched_records_are_preserved_not_merged():
    unmatched = load(INT / "unmatched_records.csv")
    mapping = load(INT / "entity_mapping.csv")
    assert unmatched, "a zero-unmatched result would mean silent merging"
    declared = sum(1 for m in mapping if m["mapping_status"] == "UNMATCHED")
    assert declared >= len(unmatched) or declared > 0


# --------------------------------------------------------------------------- #
#  safety boundary                                                             #
# --------------------------------------------------------------------------- #
def test_faers_is_never_joined_to_genotype(master):
    faers = [r for r in master if r["db_name"] == "openFDA FAERS"]
    for r in faers:
        assert r["subject_type"] == "compound", (
            "FAERS rows must stay at compound level, never patient or variant")
        assert r["object_type"] == "adverse_event_term"


def test_faers_counts_are_labelled_as_report_counts():
    faers = load(PROC / "faers_aggregate.csv")
    assert faers
    for r in faers:
        assert r["metric_type"] == "REPORT_COUNT_NOT_INCIDENCE"


def test_shared_node_counts_are_not_presented_as_a_risk_ranking():
    rows = load(TAB / "table_shared_nodes.csv")
    assert rows
    for r in rows:
        assert r["interpretation"] == "DESCRIPTIVE_OVERLAP_NOT_RISK_RANKING"


# --------------------------------------------------------------------------- #
#  hypothesis handling                                                         #
# --------------------------------------------------------------------------- #
def test_verdicts_use_the_declared_vocabulary():
    allowed = {"SUPPORTED", "NOT_SUPPORTED", "PARTIALLY_SUPPORTED", "NOT_EVALUABLE"}
    rows = load(TAB / "table_hypothesis_verdicts.csv")
    assert len(rows) == 6
    for r in rows:
        assert r["verdict"] in allowed, r
        assert r["pre_declared_rule"].strip(), "each verdict must cite its rule"


def test_h1_conjunction_is_not_rounded_up():
    """The ratio condition alone must not produce a SUPPORTED verdict."""
    rows = {r["hypothesis"]: r for r in load(TAB / "table_hypothesis_verdicts.csv")}
    h1 = rows["H1"]
    if "L_ae=3, L_eff=3" in h1["metric_value"]:
        assert h1["verdict"] == "PARTIALLY_SUPPORTED", (
            "equal evidence levels fail the declared conjunction")


def test_figures_and_coverage_table_agree(master):
    cov = load(TAB / "table_db_coverage.csv")
    assert sum(int(r["records"]) for r in cov) == len(master)


def test_all_figures_exist_and_are_non_trivial():
    figs = list((ROOT / "experiment" / "figures").glob("*.png"))
    assert len(figs) >= 10
    for f in figs:
        assert f.stat().st_size > 5000, f.name


# --------------------------------------------------------------------------- #
#  regression guards for errors found in the final audit                       #
# --------------------------------------------------------------------------- #
def test_pgx_identifiers_are_pmids_not_pmc_ids():
    """A PMC accession is not a PMID; mixing them inflates publication counts."""
    for name, field in (("pgx_evidence.csv", "pmid_list"),
                        ("pgx_variant_annotations.csv", "pmid_list"),
                        ("pgx_study_parameters.csv", "pmid")):
        for r in load(PROC / name):
            for val in str(r[field]).split(";"):
                val = val.strip()
                if val and val != "NA":
                    assert val.isdigit(), f"{name}: non-PMID identifier {val!r}"
                    assert not val.upper().startswith("PMC")


def test_h3_is_not_claimed_as_cross_database_duplication():
    """The ratio is records-per-publication within one database."""
    rows = {r["hypothesis"]: r for r in load(TAB / "table_hypothesis_verdicts.csv")}
    h3 = rows["H3"]
    cross = load(TAB / "table_cross_database_sharing.csv")
    shared = next(r for r in cross
                  if r["test"] == "PMIDs shared ACROSS the two databases")
    if int(shared["value"]) == 0:
        assert h3["verdict"] != "SUPPORTED", (
            "with zero cross-database overlap H3 must not be fully supported")


def test_h6_is_not_supported_on_a_reversed_direction():
    """The pre-declared H6 rule is directional; abs() must not be used."""
    rows = {r["hypothesis"]: r for r in load(TAB / "table_hypothesis_verdicts.csv")}
    h6 = rows["H6"]
    assert h6["verdict"] in ("NOT_EVALUABLE", "NOT_SUPPORTED",
                             "PARTIALLY_SUPPORTED"), h6["verdict"]
    assert "directional" in h6["pre_declared_rule"].lower()


def test_zero_traceability_is_flagged_as_schema_not_evidence():
    rows = load(TAB / "table_pmid_schema_availability.csv")
    for r in rows:
        if r["source_schema_has_pmid_field"] == "NO":
            assert "schema" in r["interpretation"].lower()


# --------------------------------------------------------------------------
# Regression guards added in the pre-submission audit (2026-12-18).
# Each locks a distinction the report had previously collapsed.
# --------------------------------------------------------------------------

def test_h2_metric_uses_adverse_reaction_pairs_not_all_pairs():
    """H2 is about adverse reactions, so its metric must not be the
    all-category fraction. Of the 45 gene x phenotype pairs only a handful
    carry a Toxicity category; the rest are Efficacy and answer a different
    question."""
    s = _summary("experiment/tables/_phase10_summary.json")
    assert s["ae_pairs"] < s["pairs"], (
        "adverse-reaction pairs must be a strict subset of all pairs")
    v = {r["hypothesis"]: r for r in load(ROOT /
        "experiment/tables/table_hypothesis_verdicts.csv")}
    metric = v["H2"]["metric_value"]
    assert "adverse-reaction" in metric, (
        f"H2 metric must name its population, got {metric!r}")
    assert f"/{s['pairs']} pairs" not in metric, (
        "H2 must not report the all-category denominator as its metric")


def test_cohort_median_is_not_silently_truncated_or_rounded():
    """110 reported cohorts is an even count, so the median falls between two
    integers. int() truncation gave 164 and the write-up gave 165; the report
    carried both."""
    s = _summary("experiment/tables/_phase12_summary.json")
    assert s["cohort_size_median"] == 164.5, s["cohort_size_median"]
    rows = {r["statistic"]: r["value"] for r in load(ROOT /
        "experiment/tables/table_cohort_sizes.csv")}
    assert str(rows["median"]) == "164.5", rows["median"]


def test_axis_that_increased_conflict_is_not_listed_as_reducing():
    """age_group sits at 1.0 against a base of 0.833. An axis above the base
    made disagreement worse and must never be described as reducing it."""
    s = _summary("experiment/tables/_phase12_summary.json")
    base = s["base_conflict_rate"]
    for axis, rate in s["axes_reducing_conflict"].items():
        assert rate < base, f"{axis} at {rate} is not below base {base}"
    for axis, rate in s["axes_increasing_conflict"].items():
        assert rate > base, f"{axis} at {rate} is not above base {base}"
    assert "age_group" in s["axes_increasing_conflict"]
    assert "age_group" not in s["axes_reducing_conflict"]


def test_dailymed_has_a_pmid_field_that_is_empty_not_a_missing_field():
    """An absent field and an empty field are different facts. DailyMed has
    linked_pmid and leaves it NA; FAERS, Reactome and STRING have no such
    field at all."""
    rows = {r["evidence_class"]: r for r in load(ROOT /
        "experiment/tables/table_pmid_schema_availability.csv")}
    dm = rows["DailyMed label section"]
    assert dm["source_schema_has_pmid_field"] == "YES", dm
    assert int(dm["n_rows_with_pmid"]) == 0, dm
    for cls in ("Reactome / KEGG pathway", "STRING protein interaction",
                "openFDA FAERS aggregate"):
        assert rows[cls]["source_schema_has_pmid_field"] == "NO", rows[cls]


def test_blocked_count_is_not_the_uncollected_count():
    """Three databases were unreachable; five yielded no records. Reporting
    three as 'not collected' hides the two dropped by scope decision."""
    reg = load(ROOT / "config/database_registry.csv")
    blocked = [r for r in reg if r["access_status"] == "BLOCKED"]
    uncollected = [r for r in reg
                   if r["actual_collection_status"] == "NOT_COLLECTED"]
    assert len(blocked) == 3, len(blocked)
    assert len(uncollected) == 5, len(uncollected)
    reachable_but_dropped = [r["database_name"] for r in uncollected
                             if r["access_status"] != "BLOCKED"]
    assert len(reachable_but_dropped) == 2, reachable_but_dropped


def test_h6_not_evaluable_is_recorded_as_post_hoc_not_as_gate_satisfied():
    """The declared NOT_EVALUABLE gate was 'fewer than 5 records on either
    side'. Both sides exceed it, so the verdict is a withdrawal of the test,
    not a rule-satisfied outcome, and must say so."""
    v = {r["hypothesis"]: r for r in load(ROOT /
        "experiment/tables/table_hypothesis_verdicts.csv")}
    note = v["H6"]["note"]
    assert v["H6"]["verdict"] == "NOT_EVALUABLE"
    assert "does NOT fire" in note or "post-hoc withdrawal" in note.lower(), note
    assert "circular" in note.lower()


def test_h4_is_described_as_a_reporting_rate_not_a_validation_rate():
    """p_adj and p_rep count what abstracts mention. Absence of a mention is
    not evidence that replication did not happen."""
    v = {r["hypothesis"]: r for r in load(ROOT /
        "experiment/tables/table_hypothesis_verdicts.csv")}
    note = v["H4"]["note"].lower()
    assert "reporting rate" in note
    assert "not evidence" in note or "never be written" in note


def test_h1_does_not_claim_the_level_comparison_resolved_validation():
    """Only levels 3 and 4 exist in this corpus and the adverse-reaction side
    is four annotations, so equal top levels cannot separate the purposes."""
    v = {r["hypothesis"]: r for r in load(ROOT /
        "experiment/tables/table_hypothesis_verdicts.csv")}
    note = v["H1"]["note"]
    assert v["H1"]["verdict"] == "PARTIALLY_SUPPORTED"
    assert "UNRESOLVED" in note or "unresolved" in note, note


def test_no_validator_counts_passes_as_total_minus_failures():
    """BLOCKED and INFO must never be absorbed into the pass count.

    A-039 counted an INFO check as a pass and published "22/22 PASS";
    A-045 repeated it with BLOCKED and published "12/12 passed". The
    subtraction is only correct while exactly two statuses exist, so it is
    banned outright.
    """
    import re
    banned = re.compile(r"len\((?:rows|results|checks)\)\s*-\s*len\(")
    offenders = []
    for p in list(ROOT.glob("scripts/*.py")) + list(ROOT.glob("report/*.py")) \
            + list(ROOT.glob("experiment/analysis/*.py")):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if banned.search(line) and not line.lstrip().startswith("#"):
                offenders.append(f"{p.relative_to(ROOT)}:{i}")
    assert not offenders, (
        "pass counts must be tallied per status, not as total - failures: "
        + ", ".join(offenders))


def test_blocked_submission_checks_are_not_reported_as_passed():
    """A BLOCKED submission check is recorded as BLOCKED, never as PASS."""
    rows = load(ROOT / "experiment" / "validation" / "submission_check.csv")
    statuses = {r["status"] for r in rows}
    assert statuses <= {"PASS", "FAIL", "BLOCKED"}, statuses
    for r in rows:
        if r["check_id"] == "S12" and "unpushed" in r["actual"]:
            n = r["actual"].split()[0]
            if n.isdigit() and int(n) > 0:
                assert r["status"] == "BLOCKED", (
                    "an unpushed commit cannot be a PASS")


def test_prompt_rules_are_declarative_not_imperative():
    """A rule written as an order to the writer gets copied into the body.

    The pre-submission draft shipped "Age_group must not be described as
    reducing disagreement" in section 9, which is prompt text, not prose.
    The fix was to state the facts; this keeps the imperatives from coming
    back into the parts of the prompt the model paraphrases most closely.
    """
    import re
    src = (ROOT / "report" / "build_report.py").read_text(encoding="utf-8")
    block = src[src.index('"14b.'):src.index('"15.')]
    banned = re.compile(r"Never write|Do not write|must not be described"
                        r"|Do not present|never H2", re.I)
    hits = banned.findall(block)
    assert not hits, f"imperative phrasing left in prompt rule 14b: {hits}"


def test_report_verifier_checks_for_instruction_leaks():
    src = (ROOT / "report" / "verify_report.py").read_text(encoding="utf-8")
    for cid in ("R29", "R30", "R31"):
        assert f'"{cid}"' in src, f"{cid} missing from the report verifier"


def test_r04_is_never_recorded_as_satisfied():
    """R04 must not drift to SATISFIED anywhere that records requirements."""
    import csv as _csv
    with (ROOT / "docs" / "requirements_traceability.csv").open(
            encoding="utf-8") as f:
        row = next(r for r in _csv.DictReader(f)
                   if r["requirement_id"] == "R04")
    st = row["current_status"]
    assert "PENDING" in st, f"R04 status lost its pending marker: {st}"
    assert not st.startswith("SATISFIED"), f"R04 marked satisfied: {st}"
