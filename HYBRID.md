# Hybrid constraint workbench · v9.0

The new module is separate from the previous v8 real-valued interval checks and the Design Gate. It is an exact exhaustive solver over declared finite integer and enumeration domains. It never asserts real-world completeness, performs independent verification, approves a project or mutates a committed governance revision.

## Quick start
1. Open `index.html`, load the governance example (revision V2), then scroll to **Hybrid constraint workbench · v9**.
2. Load the conflicting example and run the solver. All 242 combinations are examined; the result is UNSAT and the inclusion-minimal core contains TOTAL, PROCESS and QUEUE.
3. Load the compatible example and run again. The result is SAT and the report contains a satisfying assignment plus isolated negative test assignments where available.
4. Edit or import a JSON pack. Use **Download validated pack** to save the edited pack as a separate JSON file; download the report. Never substitute a report for the pack.
5. Paste source lines or use the supplied text example. Extract candidates. Review each against the original text, then explicitly confirm and add it. The editor is updated, the previous report is invalidated and the solver must be rerun. Unsupported lines remain visible. Re-extract to review remaining candidates; a repeated ID is rejected.

## Pack schema
See `examples/hybrid_v9.json` and `examples/hybrid_compatible_v9.json`. Root keys: `schema: "pcc-hybrid/1"`, `revision` (must match the governance source revision), `variables` (1–12), `rules` (1–60). Rule IDs and variable IDs must be unique within their respective lists. Each rule references an approved requirement in the current governance snapshot. Revision equality is a structural safeguard, not an authenticated project identifier.

Integer domain: `{"id":"processing_time","kind":"integer","min":0,"max":10}`. Enumeration: `{"id":"mode","kind":"enum","values":["normal","maintenance"]}`. Integers and coefficients are bounded by ±1,000,000; domains have at most 1,000 consecutive values; enum domains have up to 100 unique strings. Units are chosen by the reviewer and must be normalized in advance; no implicit conversion or dimensional analysis occurs. For fractional values use a documented integer scale (e.g. milliseconds). Integer arithmetic is exact within the allowed operand bounds (12 terms × 10^12 is below the safe integer limit of JavaScript).

Formula types:
- `{"op":"linear","terms":{"processing_time":1,"queue_time":1},"cmp":"<=","rhs":8}`. Comparisons: `<=`, `<`, `>=`, `>`, `==`, `!=`. Nonzero integer coefficients; referenced variables must be integer variables.
- `{"op":"is","var":"mode","value":"maintenance"}`.
- `{"op":"all","args":[...]}` and `{"op":"any","args":[...]}` (1–20 arguments).
- `{"op":"not","arg":...}`.
- `{"op":"implies","if":...,"then":...}`.

Depth ≤ 8 (root depth 0), up to 1,000 AST nodes across the pack. No code evaluation. Unknown operators and references are rejected. Exhaustive evaluation is allowed only up to 100,000 assignments and an estimated 5 million AST-node evaluations. Larger packs return UNKNOWN_LIMIT before solving. For very large domain products, the displayed count is a floating-point estimate. No SMT solver, continuous or unbounded variable domains, nonlinear expressions or automatic semantic translation. Exhaustive results apply only to the declared finite domains.

## Results
- SAT: at least one assignment satisfies all rules; the report contains one such assignment. For each rule, an isolated negative scenario is one assignment that violates only that rule. A null assignment means no such isolated violation was found in the complete declared space. These are drafts, not executed tests or approved cases.
- UNSAT: no assignment satisfies every rule. A deterministic deletion pass finds an inclusion-minimal conflict core (not necessarily smallest cardinality, not every possible core).
- UNKNOWN_LIMIT: no feasibility conclusion; reduce domains or split independent rule groups.

## Deterministic text extraction
One whole line must use `REQ-ID: variable <= 5` or `REQ-ID: variable must be at most 5` (also `must be at least`, `не более`, `не менее`). IDs must exist; values must be integer. Other text is reported as skipped, not silently accepted. Source line, number, and candidate rule are preserved. For DOCX, Markdown and PDF, use previous intake helpers or copy the text; the new module does not parse arbitrary documents directly.

## Optional Ollama helper
The browser stays offline. Install Ollama separately and use a locally downloaded non-cloud model; choose a size suited to your hardware. Model installation and live inference are not tested here. Verify that the Ollama server is local and configured not to forward data to cloud services; a loopback URL alone does not guarantee that the server never sends data elsewhere. The helper uses only direct `127.0.0.1:11434`, no proxies or redirects, and requires explicit `--confirm-local` before transmitting text. The actual model is chosen by the user. For a small locally installed model named `qwen2.5:1.5b`, an example command is:

```powershell
python ollama_candidates.py examples/governance_v6.json examples/hybrid_compatible_v9.json examples/hybrid_source_v9.txt --model qwen2.5:1.5b --confirm-local --output ai-candidates.json
```

This is an optional model example, not a verified installation or performance recommendation. API: https://docs.ollama.com/api/generate and https://docs.ollama.com/capabilities/structured-outputs. The helper requests structured JSON, validates output type, approved IDs, integer values, exact quoted source substrings and line references. This is not semantic verification. A valid quote can still support an incorrect inference. Model errors are rejected and no source file is modified. Only simple integer comparisons are proposed. Import the candidate report into the browser with the original text present in the source field; exact source and current revision are checked. Confirm each candidate manually. This integration is tested with mocked HTTP only, not a real Ollama model.

## CLI
```powershell
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python hybrid_cli.py examples/governance_v6.json examples/hybrid_v9.json --output hybrid-conflicts.json
python hybrid_cli.py examples/governance_v6.json examples/hybrid_compatible_v9.json --output hybrid-scenarios.json
python hybrid_cli.py examples/governance_v6.json examples/hybrid_compatible_v9.json --extract examples/hybrid_source_v9.txt --output text-candidates.json
```
Exit 0 = SAT or successful candidate extraction, 1 = UNSAT, 2 = invalid input or execution error, 3 = UNKNOWN_LIMIT. Existing output files are not overwritten. The CLI uses the same offline Chromium engine as the browser. The previous five CLI tools remain unchanged.

## Validation and limitations
Synthetic tests only. Browser regressions, finite-state solver, core, scenario checks, extraction, quote validation, JSON download, localization and mobile layout are covered. Ollama HTTP is mocked. No corporate accuracy benchmark, hosted GitHub CI, real model throughput or donation performance verified. No automatic application of model suggestions, no new telemetric service, no cloud API required for any browser function.
