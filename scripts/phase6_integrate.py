"""Phase 6 - Cleaning and cross-database integration.

The point of this phase is to measure, not to maximise, identifier overlap.
Unmatched and ambiguous links are preserved rather than merged, and record
counts before and after every step are written to data_quality_audit.csv.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_lib as C  # noqa: E402

C.utf8_stdout()
PROC = C.ROOT / "data" / "processed"
INT = C.ROOT / "data" / "integrated"
INT.mkdir(parents=True, exist_ok=True)

audit = []


def rec(check_id, scope, metric, before, after, status, note=""):
    audit.append(dict(check_id=check_id, scope=scope, metric=metric,
                      value_before=str(before), value_after=str(after),
                      status=status, note=note))


def load(name):
    p = PROC / name
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build_entity_mapping(genes, proteins, disease, variants, pathways):
    rows, unmatched = [], []

    # --- gene symbol <-> NCBI Gene ID <-> Ensembl -----------------------------
    sym2ncbi = {g["gene_symbol"]: g["gene_ncbi_id"] for g in genes if g["gene_symbol"]}
    for g in genes:
        ens = g["ensembl_gene_id"]
        status = "MATCHED" if C.ENSG.match(ens or "") else "UNMATCHED"
        rows.append(dict(internal_entity_id=f"GENE:{g['gene_symbol']}",
                         entity_type="gene", source_db="NCBI Gene",
                         source_identifier=g["gene_ncbi_id"],
                         target_db="Ensembl", target_identifier=ens or "NA",
                         mapping_method="CROSSREF_FIELD", mapping_status=status,
                         source_url=g["source_url"], retrieved=g["retrieved"]))
        if status == "UNMATCHED":
            unmatched.append(dict(entity_type="gene", identifier=g["gene_ncbi_id"],
                                  symbol=g["gene_symbol"], source_db="NCBI Gene",
                                  reason="NO_ENSEMBL_CROSSREF_COLLECTED",
                                  source_url=g["source_url"], retrieved=g["retrieved"]))

    # --- protein -> gene ------------------------------------------------------
    for p in proteins:
        st = "MATCHED" if p["gene_symbol"] in sym2ncbi else "UNMATCHED"
        rows.append(dict(internal_entity_id=f"PROT:{p['uniprot_acc']}",
                         entity_type="protein", source_db="UniProt",
                         source_identifier=p["uniprot_acc"], target_db="NCBI Gene",
                         target_identifier=sym2ncbi.get(p["gene_symbol"], "NA"),
                         mapping_method="SYMBOL_LOOKUP", mapping_status=st,
                         source_url=p["source_url"], retrieved=p["retrieved"]))

    # --- disease-side gene (Ensembl) -> Track A gene symbols ------------------
    trackA_syms = set(sym2ncbi) | {p["gene_symbol"] for p in proteins}
    seen = set()
    for d in disease:
        key = (d["ensembl_gene_id"], d["gene_symbol"])
        if key in seen or not d["gene_symbol"]:
            continue
        seen.add(key)
        st = "MATCHED" if d["gene_symbol"] in trackA_syms else "UNMATCHED"
        rows.append(dict(internal_entity_id=f"GENE:{d['gene_symbol']}",
                         entity_type="gene", source_db="Open Targets Platform",
                         source_identifier=d["ensembl_gene_id"],
                         target_db="NCBI Gene / UniProt (Track A)",
                         target_identifier=sym2ncbi.get(d["gene_symbol"], "NA"),
                         mapping_method="SYMBOL_LOOKUP", mapping_status=st,
                         source_url=d["source_url"], retrieved=d["retrieved"]))
        if st == "UNMATCHED":
            unmatched.append(dict(entity_type="gene",
                                  identifier=d["ensembl_gene_id"],
                                  symbol=d["gene_symbol"],
                                  source_db="Open Targets Platform",
                                  reason="TRACK_B_GENE_ABSENT_FROM_TRACK_A",
                                  source_url=d["source_url"], retrieved=d["retrieved"]))

    # --- variant -> gene ------------------------------------------------------
    for v in variants:
        st = "MATCHED" if v["gene_symbol"] else "UNMATCHED"
        rows.append(dict(internal_entity_id=f"VAR:{v['variant_rsid']}",
                         entity_type="variant", source_db="dbSNP",
                         source_identifier=v["variant_rsid"], target_db="NCBI Gene",
                         target_identifier=v["gene_symbol"] or "NA",
                         mapping_method="CROSSREF_FIELD", mapping_status=st,
                         source_url=v["source_url"], retrieved=v["retrieved"]))

    # --- pathway -> protein ---------------------------------------------------
    for pw in pathways:
        st = "MATCHED" if pw["uniprot_acc"] not in ("NA", "") else "UNMATCHED"
        rows.append(dict(internal_entity_id=f"PATH:{pw['pathway_id']}",
                         entity_type="pathway", source_db=pw["pathway_db"],
                         source_identifier=pw["pathway_id"], target_db="UniProt",
                         target_identifier=pw["uniprot_acc"],
                         mapping_method="EXACT_ID" if st == "MATCHED" else "SYMBOL_LOOKUP",
                         mapping_status=st, source_url=pw["source_url"],
                         retrieved=pw["retrieved"]))
    return rows, unmatched


def validate_identifiers(proteins, disease, variants, studies):
    """Format validation. A malformed identifier is reported, never corrected."""
    bad = []
    for p in proteins:
        if not C.UNIPROT.match(p["uniprot_acc"] or ""):
            bad.append(("uniprot", p["uniprot_acc"]))
    ens_bad = {d["ensembl_gene_id"] for d in disease
               if d["ensembl_gene_id"] and not C.ENSG.match(d["ensembl_gene_id"])}
    rs_bad = {v["variant_rsid"] for v in variants
              if not C.RS.match(v["variant_rsid"] or "")}
    pmid_bad = {s["pmid"] for s in studies if not re.fullmatch(r"\d+", s["pmid"] or "")}
    doi_bad = {s["doi"] for s in studies
               if s["doi"] not in ("NA", "") and not s["doi"].startswith("10.")}
    rec("ID01", "UniProt accession", "malformed", len(proteins), len(bad),
        "PASS" if not bad else "FAIL")
    rec("ID02", "Ensembl gene ID", "malformed",
        len({d["ensembl_gene_id"] for d in disease}), len(ens_bad),
        "PASS" if not ens_bad else "FAIL")
    rec("ID03", "dbSNP rsID", "malformed", len(variants), len(rs_bad),
        "PASS" if not rs_bad else "FAIL")
    rec("ID04", "PMID", "malformed", len(studies), len(pmid_bad),
        "PASS" if not pmid_bad else "FAIL")
    rec("ID05", "DOI prefix", "malformed",
        sum(1 for s in studies if s["doi"] not in ("NA", "")), len(doi_bad),
        "PASS" if not doi_bad else "FAIL",
        "DOIs are format-checked only; existence is verified in Phase 13")


def build_evidence_master(pharm, assays, pathways, disease, pgx, pgxva, labels,
                          ppi, studies, genes, variants, faers, compound):
    rows = []

    def add(track, st, si, ot, oi, rel, rcls, cur, pcls, pmid, src):
        rows.append(dict(
            evidence_id=f"E{len(rows)+1:05d}", track=track, subject_type=st,
            subject_id=si, object_type=ot, object_id=oi, relation=rel,
            relation_class=rcls, curation_status=cur, publication_class=pcls,
            pmid=pmid or "NA", db_name=src["db_name"], record_id=src["record_id"],
            source_url=src["source_url"], retrieved=src["retrieved"]))

    for p in pharm:
        add("A", "compound", "MPH", "protein", p["target_uniprot"],
            p["interaction_type"], p["evidence_class"], "CURATED", "UNKNOWN", "", p)
    for a in assays:
        add("A", "compound", "MPH", "assay", a["assay_id"],
            f"assay_outcome:{a['activity_outcome']}", "OBSERVED", "CURATED",
            "PRIMARY" if a["pmid"] != "NA" else "UNKNOWN", a["pmid"], a)
    for pw in pathways:
        add("A", "protein", pw["uniprot_acc"] or pw["gene_symbol"], "pathway",
            pw["pathway_id"], "participates_in", pw["relation_class"], "CURATED",
            "UNKNOWN", "", pw)
    for d in disease:
        add("B", "gene", d["gene_symbol"], "disease", d["disease_id"],
            f"associated_with:{d['evidence_type']}", "OBSERVED", d["curation_status"],
            "UNKNOWN", "", d)
    for e in ppi:
        add("B", "protein", e["protein_a"], "protein", e["protein_b"],
            f"ppi:{e['evidence_channel']}", e["relation_class"],
            "CURATED" if e["evidence_channel"] == "EXPERIMENTAL" else "PREDICTED",
            "UNKNOWN", "", e)
    for g in pgx:
        for pmid in (g["pmid_list"].split(";") if g["pmid_list"] else ["NA"]):
            add("C", "variant", g["variant_rsid"] if g["variant_rsid"] != "NA"
                else g["variant_label"], "phenotype", g["phenotype_category"],
                f"pgx_level:{g['evidence_level']}", "OBSERVED", "CURATED",
                "PRIMARY" if pmid != "NA" else "UNKNOWN", pmid, g)
    for g in pgxva:
        add("C", "variant", g["variant_rsid"] if g["variant_rsid"] != "NA"
            else g["variant_label"], "phenotype", g["phenotype_category"],
            f"variant_annotation:significance={g['significance']}", "OBSERVED",
            "CURATED", "PRIMARY" if g["pmid_list"] != "NA" else "UNKNOWN",
            g["pmid_list"], g)
    for l in labels:
        add("C", "compound", "MPH", "label_section", l["section_name"],
            f"label_topic:{l['topic']}", "OBSERVED", "CURATED", "LABEL", "NA", l)
    # Literature records are evidence in their own right: without them PubMed
    # contributes nothing to the master table even though it is the largest
    # single source of primary publications in this study.
    seen_pmid = set()
    for s in studies:
        if s["pmid"] in seen_pmid:
            continue
        seen_pmid.add(s["pmid"])
        add("C", "literature", s["pmid"], "research_focus", s["study_focus"],
            f"publication:{s['publication_class']}", "OBSERVED", "CURATED",
            s["publication_class"], s["pmid"], s)
    for g in genes:
        add("A", "gene", g["gene_symbol"], "gene_record", g["gene_ncbi_id"],
            "gene_annotation", "OBSERVED", "CURATED", "UNKNOWN", "", g)
    for v in variants:
        add("C", "variant", v["variant_rsid"], "genomic_location",
            f"chr{v['chromosome']}:{v['position']}", "variant_annotation",
            "OBSERVED", "CURATED", "UNKNOWN", "", v)
    for f in faers:
        add("C", "compound", "MPH", "adverse_event_term", f["term"],
            f"faers_report_count:{f['report_count']}", "OBSERVED", "CURATED",
            "UNKNOWN", "", f)
    for c in compound:
        add("A", "compound", c["entity_id"], "identifier", c["identifier_type"],
            f"identifier_value:{c['identifier_value'][:60]}", "OBSERVED",
            "CURATED", "UNKNOWN", "", c)
    return rows


def main():
    print("Phase 6 - cleaning and cross-database integration")
    genes = load("gene_annotations.csv")
    proteins = load("protein_annotations.csv")
    pathways = load("pathway_annotations.csv")
    disease = load("disease_evidence.csv")
    variants = load("variant_annotations.csv")
    pgx = load("pgx_evidence.csv")
    pgxva = load("pgx_variant_annotations.csv")
    labels = load("clinical_safety_evidence.csv")
    ppi = load("ppi_evidence.csv")
    pharm = load("pharmacology.csv")
    assays = load("assay_evidence.csv")
    studies = load("study_metadata.csv")

    inputs = dict(gene=len(genes), protein=len(proteins), pathway=len(pathways),
                  disease=len(disease), variant=len(variants), pgx=len(pgx),
                  pgx_variant=len(pgxva), label=len(labels), ppi=len(ppi),
                  pharmacology=len(pharm), assay=len(assays), study=len(studies))
    total_in = sum(inputs.values())
    print(f"  input rows: {total_in}")

    validate_identifiers(proteins, disease, variants, studies)

    emap, unmatched = build_entity_mapping(genes, proteins, disease, variants, pathways)
    mcount = Counter(r["mapping_status"] for r in emap)
    rec("MAP01", "entity_mapping", "rows", 0, len(emap), "PASS")
    rec("MAP02", "entity_mapping", "MATCHED", len(emap), mcount["MATCHED"], "PASS")
    rec("MAP03", "entity_mapping", "UNMATCHED", len(emap), mcount["UNMATCHED"],
        "PASS", "unmatched links are preserved, not merged")

    faers = load("faers_aggregate.csv")
    compound = load("compound_info.csv")
    master = build_evidence_master(pharm, assays, pathways, disease, pgx, pgxva,
                                   labels, ppi, studies, genes, variants,
                                   faers, compound)
    rec("INT01", "evidence_master", "rows_in_vs_out", total_in, len(master), "PASS",
        "pgx rows fan out per PMID; label/assay rows map 1:1")

    # --- provenance completeness: every row must carry all four fields --------
    missing = [r for r in master
               if not all(r.get(k) for k in ("db_name", "source_url", "retrieved"))]
    rec("PROV01", "evidence_master", "rows_missing_provenance", len(master),
        len(missing), "PASS" if not missing else "FAIL")

    # --- the headline integration measurement (RQ4) ---------------------------
    trackA = {p["gene_symbol"] for p in proteins if p["gene_symbol"]}
    trackA |= {g["gene_symbol"] for g in genes if g["gene_symbol"]}
    trackB = {d["gene_symbol"] for d in disease if d["gene_symbol"]}
    shared = trackA & trackB
    rec("RQ4A", "gene symbols", "track_A_unique", 0, len(trackA), "PASS")
    rec("RQ4B", "gene symbols", "track_B_unique", 0, len(trackB), "PASS")
    rec("RQ4C", "gene symbols", "shared_A_and_B", 0, len(shared), "PASS",
        ";".join(sorted(shared)) if shared else "no overlap")
    jacc = len(shared) / len(trackA | trackB) if (trackA | trackB) else 0
    rec("RQ4D", "gene symbols", "jaccard_A_B", 0, f"{jacc:.4f}", "PASS")

    # --- duplicate-evidence groundwork (RQ7/H3) -------------------------------
    pgx_records = len(pgx) + len(pgxva)
    pgx_pmids = set()
    for g in pgx:
        pgx_pmids |= {x for x in g["pmid_list"].split(";") if x and x != "NA"}
    for g in pgxva:
        if g["pmid_list"] not in ("NA", ""):
            pgx_pmids.add(g["pmid_list"])
    rec("DUP01", "ClinPGx", "db_records", 0, pgx_records, "PASS")
    rec("DUP02", "ClinPGx", "unique_pmids", pgx_records, len(pgx_pmids), "PASS")
    rec("DUP03", "ClinPGx", "records_per_pmid", pgx_records,
        f"{pgx_records/len(pgx_pmids):.3f}" if pgx_pmids else "NOT_EVALUABLE", "PASS")

    # --- missingness ----------------------------------------------------------
    cu = sum(1 for a in assays if a["condition_status"] == "CONDITION_UNKNOWN")
    rec("MISS01", "assay_evidence", "CONDITION_UNKNOWN", len(assays), cu, "PASS",
        "organism not supplied by the PubChem assaysummary endpoint")
    nr = sum(1 for s in studies if s["sample_size"] == "NOT_REPORTED_IN_ABSTRACT")
    rec("MISS02", "study_metadata", "sample_size_not_in_abstract", len(studies), nr,
        "PASS", "not imputed")

    C.write_csv(INT / "entity_mapping.csv", emap,
                ["internal_entity_id", "entity_type", "source_db", "source_identifier",
                 "target_db", "target_identifier", "mapping_method", "mapping_status",
                 "source_url", "retrieved"])
    C.write_csv(INT / "unmatched_records.csv", unmatched,
                ["entity_type", "identifier", "symbol", "source_db", "reason",
                 "source_url", "retrieved"])
    C.write_csv(INT / "evidence_master.csv", master,
                ["evidence_id", "track", "subject_type", "subject_id", "object_type",
                 "object_id", "relation", "relation_class", "curation_status",
                 "publication_class", "pmid", "db_name", "record_id", "source_url",
                 "retrieved"])
    C.write_csv(INT / "data_quality_audit.csv", audit,
                ["check_id", "scope", "metric", "value_before", "value_after",
                 "status", "note"])
    (INT / "_phase6_counts.json").write_text(json.dumps(
        dict(inputs=inputs, total_input_rows=total_in,
             entity_mapping=len(emap), evidence_master=len(master),
             unmatched=len(unmatched),
             track_a_genes=len(trackA), track_b_genes=len(trackB),
             shared_genes=sorted(shared), jaccard=round(jacc, 4),
             clinpgx_records=pgx_records, clinpgx_unique_pmids=len(pgx_pmids)),
        indent=1), encoding="utf-8")
    print(f"\n  Track A genes={len(trackA)}  Track B genes={len(trackB)}  "
          f"shared={len(shared)} -> {sorted(shared)}")
    print(f"  ClinPGx records={pgx_records}  unique PMIDs={len(pgx_pmids)}  "
          f"ratio={pgx_records/len(pgx_pmids):.3f}" if pgx_pmids else "")
    fails = [a for a in audit if a["status"] == "FAIL"]
    print(f"  audit checks: {len(audit)}  FAIL={len(fails)}")
    for f in fails:
        print("   FAIL:", f["check_id"], f["scope"], f["metric"], f["value_after"])


if __name__ == "__main__":
    main()
