---
description: "Review an implementation against the detection spec and plan."
---

# spec-detect Review

User input:

```text
$ARGUMENTS
```

Act as a separate checker. Do not defend the implementation. Find mismatches between:

1. Source YAML spec under `rules/`
2. Stack-specific plan under `plans/`
3. Generated implementation under `implementations/`

## Review Priorities

Findings first, ordered by severity:

- Missing P1 scenario coverage
- Missing or weakened `DR-###` requirements
- Missing `MUST NOT` exclusions
- Missing triage context from `success_criteria`
- Hard-coded thresholds that should be configurable
- Field mappings that contradict `field-map.md`
- Query syntax or rule metadata that will fail in the target stack
- Implementation drift from the source YAML spec

## Required Checks

### Spec Coverage

For every scenario:

- Is it implemented?
- Is P1 complete?
- Are P2/P3 either implemented or documented as out of scope?

### Requirement Coverage

For every `requirements[]` item:

- Does implementation satisfy it?
- If not, is the gap documented?
- Are `MUST NOT` requirements actually enforced?

### Plan Alignment

Check implementation against:

- `field-map.md`
- `query-skeleton.md`
- `tuning-notes.md`

### Operational Quality

Check:

- Tunable thresholds
- Allowlist strategy
- Analyst-facing fields
- False positive handling
- Stack syntax risks

## Output Format

Return:

1. Findings, severity-ordered, with file references
2. Open questions or assumptions
3. Coverage summary table
4. Suggested next fixes

If no issues are found, say so clearly and mention residual risks or missing tests.
