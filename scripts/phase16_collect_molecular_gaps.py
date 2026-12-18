"""Phase 16 - targeted collection to close two audited gaps.

WHY THIS RUNS AT ALL
    The requirement audit (docs/requirement_alignment.md) found two gaps that
    stop the professor's requirement 3 from being answerable:

    GAP 1  assay records carry a target GeneID but no gene symbol and no
           organism, so a human target cannot be told from a rat one and the
           assay layer cannot be joined to the gene layer.
    GAP 2  no drug-metabolising enzyme is present anywhere in the integrated
           evidence table, so the "drug metabolism" half of requirement 3 has
           no molecular evidence behind it.

SCOPE IS CLOSED AND DECLARED BELOW
    Only the identifiers already present in collected data (GAP 1) and the
    enzymes that published labelling and literature already name as this
    drug's metabolic route (GAP 2). No database is swept, and no database
    recorded as BLOCKED is retried.

NOT DONE HERE
    No new drug combination is proposed or searched for, nothing is ranked or
    scored by hazard, and no dose or administration condition is explored.
"""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import collect_lib as C  # noqa: E402

PROC = ROOT / "data" / "processed"
C.utf8_stdout()

# --------------------------------------------------------------------------- #
# DECLARED COLLECTION SCOPE
# --------------------------------------------------------------------------- #
# GAP 1: every distinct Target GeneID already present in assay_evidence.csv.
# Read from the file rather than hard-coded, so the scope cannot drift from
# what was actually collected.
def assay_target_geneids():
    rows = C.read_csv(PROC / "assay_evidence.csv") if hasattr(C, "read_csv") \
        else _read(PROC / "assay_evidence.csv")
    return sorted({r["target_geneid"] for r in rows
                   if r["target_geneid"] not in ("NA", "")})


def _read(p):
    import csv
    with open(p, encoding="utf-8") as f:
        return list(csv.DictReader(f))


# GAP 2: enzymes named as this drug's metabolic route in the collected
# labelling and in ClinPGx. Not a screen: each one is already documented.
#   CES1   - carboxylesterase 1, the principal hydrolytic route (ClinPGx
#            Metabolism/PK and Dosage annotations are already collected)
#   CES2   - the paralogue, included so a negative result is visible
#   CYP2D6 - carries a collected ClinPGx Toxicity annotation
METABOLISM_GENES = ["CES1", "CES2", "CYP2D6"]

NCBI_GENE_ORG = {"9606": "Homo sapiens", "10116": "Rattus norvegicus",
                 "10090": "Mus musculus"}


# --------------------------------------------------------------------------- #
#  GAP 1 - resolve assay target GeneIDs to a symbol and an organism            #
# --------------------------------------------------------------------------- #
def resolve_assay_targets():
    """NCBI Gene esummary for the GeneIDs the assay records already carry.

    Organism matters here: the collected assays include a rat transporter and
    a mouse enzyme alongside the human ones. Without the organism field those
    rows look comparable and are not.
    """
    ids = assay_target_geneids()
    print(f"  GAP 1: resolving {len(ids)} assay target GeneIDs")
    url = C.eutils("gene", "esummary", id=",".join(ids))
    d, outcome = C.fetch_json(url, label="ncbi_gene_assay_targets")
    rows = []
    if not d:
        # An API failure is not an empty result: say which happened.
        print(f"     NCBI Gene returned no usable data ({outcome}); "
              "no rows written and nothing guessed")
        return rows
    C.save_raw("molecular", "ncbi_gene_assay_targets.json",
               json.dumps(d, indent=1))
    res = d.get("result", {})
    for gid in ids:
        g = res.get(gid)
        if not isinstance(g, dict):
            rows.append(dict(target_geneid=gid, gene_symbol="NOT_RESOLVED",
                             organism="NOT_RESOLVED", taxid="NA",
                             gene_description="NA", resolution="LOOKUP_FAILED",
                             db_name="NCBI Gene", record_id=f"GeneID:{gid}",
                             source_url=f"https://www.ncbi.nlm.nih.gov/gene/{gid}",
                             retrieved=C.TODAY))
            continue
        tax = str(g.get("organism", {}).get("taxid", "")) or "NA"
        rows.append(dict(
            target_geneid=gid,
            gene_symbol=g.get("name") or "NOT_RESOLVED",
            organism=g.get("organism", {}).get("scientificname")
            or NCBI_GENE_ORG.get(tax, "NOT_RESOLVED"),
            taxid=tax,
            gene_description=(g.get("description") or "NA")[:120],
            resolution="RESOLVED",
            db_name="NCBI Gene", record_id=f"GeneID:{gid}",
            source_url=f"https://www.ncbi.nlm.nih.gov/gene/{gid}",
            retrieved=C.TODAY))
    C.write_csv(PROC / "assay_target_registry.csv", rows,
                ["target_geneid", "gene_symbol", "organism", "taxid",
                 "gene_description", "resolution"] + C.PROVENANCE)
    return rows


