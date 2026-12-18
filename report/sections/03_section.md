## 3. Cross-Database Integration

### 3.1 Identifier Mapping Across Sources

Cross-database integration depended on identifier mapping between the chemical, disease, and pharmacogenomic collections. The mapping outcome is shown in [[fig_integration_overlap]]. Across the integrated sources, 351 unmatched identifier links were preserved rather than merged. No unmatched record was discarded solely because a join failed, and the count of preserved unmatched links is reported as a structural feature of the mapping rather than as a measure of evidence completeness. Retaining these records allowed the integration to keep entries whose identifiers could not be resolved to another source. The 351 unmatched links are therefore a count of records affected by the mapping, not a statement that evidence is absent from any source or that the mapping itself failed to capture a complete cross-database connection.

### 3.2 Gene Set Construction and Anchor Asymmetry

Two gene sets were constructed independently and then compared. Track A was anchored on a single compound and its curated targets. Track B was anchored on disease identifiers independently of Track A, so Track B's gene list was assembled without reference to the compound-anchored set. The resulting sets differed substantially in size: Track A held 12 genes and Track B held 345 genes.

The small size of Track A is a consequence of the compound having few curated targets, which is a property of the anchoring strategy rather than an inference about the compound's biological breadth. Because Track B was anchored on disease IDs independently of Track A, the overlap between the two sets is measured rather than constructed. This asymmetry in set size affects the overlap ratio and should be kept in mind when interpreting the intersection, since a small anchored set compresses the ratio even when the shared elements are non-empty.

### 3.3 Overlap Between the Two Tracks

Only three genes appeared in both Track A and Track B: SLC6A2, SLC6A3, and SLC6A4. These three shared genes are the full intersection under the identifier mapping used here. The Jaccard index between the two gene sets is 0.0085.

The low Jaccard value reflects both the small number of shared genes and the asymmetry in set sizes. Track A contains only 12 genes, so even a modest intersection produces a low ratio when compared with a set of 345 genes. The three shared genes belong to the same transporter family, and they are the only elements common to both independently anchored sets under the current mapping. No supplementary integration step was applied to enlarge or construct the overlap beyond the measured intersection.

Cross-database overlap was assessed at the gene level through identifier mapping, and the integration retained records that could not be matched across sources. The measured overlap therefore reflects the identifier mapping and the anchoring of each set, not a curated assertion of functional relationship between the compound-anchored and disease-anchored gene lists.
