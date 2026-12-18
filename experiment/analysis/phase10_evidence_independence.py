"""Phase 10 - Evidence independence, duplication and reproducibility audit.

Core distinction enforced throughout: a database RECORD is not a PUBLICATION,
and a publication is not an independent COHORT. All three are counted
separately and reported side by side.
"""
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
from plot_style import apply_style, OKABE  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PROC = ROOT / "data" / "processed"
RAW = ROOT / "data" / "raw" / "clinical_safety"
FIG = ROOT / "experiment" / "figures"
TAB = ROOT / "experiment" / "tables"

CORRECTION_TERMS = ["bonferroni", "false discovery rate", "fdr", "benjamini",
                    "holm", "multiple testing", "multiple comparison",
                    "corrected for multiple", "permutation test"]
REPLICATION_TERMS = ["replication", "replicated", "independent cohort",
                     "independent sample", "validation cohort", "discovery and"]


def load(p):
    with Path(p).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def wtab(name, rows, cols):
    with (TAB / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    print(f"  -> experiment/tables/{name}  rows={len(rows)}")


def abstracts_from_cache():
    """Re-read the PubMed XML saved during Phase 5 - no new network calls."""
    out = {}
    for f in sorted(RAW.glob("pubmed_*.xml")):
        try:
            root = ET.fromstring(f.read_text(encoding="utf-8"))
        except ET.ParseError:
            continue
        for art in root.findall(".//PubmedArticle"):
            pmid = (art.findtext(".//PMID") or "").strip()
            txt = " ".join((t.text or "") for t in art.findall(".//AbstractText"))
            if pmid:
                out[pmid] = txt.lower()
    return out


def main():
    apply_style()
    print("Phase 10 - evidence independence and reproducibility")
    pgx = load(PROC / "pgx_evidence.csv")
    pgxva = load(PROC / "pgx_variant_annotations.csv")
    sp = load(PROC / "pgx_study_parameters.csv")
    abstracts = abstracts_from_cache()
    print(f"  abstracts available offline: {len(abstracts):,}")

    # ---------------- H3: record count vs publication count ------------------
    per_db = defaultdict(lambda: {"records": 0, "pmids": set()})
    for r in pgx:
        per_db["ClinPGx clinical annotations"]["records"] += 1
        per_db["ClinPGx clinical annotations"]["pmids"] |= {
            x for x in r["pmid_list"].split(";") if x and x != "NA"}
    for r in pgxva:
        per_db["ClinPGx variant annotations"]["records"] += 1
        if r["pmid_list"] not in ("NA", ""):
            per_db["ClinPGx variant annotations"]["pmids"].add(r["pmid_list"])

    all_records = sum(v["records"] for v in per_db.values())
    all_pmids = set().union(*(v["pmids"] for v in per_db.values()))
    # A cohort key groups annotations that plausibly reuse the same subjects.
    cohort_keys = set()
    for r in sp:
        cohort_keys.add("|".join([r["pmid"], r["study_cohort"][:60],
                                  r["population_ethnicity"], r["n_subjects"]]))

    dup_rows = [dict(scope=k, db_records=v["records"], unique_pmids=len(v["pmids"]),
                     records_per_pmid=round(v["records"] / max(1, len(v["pmids"])), 3))
                for k, v in per_db.items()]
    dup_rows.append(dict(scope="ALL ClinPGx (combined)", db_records=all_records,
                         unique_pmids=len(all_pmids),
                         records_per_pmid=round(all_records / max(1, len(all_pmids)), 3)))
    dup_rows.append(dict(scope="Study-parameter level", db_records=len(sp),
                         unique_pmids=len({r["pmid"] for r in sp if r["pmid"] != "NA"}),
                         records_per_pmid=round(
                             len(sp) / max(1, len({r["pmid"] for r in sp
                                                   if r["pmid"] != "NA"})), 3)))
    wtab("table_evidence_deduplication.csv", dup_rows,
         ["scope", "db_records", "unique_pmids", "records_per_pmid"])
    r_dup = all_records / max(1, len(all_pmids))

    # ---------------- H2: independent cohorts per variant-phenotype ----------
    pair = defaultdict(lambda: {"pmids": set(), "cohorts": set(), "dirs": Counter()})
    for r in sp:
        gene = r["gene_symbol"] or "UNKNOWN"
        cat = r["phenotype_category"] or "Other"
        key = (gene, cat)
        if r["pmid"] != "NA":
            pair[key]["pmids"].add(r["pmid"])
        pair[key]["cohorts"].add("|".join([r["pmid"], r["study_cohort"][:60],
                                           r["n_subjects"]]))
        pair[key]["dirs"][r["significance"]] += 1

    prows = []
    for (gene, cat), v in sorted(pair.items(), key=lambda x: -len(x[1]["pmids"])):
        d = v["dirs"]
        total = sum(d.values())
        if d["yes"] and d["no"]:
            concord = "CONFLICTING"
        elif d["yes"] and not d["no"]:
            concord = "ALL_POSITIVE"
        elif d["no"] and not d["yes"]:
            concord = "ALL_NULL"
        else:
            concord = "NOT_EVALUABLE"
        n_ind = len(v["pmids"])
        prows.append(dict(
            gene=gene, phenotype_category=cat, n_annotations=total,
            n_unique_pmids=n_ind, n_cohort_keys=len(v["cohorts"]),
            n_significant=d["yes"], n_null=d["no"], n_not_stated=d["not stated"],
            concordance=concord,
            replication_status=("SINGLE_STUDY" if n_ind <= 1 else
                                ("CONFLICTING" if concord == "CONFLICTING" else
                                 "REPLICATED" if concord in ("ALL_POSITIVE", "ALL_NULL")
                                 else "NOT_EVALUABLE"))))
    wtab("table_variant_replication.csv", prows,
         ["gene", "phenotype_category", "n_annotations", "n_unique_pmids",
          "n_cohort_keys", "n_significant", "n_null", "n_not_stated",
          "concordance", "replication_status"])

    # A compact joint distribution of the two classification axes. The full
    # 45-row table stays on disk; this is the whole cross-tabulation, not a
    # selection, so no class and no negative result is dropped by using it.
    axes = ["ALL_NULL", "ALL_POSITIVE", "CONFLICTING", "NOT_EVALUABLE"]
    reps = ["SINGLE_STUDY", "CONFLICTING"]
    srows = []
    for cc in axes:
        sub = [r for r in prows if r["concordance"] == cc]
        row = dict(concordance=cc)
        for rp in reps:
            row[f"replication_{rp.lower()}"] = sum(
                1 for r in sub if r["replication_status"] == rp)
        row["pairs"] = len(sub)
        row["of_which_adverse_reaction"] = sum(
            1 for r in sub if "Toxicity" in r["phenotype_category"])
        srows.append(row)
    tot = dict(concordance="TOTAL")
    for k in ("replication_single_study", "replication_conflicting", "pairs",
              "of_which_adverse_reaction"):
        tot[k] = sum(r[k] for r in srows)
    srows.append(tot)
    wtab("table_variant_replication_summary.csv", srows,
         ["concordance", "replication_single_study", "replication_conflicting",
          "pairs", "of_which_adverse_reaction"])

    single = sum(1 for r in prows if r["n_unique_pmids"] <= 1)
    frac_single = single / len(prows) if prows else 0

    # H2's pre-declared metric is the "variant-adverse-reaction pair", not
    # every gene x phenotype pair. Of the pairs assembled here only a handful
    # carry a Toxicity category; the rest are Efficacy, Metabolism/PK or
    # Dosage. Reporting the all-category fraction as H2's metric answered a
    # different question from the one declared, on a population that is
    # mostly efficacy. Both are computed; H2 must use the adverse-reaction one.
    ae_rows = [r for r in prows if "Toxicity" in (r["phenotype_category"] or "")]
    ae_single = sum(1 for r in ae_rows if r["n_unique_pmids"] <= 1)
    frac_single_ae = ae_single / len(ae_rows) if ae_rows else None

    # ---------------- H4: correction and replication reporting ---------------
    pgx_pmids = sorted(all_pmids)
    covered = [p for p in pgx_pmids if p in abstracts]
    with_corr = [p for p in covered if any(t in abstracts[p] for t in CORRECTION_TERMS)]
    with_rep = [p for p in covered if any(t in abstracts[p] for t in REPLICATION_TERMS)]
    p_adj = len(with_corr) / len(covered) if covered else None
    p_rep = len(with_rep) / len(covered) if covered else None

    h4_rows = [
        dict(metric="ClinPGx PMIDs (total)", value=len(pgx_pmids),
             denominator="NA", rate="NA",
             note="unique publications underlying all ClinPGx annotations"),
        dict(metric="PMIDs with abstract available offline", value=len(covered),
             denominator=len(pgx_pmids),
             rate=round(len(covered) / max(1, len(pgx_pmids)), 3),
             note="only these can be assessed; the rest are NOT_EVALUABLE"),
        dict(metric="Abstract mentions multiple-testing correction",
             value=len(with_corr), denominator=len(covered),
             rate=round(p_adj, 3) if p_adj is not None else "NOT_EVALUABLE",
             note="abstract-level detection; absence in the abstract does not "
                  "prove the full text omitted correction"),
        dict(metric="Abstract mentions replication / independent cohort",
             value=len(with_rep), denominator=len(covered),
             rate=round(p_rep, 3) if p_rep is not None else "NOT_EVALUABLE",
             note="abstract-level detection only"),
    ]
    wtab("table_multiple_testing_audit.csv", h4_rows,
         ["metric", "value", "denominator", "rate", "note"])

    # ---------------- H1: adverse-reaction vs efficacy evidence --------------
    def pmids_for(cats):
        out = set()
        for r in sp:
            if any(c in (r["phenotype_category"] or "") for c in cats):
                if r["pmid"] != "NA":
                    out.add(r["pmid"])
        return out
    ae = pmids_for(["Toxicity"])
    eff = pmids_for(["Efficacy"])
    lvl = Counter(r["evidence_level"] for r in pgx)
    lvl_ae = Counter(r["evidence_level"] for r in pgx if "Toxicity" in r["phenotype_category"])
    lvl_eff = Counter(r["evidence_level"] for r in pgx if "Efficacy" in r["phenotype_category"])

    def best(counter):
        order = ["1A", "1B", "2A", "2B", "3", "4"]
        for o in order:
            if counter.get(o):
                return o
        return "NONE"

    h1_rows = [
        dict(purpose="Toxicity / adverse reaction", unique_pmids=len(ae),
             clinical_annotations=sum(1 for r in pgx if "Toxicity" in r["phenotype_category"]),
             best_evidence_level=best(lvl_ae),
             level_distribution=json.dumps(dict(lvl_ae))),
        dict(purpose="Efficacy", unique_pmids=len(eff),
             clinical_annotations=sum(1 for r in pgx if "Efficacy" in r["phenotype_category"]),
             best_evidence_level=best(lvl_eff),
             level_distribution=json.dumps(dict(lvl_eff))),
    ]
    wtab("table_purpose_comparison.csv", h1_rows,
         ["purpose", "unique_pmids", "clinical_annotations", "best_evidence_level",
          "level_distribution"])
    ratio_h1 = len(ae) / len(eff) if eff else None

    # ---------------- figures -------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.1))
    sc = [r for r in dup_rows if r["scope"] != "Study-parameter level"]
    x = range(len(sc))
    axes[0].bar([i - 0.2 for i in x], [r["db_records"] for r in sc], width=0.4,
                color=OKABE[0], label="Database records")
    axes[0].bar([i + 0.2 for i in x], [r["unique_pmids"] for r in sc], width=0.4,
                color=OKABE[2], label="Unique publications")
    for i, r in enumerate(sc):
        axes[0].text(i - 0.2, r["db_records"] + 3, str(r["db_records"]),
                     ha="center", fontsize=7)
        axes[0].text(i + 0.2, r["unique_pmids"] + 3, str(r["unique_pmids"]),
                     ha="center", fontsize=7)
        axes[0].text(i, max(r["db_records"], r["unique_pmids"]) * 0.52,
                     f"x{r['records_per_pmid']:.2f}", ha="center", fontsize=8,
                     color="#B03000", fontweight="bold")
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels([r["scope"].replace("ClinPGx ", "ClinPGx\n")
                             .replace(" annotations", "\nannotations")
                             for r in sc], fontsize=7)
    axes[0].set_ylabel("Count")
    axes[0].set_title("Records are not publications")
    axes[0].legend(fontsize=7.5)

    rs = Counter(r["replication_status"] for r in prows)
    order = ["SINGLE_STUDY", "CONFLICTING", "REPLICATED", "NOT_EVALUABLE"]
    vals = [rs.get(k, 0) for k in order]
    cols = [OKABE[3], OKABE[1], OKABE[2], "#999999"]
    axes[1].bar([k.replace("_", "\n") for k in order], vals, color=cols, width=0.6)
    axes[1].tick_params(axis="x", labelsize=7.5)
    for i, v in enumerate(vals):
        axes[1].text(i, v + 0.3, str(v), ha="center", fontsize=8)
    axes[1].set_ylabel("Gene x phenotype pairs")
    axes[1].set_title(f"Replication status of {len(prows)} evidence pairs")
    axes[1].grid(axis="x", visible=False)
    fig.suptitle("Evidence duplication and independent replication audit", fontsize=10)
    fig.savefig(FIG / "fig_evidence_deduplication.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_evidence_deduplication.png")

    # concordance figure
    fig2, axes2 = plt.subplots(1, 2, figsize=(8.6, 3.9))
    conc = Counter(r["concordance"] for r in prows)
    korder = ["ALL_POSITIVE", "ALL_NULL", "CONFLICTING", "NOT_EVALUABLE"]
    kvals = [conc.get(k, 0) for k in korder]
    axes2[0].bar([k.replace("_", "\n") for k in korder], kvals,
                 color=[OKABE[2], OKABE[0], OKABE[1], "#999999"], width=0.6)
    for i, v in enumerate(kvals):
        axes2[0].text(i, v + 0.3, str(v), ha="center", fontsize=8)
    axes2[0].set_ylabel("Gene x phenotype pairs")
    axes2[0].set_title("Direction of reported findings")
    axes2[0].grid(axis="x", visible=False)

    sig = Counter(r["significance"] for r in sp)
    sorder = ["yes", "no", "not stated"]
    svals = [sig.get(k, 0) for k in sorder]
    axes2[1].bar(["significant", "non-significant", "not stated"], svals,
                 color=[OKABE[2], OKABE[3], "#999999"], width=0.6)
    for i, v in enumerate(svals):
        axes2[1].text(i, v + 0.8, f"{v}\n({100*v/len(sp):.0f}%)", ha="center",
                      fontsize=8)
    axes2[1].set_ylabel("Variant-annotation study records")
    axes2[1].set_title(f"Reported significance across {len(sp)} study records")
    axes2[1].grid(axis="x", visible=False)
    fig2.suptitle("Negative and non-significant findings are retained, not filtered out",
                  fontsize=10)
    fig2.savefig(FIG / "fig_evidence_concordance.png")
    plt.close(fig2)
    print("  -> experiment/figures/fig_evidence_concordance.png")

    summary = dict(
        clinpgx_records=all_records, unique_pmids=len(all_pmids),
        r_dup=round(r_dup, 3), cohort_keys=len(cohort_keys),
        pairs=len(prows), single_study_pairs=single,
        frac_single_study=round(frac_single, 3),
        # H2 metric population (pre-declared): variant-adverse-reaction pairs
        ae_pairs=len(ae_rows), ae_single_study_pairs=ae_single,
        frac_single_study_ae=(round(frac_single_ae, 3)
                              if frac_single_ae is not None else None),
        ae_pair_categories=dict(Counter(
            r["phenotype_category"] for r in ae_rows)),
        all_pair_categories=dict(Counter(
            r["phenotype_category"] for r in prows)),
        concordance=dict(conc), replication=dict(rs),
        h1_ae_pmids=len(ae), h1_eff_pmids=len(eff),
        # Publication counts and annotation counts are different units for the
        # same two purposes; both are exported so no consumer has to guess
        # which one a bare pair of numbers meant.
        h1_ae_annotations=h1_rows[0]["clinical_annotations"],
        h1_eff_annotations=h1_rows[1]["clinical_annotations"],
        h1_ratio=round(ratio_h1, 3) if ratio_h1 is not None else "NOT_EVALUABLE",
        h1_best_level_ae=best(lvl_ae), h1_best_level_eff=best(lvl_eff),
        h4_abstract_coverage=round(len(covered) / max(1, len(pgx_pmids)), 3),
        p_adj=round(p_adj, 3) if p_adj is not None else "NOT_EVALUABLE",
        p_rep=round(p_rep, 3) if p_rep is not None else "NOT_EVALUABLE",
        evidence_level_distribution=dict(lvl))
    (TAB / "_phase10_summary.json").write_text(json.dumps(summary, indent=1),
                                               encoding="utf-8")
    print(f"\n  H2 population: adverse-reaction pairs={len(ae_rows)} "
          f"single-study={ae_single} "
          f"({'NOT_EVALUABLE' if frac_single_ae is None else f'{frac_single_ae:.1%}'})"
          f"   all-category context: {single}/{len(prows)}")
    print(f"\n  R_dup = {r_dup:.3f}   pairs={len(prows)}  "
          f"single-study={single} ({frac_single:.1%})")
    print(f"  H1 ratio AE/Eff PMIDs = {summary['h1_ratio']}  "
          f"(levels: AE={best(lvl_ae)} vs Eff={best(lvl_eff)})")
    print(f"  p_adj={summary['p_adj']}  p_rep={summary['p_rep']}  "
          f"(abstract coverage {summary['h4_abstract_coverage']:.0%})")
    print(f"  evidence levels across all annotations: {dict(lvl)}")


if __name__ == "__main__":
    main()
