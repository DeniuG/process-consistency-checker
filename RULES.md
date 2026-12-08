# Rule reference (42 codes)

## Main audit — structure and explicit transformation contract

| Code | Condition |
|---|---|
| LANE_REF | Lane references unknown supported flow node |
| LANE_AMBIGUOUS | Node assigned to conflicting leaf lanes |
| FLOW_REF | Sequence flow references missing/unsupported node |
| FLOW_SCOPE | Flow crosses scope boundary |
| BOUNDARY_REF | Invalid attachment of boundary event |
| CATALOG_MISSING | Target operation absent from declared catalog |
| ROLE_MISMATCH | Target lane differs from declared expected role |
| CATALOG_STALE | Catalog item absent in target model |
| TRACE_MISSING | Source operation has no declared decision |
| TRACE_SOURCE | Trace references unknown source |
| TRACE_TARGET | Trace references unknown target |
| CONTROL_MISSING | Source declared control maps to target not declared control |
| ORIGIN_UNMAPPED | Target declared mapped has no valid source ID |
| ORIGIN_CONFLICT | Target declared new has a mapped source |

## RACI audit (separate output)

| Code | Condition |
|---|---|
| RACI_DUPLICATE | Repeated operation/role/assignment row |
| RACI_UNKNOWN | Operation not in TO-BE |
| RACI_ACCOUNTABLE | Expected exactly one distinct A assignment |
| RACI_RESPONSIBLE | No R assignment |
| RACI_LANE | Optional warning: named BPMN lane absent among R roles |

## Decomposition audit (separate output)

| Code | Condition |
|---|---|
| H_DUPLICATE | Repeated manifest model row |
| H_MODEL_MISSING | Declared BPMN file not uploaded |
| H_UNDECLARED | Uploaded BPMN file not in manifest |
| H_ROOT_PARENT | L0 declares a parent |
| H_PARENT_MISSING | Parent model not declared |
| H_LEVEL_GAP | Child level is not parent level + 1 |
| H_PARENT_OPERATION | Parent operation absent in uploaded parent model |
| H_DUPLICATE_CHILD | Multiple children declared for same parent operation |

Malformed XML, DTD/entity declarations, duplicate BPMN IDs, malformed contracts or CSVs are input errors, not additional rule codes. Severity is error except optional RACI_LANE warning. Scope assumptions and exclusions are described in README. The hierarchy audit does not rerun structural rules for every uploaded file; use the main audit for structural analysis.

## Requirements and verification (15 built-in codes)

| Code | Condition |
|---|---|
| REQ_DUPLICATE | Repeated requirement ID |
| REQ_SOURCE | Approved requirement lacks declared source |
| REQ_ACCEPTANCE | Approved requirement lacks acceptance criterion |
| TEST_DUPLICATE | Repeated test ID |
| TEST_EVIDENCE | Test declared passed without evidence reference |
| LINK_DUPLICATE | Repeated requirement-operation-test tuple |
| LINK_REQUIREMENT | Unknown requirement reference |
| LINK_EMPTY | Neither operation nor test specified |
| LINK_OPERATION | Referenced operation absent from TO-BE |
| LINK_TEST | Unknown verification test |
| LINK_INACTIVE | Link to deferred or retired requirement (warning) |
| REQ_OPERATION_MISSING | Approved process requirement lacks valid operation |
| REQ_TEST_MISSING | Approved requirement lacks valid test |
| REQ_VERIFICATION_PENDING | Linked test not declared passed with evidence (warning) |
| TEST_ORPHAN | Test without a valid requirement link (warning) |

User-defined `CUSTOM_*` codes are additional; counts of built-in rules do not include them. Evidence references are not opened or authenticated. Invalid register schema/status values cause an input error, not a rule finding.


## Workspace v5.0

See [WORKSPACE.md](WORKSPACE.md) for user-defined `CROSS_` cardinality policies and the five `QUALITY_` warning codes. They are separate from the 42 existing built-in audit codes.
