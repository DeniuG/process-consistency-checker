# Process Consistency Checker 10.0

Free, local-first project consistency, governance and formal audit tool (MIT).

## New in 10.0: Hybrid Project Intelligence Platform

Integrated audit with six conditions, visual linear-rule builder, optional local native Z3 backend, cross-solver agreement checks and SHA-256 evidence bundles with replay. 293 browser assertions and 48 additional CLI/SMT assertions passed locally. [Quick start and limitations](PLATFORM.md) · [Release 10.0](RELEASE_10.0.md).

![Integrated audit](preview_platform.png)

## New in 9.0: Hybrid AI Project Auditor

Exact finite-domain integer/enum solver, linear cross-variable constraints, Boolean expressions, inclusion-minimal conflict explanations, satisfying assignments, negative test drafts, deterministic text extraction and an optional local Ollama candidate helper (mock-tested only). [Hybrid guide](HYBRID.md) · [Release 9.0](RELEASE_9.0.md). All previous modules remain available.


273 browser assertions, 7 new CLI checks and 12 mocked Ollama checks passed.

![Hybrid workbench](preview_hybrid.png)

## New in 8.0: Project Knowledge Engine

Formal numeric intervals and allowed-value sets, named contexts with exceptions, aggregate conflict explanations, graph integrity review, explicit CSV relationship candidates, separate knowledge packs and CLI. 238 browser assertions and eight new CLI checks passed. No LLM, no automatic approval. [Knowledge guide](KNOWLEDGE.md) · [Release 8.0](RELEASE_8.0.md).

![Knowledge engine](preview_knowledge.png)

## New in 7.0: Intelligent Project Auditor

- Custom register CSV column mapping with atomic import.
- Local fuzzy matching and missing relationship candidates; no automatic links.
- Narrow EN/RU opposite-modality conflict heuristic.
- Visual graph policy builder without JSON.
- Preview and apply conservative audit migration across committed revisions.
- Intelligence CLI for candidate reports and migration preview.
- 194 browser assertions and seven new CLI checks passed.

[Intelligence guide](INTELLIGENCE.md) · [Release 7.0](RELEASE_7.0.md)

![Intelligent audit workbench](preview_intelligence.png)

## New in 6.0: Project Governance

- Visual graph editing, custom artifact types, exact-match candidates.
- Bounded graph path/cardinality policies, issue lifecycle and Design Gate readiness.
- Separate overlay copied from a committed v5 revision; portable JSON and offline CLI.
- 162 browser assertions and five additional governance CLI checks passed.

[Governance guide](GOVERNANCE.md) · [Release 6.0](RELEASE_6.0.md)

![Governance graph](preview_governance_graph.png)

**Local-first, open-source AS-IS / TO-BE consistency auditing.**

Compare BPMN models, explicitly document transformation decisions, and check process catalogs, roles, controls, RACI assignments, L0–L3 decomposition links, and explicit requirement–operation–test traceability. No account, server, subscription, analytics or external runtime libraries.

[Русская документация](README.ru.md) · [Rule reference](RULES.md) · [Changelog](CHANGELOG.md)

![Side-by-side process graph with highlighted trace counterparts](preview.png)

## New in 5.0: project workspace

- Up to 20 committed versions, editable draft graph, five extra artifact types and six typed relations.
- Compare revisions across explicit links with configurable 1–5 hop review depth, including removed edges.
- Cross-register cardinality rules and five heuristic requirement quality warnings.
- TXT/Markdown intake, optional local PDF-to-text helper and separate workspace CLI.
- Workspace JSON import/export and explicit optional browser storage; not a full project archive.

![Project workspace graph](preview_workspace.png)

[Workspace guide](WORKSPACE.md) · [Release 5.0](RELEASE_5.0.md)

## New in 4.0: change impact workbench

