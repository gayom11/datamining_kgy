"""Phase 9 - Review of ALREADY-PUBLISHED interaction and safety evidence.

Scope boundary: this phase evaluates how well official labelling is backed by
primary literature. It does NOT search for new combinations, rank combinations
by hazard, or assert synergy. Requirement R04 stays REQUIRES_CLARIFICATION and
is NOT marked satisfied by the analysis performed here.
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
FIG = ROOT / "experiment" / "figures"
TAB = ROOT / "experiment" / "tables"

# Topic -> terms used to look for supporting PRIMARY literature in the corpus.
TOPIC_LIT_TERMS = {
    "maoi_interaction": ["monoamine oxidase", "maoi", "tranylcypromine", "phenelzine"],
    "seizure": ["seizure", "convulsion", "epilep"],
    "tics": ["tic ", "tics", "tourette"],
    "psychiatric": ["psychosis", "psychotic", "mania", "hallucinat"],
    "priapism": ["priapism"],
    "peripheral_vasculopathy": ["raynaud", "vasculopathy", "peripheral vascular"],
    "cardiovascular": ["blood pressure", "heart rate", "cardiovascular",
                       "sudden death", "tachycardia", "hypertension"],
    "abuse_dependence": ["abuse", "dependence", "misuse", "diversion"],
    "growth_suppression": ["growth", "height", "weight gain"],
    "cyp_interaction": ["cyp", "cytochrome"],
    "anticoagulant_interaction": ["warfarin", "coumarin", "anticoagulant"],
    "anticonvulsant_interaction": ["phenytoin", "phenobarbital", "primidone",
                                   "anticonvulsant", "antiepileptic"],
}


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
    print("Phase 9 - existing interaction and safety evidence review")
    labels = load(PROC / "clinical_safety_evidence.csv")
    studies = load(PROC / "study_metadata.csv")
    faers = load(PROC / "faers_aggregate.csv")

    # Index the literature corpus by title text (abstracts are not stored).
    lit_by_pmid = {}
    for s in studies:
        lit_by_pmid.setdefault(s["pmid"], s)
    primary = [s for s in lit_by_pmid.values() if s["publication_class"] == "PRIMARY"]
    review = [s for s in lit_by_pmid.values() if s["publication_class"] == "REVIEW"]
    print(f"  literature corpus: {len(lit_by_pmid)} unique PMIDs "
          f"({len(primary)} PRIMARY / {len(review)} REVIEW)")

    # --- which label topics appear, and in how many distinct products --------
    topic_products = defaultdict(set)
    topic_sections = defaultdict(set)
    for l in labels:
        for t in l["topic"].split(";"):
            if t and t != "general":
                topic_products[t].add(l["setid"])
                topic_sections[t].add(l["section_name"])

    rows = []
    for topic in sorted(set(topic_products) | set(TOPIC_LIT_TERMS)):
        terms = TOPIC_LIT_TERMS.get(topic, [])
        matched_primary, matched_review = [], []
        for s in lit_by_pmid.values():
            title = s["title"].lower()
            if any(t in title for t in terms):
                (matched_primary if s["publication_class"] == "PRIMARY"
                 else matched_review).append(s["pmid"])
        n_prod = len(topic_products.get(topic, ()))
        # Directness is assigned from what was actually found, not assumed.
        if n_prod and matched_primary:
            directness = "DIRECT"
        elif n_prod and matched_review:
            directness = "INDIRECT"
        elif n_prod:
            directness = "LABEL_ONLY_NO_PRIMARY_IN_CORPUS"
        else:
            directness = "NOT_IN_LABEL"
        rows.append(dict(
            topic=topic,
            label_products=n_prod,
            label_sections=";".join(sorted(topic_sections.get(topic, ()))) or "NA",
            primary_pmids=len(matched_primary),
            review_pmids=len(matched_review),
            example_primary_pmid=";".join(sorted(matched_primary)[:3]) or "NA",
            evidence_directness=directness,
            search_terms=";".join(terms) or "NA",
            caveat="title-level term match; absence of a match is NOT absence of evidence"))
    rows.sort(key=lambda r: (-r["label_products"], -r["primary_pmids"]))
    wtab("table_safety_evidence.csv", rows,
         ["topic", "label_products", "label_sections", "primary_pmids",
          "review_pmids", "example_primary_pmid", "evidence_directness",
          "search_terms", "caveat"])

    # --- counterexamples and limitations, recorded explicitly ----------------
    limits = []
    for r in rows:
        if r["evidence_directness"] == "LABEL_ONLY_NO_PRIMARY_IN_CORPUS":
            limits.append(dict(
                finding_type="LABEL_WITHOUT_PRIMARY_IN_CORPUS", topic=r["topic"],
                detail=(f"{r['label_products']} product label(s) carry this topic but "
                        "no PRIMARY publication in the retrieved corpus matched the "
                        "search terms at title level"),
                interpretation=("This does NOT show the label is unsupported. The "
                                "corpus is title-matched and query-bounded; labels "
                                "also cite data not indexed by these queries.")))
        if r["evidence_directness"] == "NOT_IN_LABEL" and r["primary_pmids"] > 0:
            limits.append(dict(
                finding_type="LITERATURE_WITHOUT_LABEL_TOPIC", topic=r["topic"],
                detail=f"{r['primary_pmids']} PRIMARY publications matched but the "
                       "topic was not detected in the retrieved label sections",
                interpretation=("Label section coverage here is limited to 12 SPL "
                                "records; absence is a sampling limit, not evidence "
                                "of absence.")))
    limits.append(dict(
        finding_type="REQUIREMENT_STATUS", topic="R04",
        detail="Requirement R04 ('final combination and why interaction is high') "
               "is NOT satisfied by this phase.",
        interpretation="The safety scope excludes ranking or proposing combinations. "
                       "This review evaluates published evidence only. R04 remains "
                       "REQUIRES_CLARIFICATION pending the instructor's decision."))
    limits.append(dict(
        finding_type="FAERS_INTERPRETATION", topic="faers",
        detail=f"{len(faers)} aggregate FAERS rows collected.",
        interpretation="Report counts are NOT incidence rates and are subject to "
                       "reporting bias, duplicate reports and no denominator. They "
                       "are never linked to genotype data."))
    wtab("table_safety_limitations.csv", limits,
         ["finding_type", "topic", "detail", "interpretation"])

    # --- figure ---------------------------------------------------------------
    plotted = [r for r in rows if r["label_products"] or r["primary_pmids"]]
    plotted = sorted(plotted, key=lambda r: r["primary_pmids"])
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.4),
                             gridspec_kw={"width_ratios": [1, 1]})
    names = [r["topic"].replace("_", " ") for r in plotted]
    axes[0].barh(names, [r["label_products"] for r in plotted], color=OKABE[0],
                 height=0.62)
    axes[0].set_xlabel("Distinct product labels carrying the topic")
    axes[0].set_title("Official labelling (DailyMed SPL)")
    for i, r in enumerate(plotted):
        axes[0].text(r["label_products"] + 0.08, i, str(r["label_products"]),
                     va="center", fontsize=7)
    axes[1].barh(names, [r["primary_pmids"] for r in plotted], color=OKABE[2],
                 height=0.62, label="PRIMARY")
    axes[1].barh(names, [r["review_pmids"] for r in plotted],
                 left=[r["primary_pmids"] for r in plotted], color=OKABE[1],
                 height=0.62, label="REVIEW")
    axes[1].set_xlabel("Matching publications in the retrieved corpus")
    axes[1].set_title("Supporting literature found (title-level match)")
    axes[1].legend(fontsize=7.5)
    axes[1].set_yticklabels([])
    for a in axes:
        a.grid(axis="y", visible=False)
    fig.suptitle("Label statements vs. retrievable primary literature\n"
                 "No combination is ranked or proposed; published evidence only",
                 fontsize=9.5)
    fig.savefig(FIG / "fig_clinical_safety_evidence.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_clinical_safety_evidence.png")

    # --- FAERS descriptive figure --------------------------------------------
    pt = [r for r in faers if r["aggregation"] == "reaction_pt"][:15]
    if pt:
        fig2, ax = plt.subplots(figsize=(7.0, 4.2))
        pt_sorted = sorted(pt, key=lambda r: int(r["report_count"]))
        ax.barh([r["term"][:34].title() for r in pt_sorted],
                [int(r["report_count"]) for r in pt_sorted], color=OKABE[4],
                height=0.64)
        for i, r in enumerate(pt_sorted):
            ax.text(int(r["report_count"]) * 1.01, i, f"{int(r['report_count']):,}",
                    va="center", fontsize=7)
        ax.set_xlabel("FAERS report count (NOT an incidence rate)")
        ax.set_title("Most frequently reported MedDRA terms, openFDA FAERS\n"
                     "Spontaneous reports: no denominator, subject to reporting bias",
                     fontsize=9.5)
        ax.grid(axis="y", visible=False)
        fig2.savefig(FIG / "fig_faers_reported_terms.png")
        plt.close(fig2)
        print("  -> experiment/figures/fig_faers_reported_terms.png")

    dcount = Counter(r["evidence_directness"] for r in rows)
    summary = dict(topics=len(rows), directness=dict(dcount),
                   unique_pmids=len(lit_by_pmid), primary=len(primary),
                   review=len(review), limitations_recorded=len(limits),
                   r04_status="REQUIRES_CLARIFICATION_NOT_SATISFIED")
    (TAB / "_phase9_summary.json").write_text(json.dumps(summary, indent=1),
                                              encoding="utf-8")
    print(f"\n  directness: {dict(dcount)}")
    print(f"  limitations recorded: {len(limits)}   R04: NOT satisfied")


if __name__ == "__main__":
    main()
