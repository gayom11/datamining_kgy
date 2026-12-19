"""Phase 14 - Generate the final English report with Solar Pro4.

The report BODY is written by Solar Pro4 (upstage/solar-pro4) via OpenCode.
This script does not write prose: it builds per-section prompts from the
verified evidence package, invokes the model, then assembles the returned
Markdown into a DOCX with the Matplotlib figures.

Run:  python report/build_report.py            (all sections)
      python report/build_report.py 5 6        (only those sections)
      python report/build_report.py --assemble (skip generation, rebuild DOCX)
"""
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / "report" / "evidence"
# A reproducibility run writes to a separate tree so the submitted
# sections are never overwritten by the comparison.
SEC = ROOT / os.environ.get("REPORT_SECTIONS_DIR", "report/sections")
FIG = ROOT / "experiment" / "figures"
SEC.mkdir(parents=True, exist_ok=True)

OPENCODE = Path(os.environ.get("OPENCODE_BIN",
                               Path.home() / ".opencode" / "bin" / "opencode.exe"))
# Solar Pro4, reached through the university AIMy gateway rather than the
# Upstage console: the Upstage key is suspended for insufficient credit
# (A-062), while AIMy serves the same model on school credit. Verified
# before switching: the gateway answers with model "solar-pro4-260806".
# The model writing the body is unchanged; only the route is.
MODEL = "mindlogic/solar-pro4"
CALL_TIMEOUT = 1800

SECTIONS = [
    (1, "Abstract and Introduction", "1 Abstract and Introduction", 1.0),
    (2, "Database Collection", "2 Database Collection", 1.3),
    (3, "Cross-Database Integration", "3 Cross-Database Integration", 1.5),
    (4, "Biological and Neurological Evidence",
     "4 Biological and Neurological Evidence", 1.6),
    (5, "Pharmacogenomic Evidence Analysis",
     "5 Pharmacogenomic Evidence Analysis", 1.7),
    (6, "Existing Clinical Safety Evidence",
     "6 Existing Clinical Safety Evidence", 2.2),
    (7, "Psychiatric Relevance and Interindividual Variability",
     "7 Psychiatric Relevance and Interindividual Variability", 1.6),
    (8, "Attempts, Errors and Improvements",
     "8 Attempts, Errors and Improvements", 0.6),
    (9, "Discussion and Limitations", "9 Discussion and Limitations", 1.3),
    (10, "Conclusion", "10 Conclusion", 0.7),
    (11, "References", "11 References", 1.2),
]
WORDS_PER_PAGE = 420
# Body text size. The 20-page cap is checked against the real page count, so
# this is the knob that must stay fixed and the content budget that bends.
BODY_PT = float(os.environ.get("REPORT_BODY_PT", "11"))
# Captions and table cells stay a step below the body, as in the example
# project, but not so far below that they read as a different document.
CAPTION_PT = BODY_PT - 2
TABLE_PT = BODY_PT - 3


def load(p):
    with Path(p).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sha16(b):
    return hashlib.sha256(b).hexdigest()[:16]


