## 2. Database Collection

Nineteen databases were registered for collection across the chemical, disease, and pharmacogenomic tracks. Sixteen of the nineteen were reachable during the collection window; fourteen yielded collected records; thirteen contribute rows to the integrated evidence table. The arithmetic is fourteen equals thirteen plus one: the fourteen collected databases are the thirteen that contribute rows to evidence_master.csv plus Ensembl. Ensembl was collected for identifier mapping only, so it appears in entity_mapping.csv and contributes zero rows to evidence_master.csv. It is not one of the thirteen contributors.

Of the nineteen registered databases, three were unreachable and are recorded as BLOCKED: ChEMBL, CTD, and IUPHAR/BPS. Two more were reachable but were deliberately left uncollected by a scope decision: gnomAD and NCBI BioProject. The count of databases that yielded no records is therefore five of nineteen, of which three were blocked and two were dropped by scope.

ChEMBL returned HTTP 500 and 504 from its API while its website returned 200, indicating a server-side gateway fault rather than an access denial. Its role was covered by PubChem BioAssay; ChEMBL's unit-normalised activity values were not obtained.

The integrated evidence table holds 3886 rows.

Coverage across the collection tracks was not uniform. The table below records record counts and unique PMIDs per database; the figure below shows evidence records contributed per database by collection track.

{{table_db_coverage}}

[[fig_database_coverage]]

Field completeness varied by source. Reactome, KEGG, STRING, and openFDA FAERS have no PMID field in their record schemas; DailyMed carries a linked_pmid field, and that field is empty in all 66 collected rows. Missing values are recorded as they appear in the source and are never imputed.

[[fig_missingness]]

The PubMed literature query Q02, which targeted adverse-effect literature, was truncated during retrieval. It returned 1420 total hits but only 500 records were retrieved. Any statement about the total adverse-effect literature volume must account for this truncation.
