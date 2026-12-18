"""Phase 5 - Track C: pharmacogenomics, clinical safety, literature.

Rules enforced here:
  * negative / non-significant findings are KEPT (significance == 'no')
  * PMIDs are extracted per annotation so Phase 10 can separate DB record count
    from unique publication count
  * FAERS is collected only as aggregate counts and is NEVER joined to genotype
  * sample size absent from the abstract stays NOT_REPORTED_IN_ABSTRACT
"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_lib as C  # noqa: E402

C.utf8_stdout()
PROC = C.ROOT / "data" / "processed"
PGX = "https://api.clinpgx.org/v1/data"
MPH_ACC = "PA450464"          # ClinPGx chemical accession, resolved in Phase 5

PUBMED_QUERIES = {
    "Q01": "methylphenidate[tiab] AND (pharmacogenomic*[tiab] OR pharmacogenetic*[tiab])",
    "Q02": "methylphenidate[tiab] AND (adverse effect*[tiab] OR adverse event*[tiab] OR side effect*[tiab])",
    "Q03": "methylphenidate[tiab] AND (drug interaction*[tiab] OR coadministration[tiab])",
    "Q04": "methylphenidate[tiab] AND (SLC6A3[tiab] OR DAT1[tiab] OR dopamine transporter[tiab])",
    "Q05": "methylphenidate[tiab] AND (seizure[tiab] OR tic[tiab] OR psychosis[tiab] OR insomnia[tiab])",
    "Q06": "methylphenidate[tiab] AND pharmacokinetic*[tiab] AND (CES1[tiab] OR carboxylesterase[tiab])",
}
QUERY_FOCUS = {"Q01": "pharmacogenomics", "Q02": "adverse_event", "Q03": "drug_interaction",
               "Q04": "mechanism", "Q05": "adverse_event", "Q06": "pk"}

PMID_RE = re.compile(r"/pubmed/(\d+)|pmid[:/ ]*(\d+)", re.I)


def _pmid_of(lit):
    """Extract a true PMID from a ClinPGx literature object.

    crossReferences lists "PubMed Central" BEFORE "PubMed", and a prefix match
    on "pubmed" therefore captures the PMC accession instead of the PMID. A PMC
    ID is not a PMID: counting both makes one publication look like two and
    corrupts every unique-publication denominator. The resource name is matched
    exactly and the value must be numeric.
    """
    if not isinstance(lit, dict):
        return "NA"
    for x in lit.get("crossReferences", []) or []:
        if str(x.get("resource", "")).strip().lower() == "pubmed":
            rid = str(x.get("resourceId", "")).strip()
            if rid.isdigit():
                return rid
    for k in ("pmid", "pubMedId"):
        val = str(lit.get(k) or "").strip()
        if val.isdigit():
            return val
    for k in ("_sameAs", "url"):
        m = re.search(r"/pubmed/(\d+)", str(lit.get(k, "")))
        if m:
            return m.group(1)
    return "NA"


def _doi_of(lit):
    """DOI from the same crossReferences block; never constructed."""
    if not isinstance(lit, dict):
        return "NA"
    for x in lit.get("crossReferences", []) or []:
        if str(x.get("resource", "")).strip().lower() == "doi":
            rid = str(x.get("resourceId", "")).strip()
            if rid.startswith("10."):
                return rid
    return "NA"


def _lit_meta(lit):
    """Title / journal / year, used to build references.csv in Phase 14."""
    if not isinstance(lit, dict):
        return "NA", "NA", "NA"
    return (str(lit.get("title") or "NA")[:300],
            str(lit.get("journal") or "NA")[:200],
            str(lit.get("year") or "NA"))


def collect_clinical_annotations():
    url = f"{PGX}/clinicalAnnotation?relatedChemicals.accessionId={MPH_ACC}&view=max"
    d, oc = C.fetch_json(url, label="clinpgx_clinical_annotation")
    rows, params, neg = [], [], 0
    if d:
        C.save_raw("pharmacogenomics", "clinpgx_clinical_annotations.json",
                   json.dumps(d, indent=1))
        for a in d.get("data", []):
            loc = a.get("location") or {}
            genes = ";".join(g.get("symbol", "") for g in loc.get("genes", []) or [])
            var = loc.get("displayName", "") or ""
            rsid = var if C.RS.match(var) else "NA"
            cats = a.get("types") or []
            vas = a.get("variantAnnotations") or []
            pmids = sorted({p for p in (_pmid_of(v.get("literature")) for v in vas)
                            if p != "NA"})
            rows.append(dict(
                annotation_id=a.get("accessionId", ""),
                annotation_type="clinical_annotation",
                variant_rsid=rsid, variant_label=var, gene_symbol=genes,
                drug="methylphenidate",
                phenotype_category=";".join(cats) or "Other",
                evidence_level=str((a.get("levelOfEvidence") or {}).get("term", "UNKNOWN")),
                score=str(a.get("score", "")),
                pediatric=str(a.get("pediatric", "")),
                pmid_list=";".join(pmids), pmid_count=str(len(pmids)),
                variant_annotation_count=str(len(vas)),
                db_name="ClinPGx (PharmGKB 계열 약물유전체 지식베이스)",
                record_id=a.get("accessionId", ""),
                source_url=f"https://www.clinpgx.org/clinicalAnnotation/{a.get('accessionId','')}",
                retrieved=C.TODAY))
            # Study-level parameters drive the H5 stratification analysis.
            for v in vas:
                sig = ((v.get("significance") or {}).get("term", "UNKNOWN"))
                if sig == "no":
                    neg += 1
                for sp in v.get("studyParameters") or []:
                    eth = sp.get("populationEthnicity") or {}
                    ethn = ";".join(eth.get("ethnicities") or []) or (
                        "UNKNOWN" if eth.get("unknown") else "NA")
                    pts = ";".join(p.get("term", "") for p in sp.get("populationTypes") or [])
                    # ClinVar-style sentinel: the API returns -1, not null, for
                    # a value the curator could not record. Treating -1 as a
                    # count would fabricate cohort sizes.
                    def num(x):
                        return str(int(x)) if isinstance(x, (int, float)) and x > 0 \
                            else "NOT_REPORTED_IN_SOURCE"
                    n_cases = sp.get("studyCases")
                    n_ctrl = sp.get("studyControls")
                    n_tot = None
                    if isinstance(n_cases, (int, float)) and n_cases > 0:
                        n_tot = n_cases + (n_ctrl if isinstance(n_ctrl, (int, float))
                                           and n_ctrl > 0 else 0)
                    # studyTypes is a list of plain strings here, not of
                    # ontology objects like populationTypes.
                    stypes = ";".join(
                        s.get("term", "") if isinstance(s, dict) else str(s)
                        for s in sp.get("studyTypes") or []) or "NOT_REPORTED_IN_SOURCE"
                    def fl(x):
                        return str(x) if isinstance(x, (int, float)) and x > -1 \
                            else "NOT_REPORTED_IN_SOURCE"
                    params.append(dict(
                        annotation_id=a.get("accessionId", ""),
                        variant_annotation_id=v.get("accessionId", ""),
                        pmid=_pmid_of(v.get("literature")),
                        doi=_doi_of(v.get("literature")),
                        title=_lit_meta(v.get("literature"))[0],
                        journal=_lit_meta(v.get("literature"))[1],
                        pub_year=_lit_meta(v.get("literature"))[2],
                        gene_symbol=v.get("geneSymbol", "") or genes,
                        phenotype_category=";".join(
                            p.get("term", "") for p in v.get("phenotypeCategories") or []),
                        significance=sig,
                        is_associated=str(v.get("isAssociated", "")),
                        assay_type=v.get("assayType", "") or "NA",
                        study_cohort=(sp.get("characteristics") or "NA")[:200],
                        population_ethnicity=ethn, population_types=pts or "NA",
                        pediatric=str(sp.get("pediatric", "")),
                        n_cases=num(n_cases), n_controls=num(n_ctrl),
                        n_subjects=num(n_tot),
                        study_types=stypes,
                        characteristics_type=sp.get("characteristicsType") or "NA",
                        pvalue=str(sp.get("pvalueString") or "NOT_REPORTED_IN_SOURCE"),
                        ci_start=fl(sp.get("confidenceIntervalStart")),
                        ci_stop=fl(sp.get("confidenceIntervalStop")),
                        ratio_stat=fl(sp.get("ratioStat")),
                        ratio_stat_type=(sp.get("ratioStatType") or {}).get("term", "NA")
                        if isinstance(sp.get("ratioStatType"), dict)
                        else (sp.get("ratioStatType") or "NA"),
                        used_for_scoring=str(sp.get("usedForScoring", "")),
                        db_name="ClinPGx (PharmGKB 계열 약물유전체 지식베이스)",
                        record_id=v.get("accessionId", ""),
                        source_url=f"https://www.clinpgx.org/variantAnnotation/{v.get('accessionId','')}",
                        retrieved=C.TODAY))
    cols = ["annotation_id", "annotation_type", "variant_rsid", "variant_label",
            "gene_symbol", "drug", "phenotype_category", "evidence_level", "score",
            "pediatric", "pmid_list", "pmid_count", "variant_annotation_count"] + C.PROVENANCE
    n1 = C.write_csv(PROC / "pgx_evidence.csv", rows, cols)
    pcols = ["annotation_id", "variant_annotation_id", "pmid", "doi", "title",
             "journal", "pub_year", "gene_symbol",
             "phenotype_category", "significance", "is_associated", "assay_type",
             "study_cohort", "population_ethnicity", "population_types", "pediatric",
             "n_cases", "n_controls", "n_subjects", "study_types",
             "characteristics_type", "pvalue", "ci_start", "ci_stop",
             "ratio_stat", "ratio_stat_type", "used_for_scoring"] + C.PROVENANCE
    n2 = C.write_csv(PROC / "pgx_study_parameters.csv", params, pcols)
    print(f"     negative/non-significant variant annotations retained: {neg}")
    return n1, n2, rows


def collect_variant_annotations():
    url = f"{PGX}/variantAnnotation?relatedChemicals.accessionId={MPH_ACC}&view=base"
    d, oc = C.fetch_json(url, label="clinpgx_variant_annotation")
    rows = []
    if d:
        C.save_raw("pharmacogenomics", "clinpgx_variant_annotations.json",
                   json.dumps(d, indent=1))
        for v in d.get("data", []):
            loc = v.get("location") or {}
            var = loc.get("displayName", "") or ""
            rows.append(dict(
                annotation_id=v.get("accessionId", ""),
                annotation_type="variant_annotation",
                variant_rsid=var if C.RS.match(var) else "NA",
                variant_label=var,
                gene_symbol=v.get("geneSymbol", "") or ";".join(
                    g.get("symbol", "") for g in loc.get("genes", []) or []),
                drug="methylphenidate",
                phenotype_category=";".join(
                    p.get("term", "") for p in v.get("phenotypeCategories") or []) or "Other",
                evidence_level="NA",
                score=str(v.get("score", "")),
                pediatric=str(v.get("pediatric", "")),
                significance=(v.get("significance") or {}).get("term", "UNKNOWN"),
                is_associated=str(v.get("isAssociated", "")),
                pmid_list=_pmid_of(v.get("literature")),
                pmid_count="1" if _pmid_of(v.get("literature")) != "NA" else "0",
                doi=_doi_of(v.get("literature")),
                title=_lit_meta(v.get("literature"))[0],
                journal=_lit_meta(v.get("literature"))[1],
                pub_year=_lit_meta(v.get("literature"))[2],
                db_name="ClinPGx (PharmGKB 계열 약물유전체 지식베이스)",
                record_id=v.get("accessionId", ""),
                source_url=f"https://www.clinpgx.org/variantAnnotation/{v.get('accessionId','')}",
                retrieved=C.TODAY))
    cols = ["annotation_id", "annotation_type", "variant_rsid", "variant_label",
            "gene_symbol", "drug", "phenotype_category", "evidence_level", "score",
            "pediatric", "significance", "is_associated", "pmid_list",
            "pmid_count", "doi", "title", "journal", "pub_year"] + C.PROVENANCE
    return C.write_csv(PROC / "pgx_variant_annotations.csv", rows, cols), rows


def collect_pubmed():
    meta, screen = [], []
    totals = {}
    for qid, term in PUBMED_QUERIES.items():
        su = C.eutils("pubmed", "esearch", term=term, retmax=C.MAX_RECORDS_PER_QUERY)
        d, oc = C.fetch_json(su, label=f"pubmed_{qid}")
        res = (d or {}).get("esearchresult", {})
        ids = res.get("idlist", [])
        totals[qid] = dict(total=int(res.get("count", 0) or 0), retrieved=len(ids),
                           truncated=int(res.get("count", 0) or 0) > len(ids))
        print(f"     {qid}: total={totals[qid]['total']} retrieved={len(ids)}"
              f"{' (TRUNCATED)' if totals[qid]['truncated'] else ''}")
        for chunk_start in range(0, len(ids), 200):
            chunk = ids[chunk_start:chunk_start + 200]
            fu = C.eutils("pubmed", "efetch", id=",".join(chunk), retmode="xml")
            st, xml, oc2 = C.fetch(fu, label=f"pubmed_fetch_{qid}_{chunk_start}")
            if oc2 != "OK":
                continue
            C.save_raw("clinical_safety", f"pubmed_{qid}_{chunk_start}.xml", xml)
            try:
                root = ET.fromstring(xml)
            except ET.ParseError:
                continue
            for art in root.findall(".//PubmedArticle"):
                pmid = (art.findtext(".//PMID") or "").strip()
                ptypes = [p.text or "" for p in art.findall(".//PublicationType")]
                low = " ".join(ptypes).lower()
                if "review" in low or "meta-analysis" in low:
                    pcls = "REVIEW"
                elif "guideline" in low or "practice guideline" in low:
                    pcls = "GUIDELINE"
                elif any("journal article" in p.lower() or "clinical trial" in p.lower()
                         for p in ptypes):
                    pcls = "PRIMARY"
                else:
                    pcls = "UNKNOWN"
                retracted = "retracted publication" in low
                doi = ""
                for aid in art.findall(".//ArticleId"):
                    if aid.get("IdType") == "doi":
                        doi = (aid.text or "").strip()
                year = (art.findtext(".//PubDate/Year")
                        or (art.findtext(".//PubDate/MedlineDate") or "")[:4] or "")
                title = (art.findtext(".//ArticleTitle") or "").replace("\n", " ").strip()
                abstract = " ".join(
                    (t.text or "") for t in art.findall(".//AbstractText"))
                authors = art.findall(".//Author")
                first = ""
                if authors:
                    first = (authors[0].findtext("LastName") or "")
                meta.append(dict(
                    pmid=pmid, doi=doi or "NA", title=title[:400],
                    journal=(art.findtext(".//Journal/Title") or "")[:200],
                    pub_year=year or "NA",
                    publication_class=pcls,
                    publication_types=";".join(ptypes)[:250],
                    study_focus=QUERY_FOCUS[qid],
                    query_id=qid,
                    has_abstract=str(bool(abstract.strip())),
                    sample_size=_sample_size(abstract),
                    population_descriptor=_population(abstract),
                    cohort_key=f"{first}|{year}|{_sample_size(abstract)}",
                    db_name="PubMed", record_id=pmid,
                    source_url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    retrieved=C.TODAY))
                if retracted:
                    dec, reason = "EXCLUDED", "EXCL_RETRACTED"
                elif not abstract.strip():
                    dec, reason = "EXCLUDED", "EXCL_NO_ABSTRACT"
                else:
                    dec, reason = "INCLUDED", "NA"
                screen.append(dict(query_id=qid, pmid=pmid, screening_decision=dec,
                                   exclusion_reason=reason, db_name="PubMed",
                                   record_id=pmid,
                                   source_url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                                   retrieved=C.TODAY))
    # Deduplicate by (pmid, query) but keep the per-query link for RQ auditing.
    cols = ["pmid", "doi", "title", "journal", "pub_year", "publication_class",
            "publication_types", "study_focus", "query_id", "has_abstract",
            "sample_size", "population_descriptor", "cohort_key"] + C.PROVENANCE
    n1 = C.write_csv(PROC / "study_metadata.csv", meta, cols)
    scols = ["query_id", "pmid", "screening_decision", "exclusion_reason"] + C.PROVENANCE
    n2 = C.write_csv(PROC / "literature_screening.csv", screen, scols)
    (C.ROOT / "data" / "raw" / "clinical_safety" / "_pubmed_totals.json").write_text(
        json.dumps(totals, indent=1), encoding="utf-8")
    return n1, n2, meta, totals


N_RE = re.compile(r"\b(?:n\s*=\s*|a total of |we (?:studied|enrolled|included) )(\d{2,6})\b", re.I)
POP_RE = re.compile(r"\b(children|adolescent[s]?|adult[s]?|healthy volunteer[s]?|"
                    r"healthy subject[s]?|patients?)\b", re.I)


def _sample_size(abstract: str) -> str:
    """Only report a sample size the abstract states literally."""
    if not abstract:
        return "NOT_REPORTED_IN_ABSTRACT"
    m = N_RE.search(abstract)
    return m.group(1) if m else "NOT_REPORTED_IN_ABSTRACT"


def _population(abstract: str) -> str:
    if not abstract:
        return "NOT_REPORTED_IN_ABSTRACT"
    found = sorted({m.group(1).lower() for m in POP_RE.finditer(abstract)})
    return ";".join(found) if found else "NOT_REPORTED_IN_ABSTRACT"


SECTIONS = ("BOXED WARNING", "WARNINGS", "ADVERSE REACTIONS", "DRUG INTERACTIONS",
            "CONTRAINDICATIONS", "WARNINGS AND PRECAUTIONS")


def collect_dailymed():
    url = ("https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json"
           f"?drug_name={C.COMPOUND}&pagesize=100")
    d, oc = C.fetch_json(url, label="dailymed_list")
    rows = []
    setids = []
    if d:
        C.save_raw("clinical_safety", "dailymed_spls.json", json.dumps(d, indent=1))
        for s in d.get("data", []):
            setids.append((s.get("setid", ""), s.get("title", "")[:200]))
    print(f"     DailyMed SPL records listed: {len(setids)}")
    for setid, title in setids[:12]:      # scope limit: 12 labels
        xu = f"https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/{setid}.xml"
        st, xml, oc2 = C.fetch(xu, label=f"dailymed_{setid}")
        if oc2 != "OK":
            continue
        C.save_raw("clinical_safety", f"dailymed_{setid}.xml", xml)
        try:
            root = ET.fromstring(xml)
        except ET.ParseError:
            continue
        ns = {"v3": "urn:hl7-org:v3"}
        for comp in root.iter():
            if not comp.tag.endswith("}section") and comp.tag != "section":
                continue
            title_el = None
            for ch in comp:
                if ch.tag.endswith("}title") or ch.tag == "title":
                    title_el = ch
                    break
            sec_title = "".join(title_el.itertext()).strip().upper() if title_el is not None else ""
            if not any(s in sec_title for s in SECTIONS):
                continue
            text = " ".join("".join(t.itertext()) for t in comp)
            text = re.sub(r"\s+", " ", text).strip()
            if len(text) < 40:
                continue
            canon = next((s for s in SECTIONS if s in sec_title), "OTHER")
            rows.append(dict(
                setid=setid, product_name=title, section_name=canon,
                section_title_raw=sec_title[:150],
                topic=_topic(text), text_excerpt=text[:1200],
                evidence_directness="INDIRECT",
                publication_class="LABEL", linked_pmid="NA",
                db_name="DailyMed", record_id=f"{setid}|{canon}",
                source_url=f"https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid={setid}",
                retrieved=C.TODAY))
    cols = ["setid", "product_name", "section_name", "section_title_raw", "topic",
            "text_excerpt", "evidence_directness", "publication_class",
            "linked_pmid"] + C.PROVENANCE
    return C.write_csv(PROC / "clinical_safety_evidence.csv", rows, cols), rows


TOPIC_TERMS = {
    "MAOI": "maoi_interaction", "monoamine oxidase": "maoi_interaction",
    "seizure": "seizure", "tic": "tics", "psychosis": "psychiatric",
    "psychotic": "psychiatric", "priapism": "priapism",
    "peripheral vasculopathy": "peripheral_vasculopathy",
    "Raynaud": "peripheral_vasculopathy", "blood pressure": "cardiovascular",
    "sudden death": "cardiovascular", "dependence": "abuse_dependence",
    "abuse": "abuse_dependence", "growth": "growth_suppression",
    "CYP": "cyp_interaction", "coumarin": "anticoagulant_interaction",
    "anticonvulsant": "anticonvulsant_interaction",
}


def _topic(text: str) -> str:
    t = text.lower()
    hits = sorted({v for k, v in TOPIC_TERMS.items() if k.lower() in t})
    return ";".join(hits) if hits else "general"


def collect_faers():
    """Aggregate counts only. NEVER joined to genotype data (safety boundary)."""
    rows = []
    specs = [("reaction_pt", "patient.reaction.reactionmeddrapt.exact"),
             ("age_group", "patient.patientagegroup"),
             ("seriousness", "serious"),
             ("report_year", "receivedateformat")]
    for name, field in specs[:3]:
        url = ("https://api.fda.gov/drug/event.json?search="
               f"patient.drug.openfda.generic_name:%22{C.COMPOUND}%22"
               f"&count={field}&limit=50")
        d, oc = C.fetch_json(url, label=f"faers_{name}")
        if not d:
            print(f"     FAERS {name}: {oc}")
            continue
        C.save_raw("clinical_safety", f"faers_{name}.json", json.dumps(d, indent=1))
        for r in d.get("results", []):
            rows.append(dict(
                aggregation=name, term=str(r.get("term", "")),
                report_count=str(r.get("count", "")),
                metric_type="REPORT_COUNT_NOT_INCIDENCE",
                db_name="openFDA FAERS", record_id=f"{name}|{r.get('term','')}",
                source_url=url, retrieved=C.TODAY))
    cols = ["aggregation", "term", "report_count", "metric_type"] + C.PROVENANCE
    return C.write_csv(PROC / "faers_aggregate.csv", rows, cols), rows


def collect_variants_dbsnp(rsids):
    rows = []
    rsids = [r for r in rsids if C.RS.match(r)][:40]
    for rs in rsids:
        url = C.eutils("snp", "esummary", id=rs.replace("rs", ""))
        d, oc = C.fetch_json(url, label=f"dbsnp_{rs}")
        rec = (d or {}).get("result", {}).get(rs.replace("rs", ""))
        if not rec:
            continue
        rows.append(dict(
            variant_rsid=rs, chromosome=str(rec.get("chr", "")),
            position=str(rec.get("chrpos", "")),
            gene_symbol=";".join(g.get("name", "") for g in rec.get("genes", []) or []),
            clinical_significance=str(rec.get("clinical_significance", "") or "NA"),
            snp_class=str(rec.get("snp_class", "")),
            validated=str(rec.get("validated", "")),
            db_name="dbSNP", record_id=rs,
            source_url=f"https://www.ncbi.nlm.nih.gov/snp/{rs}", retrieved=C.TODAY))
    cols = ["variant_rsid", "chromosome", "position", "gene_symbol",
            "clinical_significance", "snp_class", "validated"] + C.PROVENANCE
    return C.write_csv(PROC / "variant_annotations.csv", rows, cols), rows


def main():
    print("Phase 5 - Track C (pharmacogenomics, clinical safety, literature)")
    n_ca, n_sp, ca_rows = collect_clinical_annotations()
    n_va, va_rows = collect_variant_annotations()
    n_lit, n_scr, meta, totals = collect_pubmed()
    n_lbl, _ = collect_dailymed()
    n_fa, _ = collect_faers()
    rsids = {r["variant_rsid"] for r in ca_rows + va_rows if r["variant_rsid"] != "NA"}
    n_var, _ = collect_variants_dbsnp(sorted(rsids))
    C.dump_log()
    summary = dict(pgx_evidence=n_ca, pgx_study_parameters=n_sp,
                   pgx_variant_annotations=n_va, study_metadata=n_lit,
                   literature_screening=n_scr, clinical_safety_evidence=n_lbl,
                   faers_aggregate=n_fa, variant_annotations=n_var,
                   pubmed_query_totals=totals)
    (PROC / "_phase5_counts.json").write_text(json.dumps(summary, indent=1),
                                              encoding="utf-8")
    print("\n", json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
