"""Phase 14 - Verify the generated report against the evidence package.

Opens the produced DOCX, converts it with the locally installed Word to measure
the REAL page count, and checks the body against the verified numbers. Failures
are reported; this script never edits the report. Per SKILL section 12, a
failure is fixed by changing the prompt or SKILL and regenerating.
"""
import csv
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "report" / "evidence"
SEC = ROOT / "report" / "sections"
DOCX = ROOT / "report" / "report.docx"
PDF = ROOT / "report" / "report.pdf"

results = []


def chk(cid, name, expected, actual, ok, note=""):
    results.append(dict(check_id=cid, check=name, expected=str(expected),
                        actual=str(actual), status="PASS" if ok else "FAIL",
                        note=note))


def load(p):
    with Path(p).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def docx_text_and_images():
    from docx import Document
    d = Document(str(DOCX))
    text = "\n".join(p.text for p in d.paragraphs)
    images = sum(1 for r in d.part.rels.values() if "image" in r.reltype)
    return text, images, d


def real_page_count():
    """Convert with the installed Word and read the true page count."""
    try:
        import win32com.client as win32
    except ImportError:
        return None, "pywin32 not available"
    word = None
    try:
        word = win32.Dispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(str(DOCX), ReadOnly=True)
        doc.Repaginate()
        pages = int(doc.ComputeStatistics(2))       # wdStatisticPages
        doc.SaveAs(str(PDF), FileFormat=17)         # wdFormatPDF
        doc.Close(False)
        return pages, "measured with Microsoft Word; PDF also exported"
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"
    finally:
        if word is not None:
            try:
                word.Quit()
            except Exception:
                pass


INSTRUCTION_LEAKS = [
    "MUST STATE", "qualify this in your own words", "VALUE:", "claim_id",
    "=== ", "ABSOLUTE RULES", "Write report/sections", "TODO", "PLACEHOLDER",
    "[[", "]]", "forbidden_phrasings", "THE TALLY IS", "cite_priority",
    "Do not write", "LENGTH:", "SECTION ", "As an AI", "language model",
]
BANNED_WORDS = ["proves", "demonstrates conclusively", "clinically significant",
                "is safe", "is unsafe", "we recommend prescribing"]


