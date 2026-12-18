"""Regression tests for the defects found in the final document pass.

Each test pins one error that actually reached the report, so the same
mistake cannot ship again.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TAB = ROOT / "experiment" / "tables"
BUILD = (ROOT / "report" / "build_report.py").read_text(encoding="utf-8")
VERIFY = (ROOT / "report" / "verify_report.py").read_text(encoding="utf-8")
PKG = (ROOT / "scripts" / "phase14_build_evidence_package.py").read_text(
    encoding="utf-8")


def load(p):
    with Path(p).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


# --- A-057: a held-back figure must never be given a number ---------------
def test_held_back_figure_is_not_numbered_in_text():
    """r04_robustness_comparison is never embedded, so numbering it produced
    a reference to a "Figure 12" that does not exist in the document."""
    assert "EXPERIMENT_ONLY" in BUILD
    # the inline reference helper must check EXPERIMENT_ONLY before numbering
    m = re.search(r"def _ref\(m\):(.{0,600}?)return \(f\"Figure", BUILD, re.S)
    assert m, "the inline figure-reference helper changed shape"
    assert "EXPERIMENT_ONLY" in m.group(1), \
        "_ref numbers a figure without checking whether it is held back"


def test_trailing_marker_path_also_checks_held_back():
    m = re.search(r"for tk, fk in trailing:(.{0,900}?)names\.append\("
                  r"f\"Figure", BUILD, re.S)
    assert m, "the trailing-marker path changed shape"
    assert "EXPERIMENT_ONLY" in m.group(1), \
        "the trailing-marker path numbers a held-back figure"


# --- A-058: a model's own word-count note is not report text --------------
def test_no_model_meta_line_reached_the_document():
    """The abstract once ended with "(본문 단어 수: 449 단어)", the model's own
    word count. Check the rendered document, which is what ships."""
    from docx import Document
    doc = Document(ROOT / "report" / "report.docx")
    bad = [p_.text for p_ in doc.paragraphs
           if re.search(r"단어\s*수|word count", p_.text, re.I)]
    assert not bad, f"a meta line reached the document: {bad[:2]}"


def test_assembler_still_filters_meta_lines():
    assert "note about its own output" in BUILD, \
        "the meta-line filter was removed from the assembler"
    assert "단어" in BUILD, "the filter lost its Korean form"


def test_no_hangul_in_the_rendered_body():
    from docx import Document
    doc = Document(ROOT / "report" / "report.docx")
    ko = [p_.text for p_ in doc.paragraphs
          if re.search(r"[\uac00-\ud7a3]", p_.text)]
    assert not ko, f"Korean text in the English report: {ko[:2]}"


# --- 3.1: the database arithmetic must be stated, not left implicit -------
def test_evidence_package_states_the_database_arithmetic():
    flat = re.sub(r'"\s*\n\s*"', "", PKG)
    assert "14 = 13 + 1" in flat, \
        "C01 no longer spells out that the 14 collected are 13 + Ensembl"
    assert "Ensembl is NOT one of the 13" in flat


def test_contributing_databases_really_exclude_ensembl():
    dbs = {r["db_name"] for r in
           load(ROOT / "data" / "integrated" / "evidence_master.csv")}
    assert len(dbs) == 13, f"contributing databases changed: {len(dbs)}"
    assert not any("ensembl" in d.lower() for d in dbs), \
        "Ensembl now contributes rows; the 14 = 13 + 1 claim is stale"


# --- 4.1: the summary table must lose no information ----------------------
def test_variant_summary_totals_match_the_full_table():
    full = load(TAB / "table_variant_replication.csv")
    summ = load(TAB / "table_variant_replication_summary.csv")
    tot = [r for r in summ if r["concordance"] == "TOTAL"]
    assert len(tot) == 1
    tot = tot[0]
    assert int(tot["pairs"]) == len(full), \
        "the summary total does not match the full table"
    assert int(tot["replication_single_study"]) == sum(
        1 for r in full if r["replication_status"] == "SINGLE_STUDY")
    assert int(tot["replication_conflicting"]) == sum(
        1 for r in full if r["replication_status"] == "CONFLICTING")
    assert int(tot["of_which_adverse_reaction"]) == sum(
        1 for r in full if "Toxicity" in r["phenotype_category"])


def test_summary_keeps_every_concordance_class():
    full = {r["concordance"] for r in
            load(TAB / "table_variant_replication.csv")}
    summ = {r["concordance"] for r in
            load(TAB / "table_variant_replication_summary.csv")}
    assert full <= summ, f"a class was dropped from the summary: {full - summ}"


# --- 3.4 / 3.6: the two wordings that were wrong --------------------------
def test_h2_unit_is_gene_by_phenotype_not_variant():
    rec = {r["hypothesis"]: r for r in
           load(TAB / "table_hypothesis_verdicts.csv")}["H2"]
    assert "gene symbol x phenotype category" in rec["note"].lower() \
        or "phenotype category" in rec["note"].lower()
    body = (ROOT / "report" / "sections" / "09_section.md").read_text(
        encoding="utf-8")
    assert "variant-toxicity" not in body.lower(), \
        "section 9 calls the H2 unit variant-toxicity again"


def test_h4_note_keeps_its_reporting_scope():
    rec = {r["hypothesis"]: r for r in
           load(TAB / "table_hypothesis_verdicts.csv")}["H4"]
    low = rec["note"].lower()
    assert "reporting rate" in low
    assert "not evidence that" in low or "is not" in low


# --- the new verifier checks must stay present ----------------------------
def test_verifier_defines_the_new_checks():
    for cid in ("R32", "R33", "R34", "R35", "R36", "R37", "R38"):
        assert f'"{cid}"' in VERIFY, f"{cid} was removed from the verifier"


# --- A-059: guidance must not be phrased as instructions to the writer ----
def test_h4_guidance_is_declarative():
    m = re.search(r"H4 is measured on what ABSTRACTS REPORT(.{0,1200}?)\"\)",
                  BUILD, re.S)
    assert m, "the H4 guidance block changed shape"
    blk = m.group(1)
    for banned in ("Never write", "never write", "Do not write"):
        assert banned not in blk, \
            f"the H4 guidance uses an imperative again: {banned}"


# --- hypothesis verdicts remain untouched by this pass --------------------
def test_verdicts_unchanged():
    v = {r["hypothesis"]: r["verdict"]
         for r in load(TAB / "table_hypothesis_verdicts.csv")}
    assert v == {"H1": "PARTIALLY_SUPPORTED", "H2": "SUPPORTED",
                 "H3": "PARTIALLY_SUPPORTED", "H4": "SUPPORTED",
                 "H5": "SUPPORTED", "H6": "NOT_EVALUABLE"}


def test_requirement_and_extended_goal_still_separate():
    a = json.loads((ROOT / "experiment" / "validation"
                    / "requirement_assessment.json").read_text(
                        encoding="utf-8"))
    assert a["course_requirement_3"]["verdict"] == "FULFILLED"
    assert a["project_extended_goal_R04"]["verdict"] == "NOT_FULFILLED"


# --- A-059 durable fix: catch imperatives BEFORE they cost a regeneration -
IMPERATIVE = re.compile(
    r"\b(?:must (?:not|never) be (?:written|described|presented|stated)"
    r"|never write|do not write|never describe|do not describe"
    r"|should be written as|do not present|write that the)\b", re.I)


def test_no_imperative_phrasing_in_the_evidence_package():
    """Guidance written as an order gets copied into the body verbatim; it
    cost two regeneration cycles. Everything the model reads must be phrased
    as a fact, so a copied sentence is still a true statement."""
    pkg = json.loads((ROOT / "report" / "evidence" / "report_evidence.json")
                     .read_text(encoding="utf-8"))
    bad = []
    for claim in pkg.get("claims", []):
        for field in ("claim", "value", "caveat"):
            v = claim.get(field)
            if isinstance(v, str) and IMPERATIVE.search(v):
                bad.append(f"{claim.get('claim_id', '?')}.{field}: "
                           f"{IMPERATIVE.search(v).group()}")
    assert not bad, f"imperative phrasing the model will copy: {bad[:3]}"


def test_no_imperative_phrasing_in_analysis_notes():
    """The hypothesis table's notes are read straight into the report."""
    bad = []
    for r in load(TAB / "table_hypothesis_verdicts.csv"):
        m = IMPERATIVE.search(r.get("note", ""))
        if m:
            bad.append(f"{r['hypothesis']}: {m.group()}")
    assert not bad, f"a verdict note is phrased as an instruction: {bad}"


