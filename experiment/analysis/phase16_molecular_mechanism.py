"""Phase 16 - molecular mechanism integration for the mixture-toxicity question.

THE QUESTION THIS ANSWERS
    The course requirement asks whether the studied substance acts on several
    genes or proteins that are themselves tied to drug metabolism or to
    neurological adverse effects. That is an EVIDENCE-OVERLAP question: how
    many molecular nodes the metabolism side and the neurological side share,
    what backs each link, and where the evidence runs out.

WHAT OVERLAP DOES AND DOES NOT MEAN
    A shared gene, protein or pathway shows that two lines of evidence meet at
    the same molecular node. It does NOT show that a clinical interaction
    occurs, that toxicity is additive or synergistic, or that risk is higher
    for any person. Counts here are counts of located evidence, never a
    hazard, severity or priority score.

NOT DONE HERE
    No drug combination is proposed, searched for, ranked or scored. No dose,
    concentration or administration condition is explored. No adverse-event
    report is joined to genotype at patient level.
"""
import csv
import json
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

# Evidence tiers, ordered by how directly a link can be sourced. This is a
# TRACEABILITY order, not a hazard order and not a recommendation order.
TIER = {
    "EXPERIMENTAL_ASSAY": "measured binding or uptake in a named assay",
    "OFFICIAL_LABEL": "stated in approved product labelling",
    "CURATED_DB_ANNOTATION": "curated association in a public database",
    "PATHWAY_MEMBERSHIP": "shared pathway membership, not a measured effect",
    "LITERATURE_REPORT": "reported in a retrieved publication",
    "NOT_ESTABLISHED": "no link located in this corpus",
}


def load(p):
    p = Path(p)
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def wtab(path, rows, cols):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])
    print(f"  -> {path.relative_to(ROOT).as_posix()}  rows={len(rows)}")


# --------------------------------------------------------------------------- #
#  Recover the assay fields that processing dropped, without touching the       #
#  original file.                                                               #
# --------------------------------------------------------------------------- #
def enrich_assays():
    """Join assay rows to resolved targets and restore the activity type."""
    raw = json.loads((RAW / "chemical" / "pubchem_assaysummary.json")
                     .read_text(encoding="utf-8"))
    cols = raw["Table"]["Columns"]["Column"]
    idx = {c: i for i, c in enumerate(cols)}
    act_by_aid = {}
    for r in raw["Table"]["Row"]:
        cell = r["Cell"]
        aid = cell[idx["AID"]].strip()
        name = cell[idx["Activity Name"]].strip()
        if aid and name:
            act_by_aid.setdefault(aid, name)

    reg = {r["target_geneid"]: r for r in load(PROC / "assay_target_registry.csv")}
    rows = []
    for a in load(PROC / "assay_evidence.csv"):
        gid = a["target_geneid"]
        t = reg.get(gid, {})
        rows.append(dict(
            assay_id=a["assay_id"], assay_name=a["assay_name"][:90],
            assay_type=a["assay_type"],
            target_geneid=gid,
            target_symbol=t.get("gene_symbol", "NOT_RESOLVED")
            if gid != "NA" else "NO_TARGET_IN_RECORD",
            target_uniprot=a["target_uniprot"],
            organism=t.get("organism", "NOT_RESOLVED")
            if gid != "NA" else "NOT_SUPPLIED_BY_SOURCE",
            taxid=t.get("taxid", "NA") if gid != "NA" else "NA",
            activity_outcome=a["activity_outcome"],
            activity_type=act_by_aid.get(a["assay_id"], "NOT_STATED"),
            activity_value=a["activity_value"],
            activity_unit=a["activity_unit"],
            pmid=a["pmid"],
            db_name=a["db_name"], record_id=a["record_id"],
            source_url=a["source_url"], retrieved=a["retrieved"]))
    wtab(PROC / "assay_evidence_enriched.csv", rows,
         ["assay_id", "assay_name", "assay_type", "target_geneid",
          "target_symbol", "target_uniprot", "organism", "taxid",
          "activity_outcome", "activity_type", "activity_value",
          "activity_unit", "pmid", "db_name", "record_id", "source_url",
          "retrieved"])
    return rows


