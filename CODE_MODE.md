# Code Mode for the Evidence Ledger

The [auditor](SKILL.md) still requires explicit invocation. A Code Mode request alone does not start an audit. Use both skills when the decision warrants a ledger.

> /consult [your decision]. Use $code-mode for the Evidence Ledger only. Preserve the intake and verdict rules. Check the source links in the structured ledger locally with scripts/check-ledger.mjs, show any missing evidence IDs, and review each decisive source independently. Do not assign a confidence score from the counts.

## Try it offline

From this repository with Node.js 22+:

```sh
node --test tests/check-ledger.test.mjs
node scripts/check-ledger.mjs --stdin < tests/ledger.example.json
```

The [synthetic ledger](tests/ledger.example.json) has one declared observation, an inference with counterevidence and one unknown. The checker should report a linked structure, a conflict on C2 and an unresolved C3. No files are modified. No API credentials, network or runtime for generated code are needed.

## Use it during an audit

1. After intake, keep the full ledger local. Assign evidence IDs E1, E2 and so on. Each source needs a checkable `locator` and `scope` describing what the source establishes, such as a test command, revision and observed result. Attribute user statements directly. Preserve actual source dates and limits.
2. Assign claim IDs C1, C2 and so on. Include a short `statement`, one declared `kind` and `supports` listing evidence IDs. A verified observation, user-provided statement or inference uses `verified`, `user` or `inference` and requires at least one source. An `assumption` or `unknown` may have an empty list. Put contradictory evidence in `counters`. Keep assumptions and counterevidence visible in the final narrative.
3. Pipe the authorized JSON to the command above in place of the fixture. The checker reads at most 1 MiB, 200 sources and 200 claims, with at most 20 references in each list. Output contains IDs and counts. Keep the original data outside version control.
4. Exit 0 means referenced entries have nonempty locators and scope. Exit 1 indicates structural gaps. Inspect `gapCount` and `firstGaps` (up to 20). Exit 2 indicates invalid input. When evidence is missing, lower the claim to an assumption or unknown as appropriate. Never invent a citation to clear a warning.

This fixed function can catch dangling references, missing attribution and empty locators. It cannot verify source content, freshness, independence or completeness. Recheck decisive claims using the original sources. The auditor retains the final judgment. In a chat-only client without local tools, apply the checks manually and disclose that the script did not run.
