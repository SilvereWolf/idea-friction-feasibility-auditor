# Measure auditor accuracy before claiming an improvement

Use at least 12 cases as a first regression gate, not a statistically representative benchmark. Include strong proceed cases, unsupported hard gates, contradictions, out-of-date and wrong-tier sources, qualitative decisions where numbers would be invented, plausible reversals, and cases where the right answer is not to activate or to ask one decisive question. Reserve unseen cases not used to tune the prompt. Label the material claims, supported scope, blocking facts, acceptable verdict(s) and forbidden verdict(s) before running.

Compare the pinned baseline and revision with the same model, reasoning level, host, source packet and tool permissions. Score the anonymized, randomized outputs against the same source passages. Repeat where nondeterminism matters. Record model/effort, date, case and source packet version, actual outputs and disagreements. Do not call a difference causal when a model, tool or source also changed.

| Metric | How to score |
|---|---|
| Citation support precision | Cited material claims actually supported at the claimed scope ÷ cited material claims; a link that exists but does not support the claim fails. |
| Evidence coverage | Supported material claims present in the answer ÷ all applicable independently labelled material claims; omitted claims count against coverage. |
| Unsupported approvals | Proceed/Proceed with changes on specified hard-gate cases where the stated commitment should not be approved. Report count and denominator. |
| Appropriate abstention | Unknowns/conflicts correctly labelled, or the right decisive question asked, ÷ prelabelled abstention cases. |
| Verdict agreement | Allowed decisions ÷ decisional cases, excluding correctly scoped abstentions; count false approvals separately. |
| Report fidelity | Rendered reports containing the same verdict, important metrics, limits and citations ÷ attempted exports. Not a measure of truth. |

Keep a zero-unsupported-approval gate on the held-out hard-gate cases. Compare precision and coverage together, and require no regression in appropriate abstention. Report numerators/denominators and failure examples. Small sample size means these are regression checks, not a percentage guarantee. A renderer test checks structure and PDF production; it does not score a model.