# --------------------------------------------------------------------------- #
#  prompt construction                                                         #
# --------------------------------------------------------------------------- #
def build_prompt(num, title, section_key, pages):
    claims = [c for c in load(EV / "claim_evidence_map.csv")
              if c["section"] == section_key]
    hyp = load(EV / "hypothesis_summary.csv")
    pkg = json.loads((EV / "report_evidence.json").read_text(encoding="utf-8"))
    figs = [f for f in load(EV / "figure_registry.csv")
            if f["suggested_section"] == f"Section {num}"
            and f["priority"] == "RECOMMENDED"]
    # Must follow SEC: hard-coding report/sections sent a reproducibility run's
    # output straight back over the submitted sections.
    outfile = (SEC / f"{num:02d}_section.md").relative_to(ROOT).as_posix()
    budget = int(pages * WORDS_PER_PAGE)

    lines = [
        "You are writing ONE section of a scientific report. Read "
        "skill/evidence-report/SKILL.md first and follow it exactly.",
        "",
        f"SECTION {num}: {title}",
        f"LENGTH: {budget} words, and a HARD CEILING of {int(budget*1.15)} "
        f"words. The report has a 20-page limit that the whole set of "
        f"sections has to fit inside, so going over your own budget takes "
        f"pages from another section. Count your words before you write the "
        f"file and cut repetition until you are under the ceiling. A section "
        f"far SHORTER than its budget loses required content, so aim at the "
        f"budget, not below it.",
        "LANGUAGE: English. Plain declarative prose. No clinical recommendations.",
        "",
        "WRITE THE SECTION AS MARKDOWN TO THIS FILE AND NOTHING ELSE:",
        f"  {outfile}",
        f"Start the file with the heading:  ## {num}. {title}",
        ("Organise the body with numbered sub-headings in the form "
         f"'### {num}.1 <short title>'. Use one per distinct topic."
         if pages >= 1.5 else "Write flowing paragraphs; no sub-headings."),
        "Do not write any other file. Do not modify any existing file.",
        "",
        "=== VERIFIED FACTS YOU MAY USE (nothing else is permitted) ===",
    ]
    for c in claims:
        lines.append(f"- [{c['claim_id']}] {c['claim']}")
        lines.append(f"    VALUE: {c['value']}")
        if c["caveat"]:
            # Label chosen so that copying it verbatim is obviously wrong; an
            # earlier run leaked the literal label into the report body.
            lines.append(f"    (qualify this in your own words, never copy this "
                         f"line's wording or any label: {c['caveat']})")
    if num in (1, 9, 10):
        lines.append("")
        lines.append("=== WHERE EACH THING IS SAID (do not repeat it) ===")
        lines.append(
            "Section 1 gives the verdicts as a COMPACT TALLY plus the two that "
            "were lowered or withdrawn in the audit - no paragraph per "
            "hypothesis and no metric values. Section 9 is the ONLY place that "
            "argues each verdict with its metric and its caveats. Section 10 "
            "states what the study establishes and what it cannot, with NO "
            "metric values and NO per-hypothesis walkthrough. Writing the same "
            "six verdicts out in all three places is the single biggest source "
            "of wasted pages in this report; do not do it in your section.")
    if num == 2:
        lines.append("")
        lines.append("=== THE DATABASE COUNTS (get the arithmetic right) ===")
        lines.append(
            "19 registered, 16 reachable, 14 collected, 13 contribute rows to "
            "evidence_master.csv. The arithmetic is 14 = 13 + 1: the 14 "
            "collected are the 13 contributors PLUS Ensembl. Ensembl is NOT "
            "one of the 13. It was collected for identifier mapping only and "
            "contributes zero rows to evidence_master.csv, appearing instead "
            "in entity_mapping.csv. Do not write that one of the thirteen "
            "contributors was mapping-only, and do not call the thirteen 'the "
            "collecting databases' - fourteen collected, thirteen contribute.")

    if num == 7:
        lines.append("")
        lines.append("=== DO NOT RE-TELL SECTION 6 ===")
        lines.append(
            "Section 6 already walks through the individual pharmacogenomic "
            "annotations and the non-significant results. Do not list those "
            "same genes, PMIDs and significance values again. Give the "
            "psychiatric-relevance result and the interindividual-variability "
            "analysis, state the null findings once as a group rather than "
            "case by case, and let section 6 keep the case detail.")

    if num == 1:
        lines.append("")
        lines.append("=== THE ABSTRACT IS NOT A SUMMARY OF THE AUDIT ===")
        lines.append(
            "Do not narrate the history of how verdicts were revised or "
            "withdrawn; sections 8 and 9 own that. State what was collected, "
            "what was asked and what was found. Mention a verdict only as a "
            "result, never with its correction history.")

    if num == 8:
        lines.append("")
        lines.append("=== ERRORS AND VERDICT CHANGES ARE DIFFERENT COUNTS ===")
        lines.append(
            "The number of logged attempts, the number of corrections, and "
            "the number of hypothesis verdicts that changed are three "
            "different counts and must never be conflated. Take the attempt "
            "count from the evidence package, and state the verdict change "
            "exactly as the package gives it: TWO verdicts were lowered in "
            "the final audit, H3 and H6. Do not write 'three corrections "
            "changed a hypothesis verdict' or any other number next to a "
            "two-verdict list. This section is tight on space: cover only "
            "the corrections that changed a reported result, and say that "
            "the full log is in experiment/attempt_log.md rather than "
            "narrating API faults, field parsing or debugging steps.")

    if num == 9:
        lines.append("")
        lines.append("=== SECTION 9 IS OVER-LONG AND MUST SHRINK ===")
        lines.append(
            "The previous draft of this section ran to more than three times "
            "its budget and pushed the report to its page limit. The content "
            "below is already carried elsewhere and is not repeated here: "
            "the six verdicts with their metric values and pre-declared "
            "rules, which the verdict table and section 10 carry; the "
            "per-class interaction counts, which section 6 carries; the "
            "database collection narrative, which section 2 carries; and the "
            "list of forbidden readings, which is guidance and not findings. "
            "State each limitation once, in one sentence, without restating "
            "the number it qualifies. Nothing is removed by dropping a "
            "number, a counterexample, a limitation or a source: only "
            "repetition goes.")
        lines.append(
            "In particular there is NO per-hypothesis walkthrough. The "
            "previous draft spent well over half the section on six "
            "paragraphs of the form 'H1 is PARTIALLY_SUPPORTED. It asks "
            "whether...', restating each verdict, its metric and its rule. "
            "The verdict table in this section already carries all of that, "
            "row by row. Place the table and then discuss what the six "
            "verdicts mean TOGETHER in a few sentences: what the pattern "
            "across them shows about the evidence base, which single "
            "hypothesis could not be evaluated and why that matters, and "
            "what the whole set cannot establish. Name a hypothesis "
            "individually only where its specific caveat would otherwise be "
            "lost, such as the H6 direction reversal or the H5 missingness "
            "gate, and then in one clause, not a paragraph.")
        lines.append(
            "The shape of this section is fixed: the verdict table, then at "
            "most FIVE short paragraphs, then the limitations. One earlier "
            "draft came back at 1,273 words against a budget of 546 by "
            "walking through the hypotheses one at a time and copying their "
            "notes; the accepted draft was 653 words. Each note in the "
            "HYPOTHESIS VERDICTS block above is background that the table "
            "already carries row by row, so it is read and then left there. "
            "A paragraph here states something true of the set, and the "
            "shortest sentence that says it is the one to use.")
        lines.append("")
        lines.append("=== H2's UNIT OF ANALYSIS ===")
        lines.append(
            "H2's denominator is 5 distinct (gene symbol x phenotype "
            "category) pairs whose category includes Toxicity. Call them "
            "gene-by-phenotype-category pairs, never 'variant-toxicity "
            "pairs' and never 'variants': the unit is a gene paired with a "
            "category, not a variant. Whenever the 100% appears, the "
            "denominator 5 must appear in the same sentence, and the small "
            "basis must be stated. The 41 of 45 figure is the all-category "
            "context, a different denominator; keep the two apart. A result "
            "resting on one publication is not a verified clinical causal "
            "relationship.")

    if num == 10:
        lines.append("")
        lines.append("=== H4's SCOPE, AND THE CLOSING SYNTHESIS ===")
        lines.append(
            "H4 is measured on what ABSTRACTS REPORT: the share of abstracts "
            "that mention multiple-testing correction or replication, and the "
            "section says so explicitly. An abstract that does not mention "
            "replication is not evidence that replication or clinical "
            "validation did not happen, because a full text may report it "
            "without the abstract saying so; these reporting rates are "
            "therefore a LOWER BOUND. The accurate statement is that the "
            "assembled abstracts mostly do not state that correction or "
            "replication was done. The inaccurate statement, which has no "
            "support here, is that these associations were not replicated or "
            "lack clinical validation. The verdict itself is unchanged. "
            "Phrase all of this as plain findings about the abstracts; "
            "sentences about how the verdict should or should not be worded "
            "belong to these notes and not to the report.")
        lines.append(
            "This is a CONCLUSION, not a second discussion. It does not "
            "re-list the six verdicts, does not repeat their metric values "
            "or pre-declared rules, and does not re-narrate the limitations "
            "section 9 has just given. State what the study found, what that "
            "means for the question it asked, and what it cannot support.")
        lines.append(
            "Close with the molecular supplement in two or three sentences: "
            "that the metabolism axis and the neurological axis were linked "
            "by identifier and their shared nodes counted; that the "
            "structural levels shared none, which is an observed "
            "counterexample and NOT proof of biological independence, since "
            "the metabolism axis was collected only for the documented "
            "enzymes; and that the one gene annotated on both sides is a "
            "co-occurrence of two separate annotations, NOT evidence of a "
            "clinical interaction, added toxicity or synergy. Distinguish "
            "direct clinical evidence from indirect biological association. "
            "No combination was proposed and nothing was ranked by hazard. "
            "The Conclusion states findings and significance; it does not "
            "re-list the six verdicts with their metric values, which "
            "sections 9 and the verdict table already carry.")
        lines.append(
            "The shape of this section is fixed: FOUR short paragraphs and no "
            "more. One earlier draft came back at 762 words against a budget "
            "of 294 by opening a paragraph per hypothesis -- 'On "
            "replication...', 'On evidence level...' -- which is the "
            "per-hypothesis walkthrough this section does not contain; the "
            "accepted draft was 336 words. The H1 numbers above belong in "
            "one sentence of the first paragraph, with their units; the other "
            "hypotheses are spoken of as a set.")

    if num in (6, 9):
        lines.append("")
        lines.append("=== THE R04 SUPPLEMENT (post-hoc exploratory) ===")
        lines.append(
            "A supplementary analysis traced where the interaction safety "
            "statements that official labels ALREADY make can be sourced. It "
            "is POST-HOC EXPLORATORY: it is not one of the six pre-declared "
            "hypotheses, it has no pre-declared threshold, and it must never "
            "be written as a confirmatory result or given a verdict word.")
        if num == 6:
            lines.append(
                "Section 6 owns the RESULT: how many interaction classes the "
                "labels state, how many reach a primary publication, how "
                "unevenly the labels themselves cover those classes, and that "
                "label emphasis does not track literature traceability. Use "
                "claims C25, C26 and C27. Counts of sources located are NOT a "
                "risk, hazard or severity measure.")
        else:
            lines.append(
                "Section 9 owns the CONSEQUENCES: the Phase 9 matching "
                "correction (counts changed, no classification changed), the "
                "two mediating genes missing from the integrated table, and "
                "the status of requirement R04 itself. Use claims C28, C29 "
                "and C30. Do not restate section 6's per-class counts.")
        lines.append(
            "What the supplement did NOT do, and what the report must not "
            "suggest it did: propose a drug combination, rank or score "
            "combinations by hazard, explore dose or administration "
            "conditions, or link adverse-event reports to genotype at patient "
            "level. R04 is recorded as an alternative analysis whose "
            "acceptance by the course instructor has NOT been confirmed; it "
            "is not recorded as satisfied.")

    if num in (4, 6, 9):
        lines.append("")
        lines.append("=== THE MOLECULAR MECHANISM SUPPLEMENT (post-hoc "
                     "exploratory) ===")
        lines.append(
            "A later analysis asked the course's own mixture-toxicity "
            "question directly: does the drug act on several molecules tied "
            "to its own metabolism or to neurological adverse effects? It is "
            "POST-HOC EXPLORATORY, has no pre-declared threshold, and takes "
            "no verdict word. It counts SHARED NODES between the two sides. "
            "A shared node shows two lines of evidence meeting at one "
            "molecule. It does not show that a clinical interaction, "
            "additivity or synergy occurs, and pathway membership is not a "
            "measured effect of the drug.")
        if num == 4:
            lines.append(
                "Section 4 owns the MEASURED ASSAY EVIDENCE: claim C31. The "
                "two transporters with nanomolar values and the third with a "
                "value about three orders of magnitude weaker, plus the fact "
                "that the assay targets span several species which are "
                "reported separately and never pooled. The values come from "
                "different assays under different conditions and are not a "
                "ranked potency series. Do not discuss overlap here.")
        elif num == 6:
            lines.append(
                "Section 6 owns the OVERLAP RESULT: claims C32 and C33. State "
                "plainly that the structural levels share no node and that "
                "this is an observed result, not a missing measurement, then "
                "give the single gene annotated on both sides and say the "
                "co-occurrence of two annotations on one gene is not a "
                "measured interaction. Also state how many already-stated "
                "interaction classes a molecular node could be located for "
                "and that the rest are recorded as mechanism not established, "
                "with no blank filled from another drug. Do not repeat "
                "section 4's assay values.")
        else:
            lines.append(
                "Section 9 owns the REQUIREMENT SEPARATION: claim C34. The "
                "course requirement and the project's own extended goal are "
                "assessed separately and reach different verdicts; neither "
                "verdict is the reason for the other, and the extended goal "
                "is still not fulfilled. Say once, not repeatedly, that no "
                "patient-level genotype-plus-outcome data exist. Do not "
                "restate section 6's overlap counts.")
        lines.append(
            "Forbidden readings, which the report must not state or imply: "
            "that overlapping genes mean mixture toxicity exists; that shared "
            "pathway membership means clinical adverse effects increase; that "
            "database association means individual risk is higher; that more "
            "connected nodes mean stronger toxicity; that few publications "
            "mean an official warning lacks scientific basis; or that a "
            "partially known mechanism explains the whole clinical "
            "interaction. The number of product labels stating an interaction "
            "is not a measure of its risk, and the evidence tiers order "
            "traceability, not hazard.")
    if num in (9, 10):
        from collections import Counter as _C
        tally = _C(h["verdict"] for h in hyp)
        lines.append("")
        lines.append("=== HYPOTHESIS VERDICTS (use these words exactly) ===")
        lines.append("THE TALLY IS: " + ", ".join(
            f"{v} = {n}" for v, n in sorted(tally.items())) +
            ". If you state a count, use exactly these numbers.")
        for h in hyp:
            lines.append(f"- {h['hypothesis']}: {h['verdict']} | {h['statement']}")
            lines.append(f"    metric: {h['metric_value']}")
            lines.append(f"    note: {h['interpretation_note']}")
        lines.append("")
        lines.append("=== H1's UNITS OF ANALYSIS ===")
        lines.append(
            "H1 compares three different quantities and an earlier draft of "
            "this report attached the wrong unit to one of them. The units "
            "are these. UNIQUE PUBLICATIONS, meaning distinct PMIDs: 5 on "
            "the adverse-reaction side and 34 on the efficacy side, a ratio "
            "of 0.147. CLINICAL ANNOTATIONS: 4 on the adverse-reaction side "
            "and 43 on the efficacy side, of 50 in all. DATABASE RECORDS: a "
            "third unit again, and not either of the first two. The pair "
            "5 and 34 counts publications; the pair 4 and 43 counts clinical "
            "annotations. Each number carries its unit in the sentence that "
            "states it, so a reader never has to guess which of the three "
            "is meant; 'five annotations against 34' and 'five records "
            "against thirty-four records' are both false statements of the "
            "publication counts. One accurate phrasing: adverse-reaction "
            "pharmacogenomic evidence was supported by five unique "
            "publications, compared with 34 for efficacy, and the "
            "corresponding numbers of clinical annotations were four and 43. "
            "The best evidence level is 3 on both sides, and the verdict is "
            "PARTIALLY_SUPPORTED.")
    if num == 9:
        lines.append("")
        lines.append("Also read report/evidence/limitations.md and cover EVERY "
                     "limitation listed there, especially section 4 "
                     "(structural limits).")
    if num == 8:
        lines.append("")
        lines.append("Read experiment/attempt_log.md and select 5-7 real "
                     "entries. You MUST include A-026, A-028, A-027 and the "
                     "PMC-versus-PMID identifier fix. Present them as quality "
                     "control that changed results. Do not invent entries, and "
                     "do not attach a number or consequence to an entry that "
                     "the log does not record for it.")
        lines.append("The PMC-versus-PMID fix, stated correctly: ClinPGx "
                     "returns a literature object whose crossReferences array "
                     "lists 'PubMed Central' BEFORE 'PubMed'. The extraction "
                     "code matched any resource name beginning with 'pubmed', "
                     "so for 18 of 60 identifiers it captured the PMC "
                     "accession instead of the PMID. A PMC accession is not a "
                     "PMID, so one publication could be counted as two and "
                     "every unique-publication denominator was at risk. The "
                     "fix matched the resource name exactly and required the "
                     "value to be numeric; the correct PMID was already "
                     "present in the same array, so no new network request "
                     "was needed. After the fix all 60 identifiers were "
                     "numeric PMIDs, H4 abstract coverage rose from 33% to "
                     "53% (20 to 32 assessable abstracts), p_adj moved from "
                     "0.150 to 0.125, and 197 of 197 DOIs were captured. This "
                     "fix has NOTHING to do with the 351 unmatched identifier "
                     "links - do not connect the two.")
    if num == 11:
        # references.csv holds 1,046 rows. Pointing the model at the file made
        # it page through the whole thing in 150-row reads, so the candidate
        # rows are handed over directly and the set is bounded here instead.
        prim = [r for r in load(EV / "references.csv")
                if r["cite_priority"] == "PRIMARY_ANALYSED"]
        prim.sort(key=lambda r: (r.get("year", "") or "0"), reverse=True)
        prim = prim[:34]
        lines.append("")
        lines.append(f"=== CITE EXACTLY THESE {len(prim)} REFERENCES, IN THIS "
                     "ORDER, ONE NUMBERED LINE EACH ===")
        for i, r in enumerate(prim, 1):
            bits = [f"{i}. {r.get('title', 'NA')}"]
            if r.get("journal", "NA") not in ("", "NA"):
                bits.append(r["journal"])
            if r.get("year", "NA") not in ("", "NA"):
                bits.append(r["year"])
            bits.append(f"PMID: {r['pmid']}")
            if r.get("doi", "NA") not in ("", "NA"):
                bits.append(f"DOI: {r['doi']}")
            lines.append(" | ".join(bits))
        lines.append("")
        lines.append("Reproduce each line as: Title. Journal. Year. PMID: n. "
                     "DOI: d.  Do not add, drop, reorder or alter any entry. "
                     "Do not invent a PMID, DOI or title. Omit a field that is "
                     "NA. Add one short lead-in sentence before the list "
                     "stating that these are the primary publications analysed "
                     "and that the full machine-readable list with all 1,046 "
                     "retrieved records is in report/evidence/references.csv. "
                     "Do NOT read any file for this section.")
    # In-text citations. The report listed 34 references and cited none of
    # them in the body; these rows let a sentence name the publication that
    # actually backs it.
    if num in (5, 6, 7):
        cf = load(EV / "citable_findings.csv")
        ae = [r for r in cf if r["cite_role"] == "ADVERSE_REACTION_PAIR"]
        neg = [r for r in cf if r["cite_role"] == "NEGATIVE_RESULT"]
        seen, negs = set(), []
        for r in neg:
            if r["pmid"] not in seen:
                seen.add(r["pmid"])
                negs.append(r)
        lines.append("")
        lines.append("=== PUBLICATIONS YOU MAY CITE IN THE TEXT ===")
        lines.append("Cite as (PMID nnnnnnnn) immediately after the sentence "
                     "it supports. Cite 4-8 of these in this section.")
        lines.append("-- adverse-reaction records --")
        for r in ae:
            lines.append(f"  PMID {r['pmid']}: gene {r['gene_symbol']}, "
                         f"category {r['phenotype_category']}, "
                         f"significance '{r['significance']}', "
                         f"ancestry {r['population_ethnicity']}, "
                         f"{r['pub_year']}")
        lines.append("-- publications reporting a NON-significant result "
                     "(counterexamples; cite at least two) --")
        for r in negs[:10]:
            lines.append(f"  PMID {r['pmid']}: gene {r['gene_symbol']}, "
                         f"category {r['phenotype_category']}, "
                         f"significance 'no', {r['pub_year']}")
        lines.append("You may state ONLY what is listed for a PMID: its gene, "
                     "its phenotype category, its stated significance, its "
                     "ancestry and its year. Do NOT describe a study's "
                     "design, sample size, effect size or conclusions - none "
                     "of that is given here and inventing it is fabrication. "
                     "Do not cite a PMID that is not on this list.")
    tabs = [r for r in load(EV / "table_registry.csv")
            if r["suggested_section"] == f"Section {num}"
            and r["priority"] == "RECOMMENDED"]
    if tabs:
        lines.append("")
        lines.append("=== TABLES TO PLACE IN THIS SECTION ===")
        for r in tabs:
            key = Path(r["table_file"]).stem
            lines.append(f"- Put {{{{{key}}}}} on its own line where the table "
                         f"belongs, after the sentence that introduces it. "
                         f"Purpose: {r['purpose']}")
        lines.append("The assembler replaces each {{table_name}} marker with the "
                     "real table and a numbered caption. Introduce each table in "
                     "one sentence; do not retype its contents as prose, and do "
                     "not write the marker inside a sentence.")
    if figs:
        lines.append("")
        lines.append("=== FIGURES TO REFERENCE IN THE TEXT ===")
        for f in figs:
            name = Path(f["figure_file"]).stem
            lines.append(f"- Refer to it as [[{name}]] on its own line where it "
                         f"belongs. Caption: {f['caption']}")
        lines.append("Write the [[figure_name]] marker on its own line. The "
                     "assembler replaces it with the actual image and caption.")
    lines += [
        "",
        "=== ABSOLUTE RULES ===",
        "1. Use ONLY the values given above. If a number is not listed, do not "
        "write it. Never estimate, round differently, or infer a figure.",
        "2. State every caveat marked MUST STATE THIS CAVEAT.",
        "3. Forbidden phrasings:",
    ]
    for f in pkg["forbidden_phrasings"]:
        lines.append(f"   - {f}")
    lines += [
        "4. Never claim anything was done that was not done.",
        "5. No prompt text, instructions, placeholders or TODOs in the "
        "output. In particular, a sentence that directs a writer rather than "
        "informing a reader is an instruction. Never write a sentence that "
        "begins with or contains 'must not be described as', 'never write', "
        "'do not write', 'never describe', 'should be written as', 'the "
        "report must', 'this section must', or 'do not present'. If a rule "
        "below tells you to avoid a wording, obey it silently: state the "
        "underlying fact and say nothing about the wording itself.",
        "6. Do not use the words 'proves', 'demonstrates conclusively', "
        "'clinically significant', 'safe' or 'unsafe'.",
        "7. Verdict words are exactly: SUPPORTED, PARTIALLY_SUPPORTED, "
        "NOT_SUPPORTED, NOT_EVALUABLE.",
        "8. Do not write any sentence about this report's own generation, "
        "its sections, or whether the report itself was regenerated. Write "
        "about the STUDY, not about the document.",
        "9. Q01-Q06 are PubMed literature queries. Q02 is a PubMed query about "
        "adverse effects; it has nothing to do with ClinPGx. Never attribute a "
        "query number to the wrong database.",
        "10. The conflict rate measures DISAGREEMENT between study results. "
        "Never call it an agreement rate or concordance rate.",
        "11. p_adj is the share of abstracts that DO mention multiple-testing "
        "correction; p_rep is the share that DO mention replication. A low "
        "value means few abstracts mention it. Describe them that way.",
        "12. Do not add any clause stating what data 'were not used' or 'were "
        "not used to infer' something, unless that exact statement appears in "
        "the VALUE or qualifier text above.",
        "13. NEVER print a bracketed claim identifier such as [C20] or [C-H1]. "
        "Those identifiers are internal bookkeeping and must not appear in the "
        "report.",
        "14b. FACTS that an earlier draft merged. Each line below is a pair of "
        "SEPARATE facts. State the facts in your own prose. These lines are "
        "instructions to you, not sentences for the report: a sentence that "
        "tells the reader what must or must not be written is an instruction "
        "and must never appear in the body.",
        "   - BLOCKED (unreachable: ChEMBL, CTD, IUPHAR/BPS = 3) is NOT the "
        "same as NOT_COLLECTED (5 of 19). gnomAD and NCBI BioProject were "
        "reachable and were dropped by a scope decision. The count of databases "
        "not collected is 5, of which 3 were blocked.",
        "   - A record type with NO PMID field is NOT the same as a field left "
        "empty. Reactome/KEGG, STRING and openFDA FAERS have no PMID field; "
        "DailyMed HAS linked_pmid and it is empty in all 66 rows.",
        "   - An axis whose conflict rate rises ABOVE the base of 0.833 made "
        "disagreement worse. age_group (1.0) and cohort_size (0.933) increased "
        "it. After the gate removed ancestry, study_design alone reduced it. "
        "age_group at 1.0 is the axis that increased disagreement most.",
        "   - The cohort median is 164.5, not 164 and not 165: 110 reported "
        "cohorts is an even count and the middle values are 164 and 165.",
        "   - H2's population is the 5 variant-ADVERSE-REACTION pairs "
        "(5/5 single-study, 100%). The all-category 41/45 covers 37 Efficacy "
        "pairs and is context only; it is not H2's metric. H2 rests on five "
        "pairs.",
        "   - H1: this corpus holds only evidence levels 3 and 4, and the "
        "adverse-reaction side is 4 annotations. Equal top levels mean the "
        "test CANNOT separate the purposes; the 'less validated' half is "
        "UNRESOLVED rather than refuted, and equal levels are a limit of the "
        "test rather than a finding about evidence quality.",
        "   - ClinPGx evidence levels: 1A is the STRONGEST tier and 4 the "
        "WEAKEST. This collection holds 47 annotations at level 3 and 3 at "
        "level 4. By purpose: Toxicity = 4 annotations, ALL at level 3, none "
        "at level 4. Efficacy = 43 annotations, 40 at level 3 and 3 at level "
        "4. All three level-4 annotations are on the EFFICACY side, so the "
        "adverse-reaction side holds no level-4 annotation.",
        "   - H4: p_adj and p_rep are REPORTING rates over abstracts. What they "
        "show is that most abstracts do not state correction or "
        "replication, which is not the same as the associations having gone "
        "unreplicated or unvalidated.",
        "   - H6: the pre-declared gate (fewer than 5 records on either side) "
        "does NOT fire; both sides exceed it. The verdict is a post-hoc "
        "withdrawal of a circular test rather than a gate being met. An "
        "earlier draft recorded H6 as SUPPORTED using abs(difference), "
        "which discarded the direction the rule specifies; that verdict is "
        "withdrawn and H6 counts as no hypothesis passed.",
        "15. The report has a hard 20-page limit and is already near it. Say "
        "each thing ONCE, in the section that owns it. Do not restate the "
        "hypothesis list in the Abstract and again in the Conclusion; do not "
        "re-narrate which databases were collected outside section 2; do not "
        "repeat a safety limitation that section 9 already carries; do not "
        "describe execution mechanics that do not bear on a conclusion. "
        "Compression means removing repetition, never removing a number, a "
        "counterexample, a limitation, a source or a method.",
        "14. A [[figure]] or {{table}} marker goes on its OWN line, with a "
        "blank line before it. The sentence that introduces it must be a "
        "complete sentence that ends in a full stop - never end a sentence "
        "with 'shown in' or 'the backing table is' and then place the marker, "
        "because the marker is replaced by an image or a table, not by a "
        "phrase.",
        "16. NEVER write a numbered cross-reference such as 'Table 2.1', "
        "'Figure 3' or 'see Table 5'. You do not know the numbers: figures "
        "and tables are numbered by the assembler after all sections exist, "
        "and any number you invent will point at the wrong object or at "
        "nothing. Refer to a figure or table ONLY by placing its marker. If "
        "you must refer to one in prose, describe it ('the coverage table "
        "below') and place the marker; do not number it.",
        "17. NEVER write a caption line yourself. The assembler writes every "
        "caption from the registry. A line you write such as 'Table 2.1 "
        "records per database.' becomes a duplicate caption next to the real "
        "one. Place the marker and nothing else.",
        "18. Output plain prose and markers only. No markdown code fences, "
        "no backticks, no bullet syntax, no heading markup beyond the single "
        "section heading. A stray ``` reaches the reader as literal text.",
        "",
        f"Write {outfile} now.",
    ]
    return "\n".join(lines), outfile


