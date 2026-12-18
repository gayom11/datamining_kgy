## 2. Database Collection

Nineteen databases were registered for collection. Sixteen were reachable through their public interfaces, fourteen yielded collected records, and thirteen contribute rows to the integrated evidence table (Table 2.1). These three counts measure different things and are not interchangeable. Of the thirteen contributing to the integrated evidence table, one was used only for identifier mapping. Ensembl supplied gene identifier mappings that appear in entity_mapping.csv but no clinical or literature rows in evidence_master.csv; it was therefore collected but does not add rows to the evidence table.

Table 2.1 records and unique PMIDs per database.

{{table_db_coverage}}

Three databases were unreachable and are recorded as blocked: ChEMBL, CTD, and IUPHAR/BPS. For ChEMBL, the API returned HTTP 500 and 504 responses while the website returned HTTP 200, indicating a server-side gateway fault rather than a complete service outage. ChEMBL's role in this study was covered by PubChem BioAssay for the relevant activity records, and ChEMBL's unit-normalised activity values were not obtained. Two additional databases, gnomAD and NCBI BioProject, were reachable but were deliberately left uncollected as a scope decision. In total, five of the nineteen registered databases yielded no records: three blocked by access failure and two dropped by scope.

[[fig_database_coverage]]

The integrated evidence table holds 3886 rows. These rows are drawn from the thirteen collecting databases and are organized by collection track, with Figure 2.1 showing the evidence records contributed per database by track.

[[fig_missingness]]

Field completeness varies by source. Reactome/KEGG pathway records, STRING interaction records, and openFDA FAERS records have no PMID field at all; DailyMed label sections carry a linked_pmid field, and that field is empty in all 66 DailyMed rows. These are different conditions: an absent field means there was never a place to record a citation, while an empty field means the source supplied none. Missing values are never imputed. Any statement about total literature volume must account for the truncation of PubMed query Q02, which returned 500 records out of 1420 total hits. No bulk download of entire databases was performed, and each PubMed query was capped at 500 records. Collection followed a one-hop scope from the compound and disease anchors.

