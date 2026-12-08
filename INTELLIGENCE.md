# Intelligent audit workbench · v7.0

The new workbench extends the v6 governance overlay without changing its `pcc-governance/1` format. Load the governance example or an existing governance project, then scroll to **Intelligent audit workbench**. Browser features work offline. No LLM, account, API key, or external runtime library is required.

## 1. User-defined CSV register import

1. Load a governance project or choose **Load governance example** (includes `custom_interface`).
2. Select an existing overlay type (built-in document/risk/decision/control/role or one of your custom types). Create custom types in the v6 section first.
3. Choose `examples/custom_interfaces_v7.csv`. Set ID column to `Identifier`, label column to `Description`, map `f_owner` to `Owner` and `f_protocol` to `Protocol`.
4. Click **Validate and import register**. Two objects are added. Duplicate IDs within the same type, missing columns, invalid field values and oversized input reject the entire batch. Existing entries are not overwritten. UTF-8 CSV with commas or semicolons, exact header mapping, 5 MB maximum and existing 500-overlay-node limit. For Excel, export the sheet as CSV UTF-8; arbitrary XLSX schema mapping is not implemented.

## 2. Candidate matching and requirement conflict review

Choose two different types and a minimum similarity from 30% to 100%. The tool normalizes case, punctuation, Unicode and Russian ё/е; identical normalized IDs of length at least three score 1. Otherwise it takes the maximum of token-set Jaccard similarity and character-trigram Dice similarity. Already connected pairs (in either direction, regardless of type) are excluded. Results are ordered by score with at most 200 displayed and 100,000 pair comparisons per request. A score of 100% is not evidence that the objects are equivalent. **Review** selects endpoints in the existing relation editor; you choose the relation and explicitly add it. No links are inferred or committed automatically.

**Find opposite-modality requirements** compares active requirement titles with the same normalized scope, subject and action, looking for `must`/`must not`, `shall`/`shall not`, Russian `должен`/`не должен` and related inflections. It reports at most 200 pairs and the total count. This is a narrow lexical heuristic, not logical inconsistency checking. Context, exceptions, timing and negation may invalidate a candidate. It does not change the Design Gate or generate issues automatically.

## 3. Visual policy builder

Choose source/target types, relationship and traversal direction, depth (1–5), minimum and optional maximum number of distinct reachable targets, severity, and a unique `GOV_` rule ID. Apply to add or replace the rule. Use the existing-rule selector to load or delete a policy. Rules use the same v6 validator and audit algorithm. Existing JSON editing remains available; unapplied JSON edits are not part of the project. Removing a policy does not silently close its registered issues.

## 4. Controlled migration

1. Export the old governance JSON. Load the original v5 workspace (including the exact committed source and target revisions) in the workspace section. Click **Refresh revisions** if needed.
2. Choose a different revision, enter reviewer, confirm that it belongs to the same project and that you saved the old audit.
3. Preview and download the migration report. It lists removed/merged overlay edges, merged nodes, detached issues, reopened issues and prior checklist evidence. Overlay nodes/edges that still fit are carried forward. Identical source/overlay node collisions merge; conflicting collisions reject migration so you can resolve them manually. Edges with missing endpoints are removed and logged. Issues on absent nodes remain in the register but lose the active node association; the previous node is recorded in the migration report. All `in_progress`, `resolved` and `verified` issues reopen with a new history record. Open issues remain open. All checklist completion/evidence is reset. Old evidence in issue history is retained but no longer qualifies as current verification.
4. Apply the preview explicitly; stale plans are rejected. Export the new governance JSON and the migration report before further edits. Old workspace versions are never mutated. The old overlay is not automatically stored as a separate version, so your exported backup matters.

The exact-source check establishes structural equality, not authenticated project identity. Migration is not a merge or independent re-verification. It is intentionally conservative and may reopen more issues than necessary.

## 5. CLI

Install dependencies as in README, then run:

```powershell
python intelligence_cli.py examples/governance_v6.json --output candidate-report.json match --from-kind custom_interface --to-kind document --threshold 0.65
python intelligence_cli.py examples/governance_v6.json --output conflicts-report.json conflicts
python intelligence_cli.py examples/governance_v6.json --output migration-report.json migration-preview --workspace examples/workspace_v5.json --target V1 --actor Reviewer --confirm-same-project
```

Exit 0 = valid analysis (even if candidates exist), exit 2 = invalid input or execution failure. The CLI never writes to the input project, refuses to overwrite an existing output, and only previews migration. Use the existing governance CLI for readiness gating.

## Limitations

No semantic AI, OCR, API integration, automatic approval or independent evidence authentication. The fuzzy matcher and conflict scan are deterministic heuristics; no accuracy benchmark on real project data. Custom registers use the existing overlay schema and CSV mapping, not arbitrary schemas. User-facing headings are bilingual EN/RU; technical IDs, some field labels, result messages and errors remain English. All new tests use synthetic fixtures in offline Chromium. GitHub-hosted CI, actual donations, and large enterprise performance remain unverified.
