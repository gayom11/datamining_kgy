"""Phase 7 - Exploratory analysis and visualisation.

Every number plotted here is written to a CSV in experiment/tables/ first, so
Phase 13 can check that figures and tables agree.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from plot_style import apply_style, annotate_n, OKABE, TRACK_COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PROC = ROOT / "data" / "processed"
INT = ROOT / "data" / "integrated"
FIG = ROOT / "experiment" / "figures"
TAB = ROOT / "experiment" / "tables"
for d in (FIG, TAB):
    d.mkdir(parents=True, exist_ok=True)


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


def fig_db_coverage(master):
    per_db = Counter(r["db_name"] for r in master)
    per_db_track = defaultdict(Counter)
    for r in master:
        per_db_track[r["db_name"]][r["track"]] += 1
    rows = []
    for db, n in per_db.most_common():
        tr = per_db_track[db]
        rows.append(dict(database=db, records=n, track_A=tr["A"], track_B=tr["B"],
                         track_C=tr["C"],
                         unique_pmids=len({r["pmid"] for r in master
                                           if r["db_name"] == db and r["pmid"] != "NA"})))
    wtab("table_db_coverage.csv", rows,
         ["database", "records", "track_A", "track_B", "track_C", "unique_pmids"])

    labels = [r["database"].split(" (")[0] for r in rows]
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    bottom = [0] * len(rows)
    for t in ("A", "B", "C"):
        vals = [r[f"track_{t}"] for r in rows]
        ax.bar(labels, vals, bottom=bottom, label=f"Track {t}",
               color=TRACK_COLORS[t], width=0.68)
        bottom = [b + v for b, v in zip(bottom, vals)]
    # Contributions span three orders of magnitude; a log axis keeps the small
    # but required sources legible instead of flattening them to zero.
    ax.set_yscale("log")
    ax.set_ylim(0.7, max(per_db.values()) * 3)
    for i, r in enumerate(rows):
        ax.text(i, r["records"] * 1.15, f"{r['records']:,}", ha="center", fontsize=7)
    ax.set_ylabel("Evidence records (log scale)")
    ax.set_title("Evidence records contributed per database, by collection track",
                 pad=18)
    ax.tick_params(axis="x", rotation=38)
    for lbl in ax.get_xticklabels():
        lbl.set_ha("right")
    # Placed below the axes so it cannot sit on top of the tallest bar label.
    ax.legend(title="Collection track", ncol=3, fontsize=7.5, title_fontsize=7.5,
              loc="upper center", bbox_to_anchor=(0.5, -0.32))
    ax.text(0.99, 1.005, f"n = {len(master):,} integrated evidence rows",
            transform=ax.transAxes, ha="right", va="bottom", fontsize=7,
            color="#444444")
    fig.savefig(FIG / "fig_database_coverage.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_database_coverage.png")
    return rows


def fig_missingness(assays, studies, pgxsp, disease):
    checks = [
        ("Assay: organism/condition stated", assays,
         lambda r: r["condition_status"] != "CONDITION_UNKNOWN"),
        ("Assay: activity value present", assays,
         lambda r: r["activity_value"] != "NA"),
        ("Literature: abstract present", studies, lambda r: r["has_abstract"] == "True"),
        ("Literature: sample size in abstract", studies,
         lambda r: r["sample_size"] != "NOT_REPORTED_IN_ABSTRACT"),
        ("Literature: DOI present", studies, lambda r: r["doi"] != "NA"),
        ("PGx study: cohort size reported", pgxsp,
         lambda r: r["n_subjects"] != "NOT_REPORTED_IN_SOURCE"),
        ("PGx study: ancestry specified", pgxsp,
         lambda r: r["population_ethnicity"] not in ("NA", "UNKNOWN")),
        ("PGx study: p-value reported", pgxsp,
         lambda r: r["pvalue"] != "NOT_REPORTED_IN_SOURCE"),
        ("Disease evidence: score present", disease,
         lambda r: r["association_score"] not in ("", "NA")),
    ]
    rows = []
    for label, data, pred in checks:
        n = len(data)
        present = sum(1 for r in data if pred(r))
        rows.append(dict(field=label, n_total=n, n_present=present,
                         n_missing=n - present,
                         pct_present=round(100 * present / n, 1) if n else 0))
    wtab("table_missingness.csv", rows,
         ["field", "n_total", "n_present", "n_missing", "pct_present"])

    rows_s = sorted(rows, key=lambda r: r["pct_present"])
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    y = range(len(rows_s))
    ax.barh(list(y), [r["pct_present"] for r in rows_s], color=OKABE[0], height=0.6)
    ax.barh(list(y), [100 - r["pct_present"] for r in rows_s],
            left=[r["pct_present"] for r in rows_s], color="#DDDDDD", height=0.6)
    ax.set_yticks(list(y))
    ax.set_yticklabels([r["field"] for r in rows_s])
    for i, r in enumerate(rows_s):
        ax.text(min(r["pct_present"] + 1.5, 86), i,
                f"{r['pct_present']:.0f}%  ({r['n_present']:,}/{r['n_total']:,})",
                va="center", fontsize=7.2)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Percent of records where the field is actually reported")
    ax.set_title("Field completeness by source (missing values are never imputed)")
    ax.grid(axis="y", visible=False)
    fig.savefig(FIG / "fig_missingness.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_missingness.png")
    return rows


def fig_publication_trend(studies):
    by_year = Counter()
    by_year_focus = defaultdict(Counter)
    uniq = {}
    for s in studies:
        uniq.setdefault(s["pmid"], s)
    for s in uniq.values():
        y = s["pub_year"]
        if not y.isdigit():
            continue
        by_year[int(y)] += 1
        by_year_focus[int(y)][s["study_focus"]] += 1
    years = sorted(by_year)
    rows = [dict(pub_year=y, n_publications=by_year[y],
                 **{f"focus_{k}": by_year_focus[y][k] for k in
                    ("adverse_event", "pharmacogenomics", "drug_interaction",
                     "mechanism", "pk")})
            for y in years]
    wtab("table_publication_trend.csv", rows,
         ["pub_year", "n_publications", "focus_adverse_event",
          "focus_pharmacogenomics", "focus_drug_interaction", "focus_mechanism",
          "focus_pk"])

    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    foci = ["adverse_event", "pharmacogenomics", "drug_interaction", "mechanism", "pk"]
    bottom = [0] * len(years)
    for i, f in enumerate(foci):
        vals = [by_year_focus[y][f] for y in years]
        ax.bar(years, vals, bottom=bottom, color=OKABE[i], width=0.85,
               label=f.replace("_", " "))
        bottom = [b + v for b, v in zip(bottom, vals)]
    ax.set_xlabel("Publication year")
    ax.set_ylabel("Unique PubMed records")
    ax.set_title("Retrieved methylphenidate literature by year and research focus")
    ax.legend(ncol=3, fontsize=7.5)
    annotate_n(ax, len(uniq), "unique PMIDs")
    fig.savefig(FIG / "fig_publication_trend.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_publication_trend.png")
    return rows, len(uniq)


def fig_evidence_type(disease, master):
    et = Counter(r["evidence_type"] for r in disease)
    pc = Counter(r["publication_class"] for r in master)
    rows = ([dict(category="disease_evidence_type", value=k, count=v)
             for k, v in et.most_common()]
            + [dict(category="publication_class", value=k, count=v)
               for k, v in pc.most_common()])
    wtab("table_evidence_types.csv", rows, ["category", "value", "count"])

    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.3))
    k1 = et.most_common()
    axes[0].barh([k for k, _ in k1][::-1], [v for _, v in k1][::-1], color=OKABE[1])
    axes[0].set_title("Track B: Open Targets evidence type")
    axes[0].set_xlabel("Association records")
    for i, (k, v) in enumerate(k1[::-1]):
        axes[0].text(v, i, f" {v:,}", va="center", fontsize=7)
    k2 = pc.most_common()
    axes[1].barh([k for k, _ in k2][::-1], [v for _, v in k2][::-1], color=OKABE[2])
    axes[1].set_title("All tracks: publication class")
    axes[1].set_xlabel("Evidence rows")
    for i, (k, v) in enumerate(k2[::-1]):
        axes[1].text(v, i, f" {v:,}", va="center", fontsize=7)
    for a in axes:
        a.grid(axis="y", visible=False)
    fig.suptitle("Evidence is counted by type, not pooled into a single score", fontsize=9)
    fig.savefig(FIG / "fig_evidence_types.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_evidence_types.png")
    return rows


def fig_integration(mapping, counts):
    st = Counter(f"{r['entity_type']}|{r['mapping_status']}" for r in mapping)
    types = sorted({r["entity_type"] for r in mapping})
    rows = [dict(entity_type=t, matched=st[f"{t}|MATCHED"],
                 unmatched=st[f"{t}|UNMATCHED"],
                 match_rate=round(100 * st[f"{t}|MATCHED"] /
                                  max(1, st[f"{t}|MATCHED"] + st[f"{t}|UNMATCHED"]), 1))
            for t in types]
    wtab("table_identifier_mapping.csv", rows,
         ["entity_type", "matched", "unmatched", "match_rate"])

    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.4),
                             gridspec_kw={"width_ratios": [1.35, 1]})
    x = range(len(types))
    axes[0].bar([i - 0.19 for i in x], [r["matched"] for r in rows], width=0.38,
                label="MATCHED", color=OKABE[2])
    axes[0].bar([i + 0.19 for i in x], [r["unmatched"] for r in rows], width=0.38,
                label="UNMATCHED (kept, not merged)", color=OKABE[3])
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(types, rotation=20, ha="right")
    axes[0].set_ylabel("Mapping rows")
    axes[0].set_title("Cross-database identifier mapping outcome")
    axes[0].legend(fontsize=7.5)

    a, b = counts["track_a_genes"], counts["track_b_genes"]
    shared = len(counts["shared_genes"])
    axes[1].bar(["Track A\n(compound-anchored)", "Track B\n(disease-anchored)", "Shared"],
                [a, b, shared], color=[TRACK_COLORS["A"], TRACK_COLORS["B"], OKABE[3]])
    for i, v in enumerate([a, b, shared]):
        axes[1].text(i, v + b * 0.02, str(v), ha="center", fontsize=8)
    axes[1].set_ylabel("Unique gene symbols")
    axes[1].set_title(f"Track overlap: Jaccard = {counts['jaccard']:.4f}")
    axes[1].grid(axis="x", visible=False)
    fig.savefig(FIG / "fig_integration_overlap.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_integration_overlap.png")
    return rows


def main():
    apply_style()
    print("Phase 7 - exploratory analysis and visualisation")
    master = load(INT / "evidence_master.csv")
    mapping = load(INT / "entity_mapping.csv")
    counts = json.loads((INT / "_phase6_counts.json").read_text(encoding="utf-8"))
    assays = load(PROC / "assay_evidence.csv")
    studies = load(PROC / "study_metadata.csv")
    pgxsp = load(PROC / "pgx_study_parameters.csv")
    disease = load(PROC / "disease_evidence.csv")

    cov = fig_db_coverage(master)
    miss = fig_missingness(assays, studies, pgxsp, disease)
    trend, n_uniq = fig_publication_trend(studies)
    etypes = fig_evidence_type(disease, master)
    integ = fig_integration(mapping, counts)

    summary = dict(databases_in_master=len(cov), evidence_rows=len(master),
                   unique_pmids_literature=n_uniq,
                   figures=["fig_database_coverage.png", "fig_missingness.png",
                            "fig_publication_trend.png", "fig_evidence_types.png",
                            "fig_integration_overlap.png"],
                   tables=["table_db_coverage.csv", "table_missingness.csv",
                           "table_publication_trend.csv", "table_evidence_types.csv",
                           "table_identifier_mapping.csv"])
    (TAB / "_phase7_summary.json").write_text(json.dumps(summary, indent=1),
                                              encoding="utf-8")
    print(f"\n  {len(cov)} databases, {len(master):,} evidence rows, "
          f"{n_uniq:,} unique PMIDs")


if __name__ == "__main__":
    main()
