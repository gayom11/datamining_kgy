"""Phase 0 — build reference artifacts from professor-supplied source files.

Generates:
  reference/input_manifest.csv       : SHA-256 inventory of supplied inputs
  data/reference/selected_compound.csv : Methylphenidate row extracted from the INCB/PubChem Excel

Reads only; never modifies the original supplied files.
Run:  python scripts/phase0_build_reference.py
"""
from __future__ import annotations

import csv
import hashlib
import io
import sys
from datetime import date
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
LOCAL_EXTRACTION_DATE = date.today().isoformat()

# Date printed inside the Excel '출처및방법' sheet ('작성일'). This is the date the
# professor queried PubChem, i.e. the provenance date of the mapping columns.
SOURCE_RETRIEVAL_DATE = "2026-10-31"

XLSX = ROOT / "INCB_PubChem_대조표.xlsx"
GREEN_SHEET = "Green List (향정신)"

SUPPLIED_INPUTS = [
    {
        "file_name": "INCB_수업안내.md",
        "relative_path": "INCB_수업안내.md",
        "file_type": "Markdown course guidance",
        "intended_use": "Scope, safety boundary, mapping caveats",
        "redistribution_status": "Course material - not redistributed in git",
    },
    {
        "file_name": "INCB_PubChem_대조표.xlsx",
        "relative_path": "INCB_PubChem_대조표.xlsx",
        "file_type": "Excel workbook (3 sheets)",
        "intended_use": "Compound selection; INCB<->PubChem identifier starting table",
        "redistribution_status": "Course material - not redistributed in git",
    },
    {
        "file_name": "INCB_Green_List_36th_EN.pdf",
        "relative_path": "INCB_Green_List_36th_EN.pdf",
        "file_type": "PDF, 26 pages",
        "intended_use": "Primary source for PM 007 row verification",
        "redistribution_status": "INCB publication - official URL recorded instead",
    },
    {
        "file_name": "INCB_Yellow_List_65th_EN.pdf",
        "relative_path": "INCB_Yellow_List_65th_EN.pdf",
        "file_type": "PDF",
        "intended_use": "Structure check only; MPH is NOT in the Yellow List",
        "redistribution_status": "INCB publication - official URL recorded instead",
    },
]

