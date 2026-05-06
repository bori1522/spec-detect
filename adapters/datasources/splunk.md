# Splunk Datasource Adapter

Target stack slug: `splunk`

Output:

```text
data-sources/splunk/<environment>/inventory.yml
```

## Discovery Goals

Collect indexes, sourcetypes, sources, useful host patterns, fields per source, type guesses, safe sample values, approximate freshness, and approximate volume.

## Executable Adapter

Script:

```text
.specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py
```

After installing the extension, run from the spec-kit project root.

Install local Python dependencies:

```bash
python3 -m pip install -r .specify/extensions/spec-detect/requirements.txt
```

Create `.env` from `.env.example`:

```bash
cp .specify/extensions/spec-detect/.env.example .env
```

Required values:

```text
SPLUNK_HOST=https://splunk.example.com:8089
SPLUNK_TOKEN=...
SPLUNK_VERIFY_SSL=true
```

Run:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --output data-sources/splunk/prod/inventory.yml
```

Use `--index` repeatedly to restrict discovery:

```bash
python3 .specify/extensions/spec-detect/scripts/datasources/splunk_inventory.py \
  --environment prod \
  --index wineventlog \
  --index main
```

## Suggested Native Evidence

Use bounded searches and metadata-style discovery where available:

- index list
- sourcetype list
- source list
- field summary by sourcetype
- limited representative samples

Avoid long unbounded searches.

## Normalization Notes

Map Splunk values into:

- `native.indexes`
- `native.sourcetypes`
- `fields[].name`
- `fields[].native_type`
- `fields[].sample_values`

Do not store Splunk tokens, session keys, URLs with embedded credentials, or search head cookies.
