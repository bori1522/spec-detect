---
description: "Create or update target detection tooling context for planning and implementation."
---

# spec-detect Stack Context

User input:

```text
$ARGUMENTS
```

Create or update receiver-local context about a detection tooling stack. This context helps `speckit.spec-detect.plan` and `speckit.spec-detect.implement` produce better stack-specific artifacts.

Output:

```text
tooling-context/<stack>/<environment>/context.yml
```

Examples:

```text
/speckit.spec-detect.stack-context splunk prod
/speckit.spec-detect.stack-context microsoft-sentinel default
/speckit.spec-detect.stack-context sigma community
```

## Purpose

Datasource inventory answers: "What telemetry and fields do we have?"

Stack context answers: "How should detections be written for this stack?"

It may include:

- Documentation links or local documentation excerpts
- Query-language constraints and idioms
- Naming conventions
- Macro/function conventions
- Required output fields
- Rule metadata requirements
- Deployment/package format
- Performance limits
- Example known-good detections
- Review checklist specific to that stack

## 1. Resolve Inputs

Required:

- `stack`: `splunk`, `microsoft-sentinel`, `sigma`, `elastic`, `chronicle`, `sumo-logic`, `qradar`, `panther`, etc.
- `environment`: `prod`, `lab`, `default`, `community`, or customer/team label

If missing, ask the user.

## 2. Gather Context

Ask the receiver for any available stack guidance. Accept:

- URLs
- pasted docs
- local files
- repo paths with existing detections
- style guide snippets
- examples of approved rules/queries

If the user provides a URL and browsing is available, summarize the relevant parts. Store concise summaries, not giant documentation dumps. Keep direct quotes short.

## 3. Write Normalized Context

Use `templates/tooling-context-template.yml`.

Minimum shape:

```yaml
schema_version: "0.1"
stack: splunk
environment: prod
updated_at: "YYYY-MM-DDTHH:MM:SSZ"
maintainer: "[team/person]"
language:
  name: "SPL"
  version: null
documentation:
  references: []
  local_files: []
query_guidance:
  preferred_patterns: []
  discouraged_patterns: []
  performance_notes: []
  time_window_guidance: []
field_conventions:
  required_output_fields: []
  naming_notes: []
packaging:
  artifact_format: ".spl"
  metadata_required: []
examples: []
review_checklist: []
quality:
  confidence: medium
  needs_human_review: true
  notes: []
```

## 4. Splunk Context Suggestions

For Splunk, capture:

- SPL version or Splunk platform version if known
- Whether CIM/datamodels are used
- Required macros
- Index restrictions
- Summary indexing or acceleration preferences
- Allowed commands and discouraged expensive commands
- Required alert fields
- Naming and saved-search conventions
- Whether output should be `.spl`, savedsearches stanza, or markdown plus SPL

## 5. Sentinel Context Suggestions

For Microsoft Sentinel, capture:

- KQL conventions
- Workspace/table naming
- Analytics rule metadata expectations
- Entity mapping expectations
- Scheduled rule frequency/lookback defaults
- Required tactics/techniques fields
- Watchlists/functions allowed

## 6. Sigma Context Suggestions

For Sigma, capture:

- Sigma spec version or target pySigma pipeline
- Backend conversion target if known
- Logsource conventions
- Field naming conventions
- Rule status policy
- Contribution/community style requirements

## 7. Completion Report

Report:

- Context path
- Stack/environment
- Sources used
- Confidence and human-review status
- Next command:

```text
/speckit.spec-detect.plan <rule-spec.yml> for <stack> using <environment>
```