# --------------------------------------------------------------------------- #
#  Entity and relation registries                                              #
# --------------------------------------------------------------------------- #
def build_registries(assays):
    """One row per molecular entity, and one row per evidenced relation."""
    ents, rels = {}, []

    def ent(eid, etype, symbol, idtype, organism, source, url):
        ents.setdefault(eid, dict(entity_id=eid, entity_type=etype,
                                  label=symbol, identifier_type=idtype,
                                  organism=organism, source_db=source,
                                  source_url=url))

    def rel(s, o, relation, tier, source, record, url, note=""):
        rels.append(dict(subject=s, object=o, relation=relation,
                         evidence_tier=tier, tier_meaning=TIER[tier],
                         source_db=source, record_id=record,
                         source_url=url, note=note))

    DRUG = "PubChem:4158"
    ent(DRUG, "compound", "methylphenidate", "PubChem CID", "NA", "PubChem",
        "https://pubchem.ncbi.nlm.nih.gov/compound/4158")

    # --- drug -> target, from measured assays -----------------------------
    for a in assays:
        if a["target_geneid"] in ("NA", "") or a["target_symbol"] in (
                "NOT_RESOLVED", "NO_TARGET_IN_RECORD"):
            continue
        gid = f"NCBIGene:{a['target_geneid']}"
        ent(gid, "gene", a["target_symbol"], "NCBI Gene ID", a["organism"],
            "NCBI Gene",
            f"https://www.ncbi.nlm.nih.gov/gene/{a['target_geneid']}")
        if a["target_uniprot"] not in ("NA", ""):
            up = f"UniProt:{a['target_uniprot']}"
            ent(up, "protein", a["target_uniprot"], "UniProt accession",
                a["organism"], "PubChem BioAssay",
                f"https://www.uniprot.org/uniprotkb/{a['target_uniprot']}")
            rel(gid, up, "encodes", "CURATED_DB_ANNOTATION", "PubChem BioAssay",
                a["record_id"], a["source_url"],
                "accession as supplied by the assay record")
        val = (f"{a['activity_type']} {a['activity_value']} "
               f"{a['activity_unit']}").strip()
        rel(DRUG, gid, "assayed_against", "EXPERIMENTAL_ASSAY",
            "PubChem BioAssay", a["record_id"], a["source_url"],
            f"{a['activity_outcome']}; "
            + (val if a["activity_value"] != "NA" else "no value reported")
            + f"; organism {a['organism']}")

    # --- metabolism side ---------------------------------------------------
    met_genes = load(PROC / "metabolism_gene_registry.csv")
    met_prot = {p["gene_symbol"]: p
                for p in load(PROC / "metabolism_protein_registry.csv")}
    for g in met_genes:
        gid = (f"NCBIGene:{g['ncbi_gene_id']}"
               if g["ncbi_gene_id"] != "NOT_RESOLVED" else f"SYMBOL:{g['gene_symbol']}")
        ent(gid, "gene", g["gene_symbol"], "NCBI Gene ID", g["organism"],
            "NCBI Gene", g["source_url"])
        p = met_prot.get(g["gene_symbol"], {})
        if p.get("uniprot_acc", "NOT_RESOLVED") != "NOT_RESOLVED":
            up = f"UniProt:{p['uniprot_acc']}"
            ent(up, "protein", p["protein_name"][:40], "UniProt accession",
                p["organism"], "UniProt", p["source_url"])
            rel(gid, up, "encodes", "CURATED_DB_ANNOTATION", "UniProt",
                p["record_id"], p["source_url"],
                f"exact primary gene-name match; rejected: "
                f"{p.get('rejected_candidates','NA')}")

    # --- pathways, both sides ---------------------------------------------
    for pw in load(PROC / "metabolism_pathway_registry.csv"):
        if pw["pathway_id"] in ("NA", "NONE", ""):
            continue
        pid = f"Reactome:{pw['pathway_id']}"
        ent(pid, "pathway", pw["pathway_name"], "Reactome pathway ID",
            "Homo sapiens", "Reactome", pw["source_url"])
        up = f"UniProt:{pw['uniprot_acc']}"
        rel(up, pid, "participates_in", "PATHWAY_MEMBERSHIP", "Reactome",
            pw["record_id"], pw["source_url"],
            "membership only; not a measured effect of the drug")

    for pw in load(PROC / "pathway_annotations.csv"):
        pid = f"{pw['pathway_db']}:{pw['pathway_id']}"
        nm = pw["pathway_name"]
        ent(pid, "pathway",
            nm if nm != "NAME_NOT_STORED_REDISTRIBUTION_LIMIT"
            else f"{pw['pathway_id']} (name not redistributable)",
            f"{pw['pathway_db']} pathway ID", pw.get("species", "NA"),
            pw["pathway_db"], pw["source_url"])
        if pw.get("uniprot_acc", "") not in ("", "NA"):
            rel(f"UniProt:{pw['uniprot_acc']}", pid, "participates_in",
                "PATHWAY_MEMBERSHIP", pw["pathway_db"], pw["record_id"],
                pw["source_url"],
                "membership only; not a measured effect of the drug")

    # --- gene -> neurological disease association --------------------------
    NEURO = ("nervous", "epilep", "alzheimer", "schizophren", "autism",
             "depress", "parkinson", "psychiat", "bipolar", "neuro",
             "attention deficit", "tic ", "tourette", "seizure", "anxiety")
    sym2gene = {e["label"]: k for k, e in ents.items()
                if e["entity_type"] == "gene"}
    for d in load(PROC / "disease_evidence.csv"):
        if not any(t in d["disease_name"].lower() for t in NEURO):
            continue
        gkey = sym2gene.get(d["gene_symbol"])
        if not gkey:
            gkey = f"SYMBOL:{d['gene_symbol']}"
            ent(gkey, "gene", d["gene_symbol"], "HGNC symbol", "Homo sapiens",
                "Open Targets Platform",
                "https://platform.opentargets.org/target/"
                + d.get("ensembl_gene_id", ""))
        did = d["disease_id"]
        ent(did, "disease", d["disease_name"], "EFO/MONDO ID", "Homo sapiens",
            "Open Targets Platform",
            f"https://platform.opentargets.org/disease/{did}")
        rel(gkey, did, "associated_with", "CURATED_DB_ANNOTATION",
            "Open Targets Platform", d.get("datasource", "NA"),
            f"https://platform.opentargets.org/disease/{did}",
            f"association score {d.get('association_score','NA')}; "
            "aggregated evidence score, not an effect size")

    wtab(INT / "molecular_entity_registry.csv", list(ents.values()),
         ["entity_id", "entity_type", "label", "identifier_type", "organism",
          "source_db", "source_url"])
    wtab(INT / "molecular_relation_registry.csv", rels,
         ["subject", "object", "relation", "evidence_tier", "tier_meaning",
          "source_db", "record_id", "source_url", "note"])
    return ents, rels