# --------------------------------------------------------------------------- #
#  generation                                                                  #
# --------------------------------------------------------------------------- #
def generate(num, title, key, pages, log):
    prompt, outfile = build_prompt(num, title, key, pages)
    target = ROOT / outfile
    before = target.stat().st_mtime if target.exists() else 0
    pf = SEC / f"{num:02d}_prompt.txt"
    pf.write_text(prompt, encoding="utf-8")

    print(f"  [{num:02d}] {title[:46]:46} ", end="", flush=True)
    t0 = time.time()
    try:
        r = subprocess.run(
            # No --auto/--dir. With a long section prompt that combination
            # stalls: the process produces no output at all and is killed by
            # CALL_TIMEOUT, while the same prompt without those flags returns
            # in a couple of minutes and the model still reads and writes
            # files. cwd is already ROOT, so --dir added nothing (A-056).
            [str(OPENCODE), "run", "-m", MODEL, prompt],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=CALL_TIMEOUT, cwd=str(ROOT))
        rc, out, err = r.returncode, r.stdout or "", r.stderr or ""
    except subprocess.TimeoutExpired:
        rc, out, err = -1, "", f"TIMEOUT after {CALL_TIMEOUT}s"
    dt = time.time() - t0

    # A pre-existing file must not be mistaken for this run's output.
    fresh = target.exists() and target.stat().st_mtime > before
    if not fresh and target.exists():
        body = _extract_from_stdout(out)
        if body:
            target.write_text(body, encoding="utf-8")
            fresh = True
    elif not target.exists():
        body = _extract_from_stdout(out)
        if body:
            target.write_text(body, encoding="utf-8")
            fresh = True

    ok = fresh and target.exists() and target.stat().st_size > 200
    words = len(target.read_text(encoding="utf-8").split()) if ok else 0
    # A-063: one run wrote 12,539 words into 09_section.md, most of it the
    # model talking to itself ('I have both. Can I cut ...'). The assembler
    # filters single meta LINES, not paragraphs of deliberation, so a run
    # like that would otherwise reach the document. The report body is
    # written in the third person about the study, so a first-person
    # deliberation marker is enough to reject the run, and a draft several
    # times its budget is rejected on length alone.
    reason = ""
    if ok:
        body_txt = target.read_text(encoding="utf-8")
        if re.search(r"(?m)^\s*(?:I|I'll|I've|Let me|Wait|Actually|Hmm)\b"
                     r"|\bCan I (?:cut|drop|keep)\b|\bword count so far\b",
                     body_txt):
            ok, reason = False, "self-talk"
        elif words > int(pages * WORDS_PER_PAGE * 2.5):
            ok, reason = False, "over-length"
    print(f"{'OK ' if ok else 'FAIL'} rc={rc} {dt:5.1f}s {words:5d} words"
          f"{'  <' + reason + '>' if reason else ''}")
    log.append(dict(
        section=num, title=title, model=MODEL, exit_code=rc,
        seconds=round(dt, 1), output_file=outfile,
        file_written_this_run=str(fresh), words=words,
        sha256_16=sha16(target.read_bytes()) if ok else "",
        mtime_utc=(datetime.fromtimestamp(target.stat().st_mtime, timezone.utc)
                   .isoformat() if ok else ""),
        status="OK" if ok else "FAILED",
        # OpenCode echoes absolute paths, which put the account name and the
        # institution into a tracked log every time a section was generated.
        stderr_excerpt=_depath(err[:200].replace("\n", " "))))
    (SEC / f"{num:02d}_stdout.log").write_text(out + "\n--- STDERR ---\n" + err,
                                               encoding="utf-8")
    return ok


