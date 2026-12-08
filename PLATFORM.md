# Platform v10.0 / Комплексный аудит

## Browser quick start / Быстрый старт

1. Open `index.html`, select EN or RU, navigate to Project Governance, load the built-in governance demo.
2. Load the sample knowledge constraints and hybrid conflict pack in their respective panels, or use **Load compatible formal examples** in Integrated audit (these samples target revision V2).
3. Run **Integrated audit**. Review all six conditions. Export the report and inputs. A compatible pair of formal packs does not override a blocked Design Gate.
4. Open **Visual linear rule builder**, refresh the variables, choose one or two distinct integer variables, integer coefficients and comparison, approved requirement, and append the validated rule. Arbitrary nested Boolean formulas remain editable in JSON.
5. For a fully ready synthetic example use `examples/governance_ready_v6.json`, `examples/knowledge_ready_v10.json` and `examples/hybrid_ready_v10.json` (revision V1). Load each through its corresponding file control.

В браузере работают все предыдущие модули без сети. Комплексный аудит объединяет управление проектом, целостность графа, текстовые кандидаты конфликтов, два формальных пакета и представленность ID утверждённых требований. Отсутствие пакета или неопределённость не считается успешной проверкой. READY_FOR_REVIEW — не утверждение проекта. Исходные BPMN, RACI и декомпозиция проверяются отдельно. Представленность ID не доказывает полноту формализации. Два языка формальных пакетов проверяются независимо; межпакетная логическая эквивалентность не установлена.

## CLI and Z3

Python 3.11+ recommended. From repository root:

```powershell
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python -m pip install -r requirements-smt.txt
python platform_cli.py audit examples/governance_v6.json --knowledge examples/knowledge_v8.json --hybrid examples/hybrid_v9.json --smt --output audit-v10.json
python platform_cli.py verify audit-v10.json --replay
```

The optional Z3 backend loads a compatible installed native library (system libz3 or the one supplied by z3-solver). It receives only SMT-LIB generated from the validated v9 AST, uses synthetic variable names, integer bounds and integer-coded enumerations. No arbitrary SMT-LIB, real-valued domains, nonlinear expressions or external queries. Z3 returns SAT/UNSAT/UNKNOWN; a SAT witness is checked by the browser evaluator. The Z3 unsat core is not guaranteed minimal. A mismatch blocks the review. The previous finite solver's UNKNOWN_LIMIT remains a review condition even if Z3 finds a satisfying model. Timeout is per native query (1–10000 ms); more than one query can occur. The adapter was tested using Linux system Z3 4.13.3.0; Windows installation and the Python wheel's bundled library discovery have not been tested here.

Exit codes for audit: 0 ready for review, 1 blocked, 2 invalid input/execution, 3 review required. Verify: 0 digest valid (and replay matched when requested), 1 check failed, 2 invalid input/execution. A blocked report can be successfully verified; verification is not approval.

## Evidence format

`pcc-evidence/1`: inputs, options, report, SHA-256 of generated HTML engine, SHA-256 of canonical JSON payload (UTF-8; sorted keys; compact separators; Python JSON serialization). `verify` checks digest; `verify --replay` also checks HTML engine fingerprint and repeats audit. Comparison uses the full result; a different valid SMT model or backend version may cause a mismatch. The bundle is **not digitally signed**, and a party who changes its content can recompute its checksum. It does not authenticate evidence or the author. Do not publish confidential bundles. The browser export is a separate unsigned `pcc-platform-export/1` with inputs and report, not a CLI evidence bundle.

## Test scope

Synthetic data only. See `tests/results_v10.json`, `tests/results_platform_cli.json`. Comparative cases use fixed seed 610 and generated variations of a single template; timings include different invocation overheads and are not a fair performance benchmark. Live Ollama is not tested, GitHub-hosted CI is not verified, and enterprise-scale performance is not established.