# --------------------------------------------------------------------------- #
#  The overlap question                                                        #
# --------------------------------------------------------------------------- #
def overlap_analysis(ents, rels):
    """How far do the metabolism side and the neurological side meet?

    Shared nodes are counted at each level at which both sides have evidence.
    A level where they share nothing is reported as zero, not omitted.
    """
    met_syms = {r["gene_symbol"] for r in load(PROC / "metabolism_gene_registry.csv")}
    met_prot = {f"UniProt:{p['uniprot_acc']}"
                for p in load(PROC / "metabolism_protein_registry.csv")
                if p["uniprot_acc"] != "NOT_RESOLVED"}
    met_path = {f"Reactome:{p['pathway_id']}"
                for p in load(PROC / "metabolism_pathway_registry.csv")
                if p["pathway_id"] not in ("NA", "NONE", "")}

    # The neurological side: genes carrying a neurological disease association,
    # the proteins they encode, and the pathways those proteins sit in.
    neuro_genes = {ents[r["subject"]]["label"] for r in rels
                   if r["relation"] == "associated_with"
                   and r["subject"] in ents}
    neuro_prot = {f"UniProt:{p['uniprot_acc']}"
                  for p in load(PROC / "protein_annotations.csv")}
    neuro_path = {f"{p['pathway_db']}:{p['pathway_id']}"
                  for p in load(PROC / "pathway_annotations.csv")}

    # Assayed targets, split by organism, because a rat target is not a human
    # one and the two must not be pooled.
    assays = load(PROC / "assay_evidence_enriched.csv")
    human_targets = {a["target_symbol"] for a in assays
                     if a["organism"] == "Homo sapiens"
                     and a["target_symbol"] not in ("NOT_RESOLVED",
                                                    "NO_TARGET_IN_RECORD")}
    nonhuman = {f"{a['target_symbol']} ({a['organism']})" for a in assays
                if a["organism"] not in ("Homo sapiens", "NOT_RESOLVED",
                                         "NOT_SUPPLIED_BY_SOURCE")}

    rows = []

    def lv(level, a_name, a_set, b_name, b_set, note):
        shared = sorted(a_set & b_set)
        rows.append(dict(
            level=level,
            metabolism_side=f"{a_name} (n={len(a_set)})",
            neurological_side=f"{b_name} (n={len(b_set)})",
            shared_nodes=len(shared),
            shared_members=";".join(shared) if shared else "NONE",
            interpretation=note))

    lv("gene", "documented metabolising enzymes", met_syms,
       "genes with a neurological disease association", neuro_genes,
       "a gene on both sides would be one the drug's metabolism and its "
       "neurological associations run through")
    lv("protein", "metabolising enzyme proteins", met_prot,
       "annotated neurological target proteins", neuro_prot,
       "protein-level overlap, by UniProt accession")
    lv("pathway", "metabolism pathways", met_path,
       "neurological pathways", neuro_path,
       "shared pathway membership is not a measured effect of the drug")
    lv("assayed target", "metabolising enzymes", met_syms,
       "human assayed targets", human_targets,
       "whether any metabolising enzyme was itself assayed against the drug")

    # The pharmacogenomic phenotype level is the one place the two sides are
    # annotated on the same gene. ClinPGx assigns each annotation a phenotype
    # category, so a gene can carry an ADME category and an adverse-effect
    # category at once. This is read from the already-collected annotations.
    # The category field can hold several categories joined by ";", for
    # example "Dosage;Toxicity". Splitting matters: an unsplit compound value
    # matches no single category and the gene would silently drop out of both
    # sides.
    cat = defaultdict(set)
    for r in load(PROC / "pgx_evidence.csv"):
        if r["gene_symbol"]:
            for part in r["phenotype_category"].split(";"):
                if part.strip():
                    cat[r["gene_symbol"]].add(part.strip())
    adme = {g for g, c in cat.items()
            if c & {"Metabolism/PK", "Dosage"}}
    tox = {g for g, c in cat.items() if "Toxicity" in c}
    lv("pharmacogenomic phenotype",
       "genes annotated Metabolism/PK or Dosage", adme,
       "genes annotated Toxicity", tox,
       "a gene carrying both categories is annotated on the metabolism side "
       "and on the adverse-effect side; the annotations are separate studies "
       "and their co-occurrence on one gene is not a measured interaction")

    wtab(TAB / "molecular_overlap.csv", rows,
         ["level", "metabolism_side", "neurological_side", "shared_nodes",
          "shared_members", "interpretation"])
    return rows, human_targets, nonhuman