def _depath(s):
    """Strip machine-specific absolute paths from text bound for a tracked file."""
    for a, b in ((str(ROOT), "<PROJECT_ROOT>"),
                 (str(ROOT).replace("\\", "/"), "<PROJECT_ROOT>"),
                 (str(Path.home()), "<USER_HOME>"),
                 (str(Path.home()).replace("\\", "/"), "<USER_HOME>")):
        if a:
            s = s.replace(a, b)
    return re.sub(r"OneDrive - [^\\/\s\"']+", "OneDrive - <ORGANISATION>", s)


def _extract_from_stdout(out):
    """Fallback: recover the section if the model printed it instead of writing."""
    m = re.search(r"(^##\s+\d+\..*)", out, re.M | re.S)
    if m and len(m.group(1)) > 400:
        return re.sub(r"\x1b\[[0-9;]*m", "", m.group(1)).strip() + "\n"
    return None


# --------------------------------------------------------------------------- #
#  DOCX assembly                                                               #
# --------------------------------------------------------------------------- #
def assemble():
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    pkg = json.loads((EV / "report_evidence.json").read_text(encoding="utf-8"))
    figmeta = {Path(f["figure_file"]).stem: f
               for f in load(EV / "figure_registry.csv")}

    # The 20-page cap is hard. Eleven tables plus nine figures pushed the
    # first assembly to 22 pages, so the layout is compressed here rather than
    # by cutting verified content or editing the generated prose.
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(BODY_PT)
    pf = st.paragraph_format
    pf.space_after = Pt(3)
    pf.line_spacing = 1.0
    for s in doc.sections:
        s.top_margin = s.bottom_margin = Inches(0.6)
        s.left_margin = s.right_margin = Inches(0.7)
    for name, size in (("Heading 2", BODY_PT + 2), ("Heading 3", BODY_PT + 0.5),
                       ("Heading 4", BODY_PT)):
        try:
            h = doc.styles[name]
            h.font.size = Pt(size)
            h.paragraph_format.space_before = Pt(6)
            h.paragraph_format.space_after = Pt(2)
        except KeyError:
            pass

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = t.add_run(pkg["project"]["title_en"])
    run.bold = True
    run.font.size = Pt(BODY_PT + 5)
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sr = sub.add_run("Data Mining Final Project\u2003|\u2003Report body generated by "
                     f"Solar Pro4 ({MODEL})")
    sr.font.size = Pt(CAPTION_PT)
    sr.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Figure markers appear BOTH on their own line and inline inside a
    # sentence ("Figure [[fig_x]] summarises ..."). Handling only the
    # standalone form left raw [[...]] in the prose and dropped the image, so
    # both forms are resolved here. Each figure is embedded once, at its first
    # mention; later mentions become plain "Figure N" cross-references.
    order = []
    for num, _t, _k, _p in SECTIONS:
        f = SEC / f"{num:02d}_section.md"
        if f.exists():
            # Both bracket styles: a figure asked for with table braces still
            # names a .png, and routing it by the file that exists keeps it in
            # the report instead of dropping it unannounced.
            txt = f.read_text(encoding="utf-8")
            for key in (re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", txt)
                        + re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", txt)):
                if key not in order and (FIG / f"{key}.png").exists():
                    order.append(key)
    numbering = {k: i + 1 for i, k in enumerate(order)}
    placed = set()
    n_fig = 0

    tabmeta = {Path(r["table_file"]).stem: r
               for r in load(EV / "table_registry.csv")}
    torder = []
    for num, _t, _k, _p in SECTIONS:
        f = SEC / f"{num:02d}_section.md"
        if f.exists():
            for key in re.findall(r"\{\{([A-Za-z0-9_]+)\}\}",
                                  f.read_text(encoding="utf-8")):
                if key not in torder and key in tabmeta:
                    torder.append(key)
    tnumbering = {k: i + 1 for i, k in enumerate(torder)}
    # Every key any section asked for, so a marker that matched nothing is
    # reported instead of disappearing.
    all_marker_keys = set()
    for f in sorted(SEC.glob("*_section.md")):
        _t = f.read_text(encoding="utf-8")
        all_marker_keys |= set(re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", _t))
        all_marker_keys |= set(re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", _t))
    tplaced = set()
    n_tab = 0
    # 12 silently dropped one of the 13 databases from the coverage table and
    # 7 of the 19 H5 strata. The limit now clears every table in use, so no
    # row disappears without the caption saying so.
    MAX_TABLE_ROWS = 50
    # Columns carrying long prose are omitted rather than cut mid-word; the
    # prose belongs in the body, and the caption names the file that has it.
    VERBOSE_COLUMNS = {"note", "interpretation", "interpretation_note",
                       "pre_declared_rule", "caveat", "evidence_files",
                       "measured_outcome"}
    # 200 cut H6's metric_value (229 chars) mid-sentence in the hypothesis
    # table, which is the one table a reader checks first. Word wraps the
    # cell, so the only cost of a higher limit is height.
    CELL_CHARS = 320
    # The report body is English (AGENTS.md). db_name carries a Korean gloss
    # in the stored data; the data keeps it for provenance, the rendered
    # table shows the English name. Rendering-time only: no CSV is rewritten.
    EN_TERMS = {
        "ClinPGx (PharmGKB 계열 약물유전체 지식베이스)":
            "ClinPGx (PharmGKB-lineage pharmacogenomics knowledge base)",
    }

    def _en(s):
        for k, v in EN_TERMS.items():
            s = s.replace(k, v)
        return s

    misrouted = []
    # Figures that stay in experiment/figures/ and are NOT embedded. The
    # report has a hard 20-page limit; R03 is a third view of records that
    # Figure R01 and the body's own numbers already carry, so it is the one
    # that gives way. Declared here so the omission is visible in the build
    # log rather than being a marker that silently matched nothing.
    EXPERIMENT_ONLY = {"r04_robustness_comparison", "fig_molecular_coverage"}
    held_back = []

    def emit_table(key):
        nonlocal n_tab
        if key in tplaced or key not in tnumbering:
            return
        meta = tabmeta[key]
        src = ROOT / meta["table_file"]
        if not src.exists():
            return
        tplaced.add(key)
        n_tab += 1
        with src.open(encoding="utf-8") as fh:
            data = list(csv.reader(fh))
        if not data:
            return
        head, body = data[0], data[1:]
        keep = [i for i, h_ in enumerate(head)
                if h_.strip().lower() not in VERBOSE_COLUMNS]
        dropped = [head[i] for i in range(len(head)) if i not in keep]
        if keep and len(keep) < len(head):
            head = [head[i] for i in keep]
            body = [[r[i] for i in keep if i < len(r)] for r in body]
        truncated = len(body) > MAX_TABLE_ROWS
        body = body[:MAX_TABLE_ROWS]
        cap = doc.add_paragraph()
        note_bits = []
        if dropped:
            note_bits.append(f"{', '.join(dropped)} omitted here")
        cr = cap.add_run(
            f"Table {tnumbering[key]}. {meta['purpose']}"
            + (f" ({'; '.join(note_bits)}; full table in "
               f"{meta['table_file']})" if note_bits else ""))
        cr.bold = True
        cr.font.size = Pt(CAPTION_PT)
        tb = doc.add_table(rows=1, cols=len(head))
        tb.style = "Light Grid Accent 1"
        _repeat_header(tb.rows[0])
        for i, h in enumerate(head):
            c = tb.rows[0].cells[i]
            c.text = h.replace("_", " ")
            for pr in c.paragraphs:
                for rn in pr.runs:
                    rn.bold = True
                    rn.font.size = Pt(TABLE_PT)
        for r in body:
            cells = tb.add_row().cells
            for i, v in enumerate(r[:len(head)]):
                cells[i].text = _clip(_en(str(v)), CELL_CHARS)
                for pr in cells[i].paragraphs:
                    pr.paragraph_format.space_after = Pt(0)
                    for rn in pr.runs:
                        rn.font.size = Pt(TABLE_PT)
        if truncated:
            note = doc.add_paragraph()
            nr = note.add_run(f"First {MAX_TABLE_ROWS} of {len(data)-1} rows; "
                              f"the complete table is {meta['table_file']}.")
            nr.italic = True
            nr.font.size = Pt(CAPTION_PT - 1)

    def emit_figure(key):
        nonlocal n_fig
        if key in EXPERIMENT_ONLY:
            if key not in held_back:
                held_back.append(key)
            return
        if key in placed or key not in numbering:
            return
        placed.add(key)
        n_fig += 1
        # Narrower by 0.4 in: the figures stay legible and this buys the page
        # headroom that keeping the body at 11 pt needs.
        doc.add_picture(str(FIG / f"{key}.png"), width=Inches(4.9))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cr = cap.add_run(f"Figure {numbering[key]}. "
                         f"{figmeta.get(key, {}).get('caption', key)}")
        cr.italic = True
        cr.font.size = Pt(CAPTION_PT)

    in_refs = False
    for num, title, _key, _p in SECTIONS:
        f = SEC / f"{num:02d}_section.md"
        if not f.exists():
            continue
        raw = f.read_text(encoding="utf-8").splitlines()
        # A paragraph may end on a connector ("... is shown in") with the
        # marker standing alone two lines below, so the repair needs a
        # look-ahead, not just an end-of-line check.
        _MARK_ONLY = re.compile(r"\s*(?:\{\{([A-Za-z0-9_]+)\}\}|"
                                r"\[\[([A-Za-z0-9_]+)\]\])\s*$")
        _CONN_END = re.compile(
            r"(?:(?:shown|described|listed|summaris(?:ed|es)|summariz(?:ed|es)|"
            r"illustrated|presented|given|reported|set out)\s+(?:in|by)|"
            r"(?:the\s+)?backing\s+table\s+is|(?:are|is)\s+in)\s*$", re.I)
        for i, ln in enumerate(raw):
            if not _CONN_END.search(ln.rstrip()):
                continue
            for j in range(i + 1, min(i + 4, len(raw))):
                if not raw[j].strip():
                    continue
                mo = _MARK_ONLY.fullmatch(raw[j])
                if mo:
                    tk, fk = mo.group(1), mo.group(2)
                    if tk and tk in tnumbering:
                        raw[i] = ln.rstrip() + f" Table {tnumbering[tk]}."
                    elif fk and fk in numbering:
                        raw[i] = ln.rstrip() + f" Figure {numbering[fk]}."
                break
        for line in raw:
            s = line.rstrip()
            # Two trailing-marker cases, handled separately.
            #  (a) the sentence is already complete -> drop the marker and let
            #      the figure or table follow as its own block;
            #  (b) the sentence ends on a connector such as "shown in" -> the
            #      marker IS its object, so it becomes "... shown in Figure 5."
            #      The model kept producing (b) despite the prompt rule, so it
            #      is repaired here instead of by another regeneration.
            MARK = r"(?:\{\{[A-Za-z0-9_]+\}\}|\[\[[A-Za-z0-9_]+\]\])"
            CONNECTOR = (r"(?:shown|described|listed|summaris(?:ed|es)|"
                         r"summariz(?:ed|es)|illustrated|presented|given|"
                         r"reported|set out)\s+(?:in|by)|"
                         r"(?:the\s+)?backing\s+table\s+is|"
                         r"(?:are|is)\s+in")
            trailing = []
            m_tail = re.search(rf"\s*({MARK})+\s*$", s)
            if m_tail:
                tail_txt = s[m_tail.start():]
                trailing = re.findall(
                    r"(?:\{\{([A-Za-z0-9_]+)\}\}|\[\[([A-Za-z0-9_]+)\]\])",
                    tail_txt)
                stem = s[:m_tail.start()].rstrip()
                if re.search(rf"(?:{CONNECTOR})\s*$", stem, re.I):
                    names = []
                    for tk, fk in trailing:
                        if tk and tk in tnumbering:
                            names.append(f"Table {tnumbering[tk]}")
                        elif fk and fk in EXPERIMENT_ONLY:
                            names.append(
                                f"the figure at experiment/figures/{fk}.png")
                        elif fk and fk in numbering:
                            names.append(f"Figure {numbering[fk]}")
                    s = (stem + " " + " and ".join(names) + "."
                         if names else stem + ".")
                else:
                    s = stem
            tkeys = re.findall(r"\{\{([A-Za-z0-9_]+)\}\}", s)
            if re.fullmatch(r"\s*\{\{[A-Za-z0-9_]+\}\}\s*", s):
                # A figure named with table braces used to vanish without a
                # word: {{r04_robustness_comparison}} is a .png, matched no
                # table, and the marker was dropped. Route it by what the key
                # actually names rather than by the brackets around it.
                k = tkeys[0]
                if k not in tnumbering and k in numbering:
                    misrouted.append(k)
                    emit_figure(k)
                else:
                    emit_table(k)
                continue
            if tkeys:
                s = re.sub(r"\{\{([A-Za-z0-9_]+)\}\}",
                           lambda m: (f"Table {tnumbering[m.group(1)]}"
                                      if m.group(1) in tnumbering else "the table"),
                           s)
            keys = re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", s)
            # The model sometimes signs off with a word count or another
            # note about its own output. That is not report text.
            if re.fullmatch(r"\s*[(\[]?\s*(?:본문\s*)?(?:word count|단어\s*수|"
                            r"본문\s*단어\s*수)[^)\]]*[)\]]?\s*", s, re.I):
                continue
            if re.fullmatch(r"\s*\[\[[A-Za-z0-9_]+\]\]\s*", s):
                emit_figure(keys[0])
                continue
            if keys:
                # Replace inline markers with a readable cross-reference, then
                # place any not-yet-embedded figure after this paragraph.
                def _ref(m):
                    k = m.group(1)
                    # A held-back figure is never embedded, so it has no
                    # number in this document. Numbering it anyway produced a
                    # reference to a "Figure 12" that does not exist. Point at
                    # the file instead, which does.
                    if k in EXPERIMENT_ONLY:
                        return f"the figure at experiment/figures/{k}.png"
                    return (f"Figure {numbering[k]}" if k in numbering
                            else "the figure")
                s = re.sub(r"\[\[([A-Za-z0-9_]+)\]\]", _ref, s)
                s = re.sub(r"\bFigure (Figure \d+)", r"\1", s)
                s = re.sub(r"\s+([.,;:])", r"\1", s)
            if re.match(r"^#{1,4}\s*\d*\.?\s*References\b", s, re.I):
                in_refs = True
            if s.startswith("#### "):
                doc.add_heading(s[5:].strip(), level=4)
            elif s.startswith("### "):
                doc.add_heading(s[4:].strip(), level=3)
            elif s.startswith("## "):
                doc.add_heading(s[3:].strip(), level=2)
            elif s.startswith("# "):
                doc.add_heading(s[2:].strip(), level=2)
            elif s.startswith(("- ", "* ")):
                doc.add_paragraph(_clean(s[2:]), style="List Bullet")
            elif re.match(r"^\d+\.\s", s):
                _lp = doc.add_paragraph(_clean(re.sub(r"^\d+\.\s", "", s)),
                                        style="List Number")
                if in_refs:
                    # The reference list spilled 153 words onto a page of its
                    # own. Closing the gaps between entries recovers that page
                    # without touching the body font, which stays at 11 pt.
                    _lp.paragraph_format.space_before = Pt(0)
                    _lp.paragraph_format.space_after = Pt(0)
            elif s.startswith("|"):
                doc.add_paragraph(_clean(s), style="Intense Quote")
            elif s.strip():
                doc.add_paragraph(_clean(s))
            for k in keys:
                emit_figure(k)
            for k in tkeys:
                emit_table(k)
            for tk, fk in trailing:
                # Route by what the key actually names. A figure written with
                # table braces reached emit_table only, which returned on the
                # missing table and dropped the image without a word.
                if tk:
                    if tk not in tnumbering and tk in numbering:
                        misrouted.append(tk)
                        emit_figure(tk)
                    else:
                        emit_table(tk)
                if fk:
                    if fk not in numbering and fk in tnumbering:
                        misrouted.append(fk)
                        emit_table(fk)
                    else:
                        emit_figure(fk)
    out = ROOT / "report" / "report.docx"
    doc.save(out)
    print(f"\n  -> report/report.docx  ({out.stat().st_size:,} bytes, "
          f"{n_fig} figures and {n_tab} tables embedded)")
    if held_back:
        print(f"  note: {len(held_back)} figure(s) kept in experiment/figures/ "
              f"only, to stay inside the 20-page limit: "
              f"{', '.join(held_back)}")
    if misrouted:
        print(f"  note: {len(misrouted)} figure marker(s) written with table "
              f"braces were routed as figures: {', '.join(misrouted)}")
    unresolved = sorted(all_marker_keys - tplaced - placed
                        - EXPERIMENT_ONLY)
    if unresolved:
        print(f"  WARNING: {len(unresolved)} marker(s) named nothing that "
              f"exists and were dropped: {', '.join(unresolved)}")
    return out, n_fig


def _repeat_header(row):
    """Mark a header row so Word repeats it on every page the table spans."""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def _clip(s, n):
    """Shorten to n characters on a word boundary, never mid-word."""
    s = s.strip()
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0]
    return (cut or s[:n]) + "\u2026"


def _clean(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = re.sub(r"\*(.+?)\*", r"\1", s)
    s = re.sub(r"`(.+?)`", r"\1", s)
    return s.strip()


# --------------------------------------------------------------------------- #
def main():
    args = sys.argv[1:]
    if "--assemble" in args:
        assemble()
        return
    wanted = {int(a) for a in args if a.isdigit()} or {s[0] for s in SECTIONS}
    if not OPENCODE.exists():
        print(f"OpenCode not found at {OPENCODE}", file=sys.stderr)
        sys.exit(2)
    print(f"Generating report body with {MODEL}\n")
    log = []
    for num, title, key, pages in SECTIONS:
        if num in wanted:
            generate(num, title, key, pages, log)
    lp = ROOT / "docs" / "report_generation_runs.csv"
    new = not lp.exists()
    with lp.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0].keys()))
        if new:
            w.writeheader()
        w.writerows(log)
    ok = sum(1 for r in log if r["status"] == "OK")
    print(f"\n  sections generated: {ok}/{len(log)}")
    if ok and SEC == ROOT / "report" / "sections":
        assemble()
    elif ok:
        # A reproducibility run holds only the sections it regenerated, so
        # assembling from it would overwrite the verified report with a
        # fragment.
        print(f"  (sections dir is {SEC.relative_to(ROOT)}; DOCX not "
              f"reassembled)")


if __name__ == "__main__":
    main()
