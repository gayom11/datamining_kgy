"""Phase 8 - Biological evidence and network analysis.

SAFETY BOUNDARY (docs/project_scope.md): shared-node counts are descriptive
provenance statistics. They are NEVER used to rank combinations by risk, to
propose new combinations, or to assert synergy. Every edge keeps the source
record that produced it; edges with no source record are not drawn.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent.parent
from plot_style import apply_style, OKABE, TRACK_COLORS, RELATION_STYLE  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.lines as mlines  # noqa: E402
import networkx as nx  # noqa: E402

PROC = ROOT / "data" / "processed"
INT = ROOT / "data" / "integrated"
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


def build_graph(proteins, pathways, disease, pgx, ppi):
    """Nodes carry a type; edges carry relation_class and a source record."""
    G = nx.Graph()
    edge_src = {}

    def node(nid, ntype, track):
        if nid and not G.has_node(nid):
            G.add_node(nid, ntype=ntype, track=track)

    def edge(u, v, rel, rcls, src):
        if not u or not v or u == v:
            return
        if not G.has_edge(u, v):
            G.add_edge(u, v, relation=rel, relation_class=rcls)
            edge_src[(u, v)] = src

    node("Methylphenidate", "compound", "A")
    for p in proteins:
        g = p["gene_symbol"]
        node(g, "protein", "A")
        edge("Methylphenidate", g, "target", "OBSERVED",
             dict(db=p["db_name"], rid=p["record_id"], url=p["source_url"]))
    # Pathways: Reactome / KEGG participation (functional proximity, not cause).
    for pw in pathways:
        if pw["pathway_db"] != "Reactome":
            continue
        pid = pw["pathway_name"][:46] or pw["pathway_id"]
        node(pid, "pathway", "A")
        edge(pw["gene_symbol"], pid, "participates_in", "OBSERVED",
             dict(db=pw["db_name"], rid=pw["record_id"], url=pw["source_url"]))
    # Disease edges limited to the genes that Track A actually reached, so the
    # drawing shows the real intersection rather than all 345 Track B genes.
    trackA_genes = {p["gene_symbol"] for p in proteins}
    for d in disease:
        if d["gene_symbol"] not in trackA_genes:
            continue
        dn = d["disease_name"][:34]
        node(dn, "disease", "B")
        edge(d["gene_symbol"], dn, f"assoc:{d['evidence_type']}", "OBSERVED",
             dict(db=d["db_name"], rid=d["record_id"], url=d["source_url"]))
    # PGx variant -> gene edges.
    for g in pgx:
        if not g["gene_symbol"]:
            continue
        for sym in g["gene_symbol"].split(";"):
            if sym not in trackA_genes:
                continue
            v = g["variant_rsid"] if g["variant_rsid"] != "NA" else g["variant_label"][:22]
            node(v, "variant", "C")
            edge(v, sym, f"pgx_level:{g['evidence_level']}", "OBSERVED",
                 dict(db=g["db_name"], rid=g["record_id"], url=g["source_url"]))
    # PPI: experimental channel solid, text-mining/prediction dashed.
    for e in ppi:
        a, b = e["protein_a"], e["protein_b"]
        if a not in trackA_genes and b not in trackA_genes:
            continue
        node(a, "protein", "A" if a in trackA_genes else "B")
        node(b, "protein", "A" if b in trackA_genes else "B")
        edge(a, b, f"ppi:{e['evidence_channel']}", e["relation_class"],
             dict(db=e["db_name"], rid=e["record_id"], url=e["source_url"]))
    return G, edge_src


def shared_nodes_table(disease, proteins, pathways):
    """Descriptive overlap only - explicitly NOT a risk ranking."""
    trackA = {p["gene_symbol"] for p in proteins}
    by_disease = defaultdict(set)
    ev_types = defaultdict(set)
    for d in disease:
        if d["gene_symbol"] in trackA:
            by_disease[(d["disease_id"], d["disease_name"])].add(d["gene_symbol"])
            ev_types[(d["disease_id"], d["disease_name"])].add(d["evidence_type"])
    rows = []
    for (did, dname), genes in by_disease.items():
        rows.append(dict(disease_id=did, disease_name=dname,
                         shared_genes=";".join(sorted(genes)),
                         n_shared_genes=len(genes),
                         evidence_types=";".join(sorted(ev_types[(did, dname)])),
                         interpretation="DESCRIPTIVE_OVERLAP_NOT_RISK_RANKING"))
    rows.sort(key=lambda r: (-r["n_shared_genes"], r["disease_name"]))
    # If every row ties, say so instead of inventing an order.
    counts = Counter(r["n_shared_genes"] for r in rows)
    tie_note = ("ALL_TIED" if len(counts) == 1 and rows else "VARIED")
    for r in rows:
        r["rank_status"] = ("NOT_DISTINGUISHABLE" if tie_note == "ALL_TIED"
                            else "ORDERED_BY_SHARED_GENE_COUNT")
    wtab("table_shared_nodes.csv", rows,
         ["disease_id", "disease_name", "shared_genes", "n_shared_genes",
          "evidence_types", "rank_status", "interpretation"])
    return rows, tie_note


def draw(G, edge_src):
    apply_style()
    ntype_color = {"compound": OKABE[3], "protein": TRACK_COLORS["A"],
                   "pathway": OKABE[5], "disease": TRACK_COLORS["B"],
                   "variant": TRACK_COLORS["C"]}
    ntype_size = {"compound": 520, "protein": 300, "pathway": 110,
                  "disease": 150, "variant": 90}
    pos = nx.spring_layout(G, seed=20261218, k=0.52, iterations=320)
    fig, ax = plt.subplots(figsize=(9.2, 7.0))

    for rcls, style in RELATION_STYLE.items():
        es = [(u, v) for u, v, d in G.edges(data=True)
              if d.get("relation_class") == rcls]
        if es:
            nx.draw_networkx_edges(G, pos, edgelist=es, ax=ax, style=style,
                                   width=0.7, alpha=0.5, edge_color="#777777")
    for nt, col in ntype_color.items():
        ns = [n for n, d in G.nodes(data=True) if d.get("ntype") == nt]
        if ns:
            nx.draw_networkx_nodes(G, pos, nodelist=ns, ax=ax, node_color=col,
                                   node_size=ntype_size[nt], linewidths=0.4,
                                   edgecolors="white")
    big = {n: n for n, d in G.nodes(data=True)
           if d.get("ntype") in ("compound", "protein", "variant")}
    nx.draw_networkx_labels(G, pos, labels=big, ax=ax, font_size=6.8)
    dis = {n: n for n, d in G.nodes(data=True) if d.get("ntype") == "disease"}
    nx.draw_networkx_labels(G, pos, labels=dis, ax=ax, font_size=5.2,
                            font_color="#8a5a00")

    handles = [mlines.Line2D([], [], marker="o", linestyle="", markersize=7,
                             color=c, label=t) for t, c in ntype_color.items()]
    handles += [
        mlines.Line2D([], [], color="#777777", linestyle="-",
                      label="OBSERVED (recorded by a database)"),
        mlines.Line2D([], [], color="#777777", linestyle="--",
                      label="INFERRED (prediction / text-mining channel)"),
    ]
    ax.legend(handles=handles, loc="upper left", fontsize=7.2, ncol=2)
    ax.set_title("Methylphenidate evidence network: every edge carries a source record\n"
                 "Shared-node counts are descriptive provenance, not a risk ranking",
                 fontsize=9.5)
    ax.axis("off")
    fig.savefig(FIG / "fig_evidence_network.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_evidence_network.png")


def draw_degree(G):
    apply_style()
    deg = sorted(G.degree, key=lambda x: -x[1])[:18]
    rows = [dict(node=n, node_type=G.nodes[n].get("ntype"),
                 track=G.nodes[n].get("track"), degree=d) for n, d in deg]
    wtab("table_node_degree.csv", rows, ["node", "node_type", "track", "degree"])
    fig, ax = plt.subplots(figsize=(7.0, 4.2))
    names = [r["node"] for r in rows][::-1]
    vals = [r["degree"] for r in rows][::-1]
    cols = [{"compound": OKABE[3], "protein": TRACK_COLORS["A"],
             "pathway": OKABE[5], "disease": TRACK_COLORS["B"],
             "variant": TRACK_COLORS["C"]}.get(r["node_type"], "#999999")
            for r in rows][::-1]
    ax.barh(names, vals, color=cols, height=0.65)
    for i, v in enumerate(vals):
        ax.text(v + 0.3, i, str(v), va="center", fontsize=7)
    ax.set_xlabel("Node degree in the evidence network")
    ax.set_title("Most connected nodes (degree reflects evidence volume, not importance)")
    ax.grid(axis="y", visible=False)
    fig.savefig(FIG / "fig_network_degree.png")
    plt.close(fig)
    print("  -> experiment/figures/fig_network_degree.png")
    return rows


def main():
    print("Phase 8 - biological evidence and network analysis")
    proteins = load(PROC / "protein_annotations.csv")
    pathways = load(PROC / "pathway_annotations.csv")
    disease = load(PROC / "disease_evidence.csv")
    pgx = load(PROC / "pgx_evidence.csv")
    ppi = load(PROC / "ppi_evidence.csv")

    G, edge_src = build_graph(proteins, pathways, disease, pgx, ppi)
    # Verification: no edge may exist without a source record.
    missing = [e for e in G.edges if e not in edge_src and (e[1], e[0]) not in edge_src]
    print(f"  nodes={G.number_of_nodes()}  edges={G.number_of_edges()}  "
          f"edges_without_source={len(missing)}")
    assert not missing, "every edge must carry a source record"

    erows = []
    for u, v, d in G.edges(data=True):
        src = edge_src.get((u, v)) or edge_src.get((v, u))
        erows.append(dict(source_node=u, target_node=v,
                          source_type=G.nodes[u].get("ntype"),
                          target_type=G.nodes[v].get("ntype"),
                          relation=d["relation"], relation_class=d["relation_class"],
                          db_name=src["db"], record_id=src["rid"],
                          source_url=src["url"]))
    wtab("table_network_edges.csv", erows,
         ["source_node", "target_node", "source_type", "target_type", "relation",
          "relation_class", "db_name", "record_id", "source_url"])

    shared, tie = shared_nodes_table(disease, proteins, pathways)
    draw(G, edge_src)
    degrees = draw_degree(G)

    rcls = Counter(d["relation_class"] for _, _, d in G.edges(data=True))
    ntypes = Counter(d["ntype"] for _, d in G.nodes(data=True))
    summary = dict(nodes=G.number_of_nodes(), edges=G.number_of_edges(),
                   node_types=dict(ntypes), relation_classes=dict(rcls),
                   diseases_sharing_track_a_genes=len(shared),
                   shared_node_rank_status=tie,
                   top_degree=[(r["node"], r["degree"]) for r in degrees[:5]],
                   safety_note="shared-node counts are not used for risk ranking")
    (TAB / "_phase8_summary.json").write_text(json.dumps(summary, indent=1),
                                              encoding="utf-8")
    print(f"\n  relation classes: {dict(rcls)}")
    print(f"  diseases sharing >=1 Track A gene: {len(shared)}  (rank status: {tie})")


if __name__ == "__main__":
    main()