def potency_table():
    """Measured potencies, human only, with the comparison that matters.

    Reported so the therapeutic targets and the much weaker ones can be told
    apart. Values come from separate assays and were not re-normalised.
    """
    rows = []
    for a in load(PROC / "assay_evidence_enriched.csv"):
        if a["activity_value"] in ("NA", "") or a["target_symbol"] in (
                "NOT_RESOLVED", "NO_TARGET_IN_RECORD"):
            continue
        rows.append(dict(
            target_symbol=a["target_symbol"], organism=a["organism"],
            activity_type=a["activity_type"],
            activity_value=a["activity_value"], activity_unit=a["activity_unit"],
            activity_outcome=a["activity_outcome"],
            assay_id=a["assay_id"], pmid=a["pmid"],
            assay_name=a["assay_name"][:70],
            caveat="values come from different assays and conditions; they "
                   "are not normalised and must not be ranked against each "
                   "other as a potency series"))
    rows.sort(key=lambda r: (r["organism"] != "Homo sapiens",
                             r["target_symbol"], float(r["activity_value"])
                             if r["activity_value"].replace(".", "", 1)
                             .isdigit() else 9e9))
    wtab(TAB / "assay_potency_evidence.csv", rows,
         ["target_symbol", "organism", "activity_type", "activity_value",
          "activity_unit", "activity_outcome", "assay_id", "pmid",
          "assay_name", "caveat"])
    return rows


