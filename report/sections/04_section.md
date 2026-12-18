## 4. Biological and Neurological Evidence

The assembled evidence network contains 136 nodes and 198 edges, and every edge carries a source record; the network reports 0 edges without a source. [[fig_evidence_network]]

Solid lines represent relations the databases recorded. Dashed lines represent channels the analysis introduced from prediction or text-mining routines. Pathway membership is a record of functional proximity, not a measured effect of the drug, and is not described as causal here.

Shared-node counts are descriptive provenance statistics. They are not used to rank combinations by risk. These counts describe where two lines of evidence meet at one molecule; they do not show that a clinical interaction, additivity or synergy occurs.

### 4.1  Network composition

The network joins the entities collected in earlier phases: compound-anchored targets, disease-anchored genes, pharmacogenomic annotations, assay records, pathways, protein interactions and labelled interaction statements. The 136 nodes and 198 edges are the integrated view of those inputs. Each edge traces to a source record, so the structure is a provenance map rather than a single composite score.

### 4.2  Assay evidence for the reported targets

Measured assay potencies separate the two transporters the drug is documented to act on from the third transporter, which it barely engages. Eleven rows in the assay evidence carry a measured value. The human targets in the dataset include CFTR, CGAS, GPX1, GPX4, IFNG, SLC6A2, SLC6A3 and SLC6A4. The target list spans five organisms: Homo sapiens (21 rows), Rattus norvegicus (2), Mus musculus (1), Severe acute respiratory syndrome coronavirus 2 (1) and Chikungunya virus (1). Rat and mouse targets are reported separately from human ones and are never pooled with them.

The SLC6A3 and SLC6A2 values fall in the tens to hundreds of nanomolar range. The single SLC6A4 value is 65 micromolar, about three orders of magnitude weaker, and that record's outcome is Unspecified rather than Active. These values come from different assays under different conditions and were not normalised, so they are not a ranked potency series. The species are reported separately and never pooled.

### 4.3  What the network can and cannot show

The network reports what the collected sources carried. It does not extend to a measured clinical outcome. Where a node is present on both a metabolic axis and a neurological axis, that presence is an observed overlap at the molecular level, not a measured interaction in a patient. Where a node is absent on one side, the absence is an observed result in this corpus, not a demonstration that the molecule is uninvolved.

This section reports the measured assay evidence and the evidence network as assembled. It does not draw conclusions about mixture toxicity from shared nodes, and it does not rank nodes by their degree as if degree were a toxicity measure.