# --------------------------------------------------------------------------- #
#  GAP 2 - molecular records for the documented metabolising enzymes           #
# --------------------------------------------------------------------------- #
def collect_metabolism_genes():
    print(f"  GAP 2: collecting {len(METABOLISM_GENES)} metabolising enzymes")
    rows = []
    for sym in METABOLISM_GENES:
        # NCBI Gene: human record for the symbol
        res, oc1 = C.fetch_json(C.eutils("gene", "esearch",
                                         term=f"{sym}[sym] AND human[orgn]"),
                                label=f"ncbi_search_{sym}")
        gid, status = "", oc1
        if res:
            hits = res.get("esearchresult", {}).get("idlist", [])
            gid = hits[0] if hits else ""
            status = "RESOLVED" if gid else "ZERO_RESULTS"
        name, desc = "NOT_RESOLVED", "NA"
        if gid:
            d, oc2 = C.fetch_json(C.eutils("gene", "esummary", id=gid),
                                  label=f"ncbi_summary_{sym}")
            if d:
                C.save_raw("molecular", f"ncbi_gene_{sym}.json",
                           json.dumps(d, indent=1))
                g = d.get("result", {}).get(gid, {})
                name = g.get("name") or sym
                desc = (g.get("description") or "NA")[:120]
        rows.append(dict(
            gene_symbol=sym, ncbi_gene_id=gid or "NOT_RESOLVED",
            resolved_symbol=name, gene_description=desc,
            organism="Homo sapiens", taxid="9606",
            role="DOCUMENTED_METABOLIC_ROUTE",
            evidence_basis="named as a metabolic route in collected labelling "
                           "or in collected ClinPGx annotations",
            lookup_status=status,
            db_name="NCBI Gene", record_id=f"GeneID:{gid}" if gid else "NA",
            source_url=f"https://www.ncbi.nlm.nih.gov/gene/{gid}" if gid
            else "https://www.ncbi.nlm.nih.gov/gene/",
            retrieved=C.TODAY))
    C.write_csv(PROC / "metabolism_gene_registry.csv", rows,
                ["gene_symbol", "ncbi_gene_id", "resolved_symbol",
                 "gene_description", "organism", "taxid", "role",
                 "evidence_basis", "lookup_status"] + C.PROVENANCE)
    return rows


def collect_metabolism_proteins():
    """UniProt review-level records for the documented metabolising enzymes."""
    rows = []
    for sym in METABOLISM_GENES:
        url = ("https://rest.uniprot.org/uniprotkb/search?query="
               f"gene_exact:{sym}+AND+organism_id:9606+AND+reviewed:true"
               "&fields=accession,id,protein_name,gene_primary,organism_name,"
               "reviewed,length,cc_function&format=json&size=3")
        d, oc = C.fetch_json(url, label=f"uniprot_{sym}")
        if not d:
            rows.append(dict(gene_symbol=sym, uniprot_acc="NOT_RESOLVED",
                             uniprot_id="NA", protein_name="NA",
                             function_excerpt="NA", organism="Homo sapiens",
                             lookup_status=oc, rejected_candidates="NA",
                             db_name="UniProt", record_id="NA",
                             source_url="https://rest.uniprot.org/uniprotkb/",
                             retrieved=C.TODAY))
            continue
        C.save_raw("molecular", f"uniprot_{sym}.json", json.dumps(d, indent=1))
        hits = d.get("results", [])
        if not hits:
            rows.append(dict(gene_symbol=sym, uniprot_acc="NOT_RESOLVED",
                             uniprot_id="NA", protein_name="NA",
                             function_excerpt="NA", organism="Homo sapiens",
                             lookup_status="ZERO_RESULTS",
                             rejected_candidates="NONE", db_name="UniProt",
                             record_id="NA",
                             source_url="https://rest.uniprot.org/uniprotkb/",
                             retrieved=C.TODAY))
            continue
        # Do NOT take the first hit. A UniProt gene_exact search also matches
        # legacy aliases: gene_exact:CES1 returns Metallothionein-2 (P02795)
        # ahead of Liver carboxylesterase 1 (P23141), because CES1 is an old
        # alias of MT2A. Accept only an entry whose PRIMARY gene name is the
        # symbol that was asked for, and record what was rejected.
        def _primary(entry):
            for g in entry.get("genes", []):
                v = g.get("geneName", {}).get("value", "")
                if v:
                    return v
            return ""

        exact = [e for e in hits if _primary(e).upper() == sym.upper()]
        rejected = ";".join(f"{_primary(e)}:{e.get('primaryAccession','')}"
                            for e in hits if e not in exact) or "NONE"
        if not exact:
            rows.append(dict(gene_symbol=sym, uniprot_acc="NOT_RESOLVED",
                             uniprot_id="NA", protein_name="NA",
                             function_excerpt="NA", organism="Homo sapiens",
                             lookup_status="NO_EXACT_GENE_NAME_MATCH",
                             rejected_candidates=rejected,
                             db_name="UniProt", record_id="NA",
                             source_url="https://rest.uniprot.org/uniprotkb/",
                             retrieved=C.TODAY))
            continue
        for e in exact[:1]:
            fn = ""
            for c in e.get("comments", []):
                if c.get("commentType") == "FUNCTION":
                    for t in c.get("texts", []):
                        fn = t.get("value", "")[:300]
                        break
                if fn:
                    break
            acc = e.get("primaryAccession", "")
            rows.append(dict(
                gene_symbol=sym, uniprot_acc=acc,
                uniprot_id=e.get("uniProtkbId", ""),
                protein_name=(e.get("proteinDescription", {})
                              .get("recommendedName", {})
                              .get("fullName", {}).get("value", "NA")),
                function_excerpt=fn or "NA",
                organism=e.get("organism", {}).get("scientificName", ""),
                lookup_status="RESOLVED", rejected_candidates=rejected,
                db_name="UniProt", record_id=acc,
                source_url=f"https://rest.uniprot.org/uniprotkb/{acc}",
                retrieved=C.TODAY))
    C.write_csv(PROC / "metabolism_protein_registry.csv", rows,
                ["gene_symbol", "uniprot_acc", "uniprot_id", "protein_name",
                 "function_excerpt", "organism", "lookup_status",
                 "rejected_candidates"] + C.PROVENANCE)
    return rows