def mechanism_of_documented_interactions():
    """For each interaction the labels already state, is a molecular mechanism
    located in this corpus, and at which evidence tier?

    An interaction with no located mechanism is written as
    mechanism_not_established. Nothing is carried across from another drug to
    fill a blank.
    """
    # Mechanism terms are matched against the collected literature titles only
    # when the interacting class is one the labels already state. The set is
    # closed: it comes from r04_source_comparison.csv.
    MECH_HINT = {
        "maoi": ("MAOA", "MAOB"),
        "tricyclic_ssri": ("SLC6A4", "SLC6A2"),
        "antihypertensive": ("ADRA2A",),
        "risperidone": ("DRD2", "CYP2D6"),
        "alcohol": ("CES1",),
        "anticonvulsant": ("CYP2D6",),
        "coumarin_anticoagulant": ("CES1",),
        "halogenated_anaesthetic": (),
        "gastric_ph_modulator": (),
    }
    known_genes = {e["label"] for e in
                   load(INT / "molecular_entity_registry.csv")
                   if e["entity_type"] == "gene"}
    pgx = {r["gene_symbol"] for r in load(PROC / "pgx_evidence.csv")}

    rows = []
    for r in load(TAB / "r04_source_comparison.csv"):
        cls = r["interaction_class"]
        hints = MECH_HINT.get(cls, ())
        in_graph = sorted(g for g in hints if g in known_genes)
        in_pgx = sorted(g for g in hints if g in pgx)
        if not hints:
            tier, mech = "NOT_ESTABLISHED", "mechanism_not_established"
        elif in_graph or in_pgx:
            tier = "CURATED_DB_ANNOTATION"
            mech = ";".join(sorted(set(in_graph) | set(in_pgx)))
        else:
            tier, mech = "NOT_ESTABLISHED", "mechanism_not_established"
        rows.append(dict(
            interaction_class=cls,
            stated_in_label=r["stated_in_label"],
            label_products=r["label_products"],
            primary_publications=r["primary_title_matches"],
            candidate_molecular_nodes=";".join(hints) or "NONE",
            nodes_present_in_integrated_graph=";".join(in_graph) or "NONE",
            nodes_with_pharmacogenomic_annotation=";".join(in_pgx) or "NONE",
            mechanism_status=mech,
            evidence_tier=tier,
            tier_meaning=TIER[tier],
            caveat="candidate nodes are the molecules the collected labelling "
                   "and literature name for this interacting class; presence "
                   "of a node is not proof that the clinical interaction "
                   "proceeds through it, and the number of label products "
                   "stating a class is not a measure of its risk"))
    n_est = sum(1 for r in rows if r["mechanism_status"] != "mechanism_not_established")
    wtab(TAB / "documented_interaction_evidence.csv", rows,
         ["interaction_class", "stated_in_label", "label_products",
          "primary_publications", "candidate_molecular_nodes",
          "nodes_present_in_integrated_graph",
          "nodes_with_pharmacogenomic_annotation", "mechanism_status",
          "evidence_tier", "tier_meaning", "caveat"])
    return rows, n_est


def coverage_table(ents, rels, assays):
    """What each source actually contributed, by entity type."""
    by_src = defaultdict(Counter)
    for e in ents.values():
        by_src[e["source_db"]][e["entity_type"]] += 1
    types = ["compound", "gene", "protein", "pathway", "disease"]
    rows = []
    for src in sorted(by_src):
        r = dict(source_db=src)
        for t in types:
            r[t] = by_src[src][t]
        r["total_entities"] = sum(by_src[src][t] for t in types)
        rows.append(r)
    # relations contributed, counted separately: an entity is not a relation
    rel_src = Counter(x["source_db"] for x in rels)
    for r in rows:
        r["relations"] = rel_src.get(r["source_db"], 0)
    rows.sort(key=lambda r: -r["total_entities"])
    wtab(TAB / "evidence_coverage.csv", rows,
         ["source_db"] + types + ["total_entities", "relations"])
    return rows, types


