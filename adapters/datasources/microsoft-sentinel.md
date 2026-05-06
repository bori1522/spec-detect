# Microsoft Sentinel Datasource Adapter

Target stack slug: `microsoft-sentinel`

Output:

```text
data-sources/microsoft-sentinel/<environment>/inventory.yml
```

## Discovery Goals

Collect Log Analytics tables, columns and types, table descriptions when available, ingestion freshness, safe sample values, and non-secret workspace/profile labels.

## Suggested Native Evidence

Use workspace schema and bounded KQL sampling:

- table schema
- column names and types
- table ingestion freshness
- small representative samples

Avoid storing tenant IDs or subscription IDs unless the user explicitly considers them non-sensitive.

## Normalization Notes

Map Sentinel values into:

- `native.tables`
- `fields[].name`
- `fields[].native_type`
- `fields[].sample_values`
- `freshness.last_seen`

Do not store access tokens, refresh tokens, client secrets, or private workspace credentials.