# --- H1 analysis unit (A-061) ------------------------------------------------

def test_h1_metric_string_names_its_unit():
    """5/34 counts unique publications; the metric must say so, because
    section 9 and section 10 read their numbers from this string and an
    earlier draft turned them into 'records' and 'annotations'."""
    import csv as _csv
    p = ROOT / "experiment" / "tables" / "table_hypothesis_verdicts.csv"
    rows = list(_csv.DictReader(p.open(encoding="utf-8")))
    h1 = [r for r in rows if r["hypothesis"] == "H1"][0]
    m = h1["metric_value"]
    assert "5/34 unique publications" in m, m
    assert "clinical annotations 4 vs 43" in m, m
    assert h1["verdict"] == "PARTIALLY_SUPPORTED"


def test_h1_publication_and_annotation_counts_come_from_the_table():
    import csv as _csv
    p = ROOT / "experiment" / "tables" / "table_purpose_comparison.csv"
    rows = {r["purpose"]: r for r in _csv.DictReader(p.open(encoding="utf-8"))}
    ae = rows["Toxicity / adverse reaction"]
    eff = rows["Efficacy"]
    assert (ae["unique_pmids"], eff["unique_pmids"]) == ("5", "34")
    assert (ae["clinical_annotations"], eff["clinical_annotations"]) == ("4", "43")
    assert ae["best_evidence_level"] == eff["best_evidence_level"] == "3"


