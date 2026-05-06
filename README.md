# spec-detect

spec-detect is a spec-kit extension for **spec-driven detection engineering**.

It lets teams describe a detection once as a vendor-agnostic YAML spec, then let different receivers plan and implement that analytic in their own stack: Splunk, Microsoft Sentinel, Elastic, Sigma, Chronicle, Panther, QRadar, or whatever comes next.

The core idea:

```text
spec first, implementation second
```

Detection rules and queries are regeneratable artifacts. The source of truth is the analytic spec.

## Why This Is A Game Changer

Detection engineering has often worked backwards:

1. Someone writes a Splunk query, Sigma rule, KQL analytic, or EDR rule.
2. Someone explains what it is supposed to detect after the fact.
3. Another team tries to port it and silently changes the behavior.
4. Review focuses on syntax, not whether the analytic still matches the original detection intent.

spec-detect flips that.

With spec-detect, the analytic begins as a structured detection specification:

- What behavior should be detected?
- Why does it matter?
- What scenarios must be covered?
- What data categories are required?
- What false positives must not fire?
- What context does an analyst need?
- What does success look like?

That spec is portable. The implementation is local.

A Windows team can implement the same spec in Splunk. A cloud team can implement it in Sentinel. A community maintainer can turn it into Sigma. Each receiver plans against their real telemetry, field names, query language, macros, and deployment conventions without changing the original intent.

This creates a clean separation:

| Phase | Owner | Output |
|---|---|---|
| Specify | Detection author | Vendor-agnostic YAML spec |
| Discover | Detection receiver | Local SIEM data source inventory |
| Stack Context | Detection receiver | Local tooling docs and conventions |
| Plan | Detection receiver | Stack-specific implementation plan |
| Implement | Detection receiver/agent | Rule, query, or analytic artifact |
| Review | Separate checker | Coverage and drift findings |

The result is less “vibes-based rule writing” and more analytic engineering: traceable, testable, portable, and reviewable.

## Repository Shape

This repository is the root of the installable spec-kit extension.

```text
extension.yml
commands/
  specify.md
  datasource-discover.md
  stack-context.md
  plan.md
  implement.md
  review.md
templates/
  spec-template.yml
  inventory-template.yml
  tooling-context-template.yml
adapters/
  datasources/
scripts/
  datasources/
rules/
  network/dns/dns_tunneling_exfiltration.yml
  windows/builtin/security/kerberoasting_attempt.yml
  windows/builtin/system/psexec_lateral_movement.yml
```

## Install Into A Spec-Kit Project

You install this extension from inside a spec-kit project, not from this extension repo.

Create or enter a spec-kit project:

```bash
mkdir -p /Users/ivan/devel/spec-detect-test
cd /Users/ivan/devel/spec-detect-test
specify init --here --integration claude --force
```

Install spec-detect in development mode:

```bash
specify extension add /Users/ivan/devel/spec-detect --dev
```

Verify:

```bash
specify extension list
```

Restart your agent session so slash commands reload.

## Commands

After installation, the extension provides:

```text
/speckit.spec-detect.specify
/speckit.spec-detect.datasource-discover
/speckit.spec-detect.stack-context
/speckit.spec-detect.plan
/speckit.spec-detect.implement
/speckit.spec-detect.review
```

These are agent slash commands, not shell commands. You run them inside Claude/Codex or another spec-kit-supported AI coding agent.

## Quick Start

### 1. Create A Detection Spec

In your AI agent, from the spec-kit project root:

```text
/speckit.spec-detect.specify detect DNS tunneling used for data exfiltration, focusing on query volume and long encoded subdomains
```

Expected output:

```text
rules/network/dns/<detection_name>.yml
```

The spec is a single YAML file. It is organized like SigmaHQ rules, but it is not a Sigma rule. It does not contain backend logic or query syntax.

### 2. Add Data Source Inventory

Planning is better when the receiver knows what telemetry and fields exist in their environment.

