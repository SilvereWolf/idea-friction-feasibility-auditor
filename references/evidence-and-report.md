# Evidence, decision metrics and PDF reports

## Verify the claim, not just the citation

1. List the assertions that could change the decision. For each, open the exact source when available. Write what the cited passage, artifact or test establishes, and what it does not. Record the check date, effective date/version, relevant geography/plan, and test scope where material. Search snippets discover sources; they are not final proof.
2. Prefer the authority for the claim: provider documentation for supported features, official terms for pricing or eligibility, the exact commit/test output for implementation, representative field results for performance and demand. A vendor is evidence of what it promises, not independent evidence that it works for this user. Trace multiple stories back to their original evidence; they do not count as separate confirmations if they share one source.
3. Look for credible contradictory evidence and compare versions, dates, methods and populations. Record counterevidence separately and mark unresolved claims **conflicted**. If tools or access are missing, mark the claim **unknown**; only say what was actually checked. Do not copy private records or identifiers into shareable exports; cite redacted locators or ask before sharing.
4. Distinguish a required gate from a preference. A hard gate that is failed, unverified or contradicted prevents approving that specific commitment. A test pass proves only its scope. If it is worth checking, cap the validation and specify what result would change the verdict. Otherwise pause or drop the idea. Analyze a smaller commitment as a separate decision and do not silently substitute it.

## Measure what could change the decision

- Specify the alternative or baseline, including doing nothing. Compare over the same time window and scope.
- Include decision-relevant benefit/adoption, total setup and recurring cost, effort/time to first result, ongoing maintenance, critical risk or failure, and reversibility/rollback if material. For AI/software, use representative workloads and include quality, latency, cost and failures when those influence the verdict. Skip irrelevant metrics instead of inventing a number.
- For each metric give status (measured, estimated, unknown or not applicable), unit, scope/time window, method, evidence IDs, and a threshold or why none applies. Use sample size and denominator for rates. Tie measured values to an actual observation. For estimates list assumptions and, when possible, plausible low/base/high inputs. Do not report confidence percentages or a weighted feasibility score without a defined and calibrated model.
- State the smallest plausible assumption change that would flip the verdict. If you cannot estimate a break-even point, state the directional flip condition and the missing input. Separate external evidence from proposed thresholds.
- Explain confidence in the evidence separately from how promising the idea is.

Method references: [GAO Cost Estimating and Assessment Guide](https://www.gao.gov/products/gao-20-195g) for sensitivity and cost uncertainty, and [NIST AI RMF 1.0, MEASURE](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf#page=34) for representative testing and generalization limits. Neither supplies evidence about a specific proposal.

## Export on request

Use `/consult <decision> — include a PDF report`. Ask the decisive question first if needed; export only once there is a verdict. Keep the normal answer concise and use the PDF for the details. Preserve the same verdict, evidence and limits across outputs. Do not synthesize missing figures to make the PDF look complete.

If the skill files and Python with ReportLab are available, follow [the example JSON](../examples/auditor-review.json) and run:

```sh
python3 scripts/render_report.py audit.json feasibility-report.pdf
```

For manual setup, install `requirements-pdf.txt` in a virtual environment of your choice. The renderer is offline, accepts plain text and clickable HTTP(S) sources, checks fields and evidence IDs, refuses a Proceed verdict with a marked blocker, and won't overwrite an existing report. It does not verify claims or fetch URLs. Use the locale/layout that the tooling can faithfully render; inspect the PDF and confirm the file exists before attaching it.

Common fields: `title`, `as_of` (ISO date), `proposal`, `objective`, `commitment`, `verdict`, `rationale`, `confidence`, `assessment` (soundness/value/timing), `alternatives`, `sensitivity`, `claims`, `metrics`, `sources`, `decision_sources`, `next_action`, `revisit_trigger`. Use stable IDs E1, E2, etc. A nonpublic source may omit `url` but must have a locator. A claim marked `blocking` prevents Proceed or Proceed with changes for the stated commitment. A conflicted claim needs both support and counterevidence IDs. Unsupported observations and unknown metrics remain unknown, not zero.

If the runner has native PDF generation but no local script, export the same sections via that tool. If it can’t write files, return Markdown with the evidence ledger plus optionally the JSON and say no PDF was created. Do not claim a file was attached if it was not.
