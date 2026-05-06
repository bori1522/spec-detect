---
description: "Create or refresh a normalized SIEM data source inventory for spec-detect planning."
---

# spec-detect Datasource Discover

User input:

```text
$ARGUMENTS
```

Discover available SIEM data sources and fields, then write a normalized inventory:

```text
data-sources/<stack>/<environment>/inventory.yml
```

Examples:

```text
/speckit.spec-detect.datasource-discover splunk prod
/speckit.spec-detect.datasource-discover microsoft-sentinel default
/speckit.spec-detect.datasource-discover elastic lab
```

This command prepares real telemetry context for `speckit.spec-detect.plan`.

## 1. Resolve Inputs

Required:

- `stack`: destination SIEM or detection backend
- `environment`: environment label such as `prod`, `lab`, `dev`, `customer-a`, or `default`

Supported adapter families:

- `splunk`
- `microsoft-sentinel`
- `elastic`
- `chronicle`
- `sumo-logic`
- `qradar`
- `panther`
- `sigma` (static/placeholder inventory only, because Sigma is not a live SIEM)

If stack or environment is missing, ask the user.

## 2. Adapter Contract

Use a SIEM-specific datasource adapter when one exists. Adapter specs live under `adapters/datasources/`. Adapters may be scripts, MCP tools, CLI calls, or documented manual steps. They must output the normalized schema in `templates/inventory-template.yml`.

Before inventing a collection approach, read the matching adapter spec when present:

```text
adapters/datasources/<stack>.md
```

Adapter responsibilities:

- Connect to the SIEM using existing user-provided authentication.
- Enumerate ALL accessible data sources.
- Enumerate ALL fields for each data source when feasible.
- Collect type guesses, sample values, null/coverage hints, and time range where possible.
- Generate best-guess descriptions for each data source and field.
- Mark confidence for guesses.

The core command must not store secrets. Never write API tokens, passwords, cookies, session keys, or private certificates to `data-sources/`.

## 3. Discovery Guidance By Stack

### Splunk

The Splunk adapter has an executable script:

```text
.specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py
```

Spec-kit installs extension assets under `.specify/extensions/spec-detect/`. The slash command file is copied into the agent command directory, but scripts, templates, adapters, and `requirements.txt` stay with the installed extension.

Run setup from the spec-kit project root:

```bash
cp .specify/extensions/spec-detect/.env.example .env
python3 -m pip install -r .specify/extensions/spec-detect/requirements.txt
```

Fill `.env` with either `SPLUNK_TOKEN` or `SPLUNK_USERNAME`/`SPLUNK_PASSWORD`.

Required `.env` values:

```text
SPLUNK_HOST=https://splunk.example.com:8089
SPLUNK_TOKEN=...
SPLUNK_VERIFY_SSL=true
SPLUNK_PROFILE=default
```

Run:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment <environment> \
  --output data-sources/splunk/<environment>/inventory.yml
```

Use bounded discovery controls when needed:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --earliest -24h \
  --max-indexes 10 \
  --max-sourcetypes-per-index 10 \
  --sample-limit 250
```

Discover:

- indexes
- sourcetypes
- sources
- host patterns when useful
- fields per sourcetype/index
- sample values and approximate coverage

Preferred evidence:

- metadata/typeahead results
- fieldsummary-like statistics
- representative search samples over a bounded time range

The script uses `python-dotenv` to load `.env`, writes normalized YAML, and never writes credentials into inventory output.

### Microsoft Sentinel

Discover:

- Log Analytics tables
- columns and inferred types
- table descriptions when available
- sample values and ingestion freshness

Preferred evidence:

- workspace schema
- table metadata
- bounded sample queries

### Elastic

Discover:

- data streams and indices
- mappings
- ECS fields
- field types
- sample values where safe

### Chronicle

Discover:

- UDM event types
- populated UDM fields
- parser/source labels
- sample values and coverage

## 4. Normalize Output

Write:

```text
data-sources/<stack>/<environment>/inventory.yml
```

Use this shape:

```yaml
schema_version: "0.1"
stack: splunk
environment: prod
generated_at: "YYYY-MM-DDTHH:MM:SSZ"
generated_by: spec-detect.datasource-discover
adapter:
  name: splunk
  version: "0.1"
  method: "manual|script|mcp|cli"
  connection_profile: "[non-secret profile name]"
discovery:
  time_range: "-7d to now"
  scope: "all accessible sources"
  limitations: []
sources:
  - id: "stable-source-id"
    name: "human-readable source"
    source_type: "sourcetype|table|index|datastream|event_type"
    native:
      indexes: []
      sourcetypes: []
      tables: []
      datasets: []
    description_guess: "Best guess of what this source contains."
    description_confidence: medium
    freshness:
      first_seen: null
      last_seen: null
    volume:
      events_per_day_guess: null
    tags: []
    fields:
      - name: "field_name"
        native_type: "string"
        type_guess: "string"
        description_guess: "Best guess of field meaning."
        description_confidence: medium
        presence: "common|occasional|rare|unknown"
        sample_values: []
        aliases: []
        notes: []
quality:
  complete: false
  confidence: medium
  needs_human_review: true
  notes: []
```

## 5. Human Review

Because descriptions are inferred, mark `quality.needs_human_review: true` unless a human has curated the file.

Encourage the user to edit descriptions, aliases, and tags after discovery. Planning can use unreviewed inventory, but should mention confidence and freshness.

## 6. Completion Report

Report:

- Inventory path
- Number of sources discovered
- Number of fields discovered
- Adapter method used
- Limitations
- Recommended next command:

```text
/speckit.spec-detect.plan <rule-spec.yml> for <stack> using <environment>
```
