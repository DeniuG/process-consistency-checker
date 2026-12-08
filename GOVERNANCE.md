> v7.0 adds a controlled migration workflow and visual rule builder. See [INTELLIGENCE.md](INTELLIGENCE.md). The v6 behavior described below remains available.

# Project Governance · v6.0

The new governance workbench is an **overlay** on one committed v5 workspace revision. It never rewrites the original snapshot, source nodes, or source relationships. It is not a replacement for the existing multi-version workspace. To audit another revision, first export the current governance project and create a new overlay from the desired committed revision. There is no automatic migration of issue histories between revisions.

## Quick start

1. Open `index.html`, follow the Project governance / Design Gate navigation link, and select **Load governance example**. This loads a synthetic project with a failed gate. Alternatively, load an existing workspace in the v5 section, select a committed version and click **Start from active workspace version**.
2. Select a graph node to focus its neighbors. Drag visible nodes to change layout. Add, update or remove overlay nodes and explicit links through the forms; the original workspace data is read-only. Up to 40 nodes are drawn at once; the selector includes the full graph. The graph layout is stored in the exported overlay.
3. Add a custom type, for example `custom_interface`, with fields `f_owner,f_protocol`. Enter values as JSON, e.g. `{"f_owner":"Operations","f_protocol":"HTTPS"}`. Required fields must be nonempty strings. A custom type is not an arbitrary JSON Schema. Up to 20 custom types, 500 overlay nodes and 2000 overlay edges.
4. Review exact normalized ID/label matches across different types. They are unverified candidates; Review fills the relationship selectors, and Add relationship is a separate action. At most 200 candidates are shown.
5. Set and apply graph policies, then optionally register current findings in the issue register. Enter actor and note when manually registering or moving an issue. A verified status requires a nonempty evidence reference. A still-active policy finding can be reopened by registering findings again; verification never overrides an active rule failure. Removing an overlay node with issue history is prevented. All timestamps are local system clock declarations, not trusted signatures.
6. Configure Design Gate thresholds, checklist items and warning policy. A completed checklist item must have an evidence reference. Readiness is evaluated automatically after applied changes. Download the readiness report and the complete governance JSON; the latter preserves graph layout, source, policies, issue history and checklist. Save the JSON before closing the page or switching projects. Unapplied field edits are not part of the export.

## Graph policies

```json
[
  {"id":"GOV_RISK_CONTROL","from":"risk","to":"control","direction":"either","relation":"mitigates","depth":1,"min":1,"max":null,"severity":"error"}
]
```

Each rule counts distinct reachable target nodes for every node of the source type. `depth` is 1–5. `direction` is `out`, `in` or `either`; the selected direction and relation (`any`, `trace`, or a declared relationship type) apply to **each hop**, not just the first or last. Cycles do not multiply counts. A zero-source rule is reported separately. Up to 50 rules. This is bounded graph reachability/cardinality, not a general-purpose logic language. Custom field presence is validated on import/edit, not inferred from arbitrary documents.

## Issue lifecycle

- `open` → `in_progress` or `resolved`.
- `in_progress` → `open` or `resolved`.
- `resolved` → `open` or `verified`.
- `verified` → `open`.

The current state must match the history. Up to 1000 issues and 100 history records per issue. Actor, note and timestamps are recorded; a verification needs an evidence reference. No cryptographic authentication, access control or independent verification is performed.

## Design Gate

Coverage denominators are: approved process requirements (operation coverage), all approved requirements (test coverage), and all approved requirements (declared verification coverage). A requirement is declared verified only when it has at least one linked test and **all** linked tests are declared passed with evidence references. Coverage is computed from the original committed source trace rows; adding overlay links does not change it. The gate also checks blocking findings in the source requirement audit, configured graph policies, unverified blocking issues and the manual checklist. By default only errors block; warnings can be enabled. Empty denominators, missing policies, zero-source rules and absent checklist cannot establish readiness. Failed conditions take precedence over unknowns.

- `BLOCKED`: at least one condition failed.
- `INCOMPLETE`: no failed conditions, but one or more unknown conditions.
- `READY_FOR_REVIEW`: all configured conditions passed; **not approval** or a guarantee of document completeness. It does not rerun raw AS-IS/TO-BE, RACI or hierarchy audits; use the existing modules for those. The gate does not authenticate evidence contents.

`examples/governance_v6.json` is a blocked example. `examples/governance_ready_v6.json` demonstrates readiness on a separate clean synthetic source. Both have explicitly declared review references.

## CLI and CI

Install Python development dependencies and Chromium as documented in README, then run:

```powershell
python governance_cli.py examples/governance_v6.json --output design-gate.json
```

Exit `0`: ready (or `--report-only` with valid input), `1`: blocked/incomplete, `2`: invalid input/execution. Existing output is not overwritten. The CLI uses the same offline JavaScript core through Playwright; no external runtime dependencies for the browser itself. All v5 commands remain supported.

## Limitations

The new overlay is saved by explicit JSON export/import, not browser persistence. Source edits require a new governance project; no automatic migration or merge between overlays. No semantic AI matching, no arbitrary executable code, no OCR, no tamper-proof version history or access control. The graph is a small interactive preview (40 visible nodes). English and Russian headings and controls; technical IDs, statuses and some error strings remain English. Synthetic test projects only; no large enterprise benchmark, hosted Pages or GitHub Actions execution, and no verification of actual donations. Do not publish confidential project JSON in a public repository.
