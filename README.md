# Process Consistency Checker

**Free, open-source, local-first project auditing for business analysts, systems analysts, process architects and researchers.**

[Русская документация](README.ru.md) · [First public release](RELEASE_INITIAL.md) · [MIT license](LICENSE)

Process Consistency Checker helps find inconsistencies in explicitly declared project artifacts, traceability links and formal constraints. It combines process-model checks, requirements verification, change impact review and governance in one portable toolkit.

![Integrated audit workspace](preview_platform.png)

## Quick start

1. Download the standalone ZIP from Releases (or download this repository as ZIP).
2. Extract it and open `index.html` in a modern browser. No installation or account is required for browser features.
3. Try **Load inconsistent example**, then **Load corrected example**, to compare results.
4. Load your own BPMN models and review the contract and mapping before running the relevant audits.
5. For a broader project audit, open the workspace, governance and platform sections and load their example projects. See [platform guide](PLATFORM.md).

## Features

| Area | Capabilities |
| --- | --- |
| Process models | AS-IS / TO-BE comparison, explicit transformation decisions, operation catalog, role and control checks, RACI and L0–L3 decomposition |
| Requirements | Requirements-to-operation and test traceability, evidence references, heuristic quality and conflict candidates |
| Document intake | BPMN/XML, CSV, values-only XLSX, structured DOCX, TXT, Markdown and JSON; optional local PDF-to-text helper |
| Change management | Project snapshots, revision history, traceability graph, change detection and bounded impact review |
| Governance | Custom artifact types, typed relationships, graph policies, issue history and Design Gate readiness |
| Formal analysis | Numeric intervals, allowed-value sets, declared contexts and exceptions, finite-domain linear and Boolean constraints, conflict explanations and test scenario drafts |
| Optional local tools | Z3 SMT solver via CLI, Ollama candidate helper, evidence bundles and audit replay |

![Traceability workspace](preview_governance_graph.png)

## Documentation

- [Rule catalog](RULES.md) and [detailed setup and register formats](README.development.md)
- [Change and impact review](CHANGE_WORKBENCH.md), [workspace](WORKSPACE.md), [governance](GOVERNANCE.md)
- [Matching and migration](INTELLIGENCE.md), [knowledge constraints](KNOWLEDGE.md), [hybrid solver](HYBRID.md), [integrated audit and CLI](PLATFORM.md)
- [Contributing](CONTRIBUTING.md), [funding](FUNDING.md), [internal development history](CHANGELOG.md)

## Optional command-line tools

From the extracted repository, install dependencies only if you need the CLI:

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m pip install -r requirements-smt.txt
```

Run a synthetic audit and replay its evidence bundle:

```sh
python platform_cli.py audit examples/governance_v6.json --knowledge examples/knowledge_v8.json --hybrid examples/hybrid_v9.json --smt --output audit.json
python platform_cli.py verify audit.json --replay
```

The first command intentionally audits a conflicting example and may return a nonzero finding status. See PLATFORM.md for exit codes and limitations. The Z3 dependency and `--smt` are optional.

## Privacy and limitations

Browser features process files locally, without a backend, telemetry, account or paid AI API. Do not publish confidential input files or evidence bundles in GitHub Issues. Formal results apply only to declared data and supported constraints; absence of findings is not project approval. Base BPMN/RACI/decomposition checks are run separately from the integrated platform audit. Evidence hashes are not digital signatures. Live Ollama inference, hosted GitHub CI, Windows Z3 installation and enterprise-scale performance have not yet been validated. Testing used synthetic projects. The local development build passed 293 browser assertions and 48 additional CLI/SMT assertions; see `tests/` and PLATFORM.md for scope.

## Support the project

All features are free under the MIT license. If the tool saves you time, please star the repository, share feedback, report reproducible bugs or contribute improvements. Voluntary funding information will be published when an eligible payment profile is configured. No payment is required to use the software.

Generative AI was used during development.

This is the first public release. The tested implementation retains its internal build version 10.0; earlier version notes describe private development milestones, not previous public releases.
