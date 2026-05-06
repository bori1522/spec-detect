---
name: spec-detect-extension-maintainer
description: Maintain the spec-detect spec-kit extension repository. Use when editing extension.yml, commands, templates, rule-spec examples, validation logic, release packaging, or alignment with spec-kit extension conventions. This skill is for developing the extension itself, not for authoring end-user detection implementations.
---

This repository is the root of the installable `spec-detect` spec-kit extension. Do not create a nested `extensions/spec-detect/` directory here.

## Expected Layout

```text
extension.yml
commands/
  specify.md
  datasource-discover.md
  plan.md
  implement.md
  review.md
templates/
  spec-template.yml
  inventory-template.yml
  tooling-context-template.yml
adapters/
  datasources/
    splunk.md
    microsoft-sentinel.md
    elastic.md
rules/
  <domain>/<source-or-category>/<detection_name>.yml
.claude/skills/
  spec-detect-extension-maintainer/
```

## Source Of Truth

The extension commands are the user-facing workflow after install. Keep them more complete than any local maintainer notes.

- `commands/specify.md`: creates one YAML spec under `rules/`
- `commands/datasource-discover.md`: creates normalized SIEM inventories under `data-sources/`
- `commands/stack-context.md`: creates or updates stack guidance under `tooling-context/`
- `commands/plan.md`: creates stack-specific plans under `plans/`
- `commands/implement.md`: creates rule/query artifacts under `implementations/`
- `commands/review.md`: separately checks implementation against spec and plan

## Design Rules

- `rules/` mirrors SigmaHQ organization and contains portable vendor-agnostic YAML specs only.
- `data-sources/` contains local environment inventories discovered from SIEMs; these are consumer-specific and should not contain secrets.
- `tooling-context/` contains receiver-local docs/style/packaging context for target detection stacks.
- A spec is one YAML file, not a Markdown folder package.
- Plan must check `data-sources/<stack>/<environment>/inventory.yml` before guessing field mappings.
- Plan and implement must check `tooling-context/<stack>/<environment>/context.yml` before relying on generic stack assumptions.
- Datasource discovery should use adapter specs under `adapters/datasources/` and normalize into `templates/inventory-template.yml`.
- The Splunk adapter script uses `python-dotenv`; keep `.env.example` documented and `.env` ignored.
- Installed extension assets live under `.specify/extensions/spec-detect/`; command docs must use that path when telling consumers how to run bundled scripts.
- Plans go under `plans/<rule-relative-path>/<stack>/`.
- Implementations go under `implementations/<rule-relative-path>/<stack>/`.
- Stack-specific fields, Event IDs, SIEM tables, SPL, KQL, Sigma `detection`, and backend syntax belong in plan/implement, not specify.
- Review must remain separate from implement to avoid self-validation.

## Validation Checklist

When changing the extension:

1. Validate `extension.yml` parses and every `provides.commands[].file` exists.
2. Validate every `rules/**/*.yml` parses.
3. Check for stale nested-extension paths (`extensions/spec-detect`).
4. Check for outdated prototype language (`detections/`, `analytics/`, `spec.md package`).
5. Validate datasource inventory templates and examples if present.
6. Make command docs at least as specific as the intended agent behavior.

Useful commands:

```bash
python3 - <<'PY'
import yaml
from pathlib import Path
m = yaml.safe_load(Path("extension.yml").read_text())
for c in m["provides"]["commands"]:
    assert Path(c["file"]).exists(), c
for p in Path("rules").rglob("*.yml"):
    yaml.safe_load(p.read_text())
print("ok")
PY

rg -n "extensions/spec-detect|detections/|analytics/|spec\\.md package" .
```

## Release Direction

This repo should be easy to add to spec-kit with:

```bash
specify extension add spec-detect --from <repo-or-release-url>
```

Keep root files focused on extension distribution and examples. Avoid reviving prototype-only workspaces.
