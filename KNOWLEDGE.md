# Project Knowledge Engine · v8

## Scope

The knowledge module is independent of the existing governance gate. It checks declared, formal constraints of approved requirements in a finite set of named contexts. It does not derive requirements from prose, prove completeness or approve a project. No LLM, account, external runtime or API is used by the browser. The governance and workspace schemas remain unchanged. Save the knowledge pack separately; it is not embedded in governance exports.

## Quick start

1. Open `index.html`, choose **Load governance example** under Project governance (revision V2).
2. Scroll to **Project Knowledge Engine · v8**, click **Load sample constraints**, then **Run knowledge audit**. The report has two `KN_EMPTY_DOMAIN` conflicts, six exercised rules and two contexts.
3. Import `examples/knowledge_compatible_v8.json` and run again. Both intersections are nonempty; the knowledge report is clean in its declared scope. The existing Design Gate can still be BLOCKED.
4. Open **Add a formal constraint** to append a rule using the form. Edit or delete rules and declare contexts in the JSON textarea. Save the validated knowledge pack and download the report. An edited pack or changed governance project invalidates the displayed report. Back up files before closing the page.
5. Under **Explicit relationship register**, load `examples/relationship_register_v8.csv`. The five rows yield one candidate, one duplicate, one existing reference, one unresolved reference and one invalid self-reference. Review selects the exact endpoints in the existing relation editor; it does not add a link. Download the separate candidate report.

## Knowledge pack schema

```json
{
  "schema": "pcc-knowledge/1",
  "revision": "V2",
  "contexts": [
    {"id":"normal", "values":{"mode":"normal"}},
    {"id":"maintenance", "values":{"mode":"maintenance"}}
  ],
  "rules": [
    {
      "id":"LIMIT-01", "requirement":"REQ-01",
      "subject":"order", "metric":"processing_time", "unit":"s",
      "kind":"number", "min":0, "max":2,
      "minInclusive":true, "maxInclusive":true,
      "when":{}, "unless":{"mode":"maintenance"}
    },
    {
      "id":"STATE-01", "requirement":"REQ-01",
      "subject":"order", "metric":"decision", "unit":"state",
      "kind":"enum", "allowed":["approved","pending"],
      "when":{"mode":"normal"}, "unless":{}
    }
  ]
}
```

Revision must match the governance source ID, and every rule must reference an approved requirement in that source. This is a structural check, not an authenticated project identifier: ensure the pack belongs to the correct project. Bounds are finite JavaScript numbers between −1e12 and +1e12 or null (unbounded); at least one bound must exist. Open/closed endpoints are explicit booleans. Enumeration values are unique, nonempty strings. A `when` map is a conjunction of exact string equalities; empty means always. A nonempty `unless` map is also a conjunction; if it matches, the rule does not apply. Empty `unless` means no exception. All keys referenced by conditions must exist in every declared context. The engine does not enumerate unlisted contexts or infer synonyms, units, exclusions, integers or cross-variable relationships. Limits: 100 contexts, 200 rules, 20 fields per condition/context, 100 values per enumeration. Browser pack import 2 MB; CLI input 20 MB.

Within each context, group applicable rules by exact subject, metric, kind and unit. Numeric constraints are real-valued intervals represented by IEEE-754 values (not an exact decimal/rational or integer solver). Enum constraints are sets of exact strings. An empty intersection is a conflict. The engine removes redundant rules from the explanation until the remaining set is inclusion-minimal: removing any one rule from that core makes its intersection nonempty. This is not necessarily a minimum-cardinality core and not an exhaustive listing of all cores. Mixed units or kinds are flagged, while comparable subgroups are still checked. An unexercised rule is reported; approved requirements with no rules are listed separately in `unformalized` but do not alone change status. An empty pack warns.

## Findings and review

| Code | Meaning |
|---|---|
| KN_EMPTY_DOMAIN | Empty numeric or enum intersection in a declared context. |
| KN_DOMAIN_MISMATCH | Mixed units or kinds; normalize explicitly. |
| KN_UNEXERCISED | Rule not active in any supplied context. |
| KN_NO_RULES | Empty formal rule pack. |
| KN_DEPENDENCY_CYCLE | Directed `depends_on` cycle with a concrete node path. Cycles are treated as errors by this module; legitimate mutual dependencies may need modeling review. |
| KN_ID_ALIAS | IDs of the same type collapse under normalization; not necessarily duplicates. |
| KN_DANGLING | Defensive endpoint check; malformed source/overlay references are normally rejected by the existing validator before this stage. |

Status `CONFLICT` = at least one error, `REVIEW_REQUIRED` = warnings only, `NO_CONFLICT_IN_DECLARED_SCOPE` = no new findings. These statuses never alter Design Gate or automatically resolve issues. The report includes the existing governance status separately. Recommendations are deterministic review actions, not automatic fixes.

## CLI and CI

Install Python dependencies and Chromium as described in README. Run:

```powershell
python knowledge_cli.py examples/governance_v6.json examples/knowledge_v8.json --output knowledge-conflicts.json
python knowledge_cli.py examples/governance_v6.json examples/knowledge_compatible_v8.json --fail-on review --output knowledge-compatible.json
```

Exit 0 = configured threshold not reached, 1 = threshold reached, 2 = invalid input or execution error. `--fail-on conflict` (default), `review` or `never`. Gate status is reported separately and is not included in the knowledge CLI threshold; run governance CLI as well if both gates are required. The CLI refuses to overwrite an existing report or mutate inputs. Browser and CLI share the same engine. GitHub Actions runs the new test suites alongside prior tests.

## Limitations

The inputs must be explicitly formalized by a reviewer. No natural-language semantic solver, unit conversion, arbitrary Boolean formula parser, SMT solver, cross-variable constraints or local LLM integration. The graphical form appends rules; contexts and rule edits still use JSON. The knowledge module is local and portable but not a tamper-proof evidence store. English technical errors, fields and recommendations remain in the Russian interface. Synthetic cases and local Chromium tests only; real corporate accuracy, performance, hosted GitHub CI and donations remain unverified.
