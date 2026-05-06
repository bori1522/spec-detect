---
description: "Create a vendor-agnostic detection spec YAML under a Sigma-style rules/ tree."
---

# spec-detect Specify

User input:

```text
$ARGUMENTS
```

Create exactly one vendor-agnostic detection specification as a single YAML file under:

```text
rules/<domain>/<source-or-category>/<detection_name>.yml
```

The YAML spec is the source of truth. It describes WHAT to detect and WHY it matters. It must not contain HOW to implement it in a SIEM or detection backend.

## 1. Parse the Detection Idea

Extract:

- Attacker action or suspicious behavior
- Affected domain/platform: `windows`, `linux`, `macos`, `network`, `cloud`, `identity`, `application`, `web`, `category`
- Primary log source category: `process_creation`, `dns`, `authentication`, `audit`, `cloudtrail`, `security`, etc.
- MITRE ATT&CK mapping when clearly implied
- Scope constraints and assumptions

If input is terse, make reasonable assumptions and record them in `assumptions`. Use `NEEDS_CLARIFICATION` only for decisions that materially change detection scope, max 3.

## 2. Choose A Sigma-Style Path

Mirror SigmaHQ's `rules/` organization:

- Windows endpoint telemetry: `rules/windows/<category>/`
- Windows native event channels: `rules/windows/builtin/<channel>/`
- Network telemetry: `rules/network/<category>/`
- Cloud telemetry: `rules/cloud/<provider>/<service>/`
- Identity SaaS: `rules/identity/<provider>/`
- Application audit: `rules/application/<product>/<category>/`
- Web logs: `rules/web/<product-or-category>/`

Use lowercase snake_case filenames. Do not add numeric prefixes. Avoid duplicates: if a similar rule exists, update it only when the scope is clearly the same; otherwise choose a more specific filename.

## 3. Write The YAML Spec

Use `templates/spec-template.yml` as the schema guide. Required top-level keys:

- `title`, `id`, `status`, `spec_version`, `created`, `modified`, `author`, `description`
- `tags`
- `logsource`
- `threat`
- `scope`
- `scenarios`
- `false_positives`
- `edge_cases`
- `data_sources`
- `behavioral_indicators`
- `requirements`
- `entities`
- `success_criteria`
- `assumptions`
- `quality_gate`

Generate a UUID for `id`. Use status `draft` unless the user explicitly says otherwise.

## 4. Scenario Requirements

Each scenario must be independently testable. P1 is the minimum valuable detection; implementing only P1 should still produce useful coverage.

Use structured Given/When/Then:

```yaml
scenarios:
  - id: SCN-001
    title: "Core behavior"
    priority: P1
    description: "..."
    why: "..."
    independent_test: "..."
    acceptance:
      - given: "..."
        when: "..."
        then: "..."
```

## 5. Keep Specs Vendor-Agnostic

Allowed in the spec:

- Category-level sources: `process execution events`, `DNS query logs`, `Kerberos service ticket request events`
- Behavioral descriptions
- MITRE technique IDs
- Detection requirements and success criteria

Forbidden in the spec:

- SIEM query syntax: SPL, KQL, SQL, EQL, YARA-L
- Backend selectors: `index=`, `sourcetype=`, table names, Sigma `detection` blocks
- Vendor-specific field names: `DeviceProcessEvents`, `CommandLine`, `EventCode`
- Raw Event ID requirements such as `Event ID 4769`
- Hard implementation thresholds unless explicitly framed as non-binding examples

Stack-specific details belong in `speckit.spec-detect.plan`.

## 6. Requirements And Quality Gate

Requirements must use `DR-###` IDs. Include at least one requirement with `MUST NOT` to force false-positive thinking.

Success criteria must use `SC-###` IDs and be measurable.

Set `quality_gate.ready_for_plan: true` only after validating:

- YAML parses
- File lives under `rules/`
- No implementation logic or query syntax
- No vendor-specific field names or raw Event ID requirements
- P1 scenario exists and has structured acceptance criteria
- Requirements include a `MUST NOT`
- Success criteria are measurable

## 7. Update Workflow Pointer

Write `.specify/feature.json`:

```json
{ "feature_file": "rules/<domain>/<source-or-category>/<detection_name>.yml" }
```

This is local workflow state. The shared artifact is the YAML file under `rules/`.

## 8. Report Completion

Report:

- Rule spec path
- Why that Sigma-style category was chosen
- Short detection summary
- Quality gate result
- Next step: run `speckit.spec-detect.plan` for a target stack
