# Report Outline — input specification for the report-writing model

Target: **English**, hard limit **20 pages**, internal target **12–15 pages**.
Shorter is acceptable if every required item is present. Do not pad.

Every number must come from `report_evidence.json` or a file named in
`claim_evidence_map.csv`. Claim IDs below (C01…C22, C-H1…C-H6) index that map.

---

## Page budget

| Section | Pages | Figures | Tables |
|---|---:|---|---|
| 1 Abstract and Introduction | 1.5 | — | — |
| 2 Database Collection | 2 | `fig_database_coverage`, `fig_missingness` | `table_db_coverage` |
| 3 Cross-Database Integration | 1.5 | `fig_integration_overlap` | `table_identifier_mapping` |
| 4 Biological and Neurological Evidence | 1.5 | `fig_evidence_network` | `table_shared_nodes` (excerpt) |
| 5 Pharmacogenomic Evidence Analysis | 2.5 | `fig_evidence_deduplication`, `fig_evidence_concordance` | `table_evidence_deduplication`, `table_analysis_populations` |
| 6 Existing Clinical Safety Evidence | 1.5 | `fig_clinical_safety_evidence` | `table_pmid_schema_availability` |
| 7 Psychiatric Relevance and Interindividual Variability | 2 | `fig_disease_association`, `fig_pgx_evidence_matrix` | `table_generalizability_limits` |
| 8 Attempts, Errors and Improvements | 1 | — | attempt table (5–7 rows) |
| 9 Discussion and Limitations | 1.5 | — | `table_hypothesis_verdicts` |
| 10 Conclusion | 0.5 | — | — |
| 11 References | 1 | — | — |
| **Total** | **~16.5** | **9 figures** | **~8 tables** |

Nine of fourteen figures and roughly eight of twenty-seven tables are used.
The rest stay in the repository as supporting detail. Figures marked
`OPTIONAL` in `figure_registry.csv` are included only if space allows.

---

## Section specifications

### 1. Abstract and Introduction
Compound identity and its verification (INCB Green List PM 007, Schedule II,
CAS 113-45-1; PubChem CID 4158 confirmed by direct query). State the research
question: not "what does methylphenidate do" but **how much independent,
traceable evidence actually exists** across databases. State the six hypotheses
and that thresholds were declared before collection.

### 2. Database Collection — claims C01–C04
Nineteen registered, **sixteen reachable, fourteen collected, thirteen in the
integrated table**; explain that these count different things and that Ensembl
was mapping-only. Report the three blocked databases honestly, including that
ChEMBL's website responded while its API did not. State the Q02 truncation.
State the scope limits (1-hop, 500/query, no bulk download).

### 3. Cross-Database Integration — claims C05, C06
Track A was anchored on the compound, Track B independently on disease IDs.
Report the overlap (3 genes, Jaccard 0.0085) **and** the caveat that Track A is
small. Report that unmatched links were preserved, not merged.

### 4. Biological and Neurological Evidence — claim C07
Network of 136 nodes and 198 edges, every edge carrying a source record. Solid
lines are database-recorded relations, dashed are prediction/text-mining
channels. State explicitly that shared-node counts are **not** a risk ranking.

### 5. Pharmacogenomic Evidence Analysis — claims C08–C12
The core quantitative section.
- Records per unique publication within ClinPGx = **4.117** (247/60). Call it
  that, **never** "duplication rate". Report the direct cross-database test
  returning **zero** shared publications.
- 41 of 45 gene × phenotype pairs rest on ≤1 publication; 39 of 45 on ≤1 cohort.
  Define the 45 as distinct pairs.
- Evidence levels: 47 × L3 + 3 × L4 of 50 annotations; **none at 1A–2B**.
- Efficacy 43 vs Toxicity 4 of the same 50.
- 29 significant / 64 non-significant / 18 not stated of 111 study records.
- Include `table_analysis_populations` so the reader can see every denominator.

### 6. Existing Clinical Safety Evidence — claims C13–C15
Label topics versus retrievable primary literature. The key point: **three** of
six evidence classes have **no PMID field at all** (Reactome/KEGG, STRING,
FAERS), so zero traceability is a format property there. DailyMed is the
separate fourth case: it HAS `linked_pmid` and the field is empty in all 66
rows. Zero traceability is a property of the record, not missing evidence.
FAERS: aggregate counts only, never incidence, never genotype-linked.
R04 is not satisfied; its status is
ALTERNATIVE_ANALYSIS_COMPLETED - INSTRUCTOR_APPROVAL_PENDING (claims C25-C27,
C30).

### 7. Psychiatric Relevance and Interindividual Variability — claims C16–C19
B01: relations that databases record, not the drug's indication. Of 42
pharmacogenomically studied genes, 3 are in the ADHD gene set and 1 is a target.
B02: ancestry unrecorded for 86%; cohorts n = 1–879, median 164.5; the ancestry
axis was excluded by the pre-declared missingness gate; H5 rests on 6 groups and
is fragile. State plainly that individual risk prediction is structurally
impossible here and was not attempted.

### 8. Attempts, Errors and Improvements — claim C20
Select **5–7 rows** from `experiment/attempt_log.md`. Include at minimum:
- **A-026 / H6**: the first metric was tautological (clinical safety defined as
  DIRECT), producing an unfalsifiable 100%-vs-0% result; it was replaced, and the
  verdict was later withdrawn entirely.
- **A-028 / H5**: the most favourable axis was excluded by our own pre-declared
  missingness gate.
- **A-027 / H1**: the ratio condition alone did not earn SUPPORTED; a test now
  prevents rounding it up.
- **PMC-vs-PMID conflation**: a prefix match on "pubmed" captured "PubMed
  Central" accessions; 18 of 60 identifiers were PMC IDs. Fixed from the already
  cached payload with no new network calls; it raised H4 abstract coverage from
  33% to 53%.
- **A-021**: assumed field names silently discarded 110 cohort sizes.
- **A-019**: an assumed EFO ID returned zero records; the whole ADHD analysis
  depended on it.

Frame these as quality control that changed results, not as anecdotes.

### 9. Discussion and Limitations — claims C21, C22, C-H1…C-H6
Hypothesis verdict table. Then limitations from `limitations.md` — do not
compress away section 4 (structural limits). State the validation status.

### 10. Conclusion
What the evidence base actually looks like: abundant records, few independent
publications, no annotation at clinical-guidance evidence level, adverse-reaction
evidence far scarcer than efficacy evidence, and ancestry mostly unrecorded.
Do **not** make clinical recommendations.

### 11. References
Cite from `references.csv`. Prefer `cite_priority = PRIMARY_ANALYSED` (60
publications actually analysed). `CORPUS_BACKGROUND` entries are the retrieved
corpus, not individually assessed — cite only if specifically discussed.
**Target 25–40 citations.** Never invent a DOI, title or PMID.

---

## Hard rules

1. Every numeric claim traces to `claim_evidence_map.csv`. If it is not there,
   do not write it.
2. Use the exact verdict words: SUPPORTED, PARTIALLY_SUPPORTED, NOT_SUPPORTED,
   NOT_EVALUABLE.
3. Observe `forbidden_phrasings` in `report_evidence.json`.
4. No prompt text, instruction text or placeholder may appear in the output.
5. Report what was not done as not done.