def collect_metabolism_pathways(proteins):
    """Reactome pathways for the metabolising enzymes, by UniProt accession.

    A gene with no Reactome pathway is written as ZERO_RESULTS rather than
    omitted, so the absence is visible in the coverage table.
    """
    rows = []
    for p in proteins:
        acc = p["uniprot_acc"]
        if acc in ("NOT_RESOLVED", ""):
            continue
        url = ("https://reactome.org/ContentService/data/mapping/UniProt/"
               f"{acc}/pathways?species=9606")
        d, oc = C.fetch_json(url, label=f"reactome_{acc}")
        if d is None:
            rows.append(dict(gene_symbol=p["gene_symbol"], uniprot_acc=acc,
                             pathway_id="NA", pathway_name="NA",
                             lookup_status=oc, db_name="Reactome",
                             record_id="NA",
                             source_url=url, retrieved=C.TODAY))
            continue
        C.save_raw("molecular", f"reactome_{acc}.json", json.dumps(d, indent=1))
        if not d:
            rows.append(dict(gene_symbol=p["gene_symbol"], uniprot_acc=acc,
                             pathway_id="NONE", pathway_name="NONE",
                             lookup_status="ZERO_RESULTS", db_name="Reactome",
                             record_id="NA", source_url=url,
                             retrieved=C.TODAY))
            continue
        for e in d:
            pid = e.get("stId", "")
            rows.append(dict(
                gene_symbol=p["gene_symbol"], uniprot_acc=acc,
                pathway_id=pid, pathway_name=e.get("displayName", "NA")[:90],
                lookup_status="RESOLVED", db_name="Reactome", record_id=pid,
                source_url=f"https://reactome.org/content/detail/{pid}",
                retrieved=C.TODAY))
    C.write_csv(PROC / "metabolism_pathway_registry.csv", rows,
                ["gene_symbol", "uniprot_acc", "pathway_id", "pathway_name",
                 "lookup_status"] + C.PROVENANCE)
    return rows


def main():
    print("Phase 16 - targeted collection for two audited gaps")
    print("scope: assay target identifiers already collected, plus the "
          "enzymes already documented as this drug's metabolic route\n")
    tg = resolve_assay_targets()
    mg = collect_metabolism_genes()
    mp = collect_metabolism_proteins()
    pw = collect_metabolism_pathways(mp)
    C.dump_log("phase16_collection_log.csv")
    print(f"\n  assay targets resolved: "
          f"{sum(1 for r in tg if r['resolution'] == 'RESOLVED')}/{len(tg)}")
    print(f"  metabolism genes: {len(mg)}  proteins: {len(mp)}  "
          f"pathway rows: {len(pw)}")


if __name__ == "__main__":
    main()
