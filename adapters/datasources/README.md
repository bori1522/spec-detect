# Data Source Adapters

Datasource adapters discover SIEM-specific telemetry and normalize it into:

```text
data-sources/<stack>/<environment>/inventory.yml
```

The `speckit.spec-detect.datasource-discover` command consumes these adapter specs. An adapter may be implemented as a script, MCP tool, vendor CLI wrapper, or manual collection workflow.

Adapters must never write secrets to inventory files.

Minimum adapter output:

- all accessible data sources
- all feasible fields for each source
- native source identifiers
- field type guesses
- best-guess descriptions
- sample values when safe
- freshness and discovery limitations
- confidence levels

Use `templates/inventory-template.yml` as the normalized output schema.
