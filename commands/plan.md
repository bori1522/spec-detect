---
description: "Create a stack-specific implementation plan from a spec-detect YAML rule spec."
---

# spec-detect Plan

User input:

```text
$ARGUMENTS
```

Create a stack-specific implementation plan from a vendor-agnostic YAML spec in `rules/`.

Input:

```text
rules/<domain>/<source-or-category>/<detection_name>.yml
```

Output:

```text
plans/<domain>/<source-or-category>/<detection_name>/<stack>/
├── plan.md
├── field-map.md
├── query-skeleton.md
└── tuning-notes.md
```

Do not write plan artifacts into `rules/`.

## 1. Resolve Inputs

Find the spec path from, in order:

1. User-provided path in `$ARGUMENTS`
2. `.specify/feature.json` key `feature_file`
3. Search `rules/**/*.yml` and ask if ambiguous

Identify the target stack from the user input. If not specified, ask for it before planning.

Common stack slugs:

- `sigma`
- `splunk`
- `microsoft-sentinel`
- `elastic`
- `chronicle`
- `sumo-logic`
- `qradar`
- `panther`

## 2. Locate Data Source Inventory

Before mapping fields, check for a normalized inventory:

```text
data-sources/<stack>/<environment>/inventory.yml
```

Resolve `<environment>` from the user input. If omitted, prefer `default`, then `prod`, then ask if multiple inventories exist.

Examples:

```text
data-sources/splunk/prod/inventory.yml
data-sources/microsoft-sentinel/default/inventory.yml
data-sources/elastic/lab/inventory.yml
```

If no inventory exists:

1. Tell the user planning will be assumption-based.
2. Recommend running:

   ```text
   /speckit.spec-detect.datasource-discover <stack> <environment>
   ```

3. Continue only if the user asks to proceed or the task explicitly says to assume sources.

Inventory files are generated or curated by SIEM-specific datasource adapters. The plan command consumes the normalized `inventory.yml`; it should not directly query Splunk, Sentinel, Elastic, or other backends.

## 3. Locate Detection Tooling Context

Before designing query skeletons, check for receiver-provided tooling context:

```text
tooling-context/<stack>/<environment>/context.yml
```

Use the same `<environment>` resolved for datasource inventory unless the user specifies a different one.

Examples:

```text
tooling-context/splunk/prod/context.yml
tooling-context/microsoft-sentinel/default/context.yml
tooling-context/sigma/community/context.yml
```

If no tooling context exists:

1. Tell the user query style, packaging, and syntax decisions will be based on general model knowledge.
2. Recommend running:

   ```text
   /speckit.spec-detect.stack-context <stack> <environment>
   ```

3. Continue only if the user asks to proceed or the task explicitly says to assume stack defaults.

Use tooling context for:

- Query language docs and constraints
- Preferred and discouraged query patterns
- Required output fields
- Macro/function conventions
- Performance guidance
- Packaging/deployment format
- Examples of approved local detections

## 4. Parse And Validate The Spec

Parse YAML with a real parser if available. Extract:

- `title`, `id`, `description`, `tags`
- `logsource`
- `threat`
- `scope`
- `scenarios`, especially P1
- `data_sources.required` and `data_sources.optional`
- `behavioral_indicators`
- `requirements`
- `false_positives`
- `success_criteria`
- `quality_gate`

Warn before proceeding if:

- `quality_gate.ready_for_plan` is false
- `NEEDS_CLARIFICATION` appears anywhere
- No P1 scenario exists
- Required data sources are missing

## 5. Determine Output Directory

For:

```text
rules/windows/builtin/security/kerberoasting_attempt.yml
```

and stack `splunk`, write:

```text
plans/windows/builtin/security/kerberoasting_attempt/splunk/
```

## 6. Map Data Sources

Create a table in `plan.md` and full detail in `field-map.md`. Use the inventory when present.

For each required source:

| Spec Data Source | Inventory Source Match | Target Stack Source | Available? | Notes |
|---|---|---|---|
| Kerberos service ticket request events | Windows Security domain controller stream | Splunk index/sourcetype/source | Yes/No/Partial | Caveats |

Mapping rules:

- Prefer inventory sources whose `description_guess`, `source_type`, tags, or field names overlap the spec source.
- Preserve the selected inventory source identifier in the plan.
- Mark confidence: `high`, `medium`, or `low`.
- If a required data source is unavailable, mark the gap and explain lost coverage.

## 7. Map Behavioral Indicators

For every `behavioral_indicators[]` entry, map:

- target-stack field names
- operators
- example values or patterns
- normalization caveats
- related scenarios
- inventory evidence used for the mapping

This is where implementation details are allowed.

When inventory is available:

- Use actual discovered fields from `inventory.yml`.
- Prefer fields whose `description_guess`, `sample_values`, `type_guess`, or normalized aliases fit the indicator.
- Include mapping confidence and alternatives when uncertain.
- Do not invent fields unless clearly marked as an assumption.

## 8. Design Query Skeletons

Write `query-skeleton.md` in the target stack syntax or close pseudocode:

- P1 first
- One skeleton per independently implementable scenario
- Include exclusions for every `MUST NOT` requirement
- Project triage context needed by `success_criteria`
- Mark all thresholds tunable, e.g. `<TUNE: baseline distinct SPN count>`
- Apply preferred query patterns from `tooling-context`, if present
- Avoid discouraged patterns from `tooling-context`, or document why they are unavoidable
- Follow packaging and artifact-format guidance from `tooling-context`

This is not the final production rule.

## 9. Write Tuning Notes

In `tuning-notes.md`, document:

- Threshold purpose
- Baseline strategy
- Starting ranges when useful
- Allowlist guidance
- Related false positives
- What happens if tuned too high or too low
- Inventory freshness and schema drift risk
- Tooling context freshness and documentation assumptions

## 10. Write `plan.md`

Use this structure:

- Summary
- Detection Stack Context
- Data Source Inventory Used
- Detection Tooling Context Used
- Spec Readiness Gate
- Data Source Map
- Field Map Summary
- Detection Logic Summary by scenario
- Known Gaps
- Artifacts
- Next Step

## 11. Validation Gate

Before finishing, verify:

- Every required data source is mapped or explicitly marked as a gap
- Every behavioral indicator appears in `field-map.md`
- Every `MUST NOT` requirement has an exclusion or tuning note
- P1 has a complete query skeleton
- Thresholds are marked configurable
- Inventory source and freshness are documented, or assumption-based planning is explicitly marked
- Tooling context source is documented, or default-stack planning is explicitly marked
- Query skeleton follows tooling-context preferred/discouraged pattern guidance when available
- Output directory is under `plans/`, not `rules/`

Report the validation gate result.