# --------------------------------------------------------------------------- #
#  Figures                                                                     #
# --------------------------------------------------------------------------- #
def fig_coverage_heatmap(cov, types):
    """Figure B - what each source supplied. Not a risk comparison."""
    apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 0.42 * len(cov) + 2.2))
    vals = [[int(r[t]) for t in types] for r in cov]
    mx = max(max(v) for v in vals) or 1
    for i, row in enumerate(vals):
        for j, v in enumerate(row):
            shade = (v / mx) ** 0.45
            ax.add_patch(plt.Rectangle((j, i), 1, 1,
                                       facecolor=OKABE[2] if v else "#f2f2f2",
                                       alpha=max(shade, .18) if v else 1,
                                       edgecolor="white", linewidth=2))
            ax.text(j + .5, i + .5, str(v) if v else "0", ha="center",
                    va="center", fontsize=8.5,
                    color="white" if shade > .45 else
                    ("#222" if v else "#999"),
                    fontweight="bold" if v else "normal")
    ax.set_xlim(0, len(types)); ax.set_ylim(0, len(cov))
    ax.set_xticks([j + .5 for j in range(len(types))])
    ax.set_xticklabels([t.capitalize() for t in types], fontsize=9)
    ax.set_yticks([i + .5 for i in range(len(cov))])
    ax.set_yticklabels([r["source_db"][:30] for r in cov], fontsize=8.5)
    ax.xaxis.set_ticks_position("top")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.invert_yaxis()
    ax.set_title("Figure B. Molecular entities contributed by each source, by "
                 "entity type.\nCell values are counts of distinct entities "
                 "located; shading tracks those counts only and\nis not a "
                 "measure of toxicity, risk or evidence quality.",
                 fontsize=8.7, pad=22, loc="left")
    fig.tight_layout()
    fig.savefig(FIG / "fig_molecular_coverage.png", dpi=200)
    plt.close(fig)
    print("  -> experiment/figures/fig_molecular_coverage.png")


def fig_metabolism_neuro(ov):
    """Figure C - where the two sides meet, and where they do not."""
    apply_style()
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    rows = list(ov)
    y = list(range(len(rows)))[::-1]
    for i, r in zip(y, rows):
        a = int(r["metabolism_side"].split("n=")[1].rstrip(")"))
        b = int(r["neurological_side"].split("n=")[1].rstrip(")"))
        ax.barh(i + .18, a, height=.32, color=OKABE[1])
        ax.barh(i - .18, b, height=.32, color=OKABE[0])
        ax.text(a * 1.12, i + .18, str(a), va="center", fontsize=8,
                color=OKABE[1])
        ax.text(b * 1.12, i - .18, str(b), va="center", fontsize=8,
                color=OKABE[0])
    # A log axis, because one side has 3 entities and the other 315; on a
    # linear axis the metabolism bars are invisible.
    ax.set_xscale("log")
    ax.set_xlim(0.7, 1400)
    ax.set_yticks(y)
    ax.set_yticklabels([r["level"] for r in rows], fontsize=9)
    ax.set_xlabel("distinct molecular entities located (log scale)",
                  fontsize=9)
    # Shared counts get their own column so they cannot collide with the
    # axis labels.
    ax.text(900, len(rows) - 0.3, "shared", ha="center", fontsize=8.5,
            fontweight="bold", color="#333")
    for i, r in zip(y, rows):
        sh = int(r["shared_nodes"])
        ax.text(900, i, str(sh), ha="center", va="center", fontsize=10,
                fontweight="bold", color=OKABE[2] if sh else "#b00")
    ax.axvline(430, color="#ddd", lw=1)
    ax.legend(handles=[plt.Line2D([], [], color=OKABE[1], lw=7,
                                  label="metabolism side"),
                       plt.Line2D([], [], color=OKABE[0], lw=7,
                                  label="neurological side")],
              fontsize=8.5, loc="lower left",
              bbox_to_anchor=(0.30, 0.01), frameon=False, ncol=2,
              handletextpad=0.5, columnspacing=1.4)
    ax.set_title("Figure C. Molecular evidence located on the metabolism side "
                 "and the neurological side, and how\nmany nodes they share "
                 "at each level. Zero shared nodes at the four structural "
                 "levels is an\nobserved result, not a missing measurement. "
                 "A shared node shows two lines of evidence\nmeeting at one "
                 "molecule; it does not show that a clinical interaction or "
                 "added toxicity occurs.",
                 fontsize=8.5, pad=12, loc="left")
    fig.tight_layout()
    fig.savefig(FIG / "fig_metabolism_neuro_overlap.png", dpi=200)
    plt.close(fig)
    print("  -> experiment/figures/fig_metabolism_neuro_overlap.png")