For Splunk, first set up `.env` from the installed extension assets:

```bash
cp .specify/extensions/spec-detect/.env.example .env
python3 -m pip install -r .specify/extensions/spec-detect/requirements.txt
```

Edit `.env`:

```text
SPLUNK_HOST=https://splunk.example.com:8089
SPLUNK_TOKEN=...
SPLUNK_VERIFY_SSL=true
SPLUNK_PROFILE=default
```

Run the bundled Splunk inventory script:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --output data-sources/splunk/prod/inventory.yml
```

Expected output:

```text
data-sources/splunk/prod/inventory.yml
```

This inventory captures discovered indexes, sourcetypes, fields, sample values, freshness, and best-guess descriptions. It does not store credentials.

For other stacks, use the slash command to create or guide inventory generation:

```text
/speckit.spec-detect.datasource-discover microsoft-sentinel prod
/speckit.spec-detect.datasource-discover elastic lab
```

### 3. Add Stack Context

Data inventory answers: “What telemetry do we have?”

Stack context answers: “How should detections be written here?”

Create local stack context:

```text
/speckit.spec-detect.stack-context splunk prod
```

Expected output:

```text
tooling-context/splunk/prod/context.yml
```

Use this to capture:

- Splunk SPL documentation links or excerpts
- local SPL style guides
- required macros
- required alert output fields
- discouraged expensive commands
- deployment format
- examples of approved detections

### 4. Plan The Implementation

Now plan against the spec, data inventory, and stack context:

```text
/speckit.spec-detect.plan rules/network/dns/<detection_name>.yml for splunk using prod
```

Expected output:

```text
plans/network/dns/<detection_name>/splunk/
├── plan.md
├── field-map.md
├── query-skeleton.md
└── tuning-notes.md
```

The plan maps the portable spec to the receiver’s real stack:

- required data sources to real sources
- behavioral indicators to real fields
- false-positive requirements to exclusions/tuning
- success criteria to output fields
- scenarios to query skeletons

### 5. Implement

Generate the production artifact:

```text
/speckit.spec-detect.implement rules/network/dns/<detection_name>.yml for splunk using prod
```

Expected output:

```text
implementations/network/dns/<detection_name>/splunk/
```

The implementation should preserve traceability to:

- scenarios: `SCN-###`
- detection requirements: `DR-###`
- success criteria: `SC-###`

### 6. Review

Review must be separate from implementation:

```text
/speckit.spec-detect.review implementations/network/dns/<detection_name>/splunk/
```

The review checks:

- missing P1 coverage
- missing `MUST NOT` requirements
- hard-coded thresholds
- missing triage fields
- field-map drift
- stack syntax or packaging risks

## Full Example: Splunk Receiver

```text
/speckit.spec-detect.specify detect kerberoasting in Active Directory by service ticket request behavior
```

```bash
cp .specify/extensions/spec-detect/.env.example .env
python3 -m pip install -r .specify/extensions/spec-detect/requirements.txt
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --index wineventlog \
  --output data-sources/splunk/prod/inventory.yml
```

```text
/speckit.spec-detect.stack-context splunk prod
/speckit.spec-detect.plan rules/windows/builtin/security/kerberoasting_attempt.yml for splunk using prod
/speckit.spec-detect.implement rules/windows/builtin/security/kerberoasting_attempt.yml for splunk using prod
/speckit.spec-detect.review implementations/windows/builtin/security/kerberoasting_attempt/splunk/
```

## Detection Spec Format

A detection spec is a single YAML file:

```text
rules/<domain>/<source-or-category>/<detection_name>.yml
```

Example:

```yaml
title: DNS Tunneling For Data Exfiltration
id: 55b8c0f5-ba62-4996-9556-3dd7e9ce8966
status: draft
spec_version: "0.1"
description: Detects DNS tunneling used for data exfiltration through abnormal query volume and long or encoded domain labels.
logsource:
  domain: network
  category: dns
threat:
  technique: Encoding data into DNS queries to exfiltrate through a permitted protocol
scenarios:
  - id: SCN-001
    title: Abnormal DNS query volume
    priority: P1
    acceptance:
      - given: DNS query logs include source host, queried name, and timestamp.
        when: A host sends sustained abnormal query volume to an external domain.
        then: Logs show the source host, queried domain family, query count, and time window.
requirements:
  - id: DR-001
    statement: Detection MUST trigger on abnormal query volume patterns consistent with DNS tunneling.
  - id: DR-003
    statement: Detection MUST NOT trigger on known-good CDN, cloud, certificate, or telemetry domains after validation.
quality_gate:
  ready_for_plan: true
```

The spec should not include:

- SPL
- KQL
- SIEM table names
- vendor field names
- Sigma `detection` blocks
- hard-coded backend thresholds

Those belong in plan and implementation.

## Data Source Inventory

Inventory files live in consumer projects:

```text
data-sources/<stack>/<environment>/inventory.yml
```

They describe actual available telemetry.

Example:

```yaml
stack: splunk
environment: prod
sources:
  - id: wineventlog_security
    name: wineventlog/WinEventLog:Security
    source_type: sourcetype
    native:
      indexes: ["wineventlog"]
      sourcetypes: ["WinEventLog:Security"]
    fields:
      - name: Account_Name
        type_guess: string
        description_guess: Account or identity value inferred from field name.
```

## Stack Context

Stack context files live in consumer projects:

```text
tooling-context/<stack>/<environment>/context.yml
```

They describe how detections should be written for that destination stack.

Example:

```yaml
stack: splunk
environment: prod
language:
  name: SPL
query_guidance:
  preferred_patterns:
    - Use accelerated data models when available.
  discouraged_patterns:
    - Avoid unbounded joins over endpoint indexes.
field_conventions:
  required_output_fields:
    - src
    - user
    - detection_reason
packaging:
  artifact_format: ".spl"
```

## What Ships With The Extension

This extension ships:

- commands
- templates
- adapter specs
- Splunk inventory script
- example YAML detection specs

It does not ship receiver-local generated artifacts:

- `data-sources/`
- `tooling-context/`
- `plans/`
- `implementations/`
- `.env`

Those are generated inside the consumer’s spec-kit project.

## Current Splunk Adapter

The bundled Splunk script uses:

- `python-dotenv`
- `PyYAML`
- Splunk REST/search export endpoints

Install dependencies:

```bash
python3 -m pip install -r .specify/extensions/spec-detect/requirements.txt
```

Run:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --earliest -24h \
  --max-indexes 10 \
  --max-sourcetypes-per-index 10 \
  --sample-limit 250
```

Limit to specific indexes:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --index wineventlog \
  --index main
```

## Development

Validate the extension:

```bash
python3 - <<'PY'
import re, yaml
from pathlib import Path

m = yaml.safe_load(Path("extension.yml").read_text())
pat = re.compile(r"^speckit\.[a-z0-9-]+\.[a-z0-9-]+$")

for command in m["provides"]["commands"]:
    assert pat.match(command["name"]), command["name"]
    assert Path(command["file"]).exists(), command["file"]

for path in Path("templates").glob("*.yml"):
    yaml.safe_load(path.read_text())

for path in Path("rules").rglob("*.yml"):
    yaml.safe_load(path.read_text())

print("ok")
PY
```

Compile scripts:

```bash
python3 -m py_compile scripts/datasources/splunk_inventory.py
```

## Status

This is early-stage but usable as a development extension.

Implemented:

- YAML analytic specs under `rules/`
- datasource inventory contract
- Splunk inventory script
- stack tooling context
- plan/implement/review workflow commands

Next useful work:

- Sentinel datasource script
- Elastic datasource script
- command evals
- packaging/release workflow
- richer review automation

