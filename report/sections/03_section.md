## 3. Cross-Database Integration

This section describes how identifier mappings were handled across the integrated databases and reports the observed overlap between the two Track A and Track B gene sets. No assumptions were made to fill gaps in identifier linkage; unmatched records were retained as separate entries rather than merged into a single record.

Identifier mapping produced 351 unmatched records. These unmatched identifier links were preserved rather than merged, so downstream analyses operated on the records as they stood after mapping. This approach keeps the mapping outcome visible instead of concealing it through forced merges.

The overlap between the compound-anchored gene set (Track A) and the disease-anchored gene set (Track B) is small. Track A contains 12 genes and Track B contains 345 genes, with only three shared genes: SLC6A2, SLC6A3, and SLC6A4. The Jaccard similarity is 0.0085.

This small overlap is partly a consequence of asymmetry between the two sets. Track A is small because the compound has few curated targets. The overlap ratio is affected by that asymmetry. Track B was anchored on disease IDs independently of Track A, so the overlap is measured rather than constructed. The three shared genes sit at the intersection of a small target set and a much larger disease gene set.

[[fig_integration_overlap]]
