"""R04 supplementary analysis - provenance of ALREADY-PUBLISHED interaction safety evidence.

WHAT THIS DOES
    For each drug-interaction topic that an official FDA product label (DailyMed
    SPL) ALREADY states for methylphenidate, this measures how well that
    statement can be traced to retrievable evidence in the collected corpus, and
    at which evidence tier. It is an evidence-provenance audit of published
    safety information.

WHAT THIS DOES NOT DO (safety scope, docs/project_scope.md)
    - It does not search for, generate, or propose any drug combination.
    - It does not rank, score or order combinations by hazard or by anything else.
    - It does not explore dose, concentration or administration conditions.
    - It does not link FAERS reports to genotype at patient level.
    - It does not use shared nodes or pathway overlap as a risk measure.
    The topic set is CLOSED: every topic comes from a label section already in
    data/processed/clinical_safety_evidence.csv. Nothing is added to it.

REQUIREMENT STATUS
    R04 asks for a "final combination and why interaction was judged high".
    Proposing or ranking combinations is outside the safety scope, so that is
    not done. This analysis is recorded as
    ALTERNATIVE_ANALYSIS_COMPLETED - INSTRUCTOR_APPROVAL_PENDING
    and is never counted as satisfying R04.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
from plot_style import apply_style, OKABE  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PROC = ROOT / "data" / "processed"
INT = ROOT / "data" / "integrated"
RAW = ROOT / "data" / "raw"
FIG = ROOT / "experiment" / "figures"
TAB = ROOT / "experiment" / "tables"
VAL = ROOT / "experiment" / "validation"
sys.stdout.reconfigure(encoding="utf-8")

# --------------------------------------------------------------------------- #
# Interacting classes NAMED IN THE LABELS themselves. Each entry: the terms used
# to detect the class in label text, and the terms used to look for retrievable
# literature. Nothing here is a proposed combination: every one of these is
# already printed in an approved FDA label for this drug.
# --------------------------------------------------------------------------- #
INTERACTION_CLASSES = {
    "maoi": dict(
        label=[r"monoamine oxidase", r"\bMAOIs?\b", r"\bMAO inhibitor"],
        lit=["monoamine oxidase", "maoi", "phenelzine", "tranylcypromine",
             "isocarboxazid", "selegiline", "moclobemide"]),
    "antihypertensive": dict(
        label=[r"antihypertensive"],
        lit=["antihypertensive", "blood pressure", "hypertension"]),
    "halogenated_anaesthetic": dict(
        label=[r"halogenated", r"anesthetic", r"anaesthetic"],
        lit=["halogenated", "halothane", "isoflurane", "sevoflurane",
             "desflurane", "anesthe", "anaesthe"]),
    "risperidone": dict(
        label=[r"risperidone"],
        lit=["risperidone", "antipsychotic"]),
    "alcohol": dict(
        label=[r"\balcohol\b"],
        lit=["alcohol", "ethanol", "ethylphenidate"]),
    "coumarin_anticoagulant": dict(
        label=[r"coumarin", r"anticoagulant", r"warfarin"],
        lit=["coumarin", "warfarin", "anticoagulant"]),
    "anticonvulsant": dict(
        label=[r"anticonvulsant", r"phenytoin", r"phenobarbital", r"primidone"],
        lit=["anticonvulsant", "antiepileptic", "phenytoin", "phenobarbital",
             "primidone", "diphenylhydantoin", "epilep"]),
    "tricyclic_ssri": dict(
        label=[r"tricyclic", r"imipramine", r"clomipramine", r"desipramine",
               r"serotonin reuptake"],
        lit=["tricyclic", "imipramine", "clomipramine", "desipramine",
             "serotonin reuptake", "ssri", "fluoxetine", "fluvoxamine",
             "sertraline", "citalopram", "paroxetine"]),
    "gastric_ph_modulator": dict(
        label=[r"gastric pH", r"proton pump", r"H2.?blocker"],
        lit=["gastric ph", "proton pump", "antacid", "omeprazole"]),
}

# Evidence tiers, from the request's five-level distinction. Order is a
# TRACEABILITY ordering (how directly a statement can be sourced), NOT a hazard
# ordering and NOT a recommendation ordering.
DISPLAY = {"maoi": "MAO inhibitor", "tricyclic_ssri": "tricyclic / SSRI",
           "gastric_ph_modulator": "gastric pH modulator",
           "halogenated_anaesthetic": "halogenated anaesthetic",
           "coumarin_anticoagulant": "coumarin anticoagulant",
           "antihypertensive": "antihypertensive", "alcohol": "alcohol",
           "risperidone": "risperidone", "anticonvulsant": "anticonvulsant"}

TIERS = ["OFFICIAL_LABEL", "PRIMARY_PUBLICATION", "REVIEW_OR_GUIDELINE_ONLY",
         "DATABASE_ASSOCIATION", "MECHANISTIC_INDIRECT", "NOT_EVALUABLE"]


def load(p):
    p = Path(p)
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def wtab(name, rows, cols):
    with (TAB / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    print(f"  -> experiment/tables/{name}  rows={len(rows)}")


def word_start(term, text):
    """Match a term at a WORD START, allowing a suffix.

    Phase 9 used a plain substring test. That counted 'pharmacogenetic' as a
    hit for 'tic' and 'tranylcypromine' as a hit for 'cyp', inflating the
    tics topic from 47 to 324 publications. A word-start anchor keeps the
    legitimate stem matches (epilep -> epilepsy) and drops the rest.
    """
    return re.search(r"(?<![a-z])" + re.escape(term.lower().strip()),
                     text.lower()) is not None


# LOINC codes of the label sections where interaction statements are made.
LABEL_SECTIONS = {
    "34073-7": "DRUG INTERACTIONS",
    "34070-3": "CONTRAINDICATIONS",
    "34071-1": "WARNINGS",
    "43685-7": "WARNINGS AND PRECAUTIONS",
    "34066-1": "BOXED WARNING",
}


def load_label_sections():
    """Full text of the interaction-relevant sections of each stored SPL.

    data/processed/clinical_safety_evidence.csv truncates text_excerpt to 1200
    characters, which hides most of a DRUG INTERACTIONS table. The stored raw
    XML is complete, so detection reads that instead. No new network call is
    made: these files were retrieved in Phase 5.
    """
    import xml.etree.ElementTree as ET
    V = "{urn:hl7-org:v3}"
    out = {}
    for f in sorted((RAW / "clinical_safety").glob("dailymed_*.xml")):
        setid = f.stem.replace("dailymed_", "")
        secs = {}
        for sec in ET.parse(f).getroot().iter(V + "section"):
            code = sec.find(V + "code")
            c = code.get("code") if code is not None else None
            if c in LABEL_SECTIONS:
                secs.setdefault(LABEL_SECTIONS[c], []).append(
                    " ".join("".join(sec.itertext()).split()))
        if secs:
            out[setid] = {k: " ".join(v) for k, v in secs.items()}
    return out


def load_abstracts():
    """Abstract text per PMID, read from the stored PubMed XML."""
    import xml.etree.ElementTree as ET
    out = {}
    for f in sorted((RAW / "clinical_safety").glob("pubmed_*.xml")):
        try:
            root = ET.parse(f).getroot()
        except ET.ParseError:
            continue
        for art in root.iter("PubmedArticle"):
            pmid = art.findtext(".//PMID")
            if not pmid:
                continue
            txt = " ".join("".join(a.itertext()) for a in art.iter("AbstractText"))
            if txt:
                out.setdefault(pmid, txt)
    return out


# --------------------------------------------------------------------------- #
#  Experiment A - per-source comparison of already-published safety evidence    #
# --------------------------------------------------------------------------- #
def experiment_a(label_secs, studies, abstracts):
    """Does an official label statement have retrievable literature behind it?"""
    lit = {}
    for s in studies:
        lit.setdefault(s["pmid"], s)

    # Which labels state which interacting class, and in which sections.
    stated = defaultdict(set)
    sections = defaultdict(set)
    for setid, secs in label_secs.items():
        for sname, text in secs.items():
            for cls, spec in INTERACTION_CLASSES.items():
                if any(re.search(p, text, re.I) for p in spec["label"]):
                    stated[cls].add(setid)
                    sections[cls].add(sname)

    rows = []
    for cls, spec in INTERACTION_CLASSES.items():
        title_pri, title_rev, title_gl, abs_only = [], [], [], []
        for pmid, s in lit.items():
            title_hit = any(word_start(t, s["title"]) for t in spec["lit"])
            abs_hit = any(word_start(t, abstracts.get(pmid, ""))
                          for t in spec["lit"]) if pmid in abstracts else False
            if title_hit:
                cl = s["publication_class"]
                (title_pri if cl == "PRIMARY" else
                 title_gl if cl == "GUIDELINE" else
                 title_rev if cl == "REVIEW" else title_pri).append(pmid)
            elif abs_hit:
                abs_only.append(pmid)

        n_lab = len(stated.get(cls, ()))
        if n_lab and title_pri:
            tier = "PRIMARY_PUBLICATION"
        elif n_lab and (title_rev or title_gl):
            tier = "REVIEW_OR_GUIDELINE_ONLY"
        elif n_lab and abs_only:
            tier = "DATABASE_ASSOCIATION"
        elif n_lab:
            tier = "NOT_EVALUABLE"
        else:
            tier = "NOT_IN_LABEL"

        rows.append(dict(
            interaction_class=cls,
            stated_in_label="YES" if n_lab else "NO",
            label_products=n_lab,
            label_sections=";".join(sorted(sections.get(cls, ()))) or "NA",
            primary_title_matches=len(title_pri),
            review_title_matches=len(title_rev),
            guideline_title_matches=len(title_gl),
            abstract_only_matches=len(abs_only),
            example_primary_pmid=";".join(sorted(title_pri)[:3]) or "NA",
            example_guideline_pmid=";".join(sorted(title_gl)[:2]) or "NA",
            highest_traceable_tier=tier,
            source_agreement=("LABEL_AND_LITERATURE" if n_lab and
                              (title_pri or title_rev or title_gl)
                              else "LABEL_WITHOUT_RETRIEVED_LITERATURE"
                              if n_lab else "LITERATURE_WITHOUT_LABEL_SECTION"
                              if title_pri else "NEITHER"),
            match_method="word-start anchored term match on title; "
                         "abstract checked only when the title did not match",
            caveat="absence of a match is NOT absence of evidence: the corpus "
                   "is query-bounded (Q02 truncated at 500 of 1420) and labels "
                   "cite data this search does not index"))
    rows.sort(key=lambda r: (r["stated_in_label"] != "YES",
                             -r["primary_title_matches"]))
    wtab("r04_source_comparison.csv", rows,
         ["interaction_class", "stated_in_label", "label_products",
          "label_sections", "primary_title_matches", "review_title_matches",
          "guideline_title_matches", "abstract_only_matches",
          "example_primary_pmid", "example_guideline_pmid",
          "highest_traceable_tier", "source_agreement", "match_method",
          "caveat"])
    return rows


def label_coverage(label_secs, products):
    """Per-product record of which interaction classes each label states.

    This is the traceability table: one row per SPL set id, so every count in
    r04_source_comparison.csv can be traced back to named source documents.
    """
    rows = []
    for setid, secs in sorted(label_secs.items()):
        joined = " ".join(secs.values())
        stated = [c for c, spec in INTERACTION_CLASSES.items()
                  if any(re.search(x, joined, re.I) for x in spec["label"])]
        rows.append(dict(
            setid=setid,
            product_name=products.get(setid, "NA")[:70],
            sections_available=";".join(sorted(secs)),
            drug_interactions_chars=len(secs.get("DRUG INTERACTIONS", "")),
            classes_stated=len(stated),
            interaction_classes=";".join(sorted(stated)) or "NONE",
            source_url="https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm"
                       f"?setid={setid}"))
    rows.sort(key=lambda r: -r["classes_stated"])
    wtab("r04_label_coverage.csv", rows,
         ["setid", "product_name", "sections_available",
          "drug_interactions_chars", "classes_stated", "interaction_classes",
          "source_url"])
    return rows


# --------------------------------------------------------------------------- #
#  Experiment B - what the integrated databases hold for the mediating genes    #
# --------------------------------------------------------------------------- #
def experiment_b(master, pgx):
    """Genes the labels name as mediating a metabolic interaction, and whether
    the integrated evidence table represents them at all."""
    # CES1 and CYP2D6 are named by the labels / DPWG guideline as the metabolic
    # route. They are NOT proposals: they are already-published mechanisms.
    MEDIATORS = ["CES1", "CYP2D6", "SLC6A2", "SLC6A3", "COMT", "DRD2",
                 "ADRA2A", "SLC6A4"]
    in_master = Counter()
    classes = defaultdict(set)
    for r in master:
        for g in MEDIATORS:
            if g in (r["subject_id"], r["object_id"]):
                in_master[g] += 1
                classes[g].add(f"{r['db_name']}:{r['relation_class']}")
    pgx_by_gene = defaultdict(list)
    for r in pgx:
        if r["gene_symbol"] in MEDIATORS:
            pgx_by_gene[r["gene_symbol"]].append(r)

    rows = []
    for g in MEDIATORS:
        ann = pgx_by_gene.get(g, [])
        rows.append(dict(
            gene_symbol=g,
            pgx_annotations=len(ann),
            pgx_phenotype_categories=";".join(sorted(
                {a["phenotype_category"] for a in ann})) or "NONE",
            pgx_evidence_levels=";".join(sorted(
                {a["evidence_level"] for a in ann})) or "NONE",
            rows_in_evidence_master=in_master.get(g, 0),
            evidence_master_channels=";".join(sorted(classes.get(g, ()))) or "NONE",
            representation=("IN_BOTH" if ann and in_master.get(g)
                            else "PGX_ONLY_NOT_IN_INTEGRATED_TABLE" if ann
                            else "INTEGRATED_TABLE_ONLY" if in_master.get(g)
                            else "ABSENT_FROM_BOTH"),
            note="Presence in a pathway or interaction database does not "
                 "establish a clinical interaction, and absence from the "
                 "integrated table does not refute one"))
    wtab("r04_mediator_representation.csv", rows,
         ["gene_symbol", "pgx_annotations", "pgx_phenotype_categories",
          "pgx_evidence_levels", "rows_in_evidence_master",
          "evidence_master_channels", "representation", "note"])
    return rows


# --------------------------------------------------------------------------- #
#  Experiment C - interindividual variation evidence behind the label statements #
# --------------------------------------------------------------------------- #
def experiment_c(params):
    """Study characteristics of the pharmacogenomic corpus, reported as study
    properties only. Population-level association is NOT individual risk."""
    rows = []
    by_cat = defaultdict(list)
    for p in params:
        by_cat[p["phenotype_category"] or "UNSPECIFIED"].append(p)
    for cat, ps in sorted(by_cat.items()):
        sizes = [int(p["n_subjects"]) for p in ps
                 if p["n_subjects"].lstrip("-").isdigit()
                 and int(p["n_subjects"]) > 0]
        anc = [p["population_ethnicity"] for p in ps
               if p["population_ethnicity"] not in ("", "NA",
                                                    "NOT_REPORTED_IN_SOURCE")]
        sig = Counter(p["significance"].upper() or "NA" for p in ps)
        rows.append(dict(
            phenotype_category=cat,
            annotations=len(ps),
            unique_pmids=len({p["pmid"] for p in ps}),
            unique_genes=len({p["gene_symbol"] for p in ps}),
            cohort_size_reported=len(sizes),
            cohort_size_missing=len(ps) - len(sizes),
            cohort_size_median=(sorted(sizes)[len(sizes) // 2] if len(sizes) % 2
                                else (sorted(sizes)[len(sizes) // 2 - 1]
                                      + sorted(sizes)[len(sizes) // 2]) / 2)
            if sizes else "NA",
            ancestry_reported=len(anc),
            ancestry_missing=len(ps) - len(anc),
            significant_yes=sig.get("YES", 0),
            significant_no=sig.get("NO", 0),
            significance_unstated=len(ps) - sig.get("YES", 0) - sig.get("NO", 0),
            note="counts are annotation rows, not independent studies; one "
                 "paper can contribute several rows"))
    wtab("r04_pgx_study_characteristics.csv", rows,
         ["phenotype_category", "annotations", "unique_pmids", "unique_genes",
          "cohort_size_reported", "cohort_size_missing", "cohort_size_median",
          "ancestry_reported", "ancestry_missing", "significant_yes",
          "significant_no", "significance_unstated", "note"])
    return rows


# --------------------------------------------------------------------------- #
#  Experiment D - robustness of the evidence base under stricter counting rules  #
# --------------------------------------------------------------------------- #
def experiment_d(src_rows, params, master):
    """Sensitivity analysis on the EVIDENCE BASE. This varies how evidence is
    counted; it does not vary, rank or optimise anything about drug use."""
    stated = [r for r in src_rows if r["stated_in_label"] == "YES"]
    scen = []

    def add(name, question, value, denom, interp):
        scen.append(dict(scenario=name, question=question, observed=value,
                         denominator=denom, interpretation=interp))

    # 1. label statements with any retrievable literature
    with_lit = [r for r in stated if r["primary_title_matches"]
                or r["review_title_matches"] or r["guideline_title_matches"]]
    add("all_evidence", "label statements with any retrievable publication",
        len(with_lit), len(stated),
        "baseline count before any restriction is applied")

    # 2. primary only - reviews and guidelines dropped
    prim = [r for r in stated if r["primary_title_matches"]]
    add("primary_only", "label statements with a PRIMARY publication",
        len(prim), len(stated),
        "restricting to original research reduces the traceable set")

    # 3. title-only - abstract-level matches dropped
    add("title_match_only", "label statements traceable by title alone",
        len(with_lit), len(stated),
        "abstract-level matches were never counted as traceable, so this "
        "scenario equals the baseline by construction")

    # 4. substring vs word-start matching (the Phase 9 defect)
    add("word_start_matching",
        "classes whose count changes under word-start vs substring matching",
        "see r04_matching_correction.csv", len(INTERACTION_CLASSES),
        "substring matching inflated one Phase 9 topic from 47 to 324 "
        "publications; directness classifications were unaffected")

    # 5. duplicate papers in the pgx corpus
    rowsn, pmids = len(params), len({p["pmid"] for p in params})
    add("pgx_dedup_by_pmid", "pgx annotation rows vs unique publications",
        pmids, rowsn,
        f"{rowsn - pmids} rows share a publication with another row; counting "
        "rows as independent studies would overstate the evidence")

    # 6. single-database dependency
    per_db = Counter(r["db_name"] for r in master)
    tot = sum(per_db.values())
    top, topn = per_db.most_common(1)[0]
    add("single_db_dependency",
        "largest single database share of integrated evidence rows",
        f"{top}={topn}", tot,
        f"{100*topn/tot:.1f}% of integrated rows come from one database, so "
        "the integrated view is not evenly sourced")

    # 7. mediating genes missing from the integrated table
    miss = [r["gene_symbol"] for r in experiment_b.cache
            if r["representation"] == "PGX_ONLY_NOT_IN_INTEGRATED_TABLE"]
    add("mediator_coverage",
        "label-named mediating genes absent from the integrated table",
        len(miss), len(experiment_b.cache),
        "missing: " + (";".join(miss) if miss else "none")
        + " - absence is a coverage gap in this project's collection, not "
          "evidence against the published mechanism")

    wtab("r04_evidence_robustness.csv", scen,
         ["scenario", "question", "observed", "denominator", "interpretation"])
    return scen


# --------------------------------------------------------------------------- #
#  Correction of the Phase 9 substring-matching defect                          #
# --------------------------------------------------------------------------- #
def matching_correction(studies):
    """Re-measure the Phase 9 topic/literature counts with word-start anchoring
    and record the difference. Phase 9 output files are left untouched."""
    old = load(TAB / "table_safety_evidence.csv")
    titles = {}
    for s in studies:
        titles.setdefault(s["pmid"], s)
    rows = []
    for t in old:
        terms = [x.strip() for x in t["search_terms"].split(";") if x != "NA"]
        if not terms:
            continue
        sub = {p for p, s in titles.items()
               if any(x.lower() in s["title"].lower() for x in terms)}
        wst = {p for p, s in titles.items()
               if any(word_start(x, s["title"]) for x in terms)}
        pri = sum(1 for p in wst if titles[p]["publication_class"] == "PRIMARY")
        rev = sum(1 for p in wst if titles[p]["publication_class"] == "REVIEW")
        n = int(t["label_products"])
        new_dir = ("DIRECT" if n and pri else "INDIRECT" if n and rev
                   else "LABEL_ONLY_NO_PRIMARY_IN_CORPUS" if n else "NOT_IN_LABEL")
        rows.append(dict(
            topic=t["topic"],
            substring_matches=len(sub),
            word_start_matches=len(wst),
            false_positives=len(sub) - len(wst),
            corrected_primary=pri,
            corrected_review=rev,
            phase9_directness=t["evidence_directness"],
            corrected_directness=new_dir,
            directness_changed="YES" if new_dir != t["evidence_directness"] else "NO"))
    rows.sort(key=lambda r: -r["false_positives"])
    wtab("r04_matching_correction.csv", rows,
         ["topic", "substring_matches", "word_start_matches", "false_positives",
          "corrected_primary", "corrected_review", "phase9_directness",
          "corrected_directness", "directness_changed"])
    return rows


# --------------------------------------------------------------------------- #
#  Figures                                                                      #
# --------------------------------------------------------------------------- #
def fig_matrix(src):
    """R01 - evidence provenance matrix. Cells show WHERE evidence was found,
    not how hazardous anything is."""
    apply_style()
    cols = [("stated_in_label", "Official\nlabel"),
            ("primary_title_matches", "Primary\npublication"),
            ("review_title_matches", "Review /\nguideline"),
            ("abstract_only_matches", "Abstract-level\nmention only")]
    rows = [r for r in src if r["stated_in_label"] == "YES"]
    fig, ax = plt.subplots(figsize=(7.4, 0.46 * len(rows) + 2.3))
    for i, r in enumerate(rows):
        for j, (k, _) in enumerate(cols):
            v = r[k]
            present = (v == "YES") if k == "stated_in_label" else (int(v) > 0)
            ax.add_patch(plt.Rectangle((j, i), 1, 1, facecolor=OKABE[2] if present
                                       else "#f2f2f2",
                                       edgecolor="white", linewidth=2))
            txt = (str(r["label_products"]) if k == "stated_in_label"
                   else str(v) if present else "0")
            ax.text(j + .5, i + .5, txt, ha="center", va="center",
                    fontsize=9, color="white" if present else "#888",
                    fontweight="bold" if present else "normal")
    ax.set_xlim(0, len(cols)); ax.set_ylim(0, len(rows))
    ax.set_xticks([j + .5 for j in range(len(cols))])
    ax.set_xticklabels([c[1] for c in cols], fontsize=8.5)
    ax.set_yticks([i + .5 for i in range(len(rows))])
    ax.set_yticklabels([DISPLAY.get(r["interaction_class"],
                                    r["interaction_class"]) for r in rows],
                       fontsize=8.5)
    ax.xaxis.set_ticks_position("top"); ax.xaxis.set_label_position("top")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Figure R01. Where evidence was located for each interaction "
                 f"class the labels already state\n(n={len(rows)} classes; "
                 "12 SPL products; 1361-publication corpus). Cells are counts "
                 "of sources located,\nnot a measure of risk or severity.",
                 fontsize=8.6, pad=24, loc="left")
    fig.text(.01, .012, "Shaded = source located; grey = none located in this "
             "query-bounded corpus. Absence of a located source is not "
             "evidence that none exists.", fontsize=7.4, color="#555")
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(FIG / "r04_evidence_matrix.png", dpi=200)
    plt.close(fig)
    print("  -> experiment/figures/r04_evidence_matrix.png")


def fig_robustness(corr):
    """R03 - what the matching correction did to the publication counts."""
    apply_style()
    rows = sorted(corr, key=lambda r: -r["substring_matches"])
    fig, ax = plt.subplots(figsize=(7.4, 0.36 * len(rows) + 2.0))
    y = range(len(rows))
    ax.barh([i + .2 for i in y], [r["substring_matches"] for r in rows],
            height=.38, color=OKABE[1], label="Phase 9 substring match")
    ax.barh([i - .2 for i in y], [r["word_start_matches"] for r in rows],
            height=.38, color=OKABE[2], label="corrected word-start match")
    for i, r in enumerate(rows):
        ax.text(r["substring_matches"] + 4, i + .2, str(r["substring_matches"]),
                va="center", fontsize=7.6, color=OKABE[1])
        ax.text(r["word_start_matches"] + 4, i - .2, str(r["word_start_matches"]),
                va="center", fontsize=7.6, color=OKABE[2])
    ax.set_yticks(list(y))
    ax.set_yticklabels([r["topic"].replace("_", " ") for r in rows],
                       fontsize=8.2)
    ax.set_xlim(0, max(r["substring_matches"] for r in rows) * 1.12 + 6)
    ax.set_xlabel("publications matched to the topic (of 1361 in corpus); "
                  "0 = no title match located", fontsize=8.5)
    ax.legend(fontsize=8, loc="lower right", frameon=False)
    ax.set_title("Figure R03. Effect of correcting the topic-to-literature "
                 "matching rule. Substring matching counted\n"
                 "'pharmacogenetic' as a hit for 'tic'. All 12 directness "
                 "classifications were unchanged by the correction.",
                 fontsize=8.6, pad=12, loc="left")
    fig.tight_layout()
    fig.savefig(FIG / "r04_robustness_comparison.png", dpi=200)
    plt.close(fig)
    print("  -> experiment/figures/r04_robustness_comparison.png")


def fig_provenance(src, med):
    """R02 - provenance network. Every edge is a record that exists in a source
    document or database. No edge asserts causality, synergy or risk."""
    import networkx as nx
    apply_style()
    G = nx.Graph()
    stated = [r for r in src if r["stated_in_label"] == "YES"]
    SRC = {"DailyMed SPL": OKABE[0], "PubMed primary": OKABE[2],
           "PubMed review/guideline": OKABE[4], "ClinPGx": OKABE[5]}
    for s in SRC:
        G.add_node(s, kind="source")
    for r in stated:
        c = r["interaction_class"]
        G.add_node(c, kind="class")
        G.add_edge("DailyMed SPL", c, w=int(r["label_products"]))
        if int(r["primary_title_matches"]):
            G.add_edge("PubMed primary", c, w=int(r["primary_title_matches"]))
        if int(r["review_title_matches"]) + int(r["guideline_title_matches"]):
            G.add_edge("PubMed review/guideline", c,
                       w=int(r["review_title_matches"])
                       + int(r["guideline_title_matches"]))
    for m in med:
        if m["pgx_annotations"]:
            G.add_node(m["gene_symbol"], kind="gene")
            G.add_edge("ClinPGx", m["gene_symbol"], w=m["pgx_annotations"])

    pos = {}
    pos.update({s: (0, i * 3 - 4.5) for i, s in enumerate(SRC)})
    cls = [n for n, d in G.nodes(data=True) if d["kind"] == "class"]
    gen = [n for n, d in G.nodes(data=True) if d["kind"] == "gene"]
    for i, n in enumerate(cls):
        pos[n] = (2.2, (i - (len(cls) - 1) / 2) * 1.5)
    for i, n in enumerate(gen):
        pos[n] = (3.8, (i - (len(gen) - 1) / 2) * 1.5)

    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    for u, v, d in G.edges(data=True):
        col = SRC.get(u, SRC.get(v, "#999"))
        ax.plot(*zip(pos[u], pos[v]), color=col, linewidth=.5 + min(d["w"], 12) * .17,
                alpha=.55, solid_capstyle="round", zorder=1)
    for n, d in G.nodes(data=True):
        x, y = pos[n]
        if d["kind"] == "source":
            ax.scatter([x], [y], s=190, color=SRC[n], zorder=3, marker="s")
            ax.text(x - .12, y, n, ha="right", va="center", fontsize=8,
                    fontweight="bold")
        else:
            ax.scatter([x], [y], s=70, color="#555" if d["kind"] == "class"
                       else OKABE[5], zorder=3)
            ax.text(x + .09, y, DISPLAY.get(n, n), ha="left", va="center",
                    fontsize=7.6)
    ax.set_xlim(-2.0, 5.1); ax.axis("off")
    ax.set_title("Figure R02. Provenance of the already-published interaction "
                 "safety evidence. Line width = number of\nsource records "
                 "located. Every line is a record held by the named source; "
                 "no line asserts causality,\nsynergy or clinical risk, and "
                 "no analyst-proposed link is drawn. The pharmacogenomic "
                 "genes form a\nseparate component: no record in this corpus "
                 "ties them to the labelled interaction classes.",
                 fontsize=8.6, pad=10, loc="left")
    fig.tight_layout()
    fig.savefig(FIG / "r04_provenance_network.png", dpi=200)
    plt.close(fig)
    print("  -> experiment/figures/r04_provenance_network.png")


# --------------------------------------------------------------------------- #
def main():
    print("R04 supplementary analysis - evidence provenance audit")
    print("scope: already-published interaction safety statements only; "
          "no combination discovery, no ranking, no hazard scoring\n")
    label_secs = load_label_sections()
    studies = load(PROC / "study_metadata.csv")
    params = load(PROC / "pgx_study_parameters.csv")
    pgx = load(PROC / "pgx_evidence.csv")
    master = load(INT / "evidence_master.csv")
    print(f"inputs: SPL labels={len(label_secs)} studies={len(studies)} "
          f"pgx_params={len(params)} pgx={len(pgx)} master={len(master)}")
    abstracts = load_abstracts()
    print(f"abstracts available: {len(abstracts)}\n")

    print("[A] per-source comparison")
    src = experiment_a(label_secs, studies, abstracts)
    print("[A2] per-product label coverage")
    products = {}
    for r in load(PROC / "clinical_safety_evidence.csv"):
        products.setdefault(r["setid"], r["product_name"])
    cov = label_coverage(label_secs, products)
    print("[B] mediating-gene representation")
    med = experiment_b(master, pgx)
    experiment_b.cache = med
    print("[C] pharmacogenomic study characteristics")
    pc = experiment_c(params)
    print("[*] Phase 9 matching correction")
    corr = matching_correction(studies)
    print("[D] evidence robustness")
    rob = experiment_d(src, params, master)

    print("\nfigures")
    fig_matrix(src)
    fig_provenance(src, med)
    fig_robustness(corr)

    # one compact summary table for the report
    summary = []
    for r in src:
        if r["stated_in_label"] != "YES":
            continue
        summary.append(dict(
            interaction_class=DISPLAY.get(r["interaction_class"],
                                          r["interaction_class"]),
            label_products=r["label_products"],
            primary_pubs=r["primary_title_matches"],
            review_or_guideline=int(r["review_title_matches"])
            + int(r["guideline_title_matches"]),
            highest_traceable_tier=r["highest_traceable_tier"]))
    wtab("r04_evidence_summary.csv", summary,
         ["interaction_class", "label_products", "primary_pubs",
          "review_or_guideline", "highest_traceable_tier"])

    val = dict(
        analysis="r04_safety_evidence_analysis",
        requirement="R04",
        r04_status="ALTERNATIVE_ANALYSIS_COMPLETED - INSTRUCTOR_APPROVAL_PENDING",
        r04_note="Proposing or ranking drug combinations is outside the "
                 "declared safety scope, so it was not done. What was done is "
                 "a provenance audit of interaction safety statements that "
                 "official labelling already makes.",
        analysis_type="post-hoc exploratory; not a pre-declared hypothesis",
        interaction_classes_examined=len(INTERACTION_CLASSES),
        classes_stated_in_label=sum(1 for r in src
                                    if r["stated_in_label"] == "YES"),
        classes_with_primary_publication=sum(
            1 for r in src if r["stated_in_label"] == "YES"
            and int(r["primary_title_matches"]) > 0),
        classes_label_only=sum(1 for r in src if r["stated_in_label"] == "YES"
                               and r["source_agreement"]
                               == "LABEL_WITHOUT_RETRIEVED_LITERATURE"),
        phase9_false_positive_total=sum(r["false_positives"] for r in corr),
        phase9_directness_changes=sum(1 for r in corr
                                      if r["directness_changed"] == "YES"),
        mediators_absent_from_integrated_table=[
            m["gene_symbol"] for m in med
            if m["representation"] == "PGX_ONLY_NOT_IN_INTEGRATED_TABLE"],
        hypothesis_verdicts_modified=False,
        new_combinations_proposed=0,
        hazard_rankings_produced=0,
        dose_conditions_explored=0,
        patient_level_linkage_performed=False,
        label_products_examined=len(cov),
        label_products_stating_all_classes=sum(
            1 for c in cov if c["classes_stated"] == len(INTERACTION_CLASSES)),
        label_class_count_min=min(c["classes_stated"] for c in cov),
        label_class_count_max=max(c["classes_stated"] for c in cov),
        robustness_scenarios=len(rob),
        pgx_categories=len(pc),
        tables=["r04_source_comparison.csv", "r04_label_coverage.csv", "r04_mediator_representation.csv",
                "r04_pgx_study_characteristics.csv",
                "r04_matching_correction.csv", "r04_evidence_robustness.csv",
                "r04_evidence_summary.csv"],
        figures=["r04_evidence_matrix.png", "r04_provenance_network.png",
                 "r04_robustness_comparison.png"])
    VAL.mkdir(parents=True, exist_ok=True)
    (VAL / "r04_validation.json").write_text(
        json.dumps(val, indent=2, ensure_ascii=False), encoding="utf-8")
    print("  -> experiment/validation/r04_validation.json")
    print(f"\nR04: {val['r04_status']}")
    print(f"classes stated in label: {val['classes_stated_in_label']}"
          f"/{val['interaction_classes_examined']}  "
          f"with primary publication: {val['classes_with_primary_publication']}"
          f"  label-only: {val['classes_label_only']}")


if __name__ == "__main__":
    main()
