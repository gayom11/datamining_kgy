"""Phase 12 - Interindividual adverse-reaction variability (Bonus B02).

This phase evaluates GROUP-LEVEL evidence about between-person differences.
It does NOT build, fit, or claim any individual risk prediction, and it never
links FAERS reports to genotype data. Where patient-level data would be needed,
that is stated as a structural limit, not worked around.
"""
import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
from plot_style import apply_style, OKABE  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PROC = ROOT / "data" / "processed"
FIG = ROOT / "experiment" / "figures"
TAB = ROOT / "experiment" / "tables"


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


def conflict_rate(records):
    """Share of gene x phenotype groups that report conflicting directions."""
    g = defaultdict(Counter)
    for r in records:
        g[(r["gene_symbol"], r["phenotype_category"])][r["significance"]] += 1
    groups = [c for c in g.values() if (c["yes"] + c["no"]) >= 2]
    if not groups:
        return None, 0, 0
    conf = sum(1 for c in groups if c["yes"] and c["no"])
    return conf / len(groups), conf, len(groups)


def main():
    apply_style()
    print("Phase 12 - interindividual variability (Bonus B02)")
    sp = load(PROC / "pgx_study_parameters.csv")
    pgx = load(PROC / "pgx_evidence.csv")

    # ---------------- descriptive heterogeneity ------------------------------
    anc = Counter(r["population_ethnicity"] for r in sp)
    pop = Counter(r["population_types"] for r in sp)
    des = Counter(r["study_types"] for r in sp)
    ped = Counter(r["pediatric"] for r in sp)
    assay = Counter(r["assay_type"] for r in sp)
    cohort_desc = Counter(r["characteristics_type"] for r in sp)

    het_rows = []
    for name, c in (("population_ethnicity", anc), ("population_types", pop),
                    ("study_types", des), ("pediatric", ped),
                    ("assay_type", assay), ("characteristics_type", cohort_desc)):
        for k, v in c.most_common():
            het_rows.append(dict(dimension=name, value=k or "NA", n_records=v,
                                 pct=round(100 * v / len(sp), 1)))
    wtab("table_study_heterogeneity.csv", het_rows,
         ["dimension", "value", "n_records", "pct"])

    # ---------------- cohort size distribution -------------------------------
    sizes = sorted(int(r["n_subjects"]) for r in sp
                   if r["n_subjects"] != "NOT_REPORTED_IN_SOURCE")
    size_rows = [dict(statistic="n_records_with_size", value=len(sizes)),
                 dict(statistic="n_records_total", value=len(sp)),
                 dict(statistic="min", value=sizes[0] if sizes else "NOT_EVALUABLE"),
                 dict(statistic="median",
                      # 110 reported cohorts is an even count, so the median
                      # falls between 164 and 165. int() truncated it to 164
                      # while the write-up rounded it to 165; neither is the
                      # value. It is reported exactly.
                      value=(statistics.median(sizes) if sizes
                             else "NOT_EVALUABLE")),
                 dict(statistic="max", value=sizes[-1] if sizes else "NOT_EVALUABLE"),
                 dict(statistic="n_below_100",
                      value=sum(1 for s in sizes if s < 100)),
                 dict(statistic="n_at_or_above_500",
                      value=sum(1 for s in sizes if s >= 500))]
    wtab("table_cohort_sizes.csv", size_rows, ["statistic", "value"])

    # ---------------- H5: does stratification reduce conflict? ---------------
    base_rate, base_conf, base_n = conflict_rate(sp)
    strat_rows = [dict(axis="OVERALL (no stratification)", stratum="all",
                       n_records=len(sp), n_groups=base_n,
                       n_conflicting=base_conf,
                       conflict_rate=round(base_rate, 3) if base_rate is not None
                       else "NOT_EVALUABLE",
                       change_vs_overall="NA")]

    def add_axis(axis, keyfn):
        buckets = defaultdict(list)
        for r in sp:
            buckets[keyfn(r)].append(r)
        rates = []
        for k, recs in sorted(buckets.items(), key=lambda x: -len(x[1])):
            rate, conf, n = conflict_rate(recs)
            strat_rows.append(dict(
                axis=axis, stratum=k, n_records=len(recs), n_groups=n,
                n_conflicting=conf,
                conflict_rate=round(rate, 3) if rate is not None else "NOT_EVALUABLE",
                change_vs_overall=(round(rate - base_rate, 3)
                                   if rate is not None and base_rate is not None
                                   else "NOT_EVALUABLE")))
            if rate is not None and n >= 2:
                rates.append(rate)
        # Weighted-average conflict rate across evaluable strata on this axis.
        return (sum(rates) / len(rates)) if rates else None

    def size_band(r):
        if r["n_subjects"] == "NOT_REPORTED_IN_SOURCE":
            return "size NOT_REPORTED"
        n = int(r["n_subjects"])
        return "n < 100" if n < 100 else ("100 <= n < 300" if n < 300 else "n >= 300")

    axis_means = {
        "ancestry": add_axis("ancestry", lambda r: r["population_ethnicity"] or "NA"),
        "cohort_size": add_axis("cohort_size", size_band),
        "study_design": add_axis("study_design", lambda r: r["study_types"]),
        "age_group": add_axis("age_group",
                              lambda r: "pediatric" if r["pediatric"] == "True"
                              else "non-pediatric/unspecified"),
    }
    wtab("table_h5_stratification.csv", strat_rows,
         ["axis", "stratum", "n_records", "n_groups", "n_conflicting",
          "conflict_rate", "change_vs_overall"])

    reduced = {k: round(v, 3) for k, v in axis_means.items()
               if v is not None and base_rate is not None and v < base_rate}

    # ---------------- generalizability limits --------------------------------
    unknown_anc = sum(1 for r in sp if r["population_ethnicity"] in ("NA", "UNKNOWN"))
    gen_rows = [
        dict(limit="ancestry unspecified or unknown", n=unknown_anc,
             denominator=len(sp), pct=round(100 * unknown_anc / len(sp), 1),
             consequence="ancestry-stratified generalisation is not supportable "
                         "for most records"),
        dict(limit="cohort size below 100", n=sum(1 for s in sizes if s < 100),
             denominator=len(sizes),
             pct=round(100 * sum(1 for s in sizes if s < 100) / max(1, len(sizes)), 1),
             consequence="small-sample findings are vulnerable to winner's curse"),
        dict(limit="no ClinPGx annotation above evidence level 2B",
             n=sum(1 for r in pgx if r["evidence_level"] in ("3", "4")),
             denominator=len(pgx),
             pct=round(100 * sum(1 for r in pgx if r["evidence_level"] in ("3", "4"))
                       / max(1, len(pgx)), 1),
             consequence="no annotation reaches the tier used for clinical "
                         "prescribing guidance"),
        dict(limit="patient-level genotype + outcome data unavailable",
             n="NA", denominator="NA", pct="NA",
             consequence="individual risk prediction is STRUCTURALLY not possible "
                         "here and is not attempted or claimed"),
    ]
    wtab("table_generalizability_limits.csv", gen_rows,
         ["limit", "n", "denominator", "pct", "consequence"])

    # ---------------- figures -------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(10.2, 3.8),
                             gridspec_kw={"width_ratios": [1, 1, 1.15]})
    a = anc.most_common()
    axes[0].bar([k if k not in ("NA",) else "not recorded" for k, _ in a],
                [v for _, v in a],
                color=[OKABE[3] if k in ("NA", "UNKNOWN") else OKABE[0] for k, _ in a],
                width=0.62)
    for i, (k, v) in enumerate(a):
        axes[0].text(i, v + 1, f"{v}\n{100*v/len(sp):.0f}%", ha="center", fontsize=7)
    axes[0].set_title("Reported ancestry")
    axes[0].set_ylabel("Study records")
    axes[0].tick_params(axis="x", rotation=30)
    for l in axes[0].get_xticklabels():
        l.set_ha("right")
    axes[0].grid(axis="x", visible=False)

    if sizes:
        axes[1].hist(sizes, bins=14, color=OKABE[0], edgecolor="white")
        axes[1].axvline(statistics.median(sizes), color=OKABE[3], linestyle="--",
                        label=f"median = {statistics.median(sizes):g}")
        axes[1].legend(fontsize=7.5)
    axes[1].set_xlabel("Reported cohort size (cases + controls)")
    axes[1].set_ylabel("Study records")
    axes[1].set_title(f"Cohort sizes (n = {len(sizes)} of {len(sp)} records)")

    ax_items = [(k, v) for k, v in axis_means.items() if v is not None]
    names = ["overall"] + [k.replace("_", "\n") for k, _ in ax_items]
    vals = [base_rate or 0] + [v for _, v in ax_items]
    cols = ["#999999"] + [OKABE[2] if v < (base_rate or 0) else OKABE[1]
                          for _, v in ax_items]
    axes[2].bar(names, vals, color=cols, width=0.6)
    axes[2].axhline(base_rate or 0, color="#555555", linewidth=0.8, linestyle=":")
    for i, v in enumerate(vals):
        axes[2].text(i, v + 0.012, f"{v:.2f}", ha="center", fontsize=7.5)
    axes[2].set_ylabel("Mean conflicting-direction rate")
    axes[2].set_title("H5: does stratification reduce conflict?")
    axes[2].grid(axis="x", visible=False)
    fig.suptitle("Between-study heterogeneity in methylphenidate pharmacogenomic "
                 "evidence (group level only)", fontsize=9.5)
    fig.savefig(FIG / "fig_pgx_evidence_matrix.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_pgx_evidence_matrix.png")

    summary = dict(
        study_records=len(sp),
        ancestry_distribution=dict(anc),
        ancestry_unknown_or_na=unknown_anc,
        design_distribution=dict(des),
        cohort_size_reported=len(sizes),
        cohort_size_median=(statistics.median(sizes) if sizes
                            else "NOT_EVALUABLE"),
        cohort_size_min=sizes[0] if sizes else "NOT_EVALUABLE",
        cohort_size_max=sizes[-1] if sizes else "NOT_EVALUABLE",
        base_conflict_rate=round(base_rate, 3) if base_rate is not None
        else "NOT_EVALUABLE",
        base_evaluable_groups=base_n,
        axis_mean_conflict_rates={k: (round(v, 3) if v is not None else "NOT_EVALUABLE")
                                  for k, v in axis_means.items()},
        axes_reducing_conflict=reduced,
        # Separated so that an axis which made disagreement WORSE is never
        # described as having reduced it: age_group sits at 1.0 against a base
        # of 0.833, which is an increase.
        axes_increasing_conflict={
            k: v for k, v in axis_means.items()
            if isinstance(v, float) and v > base_rate},
        axes_no_change={
            k: v for k, v in axis_means.items()
            if isinstance(v, float) and v == base_rate},
        individual_prediction="NOT_PERFORMED_STRUCTURALLY_IMPOSSIBLE")
    (TAB / "_phase12_summary.json").write_text(json.dumps(summary, indent=1),
                                               encoding="utf-8")
    print(f"\n  ancestry unknown/NA: {unknown_anc}/{len(sp)} "
          f"({100*unknown_anc/len(sp):.0f}%)")
    print(f"  base conflict rate = {summary['base_conflict_rate']} "
          f"over {base_n} evaluable groups")
    print(f"  axis means: {summary['axis_mean_conflict_rates']}")
    print(f"  axes reducing conflict: {reduced or 'NONE'}")


if __name__ == "__main__":
    main()
