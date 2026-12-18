"""Phase 13 - Scientific validation, error audit and hypothesis verdicts.

Verdicts apply the thresholds declared in docs/research_questions.md section 7
BEFORE any data was collected. The thresholds are read as written; where a
pre-declared NOT_EVALUABLE gate fires, it fires, even when the headline number
would otherwise look supportive.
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
TAB = ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"
VAL = ROOT / "experiment" / "validation"
VAL.mkdir(parents=True, exist_ok=True)

checks = []


def chk(cid, name, expected, actual, status, note=""):
    checks.append(dict(check_id=cid, check=name, expected=str(expected),
                       actual=str(actual), status=status, note=note))


def load(p):
    p = Path(p)
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def jload(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def wtab(name, rows, cols, where=TAB):
    with (where / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    print(f"  -> {where.relative_to(ROOT)}/{name}  rows={len(rows)}")


# --------------------------------------------------------------------------- #
#  A. data integrity                                                           #
# --------------------------------------------------------------------------- #
def validate_data():
    master = load(INT / "evidence_master.csv")
    chk("D01", "evidence_master has rows", ">0", len(master),
        "PASS" if master else "FAIL")

    miss = [r for r in master if not (r["db_name"] and r["source_url"]
                                      and r["retrieved"])]
    chk("D02", "every evidence row carries db_name+source_url+retrieved", 0,
        len(miss), "PASS" if not miss else "FAIL")

    bad_date = [r for r in master
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["retrieved"] or "")]
    chk("D03", "retrieval dates are ISO formatted", 0, len(bad_date),
        "PASS" if not bad_date else "FAIL")

    bad_url = [r for r in master if not str(r["source_url"]).startswith("https://")]
    chk("D04", "all source URLs are https", 0, len(bad_url),
        "PASS" if not bad_url else "FAIL")

    # Processed -> integrated consistency for a source that maps 1:1.
    labels = load(PROC / "clinical_safety_evidence.csv")
    lab_master = [r for r in master if r["db_name"] == "DailyMed"]
    chk("D05", "DailyMed rows preserved into evidence_master", len(labels),
        len(lab_master), "PASS" if len(labels) == len(lab_master) else "FAIL")

    assays = load(PROC / "assay_evidence.csv")
    as_master = [r for r in master if r["object_type"] == "assay"]
    chk("D06", "assay rows preserved into evidence_master", len(assays),
        len(as_master), "PASS" if len(assays) == len(as_master) else "FAIL")

    # Identifier formats.
    prot = load(PROC / "protein_annotations.csv")
    bad_acc = [p for p in prot if not re.fullmatch(
        r"[A-NR-Z][0-9][A-Z0-9]{3}[0-9]|[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-Z0-9]{10}",
        p["uniprot_acc"] or "")]
    chk("D07", "UniProt accessions well formed", 0, len(bad_acc),
        "PASS" if not bad_acc else "FAIL")

    var = load(PROC / "variant_annotations.csv")
    bad_rs = [v for v in var if not re.fullmatch(r"rs\d+", v["variant_rsid"] or "")]
    chk("D08", "dbSNP rsIDs well formed", 0, len(bad_rs),
        "PASS" if not bad_rs else "FAIL")

    studies = load(PROC / "study_metadata.csv")
    bad_pmid = [s for s in studies if not re.fullmatch(r"\d+", s["pmid"] or "")]
    chk("D09", "PMIDs numeric", 0, len(bad_pmid),
        "PASS" if not bad_pmid else "FAIL")
    bad_doi = [s for s in studies
               if s["doi"] not in ("NA", "") and not s["doi"].startswith("10.")]
    chk("D10", "DOIs use the 10. prefix", 0, len(bad_doi),
        "PASS" if not bad_doi else "FAIL",
        "format only; DOI resolution is not performed offline")

    # No fabricated sample sizes: every numeric size must be a literal integer.
    sizes = [s["sample_size"] for s in studies
             if s["sample_size"] != "NOT_REPORTED_IN_ABSTRACT"]
    chk("D11", "reported sample sizes are integers", "all",
        all(x.isdigit() for x in sizes), "PASS" if all(x.isdigit() for x in sizes)
        else "FAIL")

    # Secrets.
    pat = re.compile(r"(api[_-]?key|secret|password|token|bearer)\s*[=:]\s*"
                     r"['\"]?[A-Za-z0-9_\-\.]{12,}", re.I)
    # Two populations must not be conflated: files this project authors, and
    # raw payloads downloaded from external services. A token-shaped string
    # inside a PubMed abstract is third-party article text, not a leaked
    # credential of ours, so it is reported separately instead of failing the
    # check - while still being surfaced rather than silently excluded.
    ours, external = [], []
    for p in ROOT.rglob("*"):
        if (not p.is_file() or ".git" in p.parts or "professor_example" in p.parts
                or p.suffix in (".png", ".pdf", ".xlsx")):
            continue
        if p.resolve() == Path(__file__).resolve():
            continue
        rel = p.relative_to(ROOT).as_posix()
        try:
            if pat.search(p.read_text(encoding="utf-8", errors="ignore")):
                (external if rel.startswith(("data/raw/", "data/cache/"))
                 else ours).append(rel)
        except Exception:
            pass
    chk("D12", "no credential-shaped strings in project-authored files", 0,
        len(ours), "PASS" if not ours else "FAIL", ";".join(ours[:5]))
    chk("D13", "credential-shaped strings inside downloaded third-party payloads",
        "informational", len(external), "INFO",
        (f"{external[0]} etc. - external article/API text, not our credentials; "
         "no secret is stored by this project") if external else "none")
    return master, studies


# --------------------------------------------------------------------------- #
#  B. figure <-> table agreement                                               #
# --------------------------------------------------------------------------- #
def validate_figures(master):
    cov = load(TAB / "table_db_coverage.csv")
    tot = sum(int(r["records"]) for r in cov)
    chk("F01", "table_db_coverage total equals evidence_master rows", len(master),
        tot, "PASS" if tot == len(master) else "FAIL")

    dedup = load(TAB / "table_evidence_deduplication.csv")
    combined = next((r for r in dedup if r["scope"].startswith("ALL ClinPGx")), None)
    p6 = jload(INT / "_phase6_counts.json")
    ok = (combined and int(combined["db_records"]) == p6["clinpgx_records"]
          and int(combined["unique_pmids"]) == p6["clinpgx_unique_pmids"])
    chk("F02", "dedup table matches Phase 6 integration counts",
        f"{p6['clinpgx_records']}/{p6['clinpgx_unique_pmids']}",
        f"{combined['db_records']}/{combined['unique_pmids']}" if combined else "missing",
        "PASS" if ok else "FAIL")

    edges = load(TAB / "table_network_edges.csv")
    no_src = [e for e in edges if not e["source_url"]]
    chk("F03", "every network edge has a source record", 0, len(no_src),
        "PASS" if not no_src else "FAIL")

    miss = load(TAB / "table_missingness.csv")
    bad = [r for r in miss
           if int(r["n_present"]) + int(r["n_missing"]) != int(r["n_total"])]
    chk("F04", "missingness rows are internally consistent", 0, len(bad),
        "PASS" if not bad else "FAIL")

    figs = sorted(p.name for p in FIG.glob("*.png"))
    empty = [f for f in figs if (FIG / f).stat().st_size < 5000]
    chk("F05", "all figures are non-trivial files", 0, len(empty),
        "PASS" if not empty else "FAIL", f"{len(figs)} figures")
    return figs


# --------------------------------------------------------------------------- #
#  B2. final scientific audit (Phase 13b)                                      #
# --------------------------------------------------------------------------- #
def audit_cross_database_sharing():
    """Does the SAME publication back records in DIFFERENT databases?

    H3 is worded as a cross-database claim. The pre-declared metric
    (records / unique PMID) does not actually test that, so it is tested
    directly here instead of being asserted.
    """
    pgx = load(PROC / "pgx_evidence.csv")
    va = load(PROC / "pgx_variant_annotations.csv")
    assays = load(PROC / "assay_evidence.csv")

    clinpgx = set()
    for r in pgx:
        clinpgx |= {x for x in r["pmid_list"].split(";") if x and x != "NA"}
    for r in va:
        if r["pmid_list"] not in ("NA", ""):
            clinpgx.add(r["pmid_list"])
    pubchem = {r["pmid"] for r in assays if r["pmid"] not in ("NA", "")}
    shared = clinpgx & pubchem

    # Within-database multiplicity, counted explicitly.
    per_pmid = Counter()
    for r in pgx:
        for x in r["pmid_list"].split(";"):
            if x and x != "NA":
                per_pmid[x] += 1
    for r in va:
        if r["pmid_list"] not in ("NA", ""):
            per_pmid[r["pmid_list"]] += 1
    multi = sum(1 for v in per_pmid.values() if v >= 2)
    rows = [
        dict(test="ClinPGx unique PMIDs", value=len(clinpgx), denominator="NA",
             note="clinical + variant annotations combined"),
        dict(test="PubChem BioAssay unique PMIDs", value=len(pubchem),
             denominator="NA", note="assay records carrying a PubMed ID"),
        dict(test="PMIDs shared ACROSS the two databases", value=len(shared),
             denominator=len(clinpgx | pubchem),
             note="direct test of the cross-database element of H3"),
        dict(test="ClinPGx PMIDs backing >=2 records (within-database)",
             value=multi, denominator=len(per_pmid),
             note="within-database multiplicity, which IS demonstrated"),
        dict(test="largest number of records from one publication",
             value=max(per_pmid.values()) if per_pmid else 0,
             denominator="NA", note="single most-reused publication"),
    ]
    wtab("table_cross_database_sharing.csv", rows,
         ["test", "value", "denominator", "note"])
    chk("A01", "cross-database PMID sharing tested directly", "measured",
        f"{len(shared)} shared of {len(clinpgx | pubchem)}", "PASS",
        "zero overlap: the cross-database element of H3 is NOT demonstrated")
    return len(shared), len(clinpgx), len(pubchem), multi, len(per_pmid)


def audit_analysis_populations():
    """Each headline number has its own denominator; they are not interchangeable."""
    pgx = load(PROC / "pgx_evidence.csv")
    va = load(PROC / "pgx_variant_annotations.csv")
    sp = load(PROC / "pgx_study_parameters.csv")
    pairs = {(r["gene_symbol"], r["phenotype_category"]) for r in sp}
    stated = sum(1 for r in sp if r["significance"] in ("yes", "no"))
    rows = [
        dict(population="ClinPGx clinical annotations", n=len(pgx),
             unit="annotation",
             used_for="evidence level (47 x L3 + 3 x L4) AND phenotype category "
                      "(43 Efficacy / 4 Toxicity / 2 PK / 1 Dosage)",
             note="BOTH breakdowns share this same denominator of 50"),
        dict(population="ClinPGx variant annotations", n=len(va),
             unit="annotation", used_for="PMID traceability, significance",
             note="no levelOfEvidence field; NOT part of the 50"),
        dict(population="ClinPGx study-parameter records", n=len(sp),
             unit="study record nested under a variant annotation",
             used_for="cohort size, ancestry, design, significance",
             note="29 yes + 64 no + 18 not stated = 111"),
        dict(population="study records with a stated significance", n=stated,
             unit="study record",
             used_for="direction-of-finding analysis",
             note="18 'not stated' records are excluded from direction counts "
                  "but retained in the data"),
        dict(population="gene x phenotype-category pairs", n=len(pairs),
             unit="pair derived from the 111 study records",
             used_for="H2 replication denominator (41/45)",
             note="the 45 is a count of DISTINCT pairs, not of studies or records"),
    ]
    wtab("table_analysis_populations.csv", rows,
         ["population", "n", "unit", "used_for", "note"])
    chk("A02", "headline denominators documented separately", 5, len(rows), "PASS",
        "50 / 197 / 111 / 93 / 45 are different populations")
    return len(pairs), stated


def audit_cohort_independence():
    """A publication is not a cohort. Two papers can report the same subjects."""
    sp = load(PROC / "pgx_study_parameters.csv")
    sig = defaultdict(set)
    for r in sp:
        if r["n_subjects"] != "NOT_REPORTED_IN_SOURCE":
            sig[(r["study_cohort"][:60], r["population_ethnicity"],
                 r["n_subjects"])].add(r["pmid"])
    reuse = {k: v for k, v in sig.items() if len(v) > 1}

    pair = defaultdict(lambda: {"pmids": set(), "cohorts": set()})
    for r in sp:
        k = (r["gene_symbol"], r["phenotype_category"])
        if r["pmid"] != "NA":
            pair[k]["pmids"].add(r["pmid"])
        pair[k]["cohorts"].add("|".join([r["pmid"], r["study_cohort"][:60],
                                         r["n_subjects"]]))
    single_pub = sum(1 for v in pair.values() if len(v["pmids"]) <= 1)
    single_coh = sum(1 for v in pair.values() if len(v["cohorts"]) <= 1)

    rows = [
        dict(test="distinct cohort signatures", value=len(sig), denominator="NA",
             note="signature = cohort description + ancestry + reported n"),
        dict(test="signatures appearing in >1 publication", value=len(reuse),
             denominator=len(sig),
             note="candidate same-cohort reuse; INFERRED, not confirmed"),
        dict(test="gene x phenotype pairs resting on <=1 publication",
             value=single_pub, denominator=len(pair),
             note="the H2 numerator"),
        dict(test="gene x phenotype pairs resting on <=1 cohort signature",
             value=single_coh, denominator=len(pair),
             note="cohort-level view; differs from the publication-level view"),
        dict(test="pairs where cohorts outnumber publications",
             value=sum(1 for v in pair.values()
                       if len(v["cohorts"]) > len(v["pmids"])),
             denominator=len(pair),
             note="one publication reporting several cohorts"),
        dict(test="pairs where publications outnumber cohorts",
             value=sum(1 for v in pair.values()
                       if len(v["cohorts"]) < len(v["pmids"])),
             denominator=len(pair),
             note="several publications sharing one cohort"),
    ]
    for k, v in reuse.items():
        rows.append(dict(test="REUSE CANDIDATE", value=";".join(sorted(v)),
                         denominator=f"n={k[2]}",
                         note=f"ancestry={k[1]}; cohort='{k[0][:40]}'"))
    wtab("table_cohort_independence.csv", rows,
         ["test", "value", "denominator", "note"])
    chk("A04", "cohort independence assessed separately from publication count",
        "measured", f"{len(reuse)} reuse candidates of {len(sig)} signatures",
        "PASS", "cohort keys are INFERRED signatures, not confirmed identities")
    return len(reuse), len(sig), single_pub, single_coh, len(pair)


def audit_pmid_schema_availability():
    """Is a 0% traceability rate evidence scarcity, or a missing field?"""
    specs = [
        ("Reactome / KEGG pathway", PROC / "pathway_annotations.csv", None),
        ("STRING protein interaction", PROC / "ppi_evidence.csv", None),
        ("DailyMed label section", PROC / "clinical_safety_evidence.csv", "linked_pmid"),
        ("openFDA FAERS aggregate", PROC / "faers_aggregate.csv", None),
        ("PubChem BioAssay", PROC / "assay_evidence.csv", "pmid"),
        ("ClinPGx variant annotation", PROC / "pgx_variant_annotations.csv", "pmid_list"),
    ]
    rows = []
    for label, path, field in specs:
        data = load(path)
        has_field = bool(data) and field is not None and field in data[0]
        populated = (sum(1 for r in data
                         if str(r.get(field, "")).strip() not in ("", "NA", "0"))
                     if has_field else 0)
        rows.append(dict(
            evidence_class=label, n_rows=len(data),
            source_schema_has_pmid_field="YES" if has_field else "NO",
            n_rows_with_pmid=populated,
            interpretation=("populated" if populated else
                            ("field exists but is empty in every row"
                             if has_field else
                             "THE SOURCE RECORD TYPE HAS NO PMID FIELD AT ALL - "
                             "a 0% rate here measures schema, not evidence"))))
    wtab("table_pmid_schema_availability.csv", rows,
         ["evidence_class", "n_rows", "source_schema_has_pmid_field",
          "n_rows_with_pmid", "interpretation"])
    no_field = sum(1 for r in rows if r["source_schema_has_pmid_field"] == "NO")
    chk("A03", "0% traceability explained as schema vs evidence", "explained",
        f"{no_field}/6 classes have no PMID field in the source schema", "PASS",
        "the exploratory H6 metric is confounded by record schema")
    return rows


# --------------------------------------------------------------------------- #
#  C. hypothesis verdicts against the pre-declared thresholds                  #
# --------------------------------------------------------------------------- #
AUDIT = {}


def verdicts():
    p10 = jload(TAB / "_phase10_summary.json")
    p12 = jload(TAB / "_phase12_summary.json")
    sp = load(PROC / "pgx_study_parameters.csv")
    master = load(INT / "evidence_master.csv")
    rows = []

    def v(h, verdict, metric, rule, note):
        rows.append(dict(hypothesis=h, verdict=verdict, metric_value=metric,
                         pre_declared_rule=rule, note=note))

    # --- H1 -----------------------------------------------------------------
    n_ae, n_eff = p10["h1_ae_pmids"], p10["h1_eff_pmids"]
    ratio = p10["h1_ratio"]
    l_ae, l_eff = p10["h1_best_level_ae"], p10["h1_best_level_eff"]
    order = {"1A": 1, "1B": 2, "2A": 3, "2B": 4, "3": 5, "4": 6, "NONE": 9}
    lower = order.get(l_ae, 9) > order.get(l_eff, 9)
    if n_eff == 0:
        h1 = "NOT_EVALUABLE"
    elif isinstance(ratio, (int, float)) and ratio < 0.5 and lower:
        h1 = "SUPPORTED"
    elif isinstance(ratio, (int, float)) and ratio >= 1.0 and not lower:
        h1 = "NOT_SUPPORTED"
    else:
        h1 = "PARTIALLY_SUPPORTED"
    # The ratio counts UNIQUE PUBLICATIONS, not annotations and not database
    # records. Those are three different units with three different values
    # here, and a bare "5/34" invites the wrong one: the clinical-annotation
    # counts for the same two purposes are 4 and 43. The unit is therefore
    # carried in the metric string itself, where every downstream consumer
    # reads it.
    n_ann_ae = int(p10["h1_ae_annotations"])
    n_ann_eff = int(p10["h1_eff_annotations"])
    v("H1", h1,
      f"N_ae/N_eff = {n_ae}/{n_eff} unique publications = {ratio} "
      f"(clinical annotations {n_ann_ae} vs {n_ann_eff}); "
      f"L_ae={l_ae}, L_eff={l_eff}",
      "SUPPORTED iff ratio<0.5 AND L_ae strictly lower than L_eff",
      f"The analysis unit of the {n_ae}/{n_eff} comparison is UNIQUE "
      "PUBLICATIONS (distinct PMIDs). The clinical-annotation counts for the "
      f"same two purposes are {n_ann_ae} for adverse reaction and "
      f"{n_ann_eff} for efficacy. Publications, clinical annotations and "
      "database records are three separate units and none of the three "
      "numbers stands for either of the others. "
      "The quantity condition is met but the evidence-level condition is not: "
      "both purposes top out at level 3, so the declared conjunction fails and "
      "the verdict stays PARTIALLY_SUPPORTED rather than being rounded up. "
      "The level comparison carries almost no resolving power. In ClinPGx, "
      "level 1A is the strongest tier and level 4 the weakest; this whole "
      "collection sits in the two weakest, with 47 annotations at level 3 and "
      "3 at level 4. The EXACT split by purpose is: Toxicity = 4 annotations, "
      "ALL at level 3 (none at level 4); Efficacy = 43 annotations, 40 at "
      "level 3 and 3 at level 4. The three level-4 annotations are therefore "
      "on the EFFICACY side, not the adverse-reaction side. Equal top levels "
      "(both 3) therefore show that this "
      "corpus cannot separate the two purposes by evidence level - NOT that "
      "the two bodies of evidence are equally validated. The 'less validated' "
      "half of the hypothesis is UNRESOLVED, not refuted.")

    # --- H2 -----------------------------------------------------------------
    # The pre-declared metric is "변이-이상반응 쌍별 n_independent_cohorts":
    # variant-ADVERSE-REACTION pairs, with a NOT_EVALUABLE gate below 3 pairs.
    # The first implementation used all 45 gene x phenotype pairs, of which
    # only 5 carry a Toxicity category and 37 are Efficacy, so it answered a
    # question about efficacy evidence while the hypothesis is about adverse
    # reactions. The verdict is now taken on the declared population; the
    # all-category figure is kept as context, never as H2's metric.
    ae_pairs = p10["ae_pairs"]
    frac_ae = p10["frac_single_study_ae"]
    frac_all, pairs_all = p10["frac_single_study"], p10["pairs"]
    h2 = ("NOT_EVALUABLE" if ae_pairs < 3 or frac_ae is None else
          "SUPPORTED" if frac_ae >= 0.70 else
          "NOT_SUPPORTED" if (1 - frac_ae) >= 0.50 else "PARTIALLY_SUPPORTED")
    v("H2", h2,
      (f"{p10['ae_single_study_pairs']}/{ae_pairs} adverse-reaction pairs "
       f"single-study = {frac_ae:.1%}" if frac_ae is not None
       else f"{ae_pairs} adverse-reaction pairs (<3, gate)"),
      "SUPPORTED iff >=70% of variant-ADVERSE-REACTION pairs rest on <=1 "
      "unique publication; NOT_EVALUABLE below 3 such pairs",
      "Denominator: the "
      f"{ae_pairs} DISTINCT (gene symbol x phenotype category) pairs whose "
      "category includes Toxicity, derived from the 111 ClinPGx "
      "study-parameter records - not studies and not records. The "
      f"all-category figure is {p10['single_study_pairs']}/{pairs_all} "
      f"({frac_all:.1%}), but {pairs_all - ae_pairs} of those pairs are "
      "Efficacy, Metabolism/PK or Dosage and are NOT adverse-reaction "
      "evidence, so that figure is context and not this hypothesis's metric. "
      f"The declared gate (>=3 pairs) is met at {ae_pairs}, but {ae_pairs} is "
      "a very small basis and the verdict must be read accordingly. Counting "
      "by cohort signature across all categories gives "
      f"{AUDIT['cohort'][3]}/{AUDIT['cohort'][4]} single-source pairs.")

    # --- H3 -----------------------------------------------------------------
    # The pre-declared metric counts records per publication. The hypothesis
    # STATEMENT, however, claims sharing "서로 다른 DB" - across databases.
    # Those are not the same thing, so both are evaluated and the weaker one
    # governs. The cross-database test is run directly in audit_cross_database
    # _sharing(): it returns zero overlap.
    r_dup = p10["r_dup"]
    shared_cross, n_cp, n_pc, multi, n_pmid = AUDIT["cross_db"]
    metric_met = r_dup > 1.2
    if p10["unique_pmids"] == 0:
        h3 = "NOT_EVALUABLE"
    elif metric_met and shared_cross > 0:
        h3 = "SUPPORTED"
    elif metric_met and shared_cross == 0:
        h3 = "PARTIALLY_SUPPORTED"
    elif r_dup <= 1.05:
        h3 = "NOT_SUPPORTED"
    else:
        h3 = "PARTIALLY_SUPPORTED"
    v("H3", h3,
      f"records per publication = {p10['clinpgx_records']}/{p10['unique_pmids']} "
      f"= {r_dup} (within ClinPGx); {multi}/{n_pmid} publications back >=2 "
      f"records; cross-database shared PMIDs = {shared_cross} "
      f"(ClinPGx {n_cp} vs PubChem {n_pc})",
      "metric: records per unique publication > 1.2; statement: the same "
      "publication underlies records in DIFFERENT databases",
      "The metric threshold is met and within-database multiplicity is strong, "
      "but a direct test found NO publication shared between ClinPGx and "
      "PubChem BioAssay. The ratio is therefore an average number of records "
      "per publication inside one database, not a verified cross-database "
      "duplication rate, so the verdict is not raised to SUPPORTED.")

    # --- H4 -----------------------------------------------------------------
    p_adj, p_rep = p10["p_adj"], p10["p_rep"]
    cov = p10["h4_abstract_coverage"]
    n_cov = round(cov * p10["unique_pmids"])
    if n_cov < 5:
        h4 = "NOT_EVALUABLE"
    elif (isinstance(p_rep, float) and p_rep < 0.5) or (isinstance(p_adj, float)
                                                        and p_adj < 0.5):
        h4 = "SUPPORTED"
    else:
        h4 = "NOT_SUPPORTED"
    v("H4", h4, f"p_rep={p_rep}, p_adj={p_adj} over {n_cov} assessable abstracts "
                f"({cov:.0%} coverage)",
      "SUPPORTED iff p_rep<0.5 OR p_adj<0.5; NOT_EVALUABLE if <5 assessable",
      "p_adj and p_rep are REPORTING rates, as the pre-declared metric names "
      "them: the share of abstracts that MENTION multiple-testing correction "
      "or replication. They measure what abstracts say, not what the studies "
      "did. A full text may report correction without saying so in the "
      "abstract, so these are lower bounds on reporting. Absence of a mention "
      "is NOT evidence that replication or clinical validation did not occur. "
      "The claim this verdict supports is narrower: the assembled abstracts "
      "mostly do not state that correction or replication was done. The "
      "stronger claim, that these associations were not replicated, has no "
      "support here.")

    # --- H5: apply the >50% missingness gate per axis ------------------------
    axis_means = p12["axis_mean_conflict_rates"]
    base = p12["base_conflict_rate"]
    gates = {}
    for axis, field, miss_vals in (("ancestry", "population_ethnicity", ("NA", "UNKNOWN")),
                                   ("study_design", "study_types",
                                    ("NOT_REPORTED_IN_SOURCE",)),
                                   ("cohort_size", "n_subjects",
                                    ("NOT_REPORTED_IN_SOURCE",)),
                                   ("age_group", "pediatric", ())):
        if not miss_vals:
            gates[axis] = 0.0
            continue
        m = sum(1 for r in sp if r[field] in miss_vals) / len(sp)
        gates[axis] = round(m, 3)
    evaluable = {a: r for a, r in axis_means.items()
                 if isinstance(r, float) and gates.get(a, 0) <= 0.50}
    gated_out = {a: gates[a] for a in axis_means if gates.get(a, 0) > 0.50}
    reducing = {a: r for a, r in evaluable.items()
                if isinstance(base, float) and r < base}
    if p12["base_evaluable_groups"] < 3 or not evaluable:
        h5 = "NOT_EVALUABLE"
    elif reducing:
        h5 = "SUPPORTED"
    else:
        h5 = "NOT_SUPPORTED"
    v("H5", h5,
      f"base={base} over {p12['base_evaluable_groups']} groups; "
      f"axes after missingness gate={list(evaluable)}; reducing={list(reducing)}",
      "SUPPORTED iff >=1 axis lowers the conflict rate; an axis with >50% missing "
      "values is NOT_EVALUABLE and is excluded first",
      f"Ancestry was excluded by its own pre-declared gate ({gates['ancestry']:.0%} "
      f"missing) even though it showed the largest reduction. Only "
      f"{p12['base_evaluable_groups']} groups are evaluable, so this verdict is "
      "fragile and should not be read as a robust effect.")

    # --- H6 -----------------------------------------------------------------
    # The pre-declared rule in docs/research_questions.md section 7 is
    # DIRECTIONAL: mechanistic evidence must show a DIRECT share at least 20
    # percentage points LOWER than clinical-safety evidence. Two separate
    # problems surfaced in the final audit:
    #
    #  (1) The pre-declared metric cannot discriminate. evidence_directness is
    #      assigned FROM the source type (pathway/assay -> MECHANISTIC, label ->
    #      INDIRECT, per docs/data_dictionary.md section 3), so comparing source
    #      types by it is circular. The confirmatory test is therefore
    #      NOT_EVALUABLE as specified.
    #  (2) The replacement metric used abs(difference), which silently dropped
    #      the direction the rule requires, and it is itself confounded: the
    #      0% traceability of label and FAERS records reflects those record
    #      types having NO PMID FIELD in their source schema at all, not an
    #      absence of literature support.
    #
    # The replacement result is retained as a POST-HOC EXPLORATORY finding and
    # is explicitly NOT counted as a confirmatory hypothesis test.
    schema_rows = AUDIT["schema"]
    assays = load(PROC / "assay_evidence.csv")
    pathways = load(PROC / "pathway_annotations.csv")
    ppi = load(PROC / "ppi_evidence.csv")
    labels = load(PROC / "clinical_safety_evidence.csv")
    faers = load(PROC / "faers_aggregate.csv")
    pgxva = load(PROC / "pgx_variant_annotations.csv")

    def share(rows_, field):
        if not rows_:
            return None, 0
        n = sum(1 for r in rows_
                if str(r.get(field, "")).strip() not in ("", "NA", "0"))
        return n / len(rows_), len(rows_)

    classes = {
        "pathway_membership": share(pathways, "pmid"),
        "protein_interaction": share(ppi, "pmid"),
        "in_vitro_assay": share(assays, "pmid"),
        "label_statement": share(labels, "linked_pmid"),
        "faers_aggregate": share(faers, "pmid"),
        "pharmacogenomic_annotation": share(pgxva, "pmid_list"),
    }
    schema_has = {r["evidence_class"]: r["source_schema_has_pmid_field"]
                  for r in schema_rows}
    name_map = {"pathway_membership": "Reactome / KEGG pathway",
                "protein_interaction": "STRING protein interaction",
                "in_vitro_assay": "PubChem BioAssay",
                "label_statement": "DailyMed label section",
                "faers_aggregate": "openFDA FAERS aggregate",
                "pharmacogenomic_annotation": "ClinPGx variant annotation"}
    trace_rows = [dict(
        evidence_class=k, n_rows=v[1],
        traceable_to_primary_publication=(f"{v[0]:.3f}" if v[0] is not None
                                          else "NOT_EVALUABLE"),
        n_traceable=(int(round(v[0] * v[1])) if v[0] is not None else 0),
        source_schema_has_pmid_field=schema_has.get(name_map[k], "UNKNOWN"),
        confound_warning=("rate is 0 because the source record type carries no "
                          "PMID field; this is NOT evidence scarcity"
                          if schema_has.get(name_map[k]) == "NO" else "none"))
        for k, v in classes.items()]
    wtab("table_evidence_traceability.csv", trace_rows,
         ["evidence_class", "n_rows", "traceable_to_primary_publication",
          "n_traceable", "source_schema_has_pmid_field", "confound_warning"])

    mech_c = ["pathway_membership", "protein_interaction", "in_vitro_assay"]
    clin_c = ["label_statement", "faers_aggregate"]
    mech_n = sum(classes[c][1] for c in mech_c)
    clin_n = sum(classes[c][1] for c in clin_c)
    mech_rate = sum((classes[c][0] or 0) * classes[c][1] for c in mech_c) / mech_n
    clin_rate = sum((classes[c][0] or 0) * classes[c][1] for c in clin_c) / clin_n
    signed = clin_rate - mech_rate          # positive = direction the rule needs
    h6 = "NOT_EVALUABLE"
    v("H6", h6,
      f"confirmatory metric not computable (directness is assigned from source "
      f"type); exploratory post-hoc: mechanistic {mech_rate:.1%} (n={mech_n}) vs "
      f"clinical-safety {clin_rate:.1%} (n={clin_n}), signed difference "
      f"{signed:+.1%} - OPPOSITE to the direction the rule requires",
      "SUPPORTED iff the mechanistic DIRECT share is >=20 percentage points "
      "LOWER than the clinical-safety share (directional)",
      "NOT_EVALUABLE on two independent grounds, NEITHER of which is the "
      "pre-declared gate. The declared NOT_EVALUABLE condition was 'fewer "
      f"than 5 records on either side'; both sides exceed it (mechanistic "
      f"n={mech_n}, clinical-safety n={clin_n}), so that gate does NOT fire. "
      "This verdict is a POST-HOC WITHDRAWAL of the test, recorded as such, "
      "not a rule-satisfied outcome. First ground: the pre-declared metric is "
      "circular, because evidence_directness is derived from the source type "
      "being compared, so the comparison restates its own definition. Second "
      "ground: the post-hoc replacement metric is confounded by record schema. "
      "Reactome/KEGG pathway, STRING interaction and openFDA FAERS records "
      "have NO PMID field at all; DailyMed label sections DO have linked_pmid "
      "but it is empty in all 66 rows. Only the first three make a 0% rate a "
      "property of the format. The earlier SUPPORTED verdict was reached with "
      "abs(difference), which discarded the direction the rule specifies, and "
      "is withdrawn. H6 is not counted as a passed hypothesis.")

    wtab("table_hypothesis_verdicts.csv", rows,
         ["hypothesis", "verdict", "metric_value", "pre_declared_rule", "note"])
    return rows


def fig_verdicts(rows):
    apply_style()
    colmap = {"SUPPORTED": OKABE[2], "PARTIALLY_SUPPORTED": OKABE[1],
              "NOT_SUPPORTED": OKABE[3], "NOT_EVALUABLE": "#999999"}
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
    hs = [r["hypothesis"] for r in rows]
    vs = [r["verdict"] for r in rows]
    ax.bar(hs, [1] * len(hs), color=[colmap[v] for v in vs], width=0.62)
    for i, vv in enumerate(vs):
        ax.text(i, 0.5, vv.replace("_", "\n"), ha="center", va="center",
                fontsize=7.5, color="white", fontweight="bold")
    ax.set_yticks([])
    ax.set_ylim(0, 1.25)
    ax.set_title("Hypothesis verdicts against thresholds declared before data "
                 "collection", fontsize=9.5)
    ax.grid(visible=False)
    fig.savefig(FIG / "fig_hypothesis_verdicts.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_hypothesis_verdicts.png")


def main():
    print("Phase 13 - scientific validation and error audit")
    master, studies = validate_data()
    figs = validate_figures(master)
    AUDIT["cross_db"] = audit_cross_database_sharing()
    AUDIT["pairs"], AUDIT["stated"] = audit_analysis_populations()
    AUDIT["schema"] = audit_pmid_schema_availability()
    AUDIT["cohort"] = audit_cohort_independence()
    rows = verdicts()
    fig_verdicts(rows)

    wtab("validation_checks.csv", checks,
         ["check_id", "check", "expected", "actual", "status", "note"], where=VAL)
    # Count each status for itself. "passed = total - failed" counted the
    # INFO row (D13) as a pass, which reported 22/22 when the truth is
    # 21 PASS + 1 INFO. An informational check is not evidence of a pass.
    fails = [c for c in checks if c["status"] == "FAIL"]
    passes = [c for c in checks if c["status"] == "PASS"]
    infos = [c for c in checks if c["status"] not in ("PASS", "FAIL")]
    summary = dict(checks=len(checks), passed=len(passes),
                   failed=len(fails), informational=len(infos),
                   figures=len(figs),
                   verdicts={r["hypothesis"]: r["verdict"] for r in rows})
    (VAL / "_phase13_summary.json").write_text(json.dumps(summary, indent=1),
                                               encoding="utf-8")
    print(f"\n  checks: {len(checks)}  PASS={len(passes)}  FAIL={len(fails)}"
          f"  INFO={len(infos)}")
    for c in infos:
        print(f"   INFO {c['check_id']}: {c['check']} -> {c['actual']}")
    for f in fails:
        print(f"   FAIL {f['check_id']}: {f['check']} -> {f['actual']}")
    print("\n  verdicts:")
    for r in rows:
        print(f"   {r['hypothesis']}: {r['verdict']:22} {r['metric_value'][:72]}")


if __name__ == "__main__":
    main()
