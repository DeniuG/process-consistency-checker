# Project workspace v5.0

The new workspace is a separate, local-first extension of the v4 snapshot interchange format. The existing four audit modules and v4 snapshot/HTML exports remain available and their schemas stay compatible. A workspace is not a full backup of original BPMN/Word/Excel files, RACI or hierarchy manifests. Keep those separately.

## Start here

1. Open `index.html` and jump to **Project workspace · version history**. Choose **Load workspace example** (replaces the in-memory workspace; export existing work first).
2. Select V1 and V2, then **Compare versions**. The sample has two modified core objects, one modified risk, one removed evidence edge and six review candidates at depth 2. Open the changes table and choose an artifact in the graph.
3. Choose **Load cross-rule examples**, then **Run workspace audit**. V2 has two cross-rule findings and three quality warnings. These are sample outputs, not claims about a real organization.
4. Add a `control` named `CTRL-01` with label `Timestamp control` to the draft, then add a `mitigates` relation from the control to `risk · RISK-01`. Set a revision label and commit. V3 is a new revision; V2 remains unchanged. Re-run the audit: the risk rule now passes, but the unpassed test remains.
5. Export the workspace JSON and keep it safe. The workspace audit JSON is a separate export; it is not the existing v4 combined HTML report. You can optionally save the committed versions to this browser (localStorage); no autosave, encryption or synchronization is provided. If unavailable, use JSON. Do not store confidential data on shared devices. Clearing the local copy does not delete downloaded files or the in-memory workspace.
6. Import your own v4 current snapshot via the existing change workbench, then choose **Add captured current snapshot**. This creates a version with empty additional artifacts/relations. For a revision of an existing version with its metadata, edit the draft and commit instead. Save before switching versions; unsaved drafts are discarded.

## Workspace model

`pcc-workspace/1` contains `versions`, up to 20 versions. Each version has `id` (`V1`, `V2`, …), `label`, `snapshot` (the unchanged `pcc-project-snapshot/1` schema), `artifacts` (up to 500), and `relations` (up to 2000). Extra artifacts have `kind`, `id`, `label` and one of `document`, `risk`, `decision`, `control`, `role`. Core graph nodes are requirements, operations, tests and declared evidence references. A key is the JSON encoding of `[kind,id]`; edge endpoints use these key strings. Types: `references`, `mitigates`, `implements`, `verifies`, `owns`, `depends_on`. Core trace edges are separate and have type `trace` in the workspace graph. A relation is a user declaration; the app validates endpoints and duplicates, not domain truth. Deletions and edits are made in draft JSON and require explicit commit. Graph shows up to 30 incident edges per focus node; counts show truncation. No drag-and-drop diagram editor.

Comparison detects changes in the v4 snapshot fields, additional artifact labels, and added/removed projected relationships. It searches both graphs, including removed edges, with an undirected 1–5 hop bounded multi-source BFS. Review paths are shortest witness paths to a change root, not causal impact. No behavior-level BPMN flow diff. Workspace versions are append-only in the UI, not cryptographically immutable; the JSON file can be edited. The version history only records explicitly committed states.

## Cross-register rules

See `examples/cross_rules.json`. Up to 50 `CROSS_...` rules use source kind `from`, target kind `to`, `direction` (`out`, `in`, `either`), `relation` (`trace`, one of six declared types, or `any`), minimum and optional maximum distinct linked targets, severity, optional `when` source field condition and `target_where` target field condition. Conditions use exact string equality. Counts use direct graph neighbors, not transitive closure. The sample checks an approved requirement has at least one declared passed test, and every risk has a direct mitigation relation to a control. This does not authenticate test execution or demonstrate mitigation effectiveness. No user code is executed.

Quality warnings: `QUALITY_SHORT` (title shorter than 15 characters), `QUALITY_VAGUE` (small English/Russian phrase list), `QUALITY_ACCEPTANCE` (missing acceptance text on approved requirement), `QUALITY_REVIEW_MEASURE` (no simple marker in existing approved acceptance text), `QUALITY_DUPLICATE_TEXT` (identical normalized titles). Retired requirements are excluded. Review each warning; thresholds are heuristic, not language-independent or exhaustive.

## Text intake and optional PDF extraction

Paste or load UTF-8 TXT/Markdown. Explicit one-line `REQ-01: ...` or Markdown heading/list forms become draft candidates. Export CSV, review IDs and source, then import using the requirements CSV input. No semantic extraction or auto-approval. PDF text layer only: install Poppler `pdftotext` separately, then run `python extract_pdf_text.py specification.pdf specification.txt` and load the TXT. The helper uses local files, no OCR or network; PDFs with missing text layers, complex layout, encryption or broken encoding may fail or extract incomplete text. Input 20 MB, text 2 MB, timeout 60 seconds. Existing output files are not overwritten.

## CLI

After installing development requirements and Chromium as documented in README:

```sh
python workspace_cli.py examples/workspace_v5.json --baseline V1 --current V3 --rules examples/cross_rules.json --output workspace-audit.json --fail-on never
```

Exit codes: 0 no threshold breach (or `never`), 1 rule threshold reached, 2 invalid input/execution. Use `--fail-on error` (default) or `warning` for CI. Existing `cli.py` still runs v4 modules with the prior arguments. Workspace CLI is separate and uses the same JS workspace engine in headless Chromium.

## Limits and safety

Synthetic data tests only; large corporate workloads, real localStorage persistence, local-file navigation and hosted GitHub Pages/Actions remain unverified. Browser messages and technical codes may remain English. MIT licensing and voluntary sponsorship remain unchanged. No activated payment link is included. No telemetry or backend. Treat imported files as confidential, and do not attach real internal project files to public issues.
