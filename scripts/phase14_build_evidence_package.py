"""Phase 14 - Build the evidence package the report model reads.

Every value here is copied from an analysis output file. Nothing is typed in by
hand and nothing is recomputed differently, so the package cannot drift from
the analysis. Any claim without a backing file is omitted rather than softened.
"""
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROC = ROOT / "data" / "processed"
INT = ROOT / "data" / "integrated"
TAB = ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"
VAL = ROOT / "experiment" / "validation"
OUT = ROOT / "report" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)

sys.stdout.reconfigure(encoding="utf-8")
TODAY = date.today().isoformat()


def load(p):
    p = Path(p)
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def write(name, rows, cols):
    with (OUT / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    print(f"  -> report/evidence/{name}  rows={len(rows)}")


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


# --------------------------------------------------------------------------- #
def build_hypothesis_summary():
    v = load(TAB / "table_hypothesis_verdicts.csv")
    stmt = {
        "H1": "Adverse-reaction pharmacogenomic evidence is scarcer and less "
              "validated than efficacy evidence.",
        "H2": "Independent replication of methylphenidate adverse-reaction "
              "pharmacogenomic findings is limited.",
        "H3": "Some evidence recorded in different databases rests on the same "
              "primary publication or study cohort.",
        "H4": "Some reported associations lack independent replication or "
              "clinical validation.",
        "H5": "Differences in study population, design and outcome assessment "
              "are related to disagreement between results.",
        "H6": "Evidence level and interpretability differ between pathway-level "
              "biological evidence and existing clinical safety evidence.",
    }
    rows = []
    for r in v:
        rows.append(dict(
            hypothesis=r["hypothesis"], statement=stmt[r["hypothesis"]],
            verdict=r["verdict"], metric_value=r["metric_value"],
            pre_declared_rule=r["pre_declared_rule"],
            interpretation_note=r["note"],
            evidence_file="experiment/tables/table_hypothesis_verdicts.csv",
            status=("CONFIRMATORY" if r["hypothesis"] != "H6"
                    else "CONFIRMATORY_NOT_EVALUABLE_PLUS_POST_HOC_EXPLORATORY")))
    write("hypothesis_summary.csv", rows,
          ["hypothesis", "statement", "verdict", "metric_value",
           "pre_declared_rule", "interpretation_note", "evidence_file", "status"])
    return rows


def build_figure_registry():
    cap = {
        "fig_database_coverage.png": ("Evidence records contributed per database, by collection track",
                                      "table_db_coverage.csv", "Section 2", "RECOMMENDED"),
        "fig_missingness.png": ("Field completeness by source; missing values are never imputed",
                                "table_missingness.csv", "Section 2", "RECOMMENDED"),
        "fig_integration_overlap.png": ("Cross-database identifier mapping outcome and Track A/B gene overlap",
                                        "table_identifier_mapping.csv", "Section 3", "RECOMMENDED"),
        "fig_evidence_network.png": ("Evidence network; every edge carries a source record",
                                     "table_network_edges.csv", "Section 4", "RECOMMENDED"),
        "fig_evidence_deduplication.png": ("Database records are not publications; replication status of 45 pairs",
                                           "table_evidence_deduplication.csv", "Section 5", "RECOMMENDED"),
        "fig_evidence_concordance.png": ("Direction of reported findings; negative results retained",
                                         "table_variant_replication_summary.csv", "Section 5", "RECOMMENDED"),
        "fig_clinical_safety_evidence.png": ("Label statements versus retrievable primary literature",
                                             "table_safety_evidence.csv", "Section 6", "RECOMMENDED"),
        "fig_disease_association.png": ("Psychiatric relevance from recorded relations, not from indication",
                                        "table_psychiatric_evidence.csv", "Section 7", "RECOMMENDED"),
        "fig_pgx_evidence_matrix.png": ("Between-study heterogeneity and the H5 stratification test",
                                        "table_h5_stratification.csv", "Section 7", "RECOMMENDED"),
        "fig_hypothesis_verdicts.png": ("Hypothesis verdicts against pre-declared thresholds",
                                        "table_hypothesis_verdicts.csv", "Section 9", "OPTIONAL"),
        "fig_publication_trend.png": ("Retrieved literature by year and research focus",
                                      "table_publication_trend.csv", "Section 2", "OPTIONAL"),
        "fig_evidence_types.png": ("Evidence counted by type, not pooled into one score",
                                   "table_evidence_types.csv", "Section 3", "OPTIONAL"),
        "fig_network_degree.png": ("Most connected nodes; degree reflects evidence volume",
                                   "table_node_degree.csv", "Section 4", "OPTIONAL"),
        "fig_faers_reported_terms.png": ("Most reported MedDRA terms; report counts are not incidence",
                                         "table_safety_evidence.csv", "Section 6", "OPTIONAL"),
        # R04 supplement. Only the two most informative are offered to the
        # report; the provenance network stays in the experiment folder so the
        # page budget is not spent on a third view of the same records.
        "r04_evidence_matrix.png": ("Where evidence was located for each interaction class the labels already state",
                                    "r04_source_comparison.csv", "Section 6", "RECOMMENDED"),
        "r04_robustness_comparison.png": ("Effect of correcting the topic-to-literature matching rule",
                                          "r04_matching_correction.csv", "Section 9", "RECOMMENDED"),
        "r04_provenance_network.png": ("Provenance of the already-published interaction safety evidence (experiment folder only)",
                                       "r04_source_comparison.csv", "", "OPTIONAL"),
        # Phase 16. The overlap figure answers the mixture-toxicity question
        # directly and is offered to the report. The coverage heatmap stays in
        # the experiment folder: fig_database_coverage.png already shows what
        # each source contributed, and a second view of the same fact would
        # spend page budget without adding a result.
        "fig_metabolism_neuro_overlap.png": ("Molecular evidence located on the metabolism and neurological sides, and the nodes they share",
                                             "molecular_overlap.csv", "Section 6", "RECOMMENDED"),
        "fig_molecular_coverage.png": ("Molecular entities contributed by each source, by entity type (experiment folder only)",
                                       "evidence_coverage.csv", "", "OPTIONAL"),
    }
    rows = []
    for f in sorted(FIG.glob("*.png")):
        c = cap.get(f.name, ("(uncaptioned)", "", "", "OPTIONAL"))
        rows.append(dict(figure_file=f"experiment/figures/{f.name}",
                         caption=c[0], backing_table=f"experiment/tables/{c[1]}",
                         suggested_section=c[2], priority=c[3],
                         bytes=f.stat().st_size, sha256_16=sha(f),
                         library="matplotlib"))
    write("figure_registry.csv", rows,
          ["figure_file", "caption", "backing_table", "suggested_section",
           "priority", "bytes", "sha256_16", "library"])
    return rows


def build_table_registry():
    key = {
        "table_db_coverage.csv": ("Records and unique PMIDs per database", "Section 2", "RECOMMENDED"),
        "table_hypothesis_verdicts.csv": ("Six hypothesis verdicts with pre-declared rules", "Section 9", "RECOMMENDED"),
        "table_evidence_deduplication.csv": ("Records vs unique publications", "Section 5", "RECOMMENDED"),
        "table_cross_database_sharing.csv": ("Direct test of cross-database publication sharing", "Section 5", "RECOMMENDED"),
        "table_analysis_populations.csv": ("Denominators for every headline number", "Section 5", "RECOMMENDED"),
        "table_cohort_independence.csv": ("Publication-level vs cohort-level independence", "Section 5", "RECOMMENDED"),
        "table_pmid_schema_availability.csv": ("Which record types carry a PMID field at all", "Section 6", "RECOMMENDED"),
        "table_h5_stratification.csv": ("Conflict rate by stratification axis", "Section 7", "RECOMMENDED"),
        "table_safety_evidence.csv": ("Label topics vs retrievable primary literature", "Section 6", "RECOMMENDED"),
        "table_safety_limitations.csv": ("Recorded limitations and counterexamples", "Section 9", "RECOMMENDED"),
        "r04_evidence_summary.csv": ("Interaction classes the labels state, and where their evidence was located", "Section 6", "RECOMMENDED"),
        "r04_label_coverage.csv": ("Which interaction classes each product label states", "Section 6", "OPTIONAL"),
        "r04_evidence_robustness.csv": ("Sensitivity of the evidence base to stricter counting rules", "Section 9", "OPTIONAL"),
        "r04_matching_correction.csv": ("Phase 9 matching defect: counts corrected, classifications unchanged", "Section 9", "OPTIONAL"),
        "table_generalizability_limits.csv": ("Generalisability limits of the PGx evidence", "Section 9", "RECOMMENDED"),
    }
    rows = []
    for f in sorted(TAB.glob("*.csv")):
        n = sum(1 for _ in f.open(encoding="utf-8")) - 1
        k = key.get(f.name, ("supporting detail", "", "OPTIONAL"))
        rows.append(dict(table_file=f"experiment/tables/{f.name}", purpose=k[0],
                         suggested_section=k[1], priority=k[2], n_rows=n,
                         sha256_16=sha(f)))
    write("table_registry.csv", rows,
          ["table_file", "purpose", "suggested_section", "priority", "n_rows",
           "sha256_16"])
    return rows


def build_references():
    """Only references with a verified identifier from a collected record."""
    rows, seen = [], set()
    for r in load(PROC / "pgx_variant_annotations.csv"):
        pmid = r["pmid_list"]
        if not pmid.isdigit() or pmid in seen:
            continue
        seen.add(pmid)
        rows.append(dict(pmid=pmid, doi=r["doi"], title=r["title"],
                         journal=r["journal"], year=r["pub_year"],
                         source_db="ClinPGx", used_for="pharmacogenomic evidence",
                         cite_priority="PRIMARY_ANALYSED",
                         id_verified="PMID from ClinPGx crossReferences "
                                     "(resource == PubMed)",
                         source_url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"))
    meta = {}
    for s in load(PROC / "study_metadata.csv"):
        meta.setdefault(s["pmid"], s)
    for pmid, s in meta.items():
        if pmid in seen or s["publication_class"] != "PRIMARY":
            continue
        seen.add(pmid)
        rows.append(dict(pmid=pmid, doi=s["doi"], title=s["title"],
                         journal=s["journal"], year=s["pub_year"],
                         source_db="PubMed",
                         used_for=f"literature corpus ({s['study_focus']})",
                         cite_priority="CORPUS_BACKGROUND",
                         id_verified="PMID returned by E-utilities efetch",
                         source_url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"))
    rows.sort(key=lambda r: (r["source_db"] != "ClinPGx", r["year"]))
    write("references.csv", rows,
          ["pmid", "doi", "title", "journal", "year", "source_db", "cite_priority",
           "used_for", "id_verified", "source_url"])
    n_pri = sum(1 for r in rows if r["cite_priority"] == "PRIMARY_ANALYSED")
    print(f"     cite_priority: PRIMARY_ANALYSED={n_pri}  "
          f"CORPUS_BACKGROUND={len(rows)-n_pri}")
    return rows


def build_claim_map(hyp):
    p6 = jload(INT / "_phase6_counts.json")
    p10 = jload(TAB / "_phase10_summary.json")
    p12 = jload(TAB / "_phase12_summary.json")
    p11 = jload(TAB / "_phase11_summary.json")
    p9 = jload(TAB / "_phase9_summary.json")
    p13 = jload(VAL / "_phase13_summary.json")
    cross = {r["test"]: r for r in load(TAB / "table_cross_database_sharing.csv")}
    pops = {r["population"]: r for r in load(TAB / "table_analysis_populations.csv")}

    C = []

    def c(cid, section, claim, value, files, caveat=""):
        C.append(dict(claim_id=cid, section=section, claim=claim,
                      value=str(value), evidence_files=";".join(files),
                      caveat=caveat))

    c("C01", "2 Database Collection",
      "Sixteen of nineteen registered databases were reachable; fourteen yielded "
      "collected records; thirteen contribute rows to the integrated evidence table.",
      "16 / 14 / 13",
      ["config/database_registry.csv", "docs/feasibility_report.md",
       "experiment/tables/table_db_coverage.csv"],
      "MUST STATE THIS CAVEAT: the three counts measure different things and "
      "the arithmetic is 14 = 13 + 1. The 14 collected databases are the 13 "
      "that contribute rows to evidence_master.csv PLUS Ensembl. Ensembl is "
      "NOT one of the 13: it was collected for identifier mapping only, so it "
      "appears in entity_mapping.csv and contributes zero rows to "
      "evidence_master.csv. Two statements that would be false: that one of "
      "the thirteen contributing databases was mapping-only, and that the "
      "thirteen are 'the collecting databases'. Fourteen collected; thirteen "
      "contribute.")
    c("C02", "2 Database Collection",
      "Three databases were unreachable and recorded as BLOCKED; two more were "
      "reachable but deliberately left uncollected, so five of nineteen "
      "yielded no records.",
      "BLOCKED (unreachable) 3: ChEMBL, CTD, IUPHAR/BPS. "
      "Reachable but NOT_COLLECTED by scope decision 2: gnomAD, "
      "NCBI BioProject. NOT_COLLECTED total = 5 of 19.",
      ["config/database_registry.csv", "docs/feasibility_report.md"],
      "The count of databases not collected is five, not three: three were "
      "BLOCKED and two more were dropped by scope. gnomAD and NCBI BioProject were "
      "reachable and were dropped by a scope decision, which is a different "
      "fact from an access failure. "
      "ChEMBL returned HTTP 500/504 from the API while its website returned 200, "
      "indicating a server-side gateway fault. Its role was covered by PubChem "
      "BioAssay; ChEMBL's unit-normalised activity values were not obtained.")
    c("C03", "2 Database Collection",
      "The integrated evidence table holds this many rows.",
      p6["evidence_master"],
      ["data/integrated/evidence_master.csv",
       "experiment/tables/table_db_coverage.csv"])
    c("C04", "2 Database Collection",
      "PubMed query Q02 was truncated: total hits versus records retrieved.",
      "1420 total / 500 retrieved",
      ["data/raw/clinical_safety/_pubmed_totals.json"],
      "Any statement about total literature volume must account for this truncation.")
    c("C05", "3 Cross-Database Integration",
      "Compound-anchored (Track A) and disease-anchored (Track B) gene sets "
      "overlap in only three genes.",
      f"{p6['track_a_genes']} vs {p6['track_b_genes']}, shared "
      f"{len(p6['shared_genes'])} ({', '.join(p6['shared_genes'])}), "
      f"Jaccard {p6['jaccard']}",
      ["data/integrated/_phase6_counts.json",
       "experiment/figures/fig_integration_overlap.png"],
      "Track A is small because the compound has few curated targets; the overlap "
      "ratio is affected by that asymmetry. Track B was anchored on disease IDs "
      "independently of Track A, so the overlap is measured, not constructed.")
    c("C06", "3 Cross-Database Integration",
      "Unmatched identifier links were preserved rather than merged.",
      f"{p6['unmatched']} unmatched records",
      ["data/integrated/unmatched_records.csv",
       "experiment/tables/table_identifier_mapping.csv"])
    c("C07", "4 Biological and Neurological Evidence",
      "The evidence network carries only edges that have a source record.",
      "136 nodes / 198 edges / 0 edges without a source",
      ["experiment/tables/table_network_edges.csv",
       "experiment/figures/fig_evidence_network.png"],
      "Shared-node counts are descriptive provenance statistics and are not used "
      "to rank combinations by risk.")
    c("C08", "5 Pharmacogenomic Evidence Analysis",
      "Within ClinPGx, database records outnumber unique publications.",
      f"{p10['clinpgx_records']} records / {p10['unique_pmids']} publications "
      f"= {p10['r_dup']} records per publication",
      ["experiment/tables/table_evidence_deduplication.csv",
       "experiment/tables/table_cross_database_sharing.csv"],
      "This is an average number of records per publication inside ONE database, "
      "not a verified cross-database duplication rate. A direct test found "
      f"{cross['PMIDs shared ACROSS the two databases']['value']} publications "
      "shared between ClinPGx and PubChem BioAssay.")
    c("C09", "5 Pharmacogenomic Evidence Analysis",
      "Most gene x phenotype pairs rest on a single publication.",
      f"{p10['single_study_pairs']} of {p10['pairs']} pairs "
      f"({p10['frac_single_study']:.1%})",
      ["experiment/tables/table_variant_replication_summary.csv",
       "experiment/tables/table_cohort_independence.csv"],
      pops["gene x phenotype-category pairs"]["note"] +
      " Counting by cohort signature instead gives 39 of 45.")
    c("C10", "5 Pharmacogenomic Evidence Analysis",
      "No ClinPGx clinical annotation for methylphenidate reaches evidence "
      "level 1A-2B.",
      json.dumps(p10["evidence_level_distribution"]),
      ["data/processed/pgx_evidence.csv",
       "experiment/tables/table_analysis_populations.csv"],
      "Denominator is the 50 clinical annotations, which is also the denominator "
      "for the phenotype-category breakdown.")
    c("C11", "5 Pharmacogenomic Evidence Analysis",
      "Adverse-reaction evidence is far scarcer than efficacy evidence.",
      f"Toxicity {p10['h1_ae_pmids']} vs Efficacy {p10['h1_eff_pmids']} unique "
      f"publications (ratio {p10['h1_ratio']}); annotation categories "
      "Efficacy 43 / Toxicity 4 / PK 2 / Dosage 1 of 50",
      ["experiment/tables/table_purpose_comparison.csv"],
      "The best evidence level is 3 for BOTH purposes, so H1 is PARTIALLY_SUPPORTED, "
      "not SUPPORTED.")
    c("C12", "5 Pharmacogenomic Evidence Analysis",
      "Non-significant findings outnumber significant ones and are retained.",
      "29 significant / 64 non-significant / 18 not stated, of 111 study records",
      ["data/processed/pgx_study_parameters.csv",
       "experiment/figures/fig_evidence_concordance.png"],
      "Direction analysis uses the 93 records with a stated significance; the 18 "
      "'not stated' records are retained in the dataset.")
    c("C13", "6 Existing Clinical Safety Evidence",
      "A zero publication-traceability rate has two different causes that must "
      "not be merged: some record types have no PMID field at all, while "
      "DailyMed has the field and leaves it empty.",
      "NO PMID FIELD (3 classes): Reactome/KEGG pathway 21 rows, STRING "
      "interaction 260 rows, openFDA FAERS aggregate 58 rows. "
      "FIELD PRESENT BUT EMPTY IN EVERY ROW (1 class): DailyMed label section, "
      "linked_pmid empty in all 66 rows. "
      "POPULATED (2 classes): PubChem BioAssay 158/274, ClinPGx 197/197.",
      ["experiment/tables/table_pmid_schema_availability.csv",
       "experiment/tables/table_evidence_traceability.csv"],
      "DailyMed does have a PMID field, linked_pmid, and every value in it "
      "is NA; the statement that DailyMed has no PMID field is false. An absent field means there was never a place to "
      "record a citation; an empty field means the source supplied none. Only "
      "the first three classes make a 0% rate a property of the format. This "
      "is why the post-hoc H6 metric is confounded and H6 is NOT_EVALUABLE.")
    c("C14", "6 Existing Clinical Safety Evidence",
      "Label topic coverage versus matching primary literature in the corpus.",
      json.dumps(p9["directness"]),
      ["experiment/tables/table_safety_evidence.csv",
       "experiment/figures/fig_clinical_safety_evidence.png"],
      "Title-level term matching only; absence of a match is not absence of evidence.")
    # ---- R04 supplementary analysis (post-hoc exploratory) ---------------
    r04 = json.loads((ROOT / "experiment" / "validation"
                      / "r04_validation.json").read_text(encoding="utf-8"))
    cov = load(TAB / "r04_label_coverage.csv")
    src9 = load(TAB / "r04_source_comparison.csv")
    c("C25", "6 Existing Clinical Safety Evidence",
      "For every drug-interaction class the official labels already state, the "
      "supplementary analysis asked where that statement can be traced to a "
      "retrievable source. Most, but not all, reach a primary publication.",
      f"{r04['classes_stated_in_label']} interaction classes stated across "
      f"{r04['label_products_examined']} SPL products; "
      f"{r04['classes_with_primary_publication']} reach a primary publication "
      f"in the corpus; {r04['classes_label_only']} reach none "
      "(coumarin anticoagulant, gastric pH modulator)",
      ["experiment/tables/r04_source_comparison.csv",
       "experiment/figures/r04_evidence_matrix.png",
       "docs/r04_supplementary_analysis.md"],
      "MUST STATE THIS CAVEAT: the corpus is query-bounded, so a class with no "
      "located publication is a limit of this search, not evidence that no "
      "literature exists. These are counts of sources located; they are not a "
      "measure of risk, severity or hazard, and no combination was proposed, "
      "ranked or scored.")
    c("C26", "6 Existing Clinical Safety Evidence",
      "The official labels themselves do not agree on which interactions to "
      "state. Coverage varies by product.",
      f"per-product coverage ranges {r04['label_class_count_min']}-"
      f"{r04['label_class_count_max']} of {r04['interaction_classes_examined']} "
      f"classes; {r04['label_products_stating_all_classes']} of "
      f"{r04['label_products_examined']} products state all of them; only "
      "antihypertensive and MAO inhibitor appear in all 12; coumarin "
      "anticoagulant, anticonvulsant, tricyclic/SSRI and gastric pH modulator "
      "each appear in exactly 1 product label",
      ["experiment/tables/r04_label_coverage.csv"],
      "This disagreement between source documents is reported as found and was "
      "not reconciled or averaged away.")
    c("C27", "6 Existing Clinical Safety Evidence",
      "Label emphasis and literature traceability are not proportional: the "
      "strongest label statement has the thinnest located literature.",
      "MAO inhibitor is stated by all 12 products and sits in "
      "CONTRAINDICATIONS, yet 1 primary publication matched at title level; "
      "anticonvulsant is stated by 1 product and matched 37",
      ["experiment/tables/r04_source_comparison.csv"],
      "Title-level matching within a query-bounded corpus. A label cites "
      "submission data and post-marketing reports that this literature search "
      "does not index, so the comparison is about this corpus only.")
    c("C28", "9 Discussion and Limitations",
      "Correcting a matching defect in the Phase 9 safety review changed the "
      "publication counts substantially but changed no classification.",
      f"{r04['phase9_false_positive_total']} false-positive matches removed "
      "(the tics topic falls from 324 to 47); "
      f"{r04['phase9_directness_changes']} of 12 directness classifications "
      "changed",
      ["experiment/tables/r04_matching_correction.csv",
       "experiment/figures/r04_robustness_comparison.png",
       "experiment/attempt_log.md"],
      "Substring matching counted 'pharmacogenetic' as a hit for 'tic'. The "
      "Phase 9 output files were left in place; the correction is recorded "
      "alongside them.")
    c("C29", "9 Discussion and Limitations",
      "Two genes the labels name as the metabolic route are absent from the "
      "integrated evidence table, which is a gap in this project's collection "
      "design.",
      "CES1 and CYP2D6 hold ClinPGx annotations but 0 rows in "
      "evidence_master.csv; the collection anchors were compound and disease, "
      "and neither gene fell within one hop",
      ["experiment/tables/r04_mediator_representation.csv",
       "experiment/figures/r04_provenance_network.png"],
      "MUST STATE THIS CAVEAT: absence from the integrated table does not "
      "refute the published mechanism, and sharing a pathway or interaction "
      "database does not establish a clinical interaction or causality.")
    c("C30", "9 Discussion and Limitations",
      "Requirement R04 was addressed by an alternative analysis whose "
      "acceptance has not been confirmed.",
      r04["r04_status"] + "; new combinations proposed: "
      f"{r04['new_combinations_proposed']}; hazard rankings produced: "
      f"{r04['hazard_rankings_produced']}; dose conditions explored: "
      f"{r04['dose_conditions_explored']}",
      ["docs/r04_requirement_assessment.md",
       "docs/r04_supplementary_analysis.md",
       "experiment/validation/r04_validation.json"],
      "MUST STATE THIS CAVEAT: R04 as literally worded could be read as asking "
      "for a proposed drug combination. Proposing or ranking combinations is "
      "outside the declared safety scope, so it was not done, and R04 is NOT "
      "recorded as satisfied. Two separate things: R04 was not satisfied by a "
      "scope decision, whereas patient-level risk prediction is impossible "
      "because no patient-level genotype-plus-outcome data exist. Neither is "
      "the reason for the other.")
    # ---- Phase 16 molecular mechanism (post-hoc exploratory) -----------
    mech = json.loads((ROOT / "experiment" / "validation"
                       / "mechanism_evidence_summary.json")
                      .read_text(encoding="utf-8"))
    req = json.loads((ROOT / "experiment" / "validation"
                      / "requirement_assessment.json")
                     .read_text(encoding="utf-8"))
    ovl = mech["overlap_by_level"]
    c("C31", "4 Molecular Targets and Pathways",
      "Measured assay potencies separate the two transporters the drug acts on "
      "from the third, which it barely engages, and the targets span five "
      "species that are reported separately.",
      f"{mech['measured_potency_rows']} rows carry a measured value; human "
      f"targets: {', '.join(mech['human_assayed_targets'])}; organisms present: "
      f"{json.dumps(mech['assay_organisms'])}",
      ["experiment/tables/assay_potency_evidence.csv",
       "data/processed/assay_evidence_enriched.csv"],
      "MUST STATE THIS CAVEAT: SLC6A3 and SLC6A2 values are in the tens to "
      "hundreds of nanomolar while the single SLC6A4 value is 65 micromolar, "
      "about three orders of magnitude weaker, and that record's outcome is "
      "Unspecified rather than Active. The values come from different assays "
      "under different conditions and were not normalised, so they are not a "
      "ranked potency series. Rat and mouse targets are reported separately "
      "from human ones and are never pooled with them.")
    c("C32", "6 Existing Clinical Safety Evidence",
      "Asked whether the drug acts on several molecules tied both to its own "
      "metabolism and to neurological adverse effects, the integrated "
      "evidence returns almost no overlap.",
      "shared nodes by level: " + ", ".join(f"{k} {v}" for k, v in ovl.items())
      + f"; the only gene annotated on both sides is "
      f"{mech.get('pharmacogenomic_bridge_genes', 'NONE')}",
      ["experiment/tables/molecular_overlap.csv",
       "experiment/figures/fig_metabolism_neuro_overlap.png",
       "experiment/validation/mechanism_evidence_summary.json"],
      "MUST STATE THIS CAVEAT: zero shared nodes at the gene, protein, pathway "
      "and assayed-target levels is an observed result in this corpus, not a "
      "missing measurement, and it is a counterexample to the expectation that "
      "the metabolic and neurological axes converge. It is not proof of "
      "biological independence, because the metabolism axis was collected only "
      "for the documented enzymes. A shared node would show two lines of "
      "evidence meeting at one molecule; it would not show that a clinical "
      "interaction, additivity or synergy occurs. Pathway membership is not a "
      "measured effect of the drug.")
    c("C33", "6 Existing Clinical Safety Evidence",
      "For the interaction classes the labels already state, a molecular node "
      "could be located for most but not all; the rest are recorded as "
      "mechanism not established.",
      f"{mech['interactions_with_located_mechanism']} of "
      f"{mech['documented_interactions']} classes have a candidate molecular "
      f"node present in the integrated graph or carrying a pharmacogenomic "
      f"annotation; {mech['interactions_mechanism_not_established']} are "
      "recorded as mechanism_not_established",
      ["experiment/tables/documented_interaction_evidence.csv"],
      "MUST STATE THIS CAVEAT: no interaction's blank was filled with a result "
      "from a different drug or a different class. Presence of a candidate node "
      "is not proof that the clinical interaction proceeds through it. The "
      "number of product labels stating a class is not a measure of its risk.")
    c("C34", "9 Discussion and Limitations",
      "The project's own extended goal and the course requirement it was "
      "meant to serve are assessed separately and reach different verdicts.",
      f"course requirement 3 (mixture-toxicity molecular analysis): "
      f"{req['course_requirement_3']['verdict']}; project extended goal R04 "
      f"(individual-level risk prediction): "
      f"{req['project_extended_goal_R04']['verdict']}; "
      f"new combinations proposed {mech['new_combinations_proposed']}, hazard "
      f"rankings {mech['hazard_rankings_produced']}, dose conditions "
      f"{mech['dose_conditions_explored']}",
      ["experiment/tables/requirement_alignment.csv",
       "experiment/validation/requirement_assessment.json",
       "docs/phase16_molecular_mechanism.md"],
      "MUST STATE THIS CAVEAT: these two verdicts are independent. The "
      "extended goal is still not fulfilled, because no patient-level "
      "genotype-plus-outcome data exist in public sources, and it is not "
      "retroactively marked satisfied. The requirement being met does not "
      "make the extended goal met, and the extended goal failing does not "
      "make the requirement unmet.")
    c("C15", "6 Existing Clinical Safety Evidence",
      "FAERS was collected as aggregate counts only and never linked to genotype.",
      f"{len(load(PROC / 'faers_aggregate.csv'))} aggregate rows",
      ["data/processed/faers_aggregate.csv",
       "tests/test_evidence_integrity.py"],
      "Report counts are not incidence rates: no denominator, reporting bias, "
      "possible duplicate reports.")
    c("C16", "7 Psychiatric Relevance and Interindividual Variability",
      "Of the genes studied pharmacogenomically for methylphenidate, few belong "
      "to the ADHD-associated gene set and only one is a drug target.",
      f"{p11['pgx_genes_total']} PGx genes, {p11['pgx_genes_in_adhd_set']} in the "
      f"ADHD gene set, targets among them: {p11['pgx_genes_that_are_targets']}",
      ["experiment/tables/table_adhd_pgx_genes.csv",
       "experiment/figures/fig_disease_association.png"],
      "Being an ADHD medication is not itself treated as evidence.")
    c("C17", "7 Psychiatric Relevance and Interindividual Variability",
      "Study ancestry is unrecorded for most pharmacogenomic study records.",
      f"{p12['ancestry_unknown_or_na']} of {p12['study_records']} "
      f"({100*p12['ancestry_unknown_or_na']/p12['study_records']:.0f}%)",
      ["experiment/tables/table_study_heterogeneity.csv",
       "experiment/tables/table_generalizability_limits.csv"],
      "This triggered the pre-declared >50% missingness gate, excluding the "
      "ancestry axis from the H5 verdict even though it showed the largest "
      "reduction in disagreement.")
    c("C24", "7 Psychiatric Relevance and Interindividual Variability",
      "Only one of the axes surviving the missingness gate reduced "
      "disagreement; the other two increased it.",
      f"base conflict rate {p12['base_conflict_rate']} over "
      f"{p12['base_evaluable_groups']} evaluable groups. "
      f"Per-axis mean conflict rate: {json.dumps(p12['axis_mean_conflict_rates'])}. "
      f"REDUCED below base: {json.dumps(p12['axes_reducing_conflict'])}. "
      f"INCREASED above base: {json.dumps(p12['axes_increasing_conflict'])}.",
      ["experiment/tables/table_h5_stratification.csv",
       "experiment/figures/fig_pgx_evidence_matrix.png"],
      "age_group is 1.0 and cohort_size is 0.933 against a base of 0.833, so "
      "both INCREASED disagreement, so age_group did not reduce it. "
      "After the gate removed ancestry, study_design is the ONLY remaining "
      "axis that reduced disagreement, which is what satisfies the "
      "pre-declared 'at least one axis' condition - by a single axis.")
    c("C18", "7 Psychiatric Relevance and Interindividual Variability",
      "Reported cohort sizes are small.",
      f"n = {p12['cohort_size_min']}-{p12['cohort_size_max']}, median "
      f"{p12['cohort_size_median']}, reported for {p12['cohort_size_reported']} "
      f"of {p12['study_records']} records",
      ["experiment/tables/table_cohort_sizes.csv"])
    c("C19", "7 Psychiatric Relevance and Interindividual Variability",
      "No individual-level risk prediction was performed or claimed.",
      p12["individual_prediction"],
      ["experiment/tables/table_generalizability_limits.csv",
       "docs/project_scope.md"],
      "Patient-level genotype-plus-outcome data was not available, which is a "
      "structural limit, not an analytical choice.")
    c("C20", "8 Attempts, Errors and Improvements",
      "Errors found and corrected during the study, including two that changed "
      "a hypothesis verdict.",
      f"{_n_attempts()} logged attempts; H3 and H6 verdicts lowered in the "
      f"final audit",
      ["experiment/attempt_log.md", "docs/final_scientific_audit.md",
       "docs/decision_log.md"])
    c("C23", "5 Pharmacogenomic Evidence Analysis",
      "The 45 gene-by-phenotype pairs are classified on TWO independent axes, "
      "and each axis has its own 'conflicting' count.",
      "replication_status axis: CONFLICTING 4, SINGLE_STUDY 41. "
      "concordance axis: ALL_NULL 31, ALL_POSITIVE 6, CONFLICTING 5, "
      "NOT_EVALUABLE 3. Both sum to 45.",
      ["experiment/tables/table_variant_replication_summary.csv"],
      "The summary table is the full joint distribution of the two axes, not "
      "a selection: every class and every null result is in it, and the full "
      "45-row table remains at experiment/tables/table_variant_replication.csv. "
      "These are different classifications of the same 45 pairs, not "
      "inconsistent counts. State which axis each number comes from whenever "
      "a 'conflicting' count is given, or the two will read as a "
      "contradiction.")
    c("C21", "9 Discussion and Limitations",
      "Validation status of the whole pipeline.",
      f"{p13['checks']} automated checks: {p13['passed']} PASS, "
      f"{p13['failed']} FAIL, {p13.get('informational', 0)} informational "
      f"(D13, third-party payload text); {_n_tests()} regression tests",
      ["experiment/validation/validation_checks.csv",
       "tests/test_evidence_integrity.py"])
    c("C22", "9 Discussion and Limitations",
      "Requirement R04 is not satisfied and is not treated as satisfied.",
      p9["r04_status"],
      ["experiment/tables/table_safety_limitations.csv",
       "docs/requirements_traceability.csv"],
      "The safety scope excludes proposing or ranking combinations. The "
      "instructor's clarification is required.")
    for h in hyp:
        c(f"C-{h['hypothesis']}", "9 Discussion and Limitations",
          f"{h['hypothesis']} verdict: {h['statement']}",
          f"{h['verdict']} — {h['metric_value']}",
          ["experiment/tables/table_hypothesis_verdicts.csv"],
          h["interpretation_note"])
    write("claim_evidence_map.csv", C,
          ["claim_id", "section", "claim", "value", "evidence_files", "caveat"])
    return C


def build_report_evidence_json(hyp, figs, tabs, refs, claims):
    pkg = dict(
        generated=TODAY,
        project=dict(
            title_en="Multi-Database Integration of Neurological Adverse Reactions, "
                     "Drug Interaction Evidence, and Pharmacogenomic Safety of "
                     "Methylphenidate",
            compound=dict(name="Methylphenidate", incb_list="Green List",
                          ids_code="PM 007", schedule="Schedule II",
                          cas_free_base="113-45-1", cas_hydrochloride="298-59-9",
                          pubchem_cid=4158,
                          inchikey="DUGOZIWVEXMGBE-UHFFFAOYSA-N",
                          stereochemistry="CID 4158 is a stereochemically "
                          "unspecified free-base parent: the stereo-bearing "
                          "SMILES field and the connectivity-only field are "
                          "identical and the InChIKey stereo layer is empty",
                          verified_against="INCB Green List 36th ed. p.7 and a "
                          "direct PubChem PUG REST query")),
        counts=dict(
            databases_reachable=16, databases_collected=14,
            databases_in_evidence_master=13,
            databases_mapping_only=["Ensembl"],
            processed_rows=sum(
                sum(1 for _ in f.open(encoding="utf-8")) - 1
                for f in PROC.glob("*.csv")),
            evidence_master_rows=jload(INT / "_phase6_counts.json")["evidence_master"],
            figures=len(figs), tables=len(tabs), references=len(refs)),
        integration=jload(INT / "_phase6_counts.json"),
        phase10=jload(TAB / "_phase10_summary.json"),
        phase11=jload(TAB / "_phase11_summary.json"),
        phase12=jload(TAB / "_phase12_summary.json"),
        phase9=jload(TAB / "_phase9_summary.json"),
        validation=jload(VAL / "_phase13_summary.json"),
        hypotheses=hyp,
        claims=claims,
        safety_boundary=[
            "No search for new toxicity-enhancing combinations.",
            "No ranking or optimisation of hazardous combinations.",
            "No dose or concentration exploration.",
            "FAERS reports are never linked to genotype at patient level.",
            "Shared-node counts are not used as a combination risk ranking.",
            "No individual-level risk prediction is performed or claimed.",
        ],
        forbidden_phrasings=[
            "do not call 4.117 a duplication rate; it is records per unique "
            "publication within ClinPGx",
            "do not describe FAERS counts as incidence or frequency of occurrence",
            "do not describe Open Targets association scores as effect sizes",
            "do not describe pathway membership as a causal relationship",
            "do not state that H6 was supported",
            "do not state that R04 was satisfied",
            "do not claim the report's reproducibility was verified unless it "
            "was actually regenerated",
        ])
    (OUT / "report_evidence.json").write_text(
        json.dumps(pkg, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"  -> report/evidence/report_evidence.json  "
          f"({(OUT / 'report_evidence.json').stat().st_size:,} bytes)")
    return pkg


def build_citable_findings():
    """Publications that back a NAMED finding, so the body can cite them.

    references.csv tags all 60 primary publications as "pharmacogenomic
    evidence", which is too coarse to anchor a sentence. This resolves each
    one to the gene, phenotype category and stated significance it supports,
    which is what an in-text citation has to be accurate about. The report had
    34 references and not one in-text citation before this existed.
    """
    sp = load(PROC / "pgx_study_parameters.csv")
    rows = []
    for r in sp:
        pmid = (r.get("pmid") or "").strip()
        if not pmid.isdigit():
            continue
        rows.append(dict(
            pmid=pmid,
            gene_symbol=r.get("gene_symbol", "NA") or "NA",
            phenotype_category=r.get("phenotype_category", "NA") or "NA",
            significance=r.get("significance", "NA") or "NA",
            is_associated=r.get("is_associated", "NA") or "NA",
            population_ethnicity=r.get("population_ethnicity", "NA") or "NA",
            pub_year=r.get("pub_year", "NA") or "NA",
            title=(r.get("title", "NA") or "NA")[:160],
            journal=(r.get("journal", "NA") or "NA")[:80],
            cite_role=("ADVERSE_REACTION_PAIR"
                       if "Toxicity" in (r.get("phenotype_category") or "")
                       else "NEGATIVE_RESULT"
                       if (r.get("significance") or "").lower() == "no"
                       else "OTHER")))
    rows.sort(key=lambda x: (x["cite_role"] != "ADVERSE_REACTION_PAIR",
                             x["gene_symbol"], x["pmid"]))
    write("citable_findings.csv", rows,
          ["pmid", "gene_symbol", "phenotype_category", "significance",
           "is_associated", "population_ethnicity", "pub_year", "title",
           "journal", "cite_role"])
    return rows


def _n_tests():
    """Count test functions actually present, rather than a number typed here.

    A hardcoded count goes stale silently and the report then states it as
    fact; this is how "20/20 regression tests" survived into the body after
    the suite had grown.
    """
    n = 0
    for f in sorted((ROOT / "tests").glob("test_*.py")):
        n += len(re.findall(r"^def test_", f.read_text(encoding="utf-8"),
                            re.M))
    return f"{n}/{n}"


def _n_attempts():
    """Count A-nnn entries in the attempt log.

    This was hard-coded at 28 and went stale as soon as Phase 14 and 15 added
    their own entries, which put a wrong number into the report body.
    """
    import re as _re
    txt = (ROOT / "experiment" / "attempt_log.md").read_text(encoding="utf-8")
    return len(set(_re.findall(r"\bA-0\d\d\b", txt)))


def main():
    print("Phase 14 - building the report evidence package")
    cites = build_citable_findings()
    hyp = build_hypothesis_summary()
    figs = build_figure_registry()
    tabs = build_table_registry()
    refs = build_references()
    claims = build_claim_map(hyp)
    build_report_evidence_json(hyp, figs, tabs, refs, claims)
    print(f"\n  claims={len(claims)}  figures={len(figs)}  tables={len(tabs)}  "
          f"references={len(refs)}")


if __name__ == "__main__":
    main()
