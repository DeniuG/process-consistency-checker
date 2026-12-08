# Process Consistency Checker — First Public Release

The first public release of a free, local-first, open-source toolkit for auditing project consistency, traceability and formal constraints.

## Features

- BPMN AS-IS / TO-BE, operation catalogs, roles, RACI and decomposition checks.
- Requirements, tests and evidence-reference traceability.
- Document intake, project revisions, artifact graphs and impact review.
- Graph validation policies, issue tracking and Design Gate readiness.
- Formal constraints, conflict explanations, satisfying assignments and test scenario drafts.
- Optional local Z3 and Ollama helpers, command-line tools and reproducible audit bundles.

## Getting started

Download the standalone ZIP, extract it and open `index.html` in a modern browser. Built-in synthetic examples are included. Optional CLI features require separate local dependencies.

## Testing and scope

293 browser assertions and 48 additional CLI/SMT assertions passed locally on synthetic examples. Live Ollama, hosted CI, Windows Z3 installation and enterprise-scale performance are not validated. Results are limited to declared models and rules. Evidence checksums are not signatures. Human review remains essential.

All features are free under MIT. Feedback, stars, contributions and voluntary financial support are welcome. Generative AI was used in development.

First public release; technical build 10.0. No earlier public release is required.
