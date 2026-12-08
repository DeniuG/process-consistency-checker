# Process Consistency Checker 5.0 — Project Workspace

Free, local-first, open-source project consistency and traceability auditing.

## New

- Multi-version workspace (up to 20 explicit revisions), JSON import/export and optional local browser storage.
- Five additional artifact types: documents, risks, decisions, controls and roles.
- Editable draft graph with six typed relation kinds and append-only revision commits in the UI.
- Version comparison across explicit graph changes and configurable 1–5 hop review paths, including deleted relationships.
- Declarative cross-register rules with source/target filters and distinct neighbor cardinality.
- Five heuristic English/Russian requirement quality warning codes.
- Text and Markdown requirement candidate intake with CSV export; optional separate PDF-to-text helper via Poppler.
- Separate workspace CLI and CI examples.

All previous BPMN, RACI, decomposition, requirements, DOCX/XLSX intake, and snapshot auditing remain available. No server, telemetry, account or paid API required for browser features. The previous 42 built-in audit codes remain, plus five heuristic quality codes and user-defined cross rules. Existing module report schemas are preserved; the workspace has its own export.

127 local browser assertions passed, with three additional workspace CLI exit-code checks. Synthetic data only. Local browser storage, file:// navigation, hosted CI and real-world project acceptance remain unverified. PDF helper is text-layer only, not OCR. Review candidates are not proven causal impact. No warranty. Generative AI was used during development.

MIT license. All features remain free. Stars, feedback, contributions and voluntary financial support are welcome.