def test_rendered_body_never_mislabels_the_h1_publication_counts():
    from docx import Document
    doc = Document(ROOT / "report" / "report.docx")
    text = "\n".join(p.text for p in doc.paragraphs)
    # Only sentences that PAIR the two numbers are about H1. "fewer than
    # five records on either side" is H6's NOT_EVALUABLE gate and carries a
    # correct use of "records" (A-060: read the sentence before believing the
    # check).
    pair = re.compile(
        r"(?:\b5\b|\bfive\b).{0,80}?(?:\b34\b|\bthirty[- ]four\b)"
        r"|(?:\b34\b|\bthirty[- ]four\b).{0,80}?(?:\b5\b|\bfive\b)",
        re.I)
    bad = re.compile(
        r"(?:\b5\b|\bfive\b|\b34\b|\bthirty[- ]four\b)"
        r"(?:\s+\w+){0,2}?\s+(?:annotations?|records?)\b", re.I)
    hits = [s[:90] for s in re.split(r"(?<=[.!?])\s+", text)
            if pair.search(s) and (bad.search(s)
                                   or not re.search(r"publication", s, re.I))]
    assert not hits, hits


def test_verifier_defines_the_h1_unit_check():
    src = (ROOT / "report" / "verify_report.py").read_text(encoding="utf-8")
    assert 'chk("R39"' in src


def test_skill_states_the_h1_unit_distinction():
    src = (ROOT / "skill" / "evidence-report" / "SKILL.md").read_text(
        encoding="utf-8")
    assert "고유 논문 수(unique publications)" in src
    assert "clinical annotations를 서로 바꿔 쓰지 않는다" in src
