## 6. Existing Clinical Safety Evidence

This section reviews the extent to which the assembled corpus provides traceable primary literature for label-level safety statements and adverse-event aggregates. Two availability dimensions are examined: which record types carry a publication identifier, and how many label topics correspond to retrievable primary literature within the corpus.


{{table_pmid_schema_availability}}

Not all record types expose a PMID field in their source schema. Label sections and FAERS aggregate records do not carry a PMID field, so the absence of a publication identifier on those record types is a property of the input format rather than an inference about whether supporting literature exists. Because this zero publication-traceability rate reflects the record schema, the post-hoc H6 metric built on it is confounded and H6 is NOT_EVALUABLE.


{{table_safety_evidence}}

The label topic coverage counts summarize how label-level safety terms relate to primary literature that can be retrieved from the assembled corpus. Term matching was performed at the title level only, and the absence of a title-level match does not mean that no supporting evidence exists.


FAERS records were collected as aggregate counts and were never linked to patient genotype. The 58 FAERS aggregate rows describe reported counts, not incidence rates: there is no denominator, reporting bias applies, and individual reports may be duplicated. These counts therefore cannot be read as frequencies of occurrence and cannot support patient-level genotype-phenotype inference.


[[fig_clinical_safety_evidence]]
