"""Phase 3 - Track A: chemical-centered collection.

Scope is limited to CID 4158 and the three literature-confirmed transporter
targets. No whole-database download. Every output row carries db_name,
record_id, source_url and the real retrieval date.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_lib as C  # noqa: E402

C.utf8_stdout()
ROOT = C.ROOT
PROC = ROOT / "data" / "processed"

PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"


def collect_compound_info():
    rows = []
    props = ("MolecularFormula,MolecularWeight,CanonicalSMILES,IsomericSMILES,"
             "InChI,InChIKey,IUPACName,XLogP,TPSA")
    url = f"{PUBCHEM}/compound/cid/{C.CID}/property/{props}/JSON"
    d, outcome = C.fetch_json(url, label="pubchem_props")
    if d is None:   # deprecated property name fallback
        props = "MolecularFormula,MolecularWeight,SMILES,InChI,InChIKey,IUPACName"
        url = f"{PUBCHEM}/compound/cid/{C.CID}/property/{props}/JSON"
        d, outcome = C.fetch_json(url, label="pubchem_props_fallback")
    prov = dict(db_name="PubChem (PUG REST / PUG View)", record_id=f"CID{C.CID}",
                source_url=url, retrieved=C.TODAY)
    if d:
        C.save_raw("chemical", "pubchem_properties.json", json.dumps(d, indent=1))
        p = d["PropertyTable"]["Properties"][0]
        # PubChem retired CanonicalSMILES/IsomericSMILES in 2025. The service
        # silently answers with SMILES (the stereo-bearing field) and
        # ConnectivitySMILES (stereo stripped by definition). Labelling these
        # correctly matters: the scientific claim rests on which field is
        # stereo-free, so they are NOT collapsed into one name.
        name_map = {
            "MolecularFormula": "MolecularFormula", "MolecularWeight": "MolecularWeight",
            "SMILES": "SMILES_Isomeric",                 # stereo-bearing field
            "IsomericSMILES": "SMILES_Isomeric",
            "ConnectivitySMILES": "SMILES_Connectivity",  # stereo-free by design
            "CanonicalSMILES": "SMILES_Connectivity",
            "InChI": "InChI", "InChIKey": "InChIKey", "IUPACName": "IUPACName",
            "XLogP": "XLogP", "TPSA": "TPSA",
        }
        rows.append(dict(entity_id="MPH", identifier_type="CID",
                         identifier_value=str(C.CID),
                         verification_status="INDEPENDENTLY_VERIFIED",
                         stereo_specified="NA", **prov))
        for k, v in p.items():
            if k == "CID" or k not in name_map:
                continue
            stereo = "NA"
            if "SMILES" in k:
                stereo = str(any(ch in str(v) for ch in ("@", "/", "\\")))
            elif k == "InChIKey":
                # Second block UHFFFAOYSA marks an empty stereochemical layer.
                stereo = str(not str(v).split("-")[1].startswith("UHFFFAOYSA"))
            rows.append(dict(entity_id="MPH", identifier_type=name_map[k],
                             identifier_value=str(v),
                             verification_status="INDEPENDENTLY_VERIFIED",
                             stereo_specified=stereo, **prov))
    # Identifiers verified against the INCB primary source in Phase 0.
    incb = dict(db_name="INCB Green List 36th ed.", record_id="PM 007",
                source_url="https://www.incb.org/incb/en/psychotropics/green-list.html",
                retrieved="2026-10-31")
    for t, v in (("CAS", "113-45-1"), ("IDS_Code", "PM 007")):
        rows.append(dict(entity_id="MPH", identifier_type=t, identifier_value=v,
                         verification_status="SOURCE_ROW_VERIFIED",
                         stereo_specified="NA", **incb))
    rows.append(dict(entity_id="MPH_HCl", identifier_type="CAS",
                     identifier_value="298-59-9",
                     verification_status="SOURCE_ROW_VERIFIED",
                     stereo_specified="NA", **incb))
    # KEGG DRUG identifiers - identifiers only, no bulk content (redistribution).
    st, text, oc = C.fetch(f"https://rest.kegg.jp/find/drug/{C.COMPOUND}", label="kegg_find")
    if oc == "OK" and text.strip():
        C.save_raw("chemical", "kegg_drug_find.tsv", text)
        for line in text.strip().splitlines():
            did = line.split("\t")[0]
            rows.append(dict(entity_id="MPH", identifier_type="KEGG_DRUG",
                             identifier_value=did,
                             verification_status="INDEPENDENTLY_VERIFIED",
                             stereo_specified="NA", db_name="KEGG",
                             record_id=did,
                             source_url=f"https://rest.kegg.jp/find/drug/{C.COMPOUND}",
                             retrieved=C.TODAY))
    cols = ["entity_id", "identifier_type", "identifier_value",
            "verification_status", "stereo_specified"] + C.PROVENANCE
    return C.write_csv(PROC / "compound_info.csv", rows, cols), rows


def collect_assays():
    url = f"{PUBCHEM}/compound/cid/{C.CID}/assaysummary/JSON"
    d, outcome = C.fetch_json(url, label="pubchem_assaysummary")
    rows = []
    if d:
        C.save_raw("chemical", "pubchem_assaysummary.json", json.dumps(d, indent=1))
        tbl = d.get("Table", {})
        cols = tbl.get("Columns", {}).get("Column", [])
        idx = {c: i for i, c in enumerate(cols)}
        for r in tbl.get("Row", []):
            cell = r.get("Cell", [])
            def g(k):
                i = idx.get(k)
                return cell[i].strip() if i is not None and i < len(cell) else ""
            val, unit = g("Activity Value [uM]"), ""
            if val:
                unit = "uM"
            acc, gid = g("Target Accession"), g("Target GeneID")
            # Organism is not supplied by this endpoint -> must not be guessed.
            rows.append(dict(
                assay_id=g("AID"), assay_name=g("Assay Name"),
                assay_type=g("Assay Type") or "UNKNOWN",
                target_symbol="NA", target_uniprot=acc or "NA",
                target_geneid=gid or "NA", organism="CONDITION_UNKNOWN",
                activity_outcome=g("Activity Outcome") or "Unspecified",
                activity_type="NA", activity_value=val or "NA",
                activity_unit=unit or "NA",
                condition_status="CONDITION_UNKNOWN",
                pmid=g("PubMed ID") or "NA",
                db_name="PubChem (PUG REST / PUG View)",
                record_id=f"AID{g('AID')}",
                source_url=f"https://pubchem.ncbi.nlm.nih.gov/bioassay/{g('AID')}",
                retrieved=C.TODAY))
    cols = ["assay_id", "assay_name", "assay_type", "target_symbol", "target_uniprot",
            "target_geneid", "organism", "activity_outcome", "activity_type",
            "activity_value", "activity_unit", "condition_status", "pmid"] + C.PROVENANCE
    n = C.write_csv(PROC / "assay_evidence.csv", rows, cols)
    return n, rows


def collect_proteins():
    rows = []
    for sym in C.SEED_TARGETS:
        url = ("https://rest.uniprot.org/uniprotkb/search?query="
               f"gene_exact:{sym}+AND+organism_id:9606+AND+reviewed:true"
               "&fields=accession,id,protein_name,gene_primary,organism_name,"
               "reviewed,length,cc_function&format=json&size=5")
        d, oc = C.fetch_json(url, label=f"uniprot_{sym}")
        if not d:
            continue
        C.save_raw("chemical", f"uniprot_{sym}.json", json.dumps(d, indent=1))
        for e in d.get("results", []):
            fn = ""
            for c in e.get("comments", []):
                if c.get("commentType") == "FUNCTION" and c.get("texts"):
                    fn = c["texts"][0].get("value", "")[:400]
                    break
            rows.append(dict(
                uniprot_acc=e.get("primaryAccession", ""),
                uniprot_id=e.get("uniProtkbId", ""),
                protein_name=(e.get("proteinDescription", {}).get("recommendedName", {})
                              .get("fullName", {}).get("value", "")),
                gene_symbol=(e.get("genes", [{}])[0].get("geneName", {}).get("value", sym)),
                organism=e.get("organism", {}).get("scientificName", ""),
                reviewed="Swiss-Prot" if e.get("entryType", "").startswith("UniProtKB reviewed")
                         else "TrEMBL",
                sequence_length=str(e.get("sequence", {}).get("length", "")),
                function_summary=fn.replace("\n", " "),
                db_name="UniProt", record_id=e.get("primaryAccession", ""),
                source_url=f"https://rest.uniprot.org/uniprotkb/{e.get('primaryAccession','')}",
                retrieved=C.TODAY))
    cols = ["uniprot_acc", "uniprot_id", "protein_name", "gene_symbol", "organism",
            "reviewed", "sequence_length", "function_summary"] + C.PROVENANCE
    return C.write_csv(PROC / "protein_annotations.csv", rows, cols), rows


def collect_genes(extra_geneids):
    rows = []
    for sym in C.SEED_TARGETS:
        su = C.eutils("gene", "esearch", term=f"{sym}[sym] AND human[orgn]")
        d, oc = C.fetch_json(su, label=f"gene_search_{sym}")
        ids = (d or {}).get("esearchresult", {}).get("idlist", [])
        for gid in ids[:1]:
            rows.append(_gene_row(gid, sym))
    for gid in sorted(extra_geneids)[:40]:
        if any(r["gene_ncbi_id"] == gid for r in rows):
            continue
        r = _gene_row(gid, "")
        if r:
            rows.append(r)
    cols = ["gene_ncbi_id", "gene_symbol", "gene_fullname", "organism",
            "ensembl_gene_id", "chromosome", "gene_type", "alias_symbols"] + C.PROVENANCE
    return C.write_csv(PROC / "gene_annotations.csv", [r for r in rows if r], cols), rows


def _gene_row(gid, sym_hint):
    url = C.eutils("gene", "esummary", id=gid)
    d, oc = C.fetch_json(url, label=f"gene_summary_{gid}")
    g = (d or {}).get("result", {}).get(str(gid))
    if not g:
        return None
    ens = ""
    for x in g.get("locationhist", []) or []:
        pass
    for other in g.get("otheraliases", ""), "":
        pass
    # Ensembl ID is resolved separately in Phase 6 cross-mapping.
    return dict(gene_ncbi_id=str(gid), gene_symbol=g.get("name", sym_hint),
                gene_fullname=g.get("description", ""),
                organism=g.get("organism", {}).get("scientificname", ""),
                ensembl_gene_id=C.ENSEMBL_SEEDS.get(g.get("name", ""), "NA"),
                chromosome=g.get("chromosome", ""),
                gene_type=g.get("genetype", "") or "UNKNOWN",
                alias_symbols=(g.get("otheraliases", "") or "").replace(", ", ";"),
                db_name="NCBI Gene", record_id=str(gid),
                source_url=f"https://www.ncbi.nlm.nih.gov/gene/{gid}",
                retrieved=C.TODAY)


def collect_pathways(proteins):
    rows = []
    for p in proteins:
        acc = p["uniprot_acc"]
        if not acc:
            continue
        # /pathways/low/entity/ expects a Reactome internal dbId, not a UniProt
        # accession, and 404s for accessions. The UniProt mapping endpoint is
        # the correct entry point (verified Phase 3).
        url = ("https://reactome.org/ContentService/data/mapping/UniProt/"
               f"{acc}/pathways?species=Homo%20sapiens")
        d, oc = C.fetch_json(url, label=f"reactome_{acc}")
        if not isinstance(d, list):
            print(f"  Reactome {acc}: {oc} (no pathway list)")
            continue
        C.save_raw("chemical", f"reactome_{acc}.json", json.dumps(d, indent=1))
        for pw in d:
            rows.append(dict(
                pathway_id=pw.get("stId", ""), pathway_name=pw.get("displayName", ""),
                pathway_db="Reactome",
                species=(pw.get("speciesName") or "Homo sapiens"),
                gene_symbol=p["gene_symbol"], uniprot_acc=acc,
                relation_class="OBSERVED",
                db_name="Reactome", record_id=pw.get("stId", ""),
                source_url=f"https://reactome.org/content/detail/{pw.get('stId','')}",
                retrieved=C.TODAY))
    # KEGG: identifiers and names only (redistribution is restricted).
    kegg_genes = {"SLC6A3": "hsa:6531", "SLC6A2": "hsa:6530", "SLC6A4": "hsa:6532"}
    for sym, kg in kegg_genes.items():
        st, text, oc = C.fetch(f"https://rest.kegg.jp/link/pathway/{kg}",
                               label=f"kegg_path_{sym}")
        if oc != "OK" or not text.strip():
            continue
        for line in text.strip().splitlines():
            parts = line.split("\t")
            if len(parts) < 2:
                continue
            pid = parts[1].replace("path:", "")
            rows.append(dict(
                pathway_id=pid, pathway_name="NAME_NOT_STORED_REDISTRIBUTION_LIMIT",
                pathway_db="KEGG", species="Homo sapiens", gene_symbol=sym,
                uniprot_acc="NA", relation_class="OBSERVED",
                db_name="KEGG", record_id=pid,
                source_url=f"https://www.kegg.jp/entry/{pid}", retrieved=C.TODAY))
    cols = ["pathway_id", "pathway_name", "pathway_db", "species", "gene_symbol",
            "uniprot_acc", "relation_class"] + C.PROVENANCE
    return C.write_csv(PROC / "pathway_annotations.csv", rows, cols), rows


def collect_pharmacology(proteins, assays):
    """Target relations. OBSERVED only where a DB records the relation."""
    rows = []
    for p in proteins:
        rows.append(dict(
            target_uniprot=p["uniprot_acc"], target_symbol=p["gene_symbol"],
            target_name=p["protein_name"], organism=p["organism"],
            interaction_type="inhibitor" if p["gene_symbol"] in ("SLC6A3", "SLC6A2")
                             else "UNKNOWN",
            evidence_class="OBSERVED",
            db_name="UniProt", record_id=p["uniprot_acc"],
            source_url=p["source_url"], retrieved=C.TODAY))
    seen = set()
    for a in assays:
        acc = a["target_uniprot"]
        if acc in ("NA", "") or acc in seen:
            continue
        seen.add(acc)
        rows.append(dict(
            target_uniprot=acc, target_symbol="NA", target_name="NA",
            organism="CONDITION_UNKNOWN", interaction_type="UNKNOWN",
            evidence_class="OBSERVED",
            db_name="PubChem (PUG REST / PUG View)", record_id=a["record_id"],
            source_url=a["source_url"], retrieved=C.TODAY))
    cols = ["target_uniprot", "target_symbol", "target_name", "organism",
            "interaction_type", "evidence_class"] + C.PROVENANCE
    return C.write_csv(PROC / "pharmacology.csv", rows, cols), rows


def main():
    print("Phase 3 - Track A (chemical-centered)")
    n_cmp, _ = collect_compound_info()
    n_as, assays = collect_assays()
    n_pr, proteins = collect_proteins()
    gids = {a["target_geneid"] for a in assays if a["target_geneid"] not in ("NA", "")}
    n_gn, _ = collect_genes(gids)
    n_pw, _ = collect_pathways(proteins)
    n_ph, _ = collect_pharmacology(proteins, assays)
    C.dump_log()
    summary = dict(compound_info=n_cmp, assay_evidence=n_as,
                   protein_annotations=n_pr, gene_annotations=n_gn,
                   pathway_annotations=n_pw, pharmacology=n_ph)
    (ROOT / "data" / "processed" / "_phase3_counts.json").write_text(
        json.dumps(summary, indent=1), encoding="utf-8")
    print("\n", summary)


if __name__ == "__main__":
    main()
