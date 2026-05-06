#!/usr/bin/env python3
"""Discover Splunk data sources and fields for spec-detect planning.

This script intentionally writes a normalized inventory file and never stores
Splunk credentials in the output.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv


DEFAULT_TIME_RANGE = "-24h"


class SplunkError(RuntimeError):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def env_bool(name: str, default: bool = True) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no", "off"}


def splunk_url(path: str) -> str:
    host = os.environ.get("SPLUNK_HOST", "").rstrip("/")
    if not host:
        raise SplunkError("SPLUNK_HOST is required in .env or environment")
    if not host.startswith(("http://", "https://")):
        raise SplunkError("SPLUNK_HOST must include http:// or https://")
    return f"{host}{path}"


def auth_headers() -> dict[str, str]:
    token = os.getenv("SPLUNK_TOKEN")
    if token:
        return {"Authorization": f"Bearer {token}"}

    username = os.getenv("SPLUNK_USERNAME")
    password = os.getenv("SPLUNK_PASSWORD")
    if username and password:
        raw = f"{username}:{password}".encode("utf-8")
        return {"Authorization": "Basic " + base64.b64encode(raw).decode("ascii")}

    raise SplunkError("Set SPLUNK_TOKEN or SPLUNK_USERNAME/SPLUNK_PASSWORD in .env")


def ssl_context() -> ssl.SSLContext | None:
    if env_bool("SPLUNK_VERIFY_SSL", True):
        return None
    return ssl._create_unverified_context()  # noqa: SLF001 - intentional CLI escape hatch


def request_json(path: str, params: dict[str, str] | None = None) -> dict[str, Any]:
    query = urllib.parse.urlencode(params or {})
    url = splunk_url(path + (f"?{query}" if query else ""))
    req = urllib.request.Request(url, headers={**auth_headers(), "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, context=ssl_context(), timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SplunkError(f"Splunk HTTP {exc.code} for {path}: {body}") from exc
    except urllib.error.URLError as exc:
        raise SplunkError(f"Could not connect to Splunk: {exc}") from exc


def export_search(search: str, earliest: str, latest: str = "now") -> list[dict[str, Any]]:
    data = urllib.parse.urlencode(
        {
            "search": search,
            "output_mode": "json",
            "earliest_time": earliest,
            "latest_time": latest,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        splunk_url("/services/search/jobs/export"),
        data=data,
        headers={**auth_headers(), "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    results: list[dict[str, Any]] = []
    try:
        with urllib.request.urlopen(req, context=ssl_context(), timeout=180) as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                try:
                    event = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "result" in event and isinstance(event["result"], dict):
                    results.append(event["result"])
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SplunkError(f"Splunk search failed: {body}") from exc
    except urllib.error.URLError as exc:
        raise SplunkError(f"Could not connect to Splunk search endpoint: {exc}") from exc
    return results


def quote(value: str) -> str:
    escaped = value.replace('"', '\\"')
    return f'"{escaped}"'


def get_indexes(include: list[str], max_indexes: int) -> list[str]:
    if include:
        return include[:max_indexes]

    data = request_json("/services/data/indexes", {"output_mode": "json", "count": "0"})
    indexes: list[str] = []
    for entry in data.get("entry", []):
        name = entry.get("name")
        content = entry.get("content", {})
        if not name or name.startswith("_"):
            continue
        if content.get("disabled") in {True, "1", 1}:
            continue
        indexes.append(name)
    return sorted(indexes)[:max_indexes]


def get_sourcetypes(index: str, earliest: str, max_sourcetypes: int) -> list[dict[str, Any]]:
    search = f'| metadata type=sourcetypes index={quote(index)} | sort - totalCount | head {max_sourcetypes}'
    return export_search(search, earliest)


def infer_type(field: dict[str, Any]) -> str:
    numeric_count = str(field.get("numeric_count", "0"))
    if numeric_count not in {"", "0", "0.0"}:
        return "number"
    name = str(field.get("field", "")).lower()
    if "time" in name or name.endswith("_at"):
        return "datetime"
    if "ip" in name or name in {"src", "dest", "src_ip", "dest_ip"}:
        return "ip"
    if "domain" in name or "dns" in name or "query" in name:
        return "domain"
    return "string"


def sample_values(field: dict[str, Any], limit: int = 5) -> list[str]:
    values = field.get("values") or field.get("modes") or []
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        return []
    out: list[str] = []
    for item in values:
        if isinstance(item, dict):
            value = item.get("value") or item.get("mode")
        else:
            value = item
        if value is None:
            continue
        rendered = str(value)
        if len(rendered) > 120:
            rendered = rendered[:117] + "..."
        out.append(rendered)
        if len(out) >= limit:
            break
    return out


def describe_source(index: str, sourcetype: str) -> str:
    st = sourcetype.lower()
    if "wineventlog:security" in st or ("windows" in st and "security" in st):
        return "Windows Security event telemetry, often used for authentication, account, and directory activity."
    if "sysmon" in st:
        return "Endpoint telemetry from Sysmon-like process, network, registry, image load, or file events."
    if "dns" in st:
        return "DNS-related query or resolver telemetry."
    if "cloudtrail" in st:
        return "AWS CloudTrail audit events."
    if "audit" in st:
        return "Audit log telemetry for administrative or security-relevant actions."
    return f"Splunk sourcetype {sourcetype} discovered in index {index}."


def describe_field(name: str) -> str:
    lower = name.lower()
    known = {
        "host": "Host that produced or is associated with the event.",
        "source": "Native Splunk source value for the event.",
        "sourcetype": "Native Splunk sourcetype value for the event.",
        "index": "Splunk index containing the event.",
        "_time": "Event timestamp as indexed by Splunk.",
        "user": "User or account associated with the event.",
        "src": "Source system or network address.",
        "src_ip": "Source IP address.",
        "dest": "Destination system or network address.",
        "dest_ip": "Destination IP address.",
        "process": "Process name or path associated with the event.",
        "commandline": "Process command line, when available.",
        "signature": "Event signature or human-readable event name.",
    }
    if lower in known:
        return known[lower]
    if "account" in lower or "user" in lower:
        return "Account or identity value inferred from field name."
    if "process" in lower or "image" in lower:
        return "Process-related value inferred from field name."
    if "service" in lower:
        return "Service-related value inferred from field name."
    if "dns" in lower or "query" in lower or "domain" in lower:
        return "DNS or domain-related value inferred from field name."
    return "Best-guess field description inferred from the field name and sample context."


def discover_fields(index: str, sourcetype: str, earliest: str, sample_limit: int, max_fields: int) -> list[dict[str, Any]]:
    search = (
        f"search index={quote(index)} sourcetype={quote(sourcetype)} "
        f"| head {sample_limit} | fieldsummary maxvals=5 | head {max_fields}"
    )
    rows = export_search(search, earliest)
    fields: list[dict[str, Any]] = []
    for row in rows:
        name = row.get("field")
        if not name:
            continue
        type_guess = infer_type(row)
        fields.append(
            {
                "name": str(name),
                "native_type": type_guess,
                "type_guess": type_guess,
                "description_guess": describe_field(str(name)),
                "description_confidence": "low" if str(name).startswith("_") else "medium",
                "presence": "unknown",
                "sample_values": sample_values(row),
                "aliases": [],
                "notes": [],
            }
        )
    return fields


def epoch_to_iso(value: Any) -> str | None:
    if value in (None, "", "0"):
        return None
    try:
        return datetime.fromtimestamp(float(value), timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    except (TypeError, ValueError, OSError):
        return None


def source_id(index: str, sourcetype: str) -> str:
    safe = f"{index}_{sourcetype}".lower()
    return "".join(ch if ch.isalnum() else "_" for ch in safe).strip("_")


def build_inventory(args: argparse.Namespace) -> dict[str, Any]:
    indexes = get_indexes(args.index, args.max_indexes)
    limitations: list[str] = []
    sources: list[dict[str, Any]] = []

    if not indexes:
        limitations.append("No non-internal indexes discovered or accessible.")

    for index in indexes:
        for st_row in get_sourcetypes(index, args.earliest, args.max_sourcetypes_per_index):
            sourcetype = st_row.get("sourcetype")
            if not sourcetype:
                continue
            fields = discover_fields(index, str(sourcetype), args.earliest, args.sample_limit, args.max_fields)
            sources.append(
                {
                    "id": source_id(index, str(sourcetype)),
                    "name": f"{index}/{sourcetype}",
                    "source_type": "sourcetype",
                    "native": {
                        "indexes": [index],
                        "sourcetypes": [str(sourcetype)],
                        "tables": [],
                        "datasets": [],
                        "event_types": [],
                    },
                    "description_guess": describe_source(index, str(sourcetype)),
                    "description_confidence": "medium",
                    "freshness": {
                        "first_seen": epoch_to_iso(st_row.get("firstTime")),
                        "last_seen": epoch_to_iso(st_row.get("lastTime")),
                    },
                    "volume": {
                        "events_per_day_guess": None,
                        "total_count_observed": int(float(st_row.get("totalCount", 0) or 0)),
                    },
                    "tags": [],
                    "fields": fields,
                }
            )
            if args.sleep:
                time.sleep(args.sleep)

    return {
        "schema_version": "0.1",
        "stack": "splunk",
        "environment": args.environment,
        "generated_at": utc_now(),
        "generated_by": "spec-detect.datasource-discover",
        "adapter": {
            "name": "splunk",
            "version": "0.1",
            "method": "script",
            "connection_profile": os.getenv("SPLUNK_PROFILE", "default"),
        },
        "discovery": {
            "time_range": f"{args.earliest} to now",
            "scope": "accessible non-internal indexes" if not args.index else "user-selected indexes",
            "limitations": limitations,
        },
        "sources": sources,
        "quality": {
            "complete": bool(sources),
            "confidence": "medium" if sources else "low",
            "needs_human_review": True,
            "notes": [
                "Field and source descriptions are inferred and should be reviewed by a human.",
                "Inventory intentionally excludes Splunk credentials and connection secrets.",
            ],
        },
    }


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--environment", required=True, help="Environment label, e.g. prod, lab, default")
    parser.add_argument("--output", help="Output inventory path")
    parser.add_argument("--env-file", default=".env", help="Path to .env file")
    parser.add_argument("--earliest", default=DEFAULT_TIME_RANGE, help="Bounded discovery time range, e.g. -24h, -7d")
    parser.add_argument("--index", action="append", default=[], help="Limit discovery to an index; repeatable")
    parser.add_argument("--max-indexes", type=int, default=25)
    parser.add_argument("--max-sourcetypes-per-index", type=int, default=25)
    parser.add_argument("--sample-limit", type=int, default=500)
    parser.add_argument("--max-fields", type=int, default=200)
    parser.add_argument("--sleep", type=float, default=0.0, help="Optional delay between sourcetype field searches")
    return parser.parse_args(argv)


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    load_dotenv(args.env_file)
    output = Path(args.output or f"data-sources/splunk/{args.environment}/inventory.yml")
    try:
        inventory = build_inventory(args)
    except SplunkError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(yaml.safe_dump(inventory, sort_keys=False, allow_unicode=True), encoding="utf-8")
    source_count = len(inventory["sources"])
    field_count = sum(len(source.get("fields", [])) for source in inventory["sources"])
    print(f"wrote {output}")
    print(f"discovered {source_count} sources and {field_count} fields")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