def main():
    print("Verifying report/report.docx\n")
    if not DOCX.exists():
        print("report.docx not found - run report/build_report.py first")
        sys.exit(2)

    text, n_img, _doc = docx_text_and_images()
    low = text.lower()
    pkg = json.loads((EV / "report_evidence.json").read_text(encoding="utf-8"))
    hyp = load(EV / "hypothesis_summary.csv")
    refs = load(EV / "references.csv")
    claims = load(EV / "claim_evidence_map.csv")

    # 1. page count ----------------------------------------------------------
    pages, note = real_page_count()
    if pages is None:
        words = len(text.split())
        est = round(words / 420 + n_img * 0.42, 1)
        chk("R01", "page count <= 20", "<=20", f"~{est} (estimated)", est <= 20,
            f"Word conversion unavailable: {note}")
    else:
        chk("R01", "page count <= 20 (measured)", "<=20", pages, pages <= 20, note)

    # 1b. body font size ---------------------------------------------------
    # The required body size was silently traded away once to fit the page
    # cap, so it is checked rather than assumed.
    REQUIRED_PT = float(os.environ.get("REPORT_BODY_PT", "11"))
    normal = _doc.styles["Normal"].font.size
    body_pt = normal.pt if normal is not None else None
    chk("R22", f"body font size is {REQUIRED_PT:g} pt", f"{REQUIRED_PT:g} pt",
        f"{body_pt:g} pt" if body_pt else "inherited",
        body_pt == REQUIRED_PT,
        "captions and table cells are intentionally one to three points below")
    # The title block is the first two paragraphs and is deliberately larger;
    # flagging it reported the document's own title as a violation.
    body_paras = [p_ for p_ in _doc.paragraphs[2:]
                  if p_.style.name == "Normal"]
    odd = sorted({r.font.size.pt for p_ in body_paras for r in p_.runs
                  if r.font.size is not None
                  and r.font.size.pt > REQUIRED_PT})
    chk("R23", "no body run is larger than the required size", 0, odd or 0,
        not odd, "the title block is exempt by design")

    # 2. language ------------------------------------------------------------
    hangul = len(re.findall(r"[\uac00-\ud7a3]", text))
    chk("R02", "report body is English", 0, f"{hangul} Hangul characters",
        hangul == 0)

    # 3. figures -------------------------------------------------------------
    chk("R03", "figures embedded", ">=8", n_img, n_img >= 8,
        "all figures come from experiment/figures/ (matplotlib)")

    # 4. sections present ----------------------------------------------------
    missing = [n for n in range(1, 12)
               if not re.search(rf"^\s*{n}\.\s", text, re.M)]
    chk("R04", "all 11 sections present", 0, f"missing {missing}", not missing)

    # 5. hypothesis verdicts -------------------------------------------------
    # Only an ASSERTION of the verdict counts. Mere co-occurrence flagged
    # correct prose such as "prevented H1 from rising to SUPPORTED" and
    # "H6 did not yield a SUPPORTED verdict".
    bad = []
    VERDICT_WORDS = r"(NOT_EVALUABLE|PARTIALLY_SUPPORTED|NOT_SUPPORTED|SUPPORTED)"
    for h in hyp:
        hid, verdict = h["hypothesis"], h["verdict"]
        for pat in (rf"\b{hid}\b\s*(?:is|was|remains|stays|stood at)\s+{VERDICT_WORDS}",
                    rf"\b{hid}\b\s*[:=]\s*{VERDICT_WORDS}",
                    rf"verdict\s+(?:for|of)\s+{hid}\b[^.]{{0,24}}?\b(?:is|was)\s+{VERDICT_WORDS}",
                    rf"{VERDICT_WORDS}\s+(?:verdict\s+)?for\s+(?:hypothesis\s+)?{hid}\b"):
            for m in re.finditer(pat, text):
                got = m.group(1)
                if got != verdict:
                    bad.append(f"{hid}: body asserts {got}, truth {verdict}")
    chk("R05", "asserted hypothesis verdicts match the evidence package", 0,
        "; ".join(sorted(set(bad))) or 0, not bad,
        "only assertions are checked; negated mentions are legitimate prose")

    tally = Counter(h["verdict"] for h in hyp)
    wrong_tally = []
    for word, num in (("SUPPORTED", tally["SUPPORTED"]),
                      ("PARTIALLY_SUPPORTED", tally["PARTIALLY_SUPPORTED"])):
        for m in re.finditer(r"(\w+|\d+)\s+(?:are|is)\s+" + word, text):
            tok = m.group(1).lower()
            names = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                     "six": 6}
            val = names.get(tok, int(tok) if tok.isdigit() else None)
            if val is not None and val != num:
                wrong_tally.append(f"{word}: body says {val}, truth {num}")
    chk("R06", "verdict tally is correct", 0, "; ".join(wrong_tally) or 0,
        not wrong_tally)

    # 6. forbidden phrasings / banned words ----------------------------------
    # Only AFFIRMATIVE use is a violation. "it is not a duplication rate" is
    # the phrasing SKILL section 7 actually requires, so a plain substring
    # search reports the correct text as a failure.
    def affirmative(term):
        hits = []
        for m in re.finditer(re.escape(term), low):
            # Look back to the start of the sentence, not a fixed window. A
            # list form such as "does not claim A, that B exists, or that C"
            # puts the negation well beyond any fixed number of characters.
            start = max(low.rfind(". ", 0, m.start()),
                        low.rfind("\n", 0, m.start())) + 1
            lead = low[start:m.start()]
            # "cannot" is one word, so \bnot\b does not see it; omitting it
            # reported the correct sentence "the ratio cannot be described as
            # a duplication rate" as a violation.
            if not re.search(r"(?:\bnot\b|\bnever\b|\bcannot\b|\bno\b|"
                             r"\bnor\b|\brather than\b|\binstead of\b|"
                             r"\bisn't\b|\bdoes not\b|\bdo not\b|"
                             r"\bwithout\b|\bneither\b|\bnone of\b)", lead):
                hits.append(low[max(0, m.start() - 60):m.end() + 20])
        return hits
    dup = affirmative("duplication rate") + affirmative("중복률")
    chk("R07", "4.117 is never affirmatively called a duplication rate", 0,
        dup[:2] or 0, not dup, "negated mentions are correct and allowed")
    inc = (affirmative("incidence rate") + affirmative("incidence of adverse")
           + affirmative("faers incidence"))
    chk("R08", "FAERS counts never affirmatively called incidence", 0,
        inc[:2] or 0, not inc, "negated mentions are correct and allowed")
    h6_bad = bool(re.search(r"H6[^.]{0,80}\bis SUPPORTED", text))
    chk("R09", "H6 is not stated as supported", False, h6_bad, not h6_bad)
    banned = [w for w in BANNED_WORDS if w in low]
    chk("R10", "no overclaiming vocabulary", 0, banned, not banned)

    # 7. instruction leakage -------------------------------------------------
    # Case-sensitive for the all-caps prompt labels: ordinary prose contains
    # "Section 7", which is not a leak.
    upper_only = {"SECTION ", "VALUE:", "ABSOLUTE RULES", "THE TALLY IS",
                  "MUST STATE", "TODO", "PLACEHOLDER"}
    leaks = [s for s in INSTRUCTION_LEAKS
             if (s in text if s in upper_only else s.lower() in low)]
    # Internal claim identifiers (C01-C23, C-H1..C-H6) are bookkeeping and had
    # leaked into section 8 as "[C20]".
    cids = re.findall(r"\[(C\d{2}|C-H\d)\]", text)
    leaks += sorted(set(f"[{c}]" for c in cids))
    # A marker left unresolved means the assembler did not place its figure.
    leaks += [m for m in ("{{", "}}") if m in text]
    chk("R11", "no prompt or instruction text leaked", 0, leaks, not leaks)

    # 8. citations -----------------------------------------------------------
    known_pmid = {r["pmid"] for r in refs}
    known_doi = {r["doi"].lower() for r in refs if r["doi"] != "NA"}
    cited_pmid = set(re.findall(r"PMID[:\s]+(\d{5,9})", text))
    cited_doi = set(m.lower() for m in re.findall(r"(10\.\d{4,9}/[^\s,;)\]]+)", text))
    bad_pmid = sorted(cited_pmid - known_pmid)
    bad_doi = sorted(d.rstrip(".") for d in cited_doi
                     if d.rstrip(".") not in known_doi)
    chk("R12", "every cited PMID exists in references.csv", 0,
        bad_pmid[:5] or 0, not bad_pmid, f"{len(cited_pmid)} PMIDs cited")
    chk("R13", "every cited DOI exists in references.csv", 0, bad_doi[:5] or 0,
        not bad_doi, f"{len(cited_doi)} DOIs cited")
    # The report once listed 34 references and cited none of them in the body.
    body_only = text
    m_ref = re.search(r"^\s*11\.\s", text, re.M)
    if m_ref:
        body_only = text[:m_ref.start()]
    in_text = set(re.findall(r"PMID[:\s]+(\d{5,9})", body_only))
    citable = {r["pmid"] for r in load(EV / "citable_findings.csv")}
    chk("R24", "the body cites publications in the text", ">=8",
        len(in_text), len(in_text) >= 8,
        "references alone do not connect a claim to its source")
    bad_cite = sorted(in_text - citable)
    chk("R25", "every in-text citation is in citable_findings.csv", 0,
        bad_cite[:5] or 0, not bad_cite,
        "a cited PMID must resolve to a gene, category and significance")

    chk("R14", "citation count in the 25-40 range", "25-40", len(cited_pmid),
        25 <= len(cited_pmid) <= 40,
        "a 20-page limit cannot carry an unbounded bibliography")

    # 9. key figures appear verbatim -----------------------------------------
    must = {
        "4.117": "records per unique publication",
        "41": "single-study pairs numerator",
        "45": "pair denominator",
        "0.0085": "Track A/B Jaccard",
        "3,886": "evidence_master rows",
    }
    text_nospace = text.replace(",", "")
    missing_nums = [f"{k} ({v})" for k, v in must.items()
                    if k not in text and k.replace(",", "") not in text_nospace]
    chk("R15", "key quantitative values present", 0, missing_nums or 0,
        not missing_nums)

    # 10. required disclosures -----------------------------------------------
    # Accept any honest negation, in either order. Requiring one exact
    # wording made the check fail on "R04 is not recorded as satisfied",
    # which discloses exactly what the check exists to require.
    _r04_neg = re.compile(
        r"(?:R04[^.]{0,200}?not\b[^.]{0,60}?"
        r"(?:satisfied|fulfilled|met|achieved)"
        r"|not\b[^.]{0,60}?(?:satisfied|fulfilled|met|achieved)[^.]{0,200}?R04"
        r"|R04[^.]{0,200}?(?:remains|is) (?:unfulfilled|unmet))", re.I)
    _r04_ok = bool(re.search(r"R04", text)) and bool(_r04_neg.search(text))
    chk("R16", "R04 is disclosed as not satisfied", True, _r04_ok, _r04_ok)
    chk("R17", "blocked databases are disclosed", True,
        all(d.lower() in low for d in ("chembl", "ctd", "iuphar")),
        all(d.lower() in low for d in ("chembl", "ctd", "iuphar")))
    chk("R18", "limitations section present", True,
        "limitation" in low, "limitation" in low)
    # A sentence must not end where a marker was removed.
    dangling = re.findall(r"(?:shown in|described in|listed in|summarised in|"
                          r"the backing table is|illustrated in|presented in)"
                          r"\s*$", text, re.M | re.I)
    chk("R20", "no sentence left dangling where a marker was replaced", 0,
        len(dangling), not dangling,
        "a figure or table marker cannot serve as the object of a sentence")

    tally_conf = ("replication_status" in low or "replication status" in low) \
        and ("concordance" in low)
    chk("R21", "the two 'conflicting' counts name their axis", True, tally_conf,
        tally_conf,
        "4 (replication_status) and 5 (concordance) classify the same 45 pairs")

    chk("R19", "individual risk prediction disclaimed", True,
        bool(re.search(r"individual[- ]level risk prediction|individual risk "
                       r"prediction", low)),
        bool(re.search(r"individual[- ]level risk prediction|individual risk "
                       r"prediction", low)))

    # 10b. table integrity ---------------------------------------------------
    # A row limit of 12 once dropped one of the 13 databases and 7 of the 19
    # H5 strata, and an 80-character cell limit cut text mid-word.
    cut_cells = [c.text for tb in _doc.tables for r in tb.rows for c in r.cells
                 if c.text.rstrip().endswith("\u2026")]
    chk("R26", "no table cell is truncated", 0, len(cut_cells), not cut_cells,
        "verbose prose columns are omitted with a caption note instead")

    treg = {Path(r["table_file"]).stem: r
            for r in load(EV / "table_registry.csv")}
    order = []
    for f in sorted(SEC.glob("*_section.md")):
        for k in re.findall(r"\{\{([A-Za-z0-9_]+)\}\}",
                            f.read_text(encoding="utf-8")):
            if k not in order:
                order.append(k)
    short = []
    for i, k in enumerate(order):
        if k not in treg or i >= len(_doc.tables):
            continue
        with (ROOT / treg[k]["table_file"]).open(encoding="utf-8") as fh:
            want = len(list(csv.reader(fh))) - 1
        got = len(_doc.tables[i].rows) - 1
        if got < want:
            short.append(f"{k}: {got}/{want} rows")
    chk("R27", "every rendered table keeps all its rows", 0, short or 0,
        not short)

    hdr = 0
    for tb in _doc.tables:
        trPr = tb.rows[0]._tr.find(
            "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}trPr")
        if trPr is not None and trPr.find(
                "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
                "tblHeader") is not None:
            hdr += 1
    chk("R28", "table headers repeat across page breaks", len(_doc.tables),
        hdr, hdr == len(_doc.tables))

    # R29: a sentence that directs a writer is prompt text, not report prose.
    # The pre-submission draft shipped "Age_group must not be described as
    # reducing disagreement" in section 9 - a generation rule copied verbatim
    # into the body. Phrasing-level check, because the leak is a phrasing.
    leak_pat = re.compile(
        r"(must not be (?:described|written|presented)"
        r"|never write|do not write|never describe|do not describe"
        r"|should be written as|do not present|this section must"
        r"|the report must|write that the)", re.I)
    leaks = []
    for sent in re.split(r"(?<=[.!?])\s+", text):
        if leak_pat.search(sent):
            leaks.append(sent.strip()[:90])
    chk("R29", "no generation instruction leaked into the body", 0, len(leaks),
        not leaks, "; ".join(leaks[:3]))

    # R30: the PMID-field distinction must be stated one way throughout.
    # Three classes have NO field; DailyMed HAS linked_pmid, empty in 66 rows.
    # Only the CLAUSE attached to the claim counts. "Reactome, STRING and
    # FAERS have no PMID field; DailyMed does have linked_pmid" is correct
    # prose and must not be flagged, so the scan stops at the clause break.
    wrong = []
    low_all = text.lower()
    for m in re.finditer(r"(?:no pmid field|carry no pmid|lack a pmid field)",
                         low_all):
        after = low_all[m.end():m.end() + 200]
        after = re.split(r"[;.]|\bwhereas\b|\bwhile\b|\bbut\b", after)[0]
        before = low_all[max(0, m.start() - 200):m.start()]
        before = re.split(r"[;.]|\bwhereas\b|\bwhile\b|\bbut\b", before)[-1]
        if "dailymed" in after or "dailymed" in before:
            wrong.append(text[max(0, m.start() - 70):m.end() + 90]
                         .replace("\n", " ").strip())
    chk("R30", "DailyMed is never listed as lacking a PMID field", 0,
        len(wrong), not wrong, "; ".join(wrong[:2]))

    # R31: the R04 supplement must be reported with its approval still pending.
    # The pending status often sits in the sentence NEXT to the one naming
    # R04, so look at a window around each mention rather than the sentence
    # alone.
    sents = re.split(r"(?<=[.!?])\s+", text)
    r04 = [i for i, s_ in enumerate(sents) if "R04" in s_]
    window = " ".join(sents[max(0, min(r04) - 1):max(r04) + 2]).lower() \
        if r04 else ""
    r04_ok = any(k in window for k in
                 ("pending", "not been confirmed", "approval",
                  "clarification is required"))
    chk("R31", "R04 is reported as awaiting instructor confirmation",
        "stated", "stated" if r04_ok else "absent", r04_ok,
        f"{len(r04)} sentence(s) mention R04")

    # R32: no unresolved figure or table placeholder may survive into the
    # body. The assembler drops a marker that names nothing, but a literal
    # placeholder the model invented, such as a bare "figure_name", would
    # otherwise reach the reader as text.
    leaks = re.findall(r"[\[{]{2}\s*[a-z_][a-z0-9_]*\s*[\]}]{2}|"
                       r"\b(?:figure|table)_name\b", text, re.I)
    chk("R32", "no unresolved figure or table placeholder in the body",
        "0", str(len(leaks)), not leaks, "; ".join(sorted(set(leaks))[:3]))

    # R33: the stated regression-test count must match the suite on disk.
    import glob as _glob
    n_tests = 0
    for f_ in sorted((ROOT / "tests").glob("test_*.py")):
        n_tests += len(re.findall(r"^def test_", f_.read_text(encoding="utf-8"),
                                  re.M))
    stated = re.findall(r"(\d+)\s*(?:of|/)\s*(\d+)\s+regression tests", text,
                        re.I)
    bad_n = [f"{a}/{b}" for a, b in stated if int(b) != n_tests]
    chk("R33", "stated regression-test count matches the suite",
        f"{n_tests}", "; ".join(bad_n) if bad_n else f"{n_tests}",
        not bad_n, f"{len(stated)} mention(s); suite has {n_tests} tests")

    # R34: every numbered cross-reference in the body must name a caption
    # that exists. The model does not know the numbers, so an invented
    # "Table 2.1" points at nothing.
    caps = {}
    for para in _doc.paragraphs:
        m = re.match(r"^(Figure|Table)\s+(\d+)\.", para.text.strip())
        if m:
            caps.setdefault(m.group(1), set()).add(m.group(2))
    ref_paras = [p_.text for p_ in _doc.paragraphs
                  if not re.match(r"^(Figure|Table)\s+\d+\.", p_.text.strip())]
    bad_ref = []
    for kind, num_ in re.findall(r"\b(Figure|Table)\s+(\d+(?:\.\d+)?)",
                                 " ".join(ref_paras)):
        if num_ not in caps.get(kind, set()):
            bad_ref.append(f"{kind} {num_}")
    chk("R34", "every numbered figure/table reference names a real caption",
        "0", "; ".join(sorted(set(bad_ref))[:4]) if bad_ref else "0",
        not bad_ref,
        f"captions: {len(caps.get('Figure', ()))} figures, "
        f"{len(caps.get('Table', ()))} tables")

    # R35: a caption number must not be used twice. A caption line the model
    # wrote itself lands next to the assembler's and both claim the number.
    dup = []
    seen = {}
    for para in _doc.paragraphs:
        m = re.match(r"^(Figure|Table)\s+([\d.]+)", para.text.strip())
        if m:
            k = f"{m.group(1)} {m.group(2)}"
            seen[k] = seen.get(k, 0) + 1
    dup = [k for k, v in seen.items() if v > 1]
    chk("R35", "no caption number appears twice", "0",
        "; ".join(dup[:4]) if dup else "0", not dup,
        f"{len(seen)} distinct caption numbers")

    # R36: no markdown artefact survives into the rendered body.
    arte = re.findall(r"```|^\s*[-*]\s+\S|\*\*\S", text, re.M)
    chk("R36", "no markdown artefact in the rendered body", "0",
        str(len(arte)), not arte, "; ".join(sorted(set(arte))[:3]))

    # R37: the H2 unit of analysis is named correctly wherever its 100%
    # appears, with its denominator in the same sentence.
    h2s = [x for x in re.split(r"(?<=[.!?])\s+", text)
           if ("100.0%" in x or "100%" in x)
           and re.search(r"single[- ](?:study|publication|source)|\bH2\b", x,
                         re.I)]
    bad_h2 = [x[:70] for x in h2s
              if "variant-toxicity" in x.lower()
              or ("5" not in x and "five" not in x.lower())]
    chk("R37", "the 100% figure names its denominator and unit", "0",
        str(len(bad_h2)), not bad_h2, "; ".join(bad_h2[:2]))

    # R38: H4 must not be written as evidence that replication did not occur.
    over = [x[:80] for x in re.split(r"(?<=[.!?])\s+", text)
            if re.search(r"(were|are) not replicated|lack(s|ed)? (independent )?"
                         r"(replication|clinical validation)", x, re.I)
            and not re.search(r"abstract|report(ed|ing|s)?\b|state[ds]?\b"
                              r"|mention|absence|lower bound", x, re.I)]
    chk("R38", "H4 is not overstated beyond abstract-level reporting", "0",
        str(len(over)), not over, "; ".join(over[:2]))

    # R39: H1's 5/34 pair counts unique publications. An earlier draft called
    # it annotations in section 10 and records in section 9, while the
    # annotation counts for the same two purposes are 4 and 43. Any sentence
    # that pairs the two numbers has to name publications and must not name
    # the other two units.
    H1_PAIR = re.compile(
        r"(?:\b5\b|\bfive\b).{0,80}?(?:\b34\b|\bthirty[- ]four\b)"
        r"|(?:\b34\b|\bthirty[- ]four\b).{0,80}?(?:\b5\b|\bfive\b)",
        re.I)
    h1s = [x for x in re.split(r"(?<=[.!?])\s+", text) if H1_PAIR.search(x)]
    # The defect is a number of this pair carrying the wrong unit word, so
    # the test is on the word attached to the number, not on the sentence
    # merely mentioning another unit: a sentence may legitimately give both
    # pairs as long as each keeps its own label.
    MISLABEL = re.compile(
        r"(?:\b5\b|\bfive\b|\b34\b|\bthirty[- ]four\b)"
        r"(?:\s+\w+){0,2}?\s+(?:annotations?|records?)\b", re.I)
    bad_h1 = [x[:80] for x in h1s
              if not re.search(r"publication", x, re.I) or MISLABEL.search(x)]
    chk("R39", "H1's 5/34 pair is labelled unique publications", "0",
        str(len(bad_h1)), not bad_h1, f"{len(h1s)} sentences pair 5 and 34")

    # 11. output -------------------------------------------------------------
    out = ROOT / "experiment" / "validation" / "report_verification.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["check_id", "check", "expected",
                                          "actual", "status", "note"])
        w.writeheader()
        w.writerows(results)
    fails = [r for r in results if r["status"] == "FAIL"]
    for r in results:
        mark = "PASS" if r["status"] == "PASS" else "FAIL"
        print(f"  {mark}  {r['check_id']}  {r['check'][:52]:52} {r['actual']}")
    # Counted per status, not as total - failures: adding a third status to
    # that subtraction silently inflates the pass count (A-039, A-045).
    n_pass = sum(1 for r in results if r["status"] == "PASS")
    other = sorted({r["status"] for r in results} - {"PASS", "FAIL"})
    if other:
        print(f"  note: statuses not counted as passed: {', '.join(other)}")
    print(f"\n  {n_pass}/{len(results)} passed   "
          f"verified_at={datetime.now().isoformat(timespec='seconds')}")
    print(f"  words={len(text.split()):,}  figures={n_img}  "
          f"pages={pages if pages else 'not measured'}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