MANIFEST_COLS = [
    "input_id", "file_name", "relative_path", "file_size_bytes", "file_type",
    "sha256", "availability", "intended_use", "redistribution_status",
    "last_write_time", "checked_on",
]


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest() -> list[dict]:
    rows = []
    for i, spec in enumerate(SUPPLIED_INPUTS, start=1):
        p = ROOT / spec["relative_path"]
        row = {
            "input_id": f"IN{i:02d}",
            "file_name": spec["file_name"],
            "relative_path": spec["relative_path"],
            "file_type": spec["file_type"],
            "intended_use": spec["intended_use"],
            "redistribution_status": spec["redistribution_status"],
            "checked_on": LOCAL_EXTRACTION_DATE,
        }
        if p.exists():
            st = p.stat()
            row["file_size_bytes"] = st.st_size
            row["sha256"] = sha256_of(p)
            row["availability"] = "AVAILABLE"
            row["last_write_time"] = __import__("datetime").datetime.fromtimestamp(
                st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        else:
            row["file_size_bytes"] = ""
            row["sha256"] = ""
            row["availability"] = "MISSING"
            row["last_write_time"] = ""
        rows.append(row)

    # The ZIP archive itself was not supplied; only a pre-extracted folder exists.
    ex_dir = ROOT / "final_project_example" / "final_project_example"
    n_files = sum(1 for _ in ex_dir.rglob("*") if _.is_file()) if ex_dir.exists() else 0
    rows.append({
        "input_id": "IN05",
        "file_name": "final_project_example.zip",
        "relative_path": "final_project_example/final_project_example/ (extracted folder)",
        "file_size_bytes": "",
        "file_type": "Directory tree (archive not present)",
        "sha256": "",
        "availability": "ARCHIVE_ABSENT_EXTRACTED_TREE_PRESENT",
        "intended_use": f"Submission-structure example; {n_files} files reviewed",
        "redistribution_status": "Course material - copied to reference/professor_example, not redistributed in git",
        "last_write_time": "",
        "checked_on": LOCAL_EXTRACTION_DATE,
    })
    return rows


def extract_compound() -> dict:
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb[GREEN_SHEET]
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    header = rows[0]
    hits = [(i, r) for i, r in enumerate(rows, start=1)
            if any(c is not None and "methylphenidate" in str(c).lower() for c in r)]
    if len(hits) != 1:
        raise SystemExit(f"Expected exactly 1 methylphenidate row, found {len(hits)}")
    excel_row, r = hits[0]
    v = {h: r[i] for i, h in enumerate(header)}

    return {
        "record_id": "MPH-INCB-PM007",
        "sheet_name": GREEN_SHEET,
        "excel_row_number": excel_row,
        "incb_list": "Green List (1971 Convention on Psychotropic Substances)",
        "incb_edition": "36th edition, 2025",
        "ids_code": v["IDS 코드"],
        "schedule": v["스케줄"],
        "drug_name": v["약물명(일반명/INN)"],
        "other_names": v["기타명(다른 일반명)"] or "",
        "cas_number": v["CAS Number (INCB 기재)"],
        "chemical_name_incb": v["화학명 (INCB 원문)"],
        "iupac_name_pubchem": v["IUPAC명 (PubChem)"],
        "pubchem_cid": v["CID"],
        "smiles": v["SMILES (Isomeric)"],
        "inchi": v["InChI"],
        "inchikey": v["InChIKey"],
        "molecular_formula": v["분자식"],
        "molecular_weight": v["분자량"],
        "pubchem_url": v["PubChem 링크"],
        "mapping_method": v["조회 방법 (참고 등급)"],
        "mapping_key": v["조회 키"],
        "review_note_excel": v["검토 사항"] or "",
        "original_pdf_page_excel": v["원본 PDF 페이지"],
        "pdf_page_verified": 7,
        "pdf_line_verified": "PM 007 113-45-1 METHYLPHENIDATE  methyl α-phenyl-2-piperidine acetate",
        "pdf_schedule_section": "Substances in Schedule II (section starts p.6, Schedule III starts p.9)",
        "salt_form_in_green_list": "Methylphenidate Hydrochloride; CAS 298-59-9; 86.5% anhydrous base (Green List p.15)",
        "source_db": "INCB Green List 36th ed. via professor-supplied Excel",
        "source_url_incb": "https://www.incb.org/incb/en/psychotropics/green-list.html",
        "source_retrieval_date": SOURCE_RETRIEVAL_DATE,
        "local_extraction_date": LOCAL_EXTRACTION_DATE,
        "verification_status": "SOURCE_ROW_VERIFIED;STRUCTURE_VERIFICATION_PENDING",
        "verification_note": (
            "IDS code, schedule, CAS, chemical name and page 7 cross-checked against the "
            "Green List PDF. PubChem CID/SMILES/InChI columns originate from the professor's "
            "PUG REST query and are NOT yet independently verified. The SMILES carries no "
            "stereodescriptors although methylphenidate has two stereocentres (threo d/l), so "
            "CID 4158 is treated as a stereochemically unspecified free-base parent pending "
            "Phase 2/3 verification."
        ),
    }


def main() -> int:
    out_manifest = ROOT / "reference" / "input_manifest.csv"
    rows = build_manifest()
    out_manifest.parent.mkdir(parents=True, exist_ok=True)
    with out_manifest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=MANIFEST_COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out_manifest.relative_to(ROOT)} ({len(rows)} rows)")

    if not XLSX.exists():
        print("ERROR: Excel not found; selected_compound.csv not written", file=sys.stderr)
        return 1
    rec = extract_compound()
    out_cmp = ROOT / "data" / "reference" / "selected_compound.csv"
    out_cmp.parent.mkdir(parents=True, exist_ok=True)
    with out_cmp.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rec))
        w.writeheader()
        w.writerow(rec)
    print(f"wrote {out_cmp.relative_to(ROOT)} (1 row, excel_row={rec['excel_row_number']})")
    return 0


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    raise SystemExit(main())