- Save and reload explicit baseline/current project snapshots (JSON).
- Compare requirement fields, operation name/type/role/scope, tests, trace rows, and graph edges by stable IDs.
- Inspect a focused trace graph including removed relationships. Review candidates are reachable within two undirected hops in the union of both version graphs, with one shortest witness path. This is a review heuristic, not established causal impact.
- Import DOCX main-body text, explicitly labeled requirement paragraphs, or structured tables with exact register headers. Paragraph candidates are drafts; review and explicitly apply the editable register.
- Define up to 50 additional declarative snapshot policies covering requirements, operations, tests and links. Export a combined JSON or printable, script-free HTML report.

![Focused trace graph and review candidates](preview_impact.png)

[Change workbench guide](CHANGE_WORKBENCH.md) · [Release notes](RELEASE_4.0.md)

## Quick start

1. Download the repository (Code → Download ZIP) or a release package and extract it.
2. Open `index.html` in a modern browser. Start with **Load inconsistent example**, then **Load corrected example**.
3. Load your own AS-IS and TO-BE BPMN XML files. Run **Compare structure**.
4. Import an independently prepared contract JSON or generate an unapproved draft. Use the editable matrix or CSV imports to prepare and review the contract; **Apply matrix to JSON** before auditing.
5. Run **Check contract** / **Run contract audit** and export findings. Suggested matches are not approved mappings. Zero findings only means no issue detected by the selected rules.
6. Optionally import a RACI CSV and a separate decomposition manifest with BPMN model files. Export supplementary findings separately.

The `examples/` folder contains synthetic BPMN models, a corrected contract, Excel-compatible UTF-8 CSVs, and an L0–L3 example. Nothing is sent to an application backend. Avoid public issue reports containing confidential files.

## Highlights

- 42 built-in rule codes across four modules (14 structural/contract, 5 RACI, 8 hierarchy, 15 requirements/verification).
- Side-by-side simplified flow graphs, per-scope selection, explicit trace counterpart highlighting, ID-based changes and name-match candidates.
- Editable operation catalog and trace decisions, including retain/replace/retire, split/merge mappings and explicit control declarations.
- CSV import of target catalog, trace decisions and long-form RACI data; spreadsheet users can export CSV UTF-8. Native `.xlsx` worksheet import is available for values-only tabular data.
- L0–L3 manifest checks, JSON/CSV main findings, separate JSON supplementary audit.
- English and Russian UI; parser diagnostics and machine codes remain in English.
- All former Pro functions are available free. No third-party runtime dependency.

## Input formats

CSV headers must match exactly; comma or semicolon separators, quoted values and UTF-8 BOM are supported. Example files are included.

| File | Headers |
| --- | --- |
| Catalog | `id,role,control,origin` |
| Trace | `source,action,targets,control,reason` |
| RACI | `operation_id,role,assignment` |
| Hierarchy | `model,level,parent_model,parent_operation` |

`control` is `true` or `false`. `origin` is `mapped` or `new`. `action` is `retain`, `replace` or `retire`; multiple target IDs are separated by `|`. Retired sources require a reason and no targets, and cannot be marked as controls. RACI is long form with one assignment per row (R/A/C/I); a role may appear in multiple rows. L0–L3 file names must match the uploaded file names exactly. One child file per parent operation is an explicit assumption. The hierarchy is declared by the user, not inferred from titles.

## Scope

Not an OMG BPMN XSD validator, diagram editor, BPMN DI renderer, execution simulator, AI semantic reviewer or certification system. Graphs are simplified summaries; optional BPMN DI positions and sequence-flow waypoints are used when complete for the selected scope. Not a full BPMN notation renderer. Links and controls are declarations; reviewers must verify them against authoritative project evidence. RACI lane-to-R check is optional and must match your modeling convention. No complete process-soundness or completeness claim. A model file is limited to 5 MB; hierarchy input to 30 files and 20 MB combined; graphs show up to 180 nodes per selected scope. Tests use synthetic inputs only.

## Build and tests

`index.html` is a generated, standalone app and is included for immediate use. Source lives in `src/` and examples in `examples/`.

```sh
python build.py
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tests/test_browser.py
python tests/test_v3.py
python tests/test_v4.py
python tests/test_v5.py
```

