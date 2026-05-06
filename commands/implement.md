---
description: "Generate a production detection rule or query from a spec-detect plan."
---

# spec-detect Implement

User input:

```text
$ARGUMENTS
```

Generate a production-ready detection artifact from:

1. Source YAML spec under `rules/`
2. Stack-specific plan under `plans/`
3. Optional detection tooling context under `tooling-context/`

Write implementation output under:

```text
implementations/<domain>/<source-or-category>/<detection_name>/<stack>/
```

## 1. Resolve Inputs

Find:

- The spec YAML path
- The plan directory
- The target stack

If the user provides only a spec path and stack, locate the expected plan directory:

```text
plans/<rule-relative-path-without-extension>/<stack>/
```

If no plan exists, stop and ask to run `speckit.spec-detect.plan` first.

## 2. Read Source Artifacts

Read:

- YAML spec
- `plan.md`
- `field-map.md`
- `query-skeleton.md`
- `tuning-notes.md`
- `tooling-context/<stack>/<environment>/context.yml` when present or referenced by the plan

The spec remains the source of truth; the plan is stack-specific guidance.

Tooling context is the receiver's local guidance for writing valid, maintainable detections in their stack. It can override generic model assumptions about syntax style, packaging, macros, required output fields, and deployment metadata.

## 3. Generate The Implementation

Produce the target artifact appropriate to the stack:

- Sigma: `.yml` rule with `logsource`, `detection`, `condition`, `falsepositives`, `level`, `tags`
- Splunk: `.spl` or `.md` containing SPL, macro/tuning notes, and output fields
- Microsoft Sentinel: `.kql` plus analytic rule metadata notes
- Elastic: `.eql`, `.kuery`, or rule TOML/YAML depending on target
- Chronicle: `.yaral`
- Panther: Python rule file plus metadata

Preserve traceability:

- Reference scenario IDs (`SCN-###`)
- Reference requirement IDs (`DR-###`)
- Note success criteria coverage (`SC-###`)

## 4. Implementation Rules

- Do not weaken `MUST NOT` requirements without documenting the gap.
- Keep thresholds configurable where the plan marks them tunable.
- Include triage context required by `success_criteria`.
- Keep implementation logic aligned with `field-map.md`.
- Follow tooling-context guidance for language idioms, packaging format, macros/functions, required metadata, and performance constraints.
- Do not use patterns listed as discouraged in tooling context unless documented in `traceability.md`.
- Prefer clear, maintainable detection logic over clever compact syntax.

## 5. Write A Traceability Note

Alongside the implementation, write `traceability.md` with:

| Spec Item | Implementation Coverage | Notes |
|---|---|---|
| SCN-001 | Covered by ... | ... |
| DR-001 | Covered by ... | ... |
| SC-001 | Validated by ... | ... |

## 6. Validation

Before finishing, check:

- Output file exists under `implementations/`
- Each P1 scenario is represented
- Every `MUST NOT` requirement is implemented or explicitly documented as a gap
- Triage fields are present
- Tooling-context packaging and required metadata are satisfied when context exists
- Discouraged stack patterns are absent or justified
- No source spec was modified during implementation

Report generated files and any implementation gaps.
