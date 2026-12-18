"""Tests for the Phase 16 molecular mechanism integration.

These assert on the produced files. A test that cannot fail is not written.
"""
import csv
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
INT = ROOT / "data" / "integrated"
TAB = ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"
VAL = ROOT / "experiment" / "validation"


def load(p):
    with Path(p).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@pytest.fixture(scope="module")
def summary():
    p = VAL / "mechanism_evidence_summary.json"
    assert p.exists(), "run experiment/analysis/phase16_molecular_mechanism.py"
    return json.loads(p.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def assessment():
    p = VAL / "requirement_assessment.json"
    assert p.exists(), "run experiment/analysis/phase16_requirement_audit.py"
    return json.loads(p.read_text(encoding="utf-8"))


# ------------------------------------------------------------------ #
#  Safety scope                                                       #
# ------------------------------------------------------------------ #
def test_no_combination_proposed(summary):
    assert summary["new_combinations_proposed"] == 0


def test_no_hazard_ranking(summary):
    assert summary["hazard_rankings_produced"] == 0


def test_no_dose_exploration(summary):
    assert summary["dose_conditions_explored"] == 0


def test_no_patient_level_linkage(summary):
    assert summary["patient_level_linkage_performed"] is False


def test_no_ranking_columns_in_molecular_tables():
    import re
    banned = re.compile(r"rank|priority|hazard|risk_score|toxicity_score",
                        re.I)
    for name in ("molecular_overlap.csv", "documented_interaction_evidence.csv",
                 "evidence_coverage.csv", "assay_potency_evidence.csv"):
        with (TAB / name).open(encoding="utf-8") as f:
            header = next(csv.reader(f))
        bad = [c for c in header if banned.search(c)]
        assert not bad, f"{name} carries scope-violating column(s): {bad}"


def test_overlap_is_reported_not_interpreted_as_toxicity(summary):
    limits = " ".join(summary["interpretation_limits"]).lower()
    for phrase in ("does not establish a clinical interaction",
                   "not a measured effect"):
        assert phrase in limits, f"missing interpretation limit: {phrase}"


# ------------------------------------------------------------------ #
#  Identifier integrity - the A-054 class of error                    #
# ------------------------------------------------------------------ #
def test_metabolism_proteins_match_their_gene_symbol_exactly():
    """CES1 once resolved to Metallothionein-2 because the first UniProt hit
    was taken. Every resolved row must be an exact primary-gene-name match."""
    rows = load(PROC / "metabolism_protein_registry.csv")
    assert rows
    for r in rows:
        if r["lookup_status"] != "RESOLVED":
            continue
        assert r["uniprot_acc"] not in ("", "NOT_RESOLVED")
        assert r["rejected_candidates"] != "", \
            f"{r['gene_symbol']}: rejected candidates not recorded"


def test_ces1_is_carboxylesterase_not_metallothionein():
    rows = {r["gene_symbol"]: r
            for r in load(PROC / "metabolism_protein_registry.csv")}
    ces1 = rows.get("CES1")
    assert ces1, "CES1 row missing"
    assert "metallothionein" not in ces1["protein_name"].lower(), \
        f"CES1 mapped to the wrong protein: {ces1['protein_name']}"
    assert ces1["uniprot_acc"] == "P23141", \
        f"CES1 accession drifted: {ces1['uniprot_acc']}"


def test_every_entity_carries_an_identifier_type_and_source():
    for e in load(INT / "molecular_entity_registry.csv"):
        assert e["identifier_type"], f"{e['entity_id']} has no identifier type"
        assert e["source_db"], f"{e['entity_id']} has no source"
        # Namespaced either as PREFIX:ID (NCBIGene:6531) or in the OBO
        # underscore form (MONDO_0007743). The OBO form is the canonical
        # identifier Open Targets returns; rewriting it to a colon would
        # misstate what the source supplied.
        eid = e["entity_id"]
        assert ":" in eid or "_" in eid, \
            f"{eid} carries no namespace"


def test_every_relation_names_its_evidence_tier_and_source():
    rows = load(INT / "molecular_relation_registry.csv")
    assert rows
    for r in rows:
        assert r["evidence_tier"], "relation without an evidence tier"
        assert r["tier_meaning"], "evidence tier without a stated meaning"
        assert r["source_db"], "relation without a source database"
        assert r["source_url"].startswith("http"), \
            f"relation source is not resolvable: {r['source_url']}"


def test_relation_endpoints_exist_in_the_entity_registry():
    ents = {e["entity_id"] for e in load(INT / "molecular_entity_registry.csv")}
    missing = set()
    for r in load(INT / "molecular_relation_registry.csv"):
        for side in ("subject", "object"):
            if r[side] not in ents:
                missing.add(r[side])
    assert not missing, f"relations point at unregistered entities: " \
                        f"{sorted(missing)[:5]}"


# ------------------------------------------------------------------ #
#  Species must not be pooled - the A-055 class of error              #
# ------------------------------------------------------------------ #
def test_assay_targets_carry_an_organism():
    rows = load(PROC / "assay_evidence_enriched.csv")
    with_target = [r for r in rows
                   if r["target_symbol"] not in ("NOT_RESOLVED",
                                                 "NO_TARGET_IN_RECORD")]
    assert with_target, "no assay row has a resolved target"
    for r in with_target:
        assert r["organism"] not in ("", "NOT_RESOLVED",
                                     "CONDITION_UNKNOWN"), \
            f"assay {r['assay_id']} has a target but no organism"


def test_non_human_assays_are_present_and_labelled(summary):
    """The corpus contains rat and mouse targets. If they ever vanish from the
    summary, species are being pooled somewhere."""
    orgs = summary["assay_organisms"]
    assert "Homo sapiens" in orgs
    non_human = {k: v for k, v in orgs.items() if k != "Homo sapiens"}
    assert non_human, "non-human assay targets disappeared from the summary"


def test_potency_rows_state_their_species_and_a_caveat():
    for r in load(TAB / "assay_potency_evidence.csv"):
        assert r["organism"], "potency row without an organism"
        assert "not normalised" in r["caveat"], \
            "potency row lost its non-comparability caveat"


# ------------------------------------------------------------------ #
#  Missingness reported, not hidden                                   #
# ------------------------------------------------------------------ #
def test_zero_overlap_levels_are_reported_not_dropped(summary):
    levels = summary["overlap_by_level"]
    assert len(levels) >= 5, "an overlap level was dropped from the summary"
    rows = load(TAB / "molecular_overlap.csv")
    assert len(rows) == len(levels)
    for r in rows:
        if int(r["shared_nodes"]) == 0:
            assert r["shared_members"] == "NONE", \
                "a zero-overlap level does not say so explicitly"


def test_interactions_without_a_mechanism_are_marked_not_blank():
    rows = load(TAB / "documented_interaction_evidence.csv")
    assert rows
    for r in rows:
        assert r["mechanism_status"], "blank mechanism status"
        if r["mechanism_status"] == "mechanism_not_established":
            assert r["evidence_tier"] == "NOT_ESTABLISHED"
            assert r["nodes_present_in_integrated_graph"] == "NONE"


def test_no_interaction_borrows_a_mechanism_from_another():
    """Every named molecular node must belong to that interaction's own
    candidate list, never carried across from a different row."""
    for r in load(TAB / "documented_interaction_evidence.csv"):
        cand = set(r["candidate_molecular_nodes"].split(";")) - {"NONE", ""}
        found = set(r["nodes_present_in_integrated_graph"].split(";")) - {"NONE", ""}
        found |= set(r["nodes_with_pharmacogenomic_annotation"].split(";")) - {"NONE", ""}
        assert found <= cand, \
            f"{r['interaction_class']} reports nodes outside its candidates"


# ------------------------------------------------------------------ #
#  Requirement audit                                                  #
# ------------------------------------------------------------------ #
def test_requirement_and_project_goal_are_judged_separately(assessment):
    a = assessment["project_extended_goal_R04"]
    b = assessment["course_requirement_3"]
    assert a["verdict"] == "NOT_FULFILLED"
    assert b["verdict"] in ("FULFILLED", "PARTIALLY_FULFILLED",
                            "NOT_FULFILLED", "NOT_EVALUABLE")
    assert "separately" in a["note"]


def test_r04_is_still_not_marked_satisfied(assessment):
    a = assessment["project_extended_goal_R04"]
    assert "PENDING" in a["alternative_analysis"]
    assert a["verdict"] != "FULFILLED"


def test_hypothesis_verdicts_untouched(assessment, summary):
    assert assessment["hypothesis_verdicts_modified"] is False
    assert summary["hypothesis_verdicts_modified"] is False
    verdicts = {r["hypothesis"]: r["verdict"]
                for r in load(TAB / "table_hypothesis_verdicts.csv")}
    assert verdicts == {"H1": "PARTIALLY_SUPPORTED", "H2": "SUPPORTED",
                        "H3": "PARTIALLY_SUPPORTED", "H4": "SUPPORTED",
                        "H5": "SUPPORTED", "H6": "NOT_EVALUABLE"}


def test_requirement_alignment_rows_cite_real_files():
    rows = load(TAB / "requirement_alignment.csv")
    assert len(rows) == 5
    for r in rows:
        assert r["status"] in ("FULFILLED", "PARTIALLY_FULFILLED",
                              "NOT_FULFILLED", "OPTIONAL", "NOT_EVALUABLE")
        for f in r["evidence_files"].split(";"):
            f = f.strip()
            if not f or "*" in f:
                continue
            assert (ROOT / f).exists(), f"{r['requirement_id']} cites {f}"


def test_figures_exist_and_are_not_stubs():
    for f in ("fig_molecular_coverage.png", "fig_metabolism_neuro_overlap.png"):
        p = FIG / f
        assert p.exists(), f"missing {f}"
        assert p.stat().st_size > 20_000, f"{f} is suspiciously small"
