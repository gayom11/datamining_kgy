## 2. Database Collection

### 2.1 Registered databases and collection outcomes

Nineteen databases were registered for collection across the three tracks of the study. Of these, sixteen were reachable, fourteen yielded collected records, and thirteen contribute rows to the integrated evidence table. These three counts measure different outcomes and are not interchangeable. A database can be reachable yet produce no collected records if its query scope returned nothing, and a database whose records were collected may not appear in the integrated evidence table if those records were used for a purpose other than direct evidence entry. Ensembl is such a case: it was collected and is used in `entity_mapping.csv` for identifier mapping, but it does not contribute rows to `evidence_master.csv`. The figures sixteen, fourteen, and thirteen are therefore distinct collection outcomes rather than points on a single scale.

{{table_db_coverage}}

The records contributed by each collected database, grouped by collection track, are shown in [[fig_database_coverage]]. Track A is anchored on the methylphenidate compound and its identifiers. Track B is anchored independently on disease identifiers, so its gene set is measured against Track A rather than derived from it. Track C covers literature and adverse-reaction evidence sources. PubMed contributes the largest literature component with 1,361 records and 1,361 distinct PMIDs. Open Targets Platform contributes 1,460 disease evidence records. PubChem, ClinPGx, STRING, DailyMed, openFDA FAERS, dbSNP, KEGG, NCBI Gene, Reactome, UniProt, and the INCB Green List each contribute rows in their respective tracks.

[[fig_database_coverage]]

### 2.2 Blocked and deliberately uncollected databases

Three registered databases were not collected and are recorded as blocked: ChEMBL, CTD, and IUPHAR/BPS. The causes differ. ChEMBL's public website returned HTTP 200, but its programmatic API returned HTTP 500 and HTTP 504 responses, consistent with a server-side gateway fault rather than an access restriction. The unit-normalised activity values that ChEMBL would have supplied were not obtained. Its functional role was covered by PubChem BioAssay, which was collected instead. CTD and IUPHAR/BPS were unreachable for their own reasons and remain listed as blocked in the database registry.

Two further databases, gnomAD and NCBI BioProject, were reachable but were deliberately left uncollected as a scope decision. They are therefore counted among the five of nineteen databases that yielded no records, but this is a different fact from an access failure. The distinction between blocked and not-collected is preserved in the database registry.

### 2.3 Integrated evidence table size

The integrated evidence table holds 3,886 rows. This is the count of records that passed collection and integration and were retained in `evidence_master.csv`. It is not the same as the count of collected databases, the count of collected records before integration, or the count of source records in any individual database.

### 2.4 Field completeness

Field completeness differs by source, and missing values were never imputed. Some fields are fully present: Open Targets Platform disease evidence scores are present for all 1,460 records, and ClinPGx cohort sizes are reported for 110 of 111 records (99.1%). Others are largely absent: the organism or condition field is absent for all 274 bioassay records, and activity values are present for only 17 of 274 (6.2%). Literature fields sit between these extremes: abstracts are present for 93.0% of the 1,537 literature records, DOIs for 93.9%, but sample sizes are stated for only 13.6% of abstracts. Ancestry is specified in only 16 of 111 ClinPGx study records (14.4%), a figure that is structurally important for the interindividual variability analysis and that triggers a pre-declared missingness gate there. These completeness figures are reported as observed, not smoothed.

[[fig_missingness]]

### 2.5 Collection scope and the PubMed truncation

The collection scope was bounded by deliberate limits. Each database was queried with a one-hop radius from the compound or from a defined set of disease identifiers; no database was bulk-downloaded in its entirety. The PubMed literature component was limited to 500 records per query. Query Q02, the PubMed query about adverse effects, illustrates the consequence of that cap: it returned 1,420 total hits against PubMed's index, but only 500 records were retrieved and retained in the corpus. Any statement about the total volume of adverse-effect literature therefore has to account for this truncation. The 1,361 PubMed records in the corpus are the union of capped queries, not the complete PubMed result set for methylphenidate. The total hit counts from PubMed's index are stored separately and are not added to the corpus rows. The collection therefore samples the available literature rather than exhausting it.

### 2.6 Summary

Together, these results establish the material basis for the rest of the report. Sixteen of nineteen databases were reachable; fourteen yielded records; thirteen feed the integrated evidence table. Three were blocked, with ChEMBL's blockage attributable to a server-side API fault that left its website functional. gnomAD and NCBI BioProject were reachable but dropped by a scope decision. The integrated table contains 3,886 rows. The PubMed adverse-effect query Q02 is truncated at 500 retrieved from 1,420 total, and all field-level missingness is reported as observed rather than imputed.