A GitHub Actions workflow is included. The local browser test report is in `tests/results.json`; hosted CI has not yet been run; 127 local browser assertions passed across four suites; three additional workspace CLI exit-code checks passed. The test falls back to injecting the app into an offline browser page if local-file navigation is unavailable. The test uses no external network at runtime.

## Support the project

If the tool saves you time, please star the repository, report a reproducible issue using synthetic data, or share it with another analyst. Voluntary financial support is welcome once the maintainer configures an eligible funding profile. All features remain available without payment. Sponsorship is not a purchase of priority support, a warranty, or a commitment to individual consulting.

## License

MIT — see [LICENSE](LICENSE). Generative AI was used in development and documentation. No customer data is bundled.

## New in 3.0: requirements & verification

Use the current TO-BE model, then import all three registers (CSV or selected XLSX sheet) and run **Requirements & verification audit**. The clean synthetic example uses `to_be_corrected.bpmn`. The inconsistent example yields ten findings (seven errors, three warnings). The combined report includes only modules actually run; other modules are `null`.

| Register | Headers |
| --- | --- |
| Requirements | `id,title,priority,status,scope,source,acceptance` |
| Links | `requirement_id,operation_id,test_id` |
| Tests | `id,status,evidence` |

Priority: `must`, `should`, `could`. Requirement status: `draft`, `approved`, `deferred`, `retired`. Scope: `process` or `general`. Approved process requirements need a valid operation; approved general requirements need not map to a process. Approved requirements need at least one valid test. Test status: `planned`, `passed`, `failed`, `blocked`. A passed test must contain an evidence reference. Declared verification means all linked test IDs are valid and all linked tests are declared passed with nonempty evidence references; it does not certify the requirement or authenticate evidence. Drafts are not included in approved coverage metrics. Duplicate IDs produce findings; correct them before relying on counts.

### XLSX

Choose `examples/project_registers.xlsx` in **Import XLSX worksheet**, choose a sheet and destination register, then import. For catalog/trace imports, apply matrix changes to JSON. The app reads normal ZIP/OOXML workbooks with inline/shared strings and numeric/boolean cell values. It rejects formulas, encrypted files, macros, unsupported ZIP compression and oversized inputs. It does not evaluate formulas or apply formatting/date conversion; paste values or export CSV when needed. It uses modern browser `DecompressionStream` support. Limit: 5 MB compressed, 30 MB declared uncompressed total, 10 MB per part, 100 sheets, 256 columns, 20,001 nonempty-or-physical rows, 500,000 cells in the imported rectangle. ZIP64 and nonstandard worksheet paths are not supported.

### Custom rules

In the requirements audit, expand **Custom rules (JSON)**. An example is included in `examples/custom_rules.json`. Each rule has a unique ID beginning `CUSTOM_`, a requirement field, one of `required`, `equals`, `one_of`, `min_length`, and severity `error` or `warning`. `equals` accepts a string, `one_of` a string array, `min_length` a positive integer; optional `when` has `field` and `equals`. Rules are data, never JavaScript. Up to 50. Custom rules apply only to requirement register rows, not arbitrary BPMN or other documents.

### CLI and CI

The CLI runs exactly the browser engine in offline Chromium, via Python/Playwright. Install `requirements-dev.txt` and Chromium as described above; no installation is needed for the standalone HTML itself. CLI input is CSV/JSON/BPMN, not native XLSX.

```sh
python cli.py --as-is examples/as_is.bpmn --to-be examples/to_be_corrected.bpmn --contract examples/contract_corrected.json --requirements examples/requirements.csv --links examples/requirement_links.csv --tests examples/verification_tests.csv --output audit.json
```

Optional `--raci`, `--raci-lane`, `--hierarchy` plus `--hierarchy-models` and `--custom-rules` extend the audit. Exit 0: no findings at the selected failure threshold; exit 1: findings reach threshold; exit 2: invalid input or runtime failure. `--fail-on error` (default), `warning` (includes errors), or `never` (still fails on runtime/input error). The repository workflow runs build consistency, browser tests and CLI on synthetic examples. Hosted CI and real customer projects have not been tested.
