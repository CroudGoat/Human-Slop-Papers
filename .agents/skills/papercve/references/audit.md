# Design a check

Write the smallest falsifiable statement with its assumptions, version and observable result. Choose one row. Record units, sample size, inputs and exclusions. Keep other conditions fixed.

| Target | Check | Control or failure to rule out |
|---|---|---|
| Equation or proof | Test boundary cases within the stated domain. Derive a small exact example independently, showing the first inconsistent step. | Restore each assumption, normalization and convention. A counterexample outside the domain has no force. |
| Numerical stability | Record intermediate values, dtype and hardware. Sweep input magnitude and reduction width separately. | Reuse the same stored input at higher precision. For RMSNorm distinguish nonfinite individual squares from overflow of their sum. |
| Implementation | Compare the specified operation and a minimal reference on one identical input. Name the exact function and release. | Match defaults, epsilon, masks, evaluation mode, device and seed before attributing the difference. |
| Data or leakage | Match row IDs, then normalized content across splits. Inspect concrete pairs and report counts before and after deduplication. | Check boilerplate and intended shared context. Overlap alone cannot establish training exposure. |
| Benchmark | Score the supplied answer against itself. Trace parsing and vary one token or delimiter. Count failures per split. | Bypass the suspected filter only. Separate synthetic bounds from a rerun with real predictions. |
| Statistics | Reconstruct the reported estimate with its denominator, pairing and unit of sampling. Check sensitivity to missing rows or weighting. | Reproduce the published aggregation first. Report uncertainty and avoid a significance claim without suitable observations. |
| Citation | Locate the exact assertion and the original passage, table, population and version. Check corrections. | Read the qualifiers and surrounding paragraphs. Distinguish missing support, a newer result and direct contradiction. |

For impact give the observed numerator/denominator, magnitude and affected setting first. A one-input counterexample can disprove a universal claim without estimating frequency. If already known, explain the extra evidence, e.g. a newly affected version, scope boundary, discriminating control or independent replication. If nothing changes, skip the post.
