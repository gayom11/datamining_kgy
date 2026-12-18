"""Phase 4 - Track B: disease-centered collection.

Deliberately anchored on DISEASE identifiers, not on the compound, so that the
Track A / Track B intersection measured in Phase 6 and Phase 8 is a real finding
rather than an artefact of having started from the drug.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_lib as C  # noqa: E402

C.utf8_stdout()
PROC = C.ROOT / "data" / "processed"
OT = "https://api.platform.opentargets.org/api/v4/graphql"

# Disease anchors - fixed in Phase 1 (docs/inclusion_exclusion_criteria.md).
# IDs resolved against the Open Targets search API in Phase 4 rather than
# assumed: EFO_0003888 / EFO_0003761 / EFO_0003108 returned no record.
DISEASE_ANCHORS = {
    "MONDO_0007743": "attention deficit-hyperactivity disorder",
    "MONDO_0005302": "ADHD, inattentive type",
    "MONDO_0005027": "epilepsy",
    "EFO_0004352": "Tourette syndrome",
    "MONDO_0005090": "schizophrenia",
    "MONDO_0004975": "Alzheimer disease",
    "MONDO_0002009": "major depressive disorder",
    "MONDO_0005260": "anxiety disorder",
    "MONDO_0005071": "nervous system disorder",
}
ADHD_PRIMARY = "MONDO_0007743"

Q_DISEASE = """
query($efoId: String!, $size: Int!) {
  disease(efoId: $efoId) {
    id name
    associatedTargets(page: {index: 0, size: $size}) {
      count
      rows {
        score
        datatypeScores { id score }
        target { id approvedSymbol approvedName }
      }
    }
  }
}"""

Q_TARGET = """
query($ensemblId: String!, $size: Int!) {
  target(ensemblId: $ensemblId) {
    id approvedSymbol
    associatedDiseases(page: {index: 0, size: $size}) {
      count
      rows { score datatypeScores { id score } disease { id name } }
    }
  }
}"""

# Open Targets datatypeId -> our controlled evidence_type vocabulary.
DT_MAP = {
    "genetic_association": "genetic_association",
    "literature": "literature",
    "animal_model": "animal_model",
    "known_drug": "known_drug",
    "somatic_mutation": "somatic_mutation",
    "rna_expression": "rna_expression",
    "affected_pathway": "pathway",
}


def collect_open_targets():
    rows = []
    counts = {}
    # --- disease -> target (the primary Track B direction) -------------------
    for efo, name in DISEASE_ANCHORS.items():
        d, oc = C.graphql(OT, Q_DISEASE, {"efoId": efo, "size": 50},
                          label=f"ot_disease_{efo}")
        dis = (d or {}).get("data", {}).get("disease")
        if not dis:
            print(f"  Open Targets {efo}: {oc} / no record")
            counts[efo] = 0
            continue
        C.save_raw("disease", f"opentargets_{efo}.json", json.dumps(d, indent=1))
        at = dis.get("associatedTargets", {})
        counts[efo] = at.get("count", 0)
        for r in at.get("rows", []):
            tgt = r.get("target", {})
            for dts in r.get("datatypeScores", []) or [{"id": "UNKNOWN", "score": ""}]:
                rows.append(dict(
                    disease_id=efo, disease_name=dis.get("name", name),
                    gene_symbol=tgt.get("approvedSymbol", ""),
                    ensembl_gene_id=tgt.get("id", ""),
                    evidence_type=DT_MAP.get(dts.get("id", ""), "UNKNOWN"),
                    association_score=f"{r.get('score', ''):.6f}" if isinstance(r.get("score"), float) else "",
                    datatype_score=f"{dts.get('score'):.6f}" if isinstance(dts.get("score"), float) else "",
                    datasource=dts.get("id", ""),
                    curation_status="CURATED",
                    anchor_direction="DISEASE_TO_TARGET", track="B",
                    db_name="Open Targets Platform",
                    record_id=f"{efo}|{tgt.get('id','')}|{dts.get('id','')}",
                    source_url=f"https://platform.opentargets.org/disease/{efo}/associations",
                    retrieved=C.TODAY))
    # --- target -> disease (cross-check direction, kept separable) -----------
    for sym, ensg in C.ENSEMBL_SEEDS.items():
        d, oc = C.graphql(OT, Q_TARGET, {"ensemblId": ensg, "size": 50},
                          label=f"ot_target_{sym}")
        tgt = (d or {}).get("data", {}).get("target")
        if not tgt:
            continue
        C.save_raw("disease", f"opentargets_target_{sym}.json", json.dumps(d, indent=1))
        for r in tgt.get("associatedDiseases", {}).get("rows", []):
            dis = r.get("disease", {})
            for dts in r.get("datatypeScores", []) or [{"id": "UNKNOWN", "score": ""}]:
                rows.append(dict(
                    disease_id=dis.get("id", ""), disease_name=dis.get("name", ""),
                    gene_symbol=sym, ensembl_gene_id=ensg,
                    evidence_type=DT_MAP.get(dts.get("id", ""), "UNKNOWN"),
                    association_score=f"{r.get('score', ''):.6f}" if isinstance(r.get("score"), float) else "",
                    datatype_score=f"{dts.get('score'):.6f}" if isinstance(dts.get("score"), float) else "",
                    datasource=dts.get("id", ""), curation_status="CURATED",
                    anchor_direction="TARGET_TO_DISEASE", track="B",
                    db_name="Open Targets Platform",
                    record_id=f"{ensg}|{dis.get('id','')}|{dts.get('id','')}",
                    source_url=f"https://platform.opentargets.org/target/{ensg}/associations",
                    retrieved=C.TODAY))
    cols = ["disease_id", "disease_name", "gene_symbol", "ensembl_gene_id",
            "evidence_type", "association_score", "datatype_score", "datasource",
            "curation_status", "anchor_direction", "track"] + C.PROVENANCE
    n = C.write_csv(PROC / "disease_evidence.csv", rows, cols)
    (C.ROOT / "data" / "raw" / "disease" / "_ot_total_counts.json").write_text(
        json.dumps(counts, indent=1), encoding="utf-8")
    return n, rows, counts


def collect_string(symbols):
    """PPI context. Experimental and predicted channels are kept separate.

    A multi-identifier /network call returns only edges BETWEEN the supplied
    nodes; for the three paralogous transporters that set is empty (a real
    zero-record answer, not an error). Each seed is therefore queried on its own
    with add_nodes so the returned neighbourhood is interpretable.
    """
    rows = []
    edges = []
    for sym in sorted(symbols):
        url = (f"https://string-db.org/api/json/network?identifiers={sym}"
               "&species=9606&required_score=700&add_nodes=10")
        d, oc = C.fetch_json(url, label=f"string_{sym}")
        if isinstance(d, list):
            edges.extend(d)
    if edges:
        C.save_raw("disease", "string_network.json", json.dumps(edges, indent=1))
    seen = set()
    if True:
        for e in edges:
            key = tuple(sorted((e.get("stringId_A", ""), e.get("stringId_B", ""))))
            if key in seen:
                continue
            seen.add(key)
            exp = float(e.get("escore", 0) or 0)
            dbs = float(e.get("dscore", 0) or 0)
            txt = float(e.get("tscore", 0) or 0)
            # An edge counts as experimentally supported only via escore/dscore.
            channel = ("EXPERIMENTAL" if exp > 0 or dbs > 0
                       else ("TEXTMINING_ONLY" if txt > 0 else "PREDICTED_ONLY"))
            rows.append(dict(
                protein_a=e.get("preferredName_A", ""), protein_b=e.get("preferredName_B", ""),
                string_id_a=e.get("stringId_A", ""), string_id_b=e.get("stringId_B", ""),
                combined_score=str(e.get("score", "")),
                experimental_score=str(exp), database_score=str(dbs),
                textmining_score=str(txt), evidence_channel=channel,
                relation_class="OBSERVED" if channel == "EXPERIMENTAL" else "INFERRED",
                db_name="STRING",
                record_id=f"{e.get('stringId_A','')}|{e.get('stringId_B','')}",
                source_url="https://string-db.org/api/json/network", retrieved=C.TODAY))
    cols = ["protein_a", "protein_b", "string_id_a", "string_id_b", "combined_score",
            "experimental_score", "database_score", "textmining_score",
            "evidence_channel", "relation_class"] + C.PROVENANCE
    return C.write_csv(PROC / "ppi_evidence.csv", rows, cols), rows


def main():
    print("Phase 4 - Track B (disease-centered)")
    n_dis, dis_rows, counts = collect_open_targets()
    # PPI context limited to seed targets plus the strongest Track B genes.
    top = [r["gene_symbol"] for r in dis_rows
           if r["disease_id"] == ADHD_PRIMARY and r["gene_symbol"]][:25]
    syms = set(C.SEED_TARGETS) | set(top)
    n_ppi, _ = collect_string(syms)
    C.dump_log()
    summary = dict(disease_evidence=n_dis, ppi_evidence=n_ppi,
                   opentargets_total_counts=counts)
    (PROC / "_phase4_counts.json").write_text(json.dumps(summary, indent=1),
                                              encoding="utf-8")
    print("\n", json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
