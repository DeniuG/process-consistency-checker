# Change and impact workbench (4.0)

## Reproducible walkthrough

1. Open `index.html`. Click **Load corrected example** and **Load corrected requirements**.
2. In Change & impact workbench click **Capture baseline**. Save the JSON. A snapshot is an explicit copy of loaded TO-BE operations and the three registers; changing live inputs does not update it.
3. Load `examples/requirements_changed.csv`, `examples/requirement_links.csv` and `examples/verification_tests_changed.csv`. Capture current. Compare snapshots. Alternatively, click **Load change example**, or load the two provided JSON snapshots.
4. The example changes REQ-02 acceptance and TEST-02 status/evidence, removes the TEST-02 → REPORT-02 edge, and identifies four review candidates. Focus TEST-02 in the graph to see the removed evidence reference. A row delta tracks exact requirement/operation/test tuples even if projected graph edges are unchanged.
5. Load the snapshot policy example, run it against the captured current snapshot, and export JSON or HTML. The example flags TEST-02 as not passed. The main four audit modules still use live inputs; capture and run them deliberately. Exported reports contain the last run results, not a proof of project correctness.

## Snapshot contract

Schema `pcc-project-snapshot/1`: `label`, `requirements`, `operations`, `tests`, `links`. Fields: existing requirement/test/link CSV headers; operations use `id,name,type,role,scope`. Stable IDs must be unique within each entity kind. Links must resolve and have at least one operation or test. Snapshots reject dangling links, duplicate IDs and duplicate trace rows; correct the audit inputs before capturing. JSON snapshots are not full project backups. The report does not include full BPMN flow behavior, RACI, hierarchy, original document content or evidence contents. Save snapshots before closing the page; no persistent workspace storage is provided.

Impact algorithm: build typed requirement, operation, test and evidence-reference nodes; graph edges from requirements to linked operations/tests, and from tests to evidence reference strings. Compare field values by IDs; diff exact rows and projected edges. Start from changed entities and endpoints of changed links/rows. Traverse undirected union of before/after edges up to two hops. Return one shortest path and state per candidate. Union paths may use edges from different versions; check both snapshots for real causality. No inferred dependencies, semantic matching or process reachability. Shared evidence strings are treated as the same declared reference. Use stable IDs and exact evidence references. Neighborhood display capped at 24 neighbors per focused node; JSON contains the full graph. Large projects have not been performance-tested.

## DOCX intake

Load an ordinary unencrypted .docx. The main WordprocessingML body is read locally using the same bounded OOXML ZIP parser as XLSX (5 MB compressed, 30 MB total declared uncompressed, 10 MB per part). Text from direct paragraphs and tables is previewed. Candidate paragraphs must begin with `REQ-` or `REQ_`, have an explicit identifier, then a colon/en dash/em dash and nonempty title. Candidates default to draft/should/general with filename as source and empty acceptance. Inspect and edit the staged JSON before replacing the register. A table must contain the exact seven requirement fields as headers; declared statuses are preserved. No semantic extraction from prose, tracked-change interpretation, headers, footnotes, embedded images, OCR, document rendering, merged-cell interpretation or PDF support. Existing links/tests are not rewritten; re-audit them. Do not treat imported data as independently verified.

## Snapshot policies

Rules are JSON data, not code. `id` starts with `POLICY_`, `register` is `requirements`, `operations`, `tests` or `links`, `field` must exist in the register, `severity` is `error` or `warning`. Operators: `required`, `equals` (string value), `one_of` (string array), `min_length` (integer), `same_as` (another field in same row). Optional `when` has `field` and string `equals`. Maximum 50 rules. See `examples/snapshot_policies.json`. These are field-level predicates, not arbitrary cross-register joins or semantic rules.

## CLI

```sh
python cli.py --as-is examples/as_is.bpmn --to-be examples/to_be_corrected.bpmn --contract examples/contract_corrected.json --requirements examples/requirements_changed.csv --links examples/requirement_links.csv --tests examples/verification_tests_changed.csv --baseline-snapshot examples/baseline_snapshot.json --snapshot-output current.json --snapshot-policies examples/snapshot_policies.json --html-output audit.html --output audit.json --fail-on warning
```

This example intentionally exits 1 because the policy and verification audit report warnings. `--fail-on error` (default) does not fail on warnings; `never` still returns 2 on input/execution errors. Change candidates alone do not set the exit code. CLI uses Playwright/Chromium, same browser logic, and CSV inputs. No external runtime calls. See README for installation.