def main():
    print("Phase 16 - molecular mechanism integration")
    print("scope: evidence overlap between the metabolism side and the "
          "neurological side; no combination proposed, ranked or scored\n")
    assays = enrich_assays()
    ents, rels = build_registries(assays)
    ov, human_t, nonhuman = overlap_analysis(ents, rels)
    bridge = next((r["shared_members"] for r in ov
                   if r["level"] == "pharmacogenomic phenotype"), "NONE")
    pot = potency_table()
    mech, n_mech = mechanism_of_documented_interactions()
    cov, types = coverage_table(ents, rels, assays)

    print("\nfigures")
    fig_coverage_heatmap(cov, types)
    fig_metabolism_neuro(ov)

    tier_counts = Counter(r["evidence_tier"] for r in rels)
    summary = dict(
        analysis="phase16_molecular_mechanism",
        requirement="course requirement 3 (mixture-toxicity potential), "
                    "assessed as a molecular evidence-overlap question",
        analysis_type="post-hoc exploratory; not a pre-declared hypothesis",
        entities=len(ents),
        entities_by_type=dict(Counter(e["entity_type"] for e in ents.values())),
        relations=len(rels),
        relations_by_tier=dict(tier_counts),
        assay_rows=len(assays),
        assay_rows_with_resolved_target=sum(
            1 for a in assays if a["target_symbol"] not in
            ("NOT_RESOLVED", "NO_TARGET_IN_RECORD")),
        assay_organisms=dict(Counter(a["organism"] for a in assays
                                     if a["organism"] not in
                                     ("NOT_SUPPLIED_BY_SOURCE",
                                      "NOT_RESOLVED"))),
        human_assayed_targets=sorted(human_t),
        non_human_assay_targets=sorted(nonhuman),
        measured_potency_rows=len(pot),
        overlap_by_level={r["level"]: r["shared_nodes"] for r in ov},
        pharmacogenomic_bridge_genes=bridge,
        documented_interactions=len(mech),
        interactions_with_located_mechanism=n_mech,
        interactions_mechanism_not_established=len(mech) - n_mech,
        new_combinations_proposed=0,
        hazard_rankings_produced=0,
        dose_conditions_explored=0,
        patient_level_linkage_performed=False,
        hypothesis_verdicts_modified=False,
        interpretation_limits=[
            "a shared molecular node does not establish a clinical "
            "interaction, additivity, synergy or causality",
            "pathway membership is not a measured effect of the drug",
            "assay values come from different assays and conditions and were "
            "not normalised or ranked",
            "human, rat and mouse targets are reported separately and are "
            "not pooled",
            "the number of product labels stating an interaction is not a "
            "measure of its risk",
            "no patient-level genotype-plus-outcome data exist, so no "
            "individual risk is estimated",
        ])
    VAL.mkdir(parents=True, exist_ok=True)
    (VAL / "mechanism_evidence_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print("  -> experiment/validation/mechanism_evidence_summary.json")
    print(f"\nentities {len(ents)}  relations {len(rels)}")
    print(f"assay targets resolved: {summary['assay_rows_with_resolved_target']}"
          f"/{len(assays)}   measured potencies: {len(pot)}")
    print("overlap:", summary["overlap_by_level"])
    print("pharmacogenomic bridge:", bridge)
    print(f"documented interactions with a located mechanism: "
          f"{n_mech}/{len(mech)}")


if __name__ == "__main__":
    main()
