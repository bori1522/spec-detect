# Elastic Datasource Adapter

Target stack slug: `elastic`

Output:

```text
data-sources/elastic/<environment>/inventory.yml
```

## Discovery Goals

Collect data streams, indices, mappings, ECS field names, field types, safe sample values, freshness, and volume hints.

## Suggested Native Evidence

Use mappings and bounded samples:

- index/data stream mappings
- field caps
- limited representative documents
- time range of recent documents

## Normalization Notes

Map Elastic values into:

- `native.datasets`
- `fields[].name`
- `fields[].native_type`
- `fields[].aliases` for ECS aliases when useful
- `freshness.last_seen`

Do not store API keys, cloud IDs if considered sensitive, or credentials.

