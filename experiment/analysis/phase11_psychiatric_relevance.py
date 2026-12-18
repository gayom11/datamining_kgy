"""Phase 11 - Psychiatric relevance analysis (Bonus B01).

Being an ADHD medication is NOT a finding. This phase only reports relations
that a database actually records, with the evidence type that produced them,
and it separates the ADHD-associated gene set from the compound's own targets.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
from plot_style import apply_style, OKABE, TRACK_COLORS  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

PROC = ROOT / "data" / "processed"
FIG = ROOT / "experiment" / "figures"
TAB = ROOT / "experiment" / "tables"

PSYCH = {
    "MONDO_0007743": "ADHD",
    "MONDO_0005302": "ADHD (inattentive)",
    "MONDO_0005090": "schizophrenia",
    "MONDO_0002009": "major depressive disorder",
    "MONDO_0005260": "anxiety disorder",
    "EFO_0004352": "Tourette syndrome",
}
NEURO = {"MONDO_0005027": "epilepsy", "MONDO_0004975": "Alzheimer disease",
         "MONDO_0005071": "nervous system disorder"}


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


def main():
    apply_style()
    print("Phase 11 - psychiatric relevance (Bonus B01)")
    disease = load(PROC / "disease_evidence.csv")
    proteins = load(PROC / "protein_annotations.csv")
    pgxsp = load(PROC / "pgx_study_parameters.csv")
    pathways = load(PROC / "pathway_annotations.csv")

    mph_targets = {p["gene_symbol"] for p in proteins if p["gene_symbol"]}

    # --- evidence-type composition per psychiatric disease -------------------
    rows = []
    gene_sets = {}
    for did, label in {**PSYCH, **NEURO}.items():
        sub = [d for d in disease if d["disease_id"] == did
               and d["anchor_direction"] == "DISEASE_TO_TARGET"]
        if not sub:
            continue
        genes = {d["gene_symbol"] for d in sub if d["gene_symbol"]}
        gene_sets[label] = genes
        et = Counter(d["evidence_type"] for d in sub)
        overlap = genes & mph_targets
        rows.append(dict(
            disease_id=did, disease_name=label,
            category="psychiatric" if did in PSYCH else "neurological",
            n_genes=len(genes), n_evidence_rows=len(sub),
            genetic_association=et["genetic_association"], literature=et["literature"],
            animal_model=et["animal_model"], known_drug=et["known_drug"],
            rna_expression=et["rna_expression"], pathway=et["pathway"],
            somatic_mutation=et["somatic_mutation"],
            overlap_with_mph_targets=";".join(sorted(overlap)) or "NONE",
            n_overlap=len(overlap)))
    rows.sort(key=lambda r: -r["n_genes"])
    wtab("table_psychiatric_evidence.csv", rows,
         ["disease_id", "disease_name", "category", "n_genes", "n_evidence_rows",
          "genetic_association", "literature", "animal_model", "known_drug",
          "rna_expression", "pathway", "somatic_mutation",
          "overlap_with_mph_targets", "n_overlap"])

    # --- which evidence types actually connect MPH targets to psychiatry -----
    tgt_rows = []
    for d in disease:
        if d["gene_symbol"] in mph_targets and d["disease_id"] in {**PSYCH, **NEURO}:
            tgt_rows.append(dict(
                gene_symbol=d["gene_symbol"],
                disease_name={**PSYCH, **NEURO}[d["disease_id"]],
                disease_id=d["disease_id"], evidence_type=d["evidence_type"],
                datatype_score=d["datatype_score"],
                association_score=d["association_score"],
                anchor_direction=d["anchor_direction"],
                curation_status=d["curation_status"],
                score_caveat="aggregate evidence score, NOT an effect size",
                db_name=d["db_name"], record_id=d["record_id"],
                source_url=d["source_url"], retrieved=d["retrieved"]))
    wtab("table_mph_target_psychiatric_links.csv", tgt_rows,
         ["gene_symbol", "disease_name", "disease_id", "evidence_type",
          "datatype_score", "association_score", "anchor_direction",
          "curation_status", "score_caveat", "db_name", "record_id",
          "source_url", "retrieved"])

    # --- ADHD pharmacogenomic study evidence (not just "it treats ADHD") -----
    adhd_genes = gene_sets.get("ADHD", set())
    pgx_genes = Counter()
    for r in pgxsp:
        for g in (r["gene_symbol"] or "").split(";"):
            if g:
                pgx_genes[g] += 1
    pgx_in_adhd = {g: n for g, n in pgx_genes.items() if g in adhd_genes}
    pgx_rows = [dict(gene=g, pgx_study_records=n,
                     in_adhd_gene_set=str(g in adhd_genes),
                     is_mph_target=str(g in mph_targets),
                     n_significant=sum(1 for r in pgxsp
                                       if g in (r["gene_symbol"] or "")
                                       and r["significance"] == "yes"),
                     n_null=sum(1 for r in pgxsp if g in (r["gene_symbol"] or "")
                                and r["significance"] == "no"))
                for g, n in pgx_genes.most_common()]
    wtab("table_adhd_pgx_genes.csv", pgx_rows,
         ["gene", "pgx_study_records", "in_adhd_gene_set", "is_mph_target",
          "n_significant", "n_null"])

    # --- figure ---------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.3),
                             gridspec_kw={"width_ratios": [1.25, 1]})
    plot = rows[:9][::-1]
    types = ["genetic_association", "literature", "animal_model", "rna_expression",
             "known_drug", "pathway"]
    left = [0] * len(plot)
    for i, t in enumerate(types):
        vals = [r[t] for r in plot]
        axes[0].barh([r["disease_name"] for r in plot], vals, left=left,
                     color=OKABE[i], height=0.64, label=t.replace("_", " "))
        left = [a + b for a, b in zip(left, vals)]
    for i, r in enumerate(plot):
        axes[0].text(left[i] + 1, i, f"{r['n_genes']} genes", va="center", fontsize=7)
    axes[0].set_xlabel("Open Targets association records by evidence type")
    axes[0].set_title("Evidence composition differs by disorder")
    axes[0].legend(fontsize=6.8, ncol=2, loc="lower right")
    axes[0].grid(axis="y", visible=False)

    top = [r for r in pgx_rows if r["pgx_study_records"] >= 2][:12][::-1]
    axes[1].barh([r["gene"] for r in top], [r["n_significant"] for r in top],
                 color=OKABE[2], height=0.6, label="significant")
    axes[1].barh([r["gene"] for r in top], [r["n_null"] for r in top],
                 left=[r["n_significant"] for r in top], color=OKABE[3],
                 height=0.6, label="non-significant")
    for i, r in enumerate(top):
        mark = " *" if r["is_mph_target"] == "True" else ""
        axes[1].text(r["n_significant"] + r["n_null"] + 0.2, i,
                     f"{r['pgx_study_records']}{mark}", va="center", fontsize=7)
    axes[1].set_xlabel("ClinPGx study records for methylphenidate")
    axes[1].set_title("Pharmacogenomic study counts per gene\n(* = methylphenidate target)",
                      fontsize=9)
    axes[1].legend(fontsize=7)
    axes[1].grid(axis="y", visible=False)
    fig.suptitle("Psychiatric relevance is assessed from recorded relations, "
                 "not from the drug's indication", fontsize=9.5)
    fig.savefig(FIG / "fig_disease_association.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_disease_association.png")

    summary = dict(diseases=len(rows), mph_targets=sorted(mph_targets),
                   adhd_gene_set_size=len(adhd_genes),
                   mph_target_psychiatric_links=len(tgt_rows),
                   pgx_genes_total=len(pgx_genes),
                   pgx_genes_in_adhd_set=len(pgx_in_adhd),
                   pgx_genes_that_are_targets=sorted(set(pgx_genes) & mph_targets),
                   note="an indication alone is not treated as evidence")
    (TAB / "_phase11_summary.json").write_text(json.dumps(summary, indent=1),
                                               encoding="utf-8")
    print(f"\n  MPH targets: {sorted(mph_targets)}")
    print(f"  MPH-target x psychiatric/neuro links: {len(tgt_rows)}")
    print(f"  PGx genes: {len(pgx_genes)}  of which in ADHD gene set: {len(pgx_in_adhd)}")
    print(f"  PGx genes that are also MPH targets: "
          f"{sorted(set(pgx_genes) & mph_targets)}")


if __name__ == "__main__":
    main()
