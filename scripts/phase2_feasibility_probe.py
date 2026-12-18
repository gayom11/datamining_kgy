"""Phase 2 - Database feasibility probe.

Sends ONE small, scope-limited request per database and records the real HTTP
status, response size, and whether the expected identifier appears. It does NOT
download datasets; Phase 3-5 scripts do the actual scoped collection.

A 0-record response and a transport/HTTP error are recorded as DIFFERENT
outcomes (AGENTS.md Data Management Rules).
"""
import io
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "pilot"
OUT.mkdir(parents=True, exist_ok=True)

TIMEOUT = 30
UA = "DataMiningCourseProject/0.1 (academic coursework; non-commercial)"
TODAY = date.today().isoformat()

# Scope constants - declared here so the collection range is auditable.
COMPOUND = "methylphenidate"
CID = 4158
SEED_GENE = "SLC6A3"          # dopamine transporter, the canonical MPH target
SEED_UNIPROT = "Q01959"       # SLC6A3_HUMAN

PROBES = [
    ("DB02", "PubChem",
     f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{CID}"
     "/property/MolecularFormula,CanonicalSMILES,IsomericSMILES,InChI,InChIKey/JSON",
     "InChIKey"),
    ("DB03", "ChEMBL",
     "https://www.ebi.ac.uk/chembl/api/data/molecule/search.json"
     f"?q={COMPOUND}&limit=5",
     "molecule_chembl_id"),
    ("DB04", "UniProt",
     f"https://rest.uniprot.org/uniprotkb/{SEED_UNIPROT}.json?fields=accession,id,reviewed",
     "primaryAccession"),
    ("DB05", "NCBI Gene",
     "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
     f"?db=gene&term={SEED_GENE}%5Bsym%5D+AND+human%5Borgn%5D&retmode=json",
     "idlist"),
    ("DB06", "Reactome",
     f"https://reactome.org/ContentService/search/query?query={SEED_GENE}&species=Homo%20sapiens",
     "stId"),
    ("DB07", "ClinPGx/PharmGKB",
     "https://api.pharmgkb.org/v1/data/clinicalAnnotation"
     "?location.genes.symbol=SLC6A3&view=base",
     "data"),
    ("DB08", "PubMed",
     "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
     f"?db=pubmed&term={COMPOUND}%5Btiab%5D+AND+pharmacogenomics%5Btiab%5D&retmode=json",
     "count"),
    ("DB09", "DailyMed",
     "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json"
     f"?drug_name={COMPOUND}&pagesize=5",
     "setid"),
    ("DB10", "Open Targets", "GRAPHQL", "SLC6A3"),
    ("DB11", "CTD",
     "https://ctdbase.org/tools/batchQuery.go?q=1&inputType=chem&inputTerms=D008774"
     "&report=genes_curated&format=json",
     "GeneSymbol"),
    ("DB12", "dbSNP",
     "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
     "?db=snp&term=rs27072&retmode=json",
     "idlist"),
    ("DB13", "Ensembl",
     f"https://rest.ensembl.org/lookup/symbol/homo_sapiens/{SEED_GENE}?content-type=application/json",
     "id"),
    ("DB14", "KEGG",
     f"https://rest.kegg.jp/find/drug/{COMPOUND}",
     "D"),
    ("DB15", "STRING",
     f"https://string-db.org/api/json/network?identifiers={SEED_GENE}&species=9606",
     "preferredName_A"),
    ("DB16", "openFDA FAERS",
     "https://api.fda.gov/drug/event.json?search=patient.drug.openfda.generic_name"
     f":%22{COMPOUND}%22&count=patient.reaction.reactionmeddrapt.exact&limit=10",
     "results"),
    ("DB17", "IUPHAR/BPS",
     f"https://www.guidetopharmacology.org/services/ligands?name={COMPOUND}",
     "ligandId"),
    ("DB18", "gnomAD", "GRAPHQL_GNOMAD", "variant"),
    ("DB19", "NCBI BioProject",
     "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
     f"?db=bioproject&term={COMPOUND}&retmode=json",
     "idlist"),
]

OT_QUERY = """{ target(ensemblId: "ENSG00000142319") { id approvedSymbol
  associatedDiseases(page:{index:0,size:5}) { count rows { score
  disease { id name } } } } }"""

GNOMAD_QUERY = """{ variant(variantId: "5-1393761-C-T", dataset: gnomad_r4)
  { variantId rsids genome { af ac an } } }"""


def fetch(url: str, data: bytes | None = None, ctype: str | None = None):
    req = urllib.request.Request(url, data=data)
    req.add_header("User-Agent", UA)
    req.add_header("Accept", "application/json")
    if ctype:
        req.add_header("Content-Type", ctype)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, r.read()


def probe(db_id, name, url, expect):
    try:
        if url == "GRAPHQL":
            status, body = fetch(
                "https://api.platform.opentargets.org/api/v4/graphql",
                json.dumps({"query": OT_QUERY}).encode(), "application/json")
        elif url == "GRAPHQL_GNOMAD":
            status, body = fetch(
                "https://gnomad.broadinstitute.org/api",
                json.dumps({"query": GNOMAD_QUERY}).encode(), "application/json")
        else:
            status, body = fetch(url)
    except urllib.error.HTTPError as e:
        return dict(db_id=db_id, database=name, http_status=e.code,
                    outcome="HTTP_ERROR", bytes=0, expected_key_found="NA",
                    note=f"HTTPError: {e.reason}", probed=TODAY)
    except Exception as e:
        return dict(db_id=db_id, database=name, http_status="", outcome="TRANSPORT_ERROR",
                    bytes=0, expected_key_found="NA",
                    note=f"{type(e).__name__}: {e}", probed=TODAY)

    text = body.decode("utf-8", "replace")
    found = expect in text
    # Distinguish "reachable but zero records" from "reachable with records".
    empty_markers = ('"count":0', '"total":0', '"data":[]', '"results":[]',
                     '"idlist":[]', '"rows":[]')
    zero = (len(text.strip()) == 0) or any(m in text.replace(" ", "") for m in empty_markers)
    if zero and not found:
        outcome = "OK_ZERO_RECORDS"
    elif found:
        outcome = "OK"
    else:
        outcome = "OK_UNEXPECTED_SHAPE"
    (OUT / f"probe_{db_id}.txt").write_text(text[:20000], encoding="utf-8")
    return dict(db_id=db_id, database=name, http_status=status, outcome=outcome,
                bytes=len(body), expected_key_found=str(found),
                note=text[:150].replace("\n", " ").replace("\r", " "), probed=TODAY)


def main():
    rows = []
    for db_id, name, url, expect in PROBES:
        r = probe(db_id, name, url, expect)
        rows.append(r)
        print(f"{db_id:5} {name:22} {str(r['http_status']):5} {r['outcome']:22} {r['bytes']:>8}B")
        time.sleep(0.5)   # courtesy delay; NCBI allows 3 req/s unauthenticated
    import csv
    with (OUT / "feasibility_probe.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    ok = sum(1 for r in rows if r["outcome"] == "OK")
    print(f"\nOK={ok}/{len(rows)}  -> data/pilot/feasibility_probe.csv")


if __name__ == "__main__":
    main()
