#!/usr/bin/env python3
"""Validate the central xfetch layer routing catalog."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.json"

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")
SEMVER_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$")

BUILTINS = {
    "plugin", "extension", "command", "layer", "run", "theme", "logo",
    "effects", "addon", "wasm", "update", "doctor", "modules", "config",
    "completions", "man", "schema", "paths", "env", "build-info",
    "self-uninstall",
}

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def is_https(value: object) -> bool:
    return isinstance(value, str) and value.startswith("https://")


def validate_route(route: object, index: int) -> None:
    if not isinstance(route, dict):
        fail(f"routes[{index}] must be an object")
        return
    category = route.get("category")
    require(isinstance(category, str) and bool(category), f"routes[{index}].category is required")
    if isinstance(category, str):
        require(
            NAME_RE.match(category) is not None,
            f"routes[{index}].category '{category}' must be lowercase kebab-case",
        )
    require(is_https(route.get("repo")), f"routes[{index}].repo must be an https URL")
    require(is_https(route.get("index")), f"routes[{index}].index must be an https URL")
    priority = route.get("priority")
    if priority is not None:
        require(isinstance(priority, int) and priority >= 0, f"routes[{index}].priority must be a non-negative integer")


def validate_entry(entry: object, index: int, routes: dict[str, dict]) -> None:
    if not isinstance(entry, dict):
        fail(f"entries[{index}] must be an object")
        return
    name = entry.get("name")
    require(isinstance(name, str) and bool(name), f"entries[{index}].name is required")
    if isinstance(name, str):
        require(NAME_RE.match(name) is not None, f"entries[{index}].name '{name}' is not safe")
        require(name not in BUILTINS, f"entries[{index}].name '{name}' collides with a built-in command")
    require(isinstance(entry.get("description"), str) and bool(entry.get("description")), f"entries[{index}].description is required")
    version = entry.get("version")
    require(isinstance(version, str) and SEMVER_RE.match(version) is not None, f"entries[{index}].version must be semver")
    require(entry.get("kind") == "layer", f"entries[{index}].kind must be 'layer'")
    require(entry.get("runtime") in {"native", "wasm"}, f"entries[{index}].runtime must be 'native' or 'wasm'")
    require(isinstance(entry.get("path"), str) and bool(entry.get("path")), f"entries[{index}].path is required")
    require(isinstance(entry.get("install"), str) and bool(entry.get("install")), f"entries[{index}].install is required")
    sdk = entry.get("sdk_version")
    if sdk is not None:
        require(isinstance(sdk, str) and SEMVER_RE.match(sdk) is not None, f"entries[{index}].sdk_version must be semver")
    minimum = entry.get("min_xfetch_version")
    if minimum is not None:
        require(
            isinstance(minimum, str) and SEMVER_RE.match(minimum.lstrip("v")) is not None,
            f"entries[{index}].min_xfetch_version must be semver",
        )
    category = entry.get("category")
    if category is not None:
        require(category in routes, f"entries[{index}].category '{category}' has no route")
        if category in routes and entry.get("repo") is not None:
            require(entry.get("repo") == routes[category]["repo"], f"entries[{index}].repo must match the route repo")
    repo = entry.get("repo")
    if repo is not None:
        require(is_https(repo), f"entries[{index}].repo must be an https URL")


def main() -> int:
    if not INDEX.is_file():
        print(f"missing {INDEX}", file=sys.stderr)
        return 1
    try:
        catalog = json.loads(INDEX.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        print(f"invalid JSON in {INDEX}: {error}", file=sys.stderr)
        return 1
    if not isinstance(catalog, dict):
        print("catalog must be a JSON object", file=sys.stderr)
        return 1

    require(catalog.get("schema_version") == 1, "schema_version must be 1")
    version = catalog.get("catalog_version")
    require(isinstance(version, str) and bool(version), "catalog_version is required")

    routes = catalog.get("routes")
    require(isinstance(routes, list), "routes must be an array")
    if not isinstance(routes, list):
        report()
        return 1
    require(bool(routes), "routes must not be empty")
    if routes:
        first = routes[0]
        require(
            isinstance(first, dict) and first.get("category") == "dev",
            "the first route must be 'dev'",
        )
    seen_categories: set[str] = set()
    route_by_category: dict[str, dict] = {}
    last_priority = -1
    for index, route in enumerate(routes):
        validate_route(route, index)
        if not isinstance(route, dict):
            continue
        category = route.get("category")
        if isinstance(category, str):
            require(category not in seen_categories, f"duplicate route category '{category}'")
            seen_categories.add(category)
            route_by_category[category] = route
        priority = route.get("priority")
        if isinstance(priority, int):
            require(priority >= last_priority, f"routes[{index}].priority is out of order")
            last_priority = priority

    default_category = catalog.get("default_category")
    if routes and isinstance(routes[0], dict):
        require(
            default_category == routes[0].get("category"),
            "default_category must match the first route",
        )

    entries = catalog.get("entries", [])
    require(isinstance(entries, list), "entries must be an array")
    if isinstance(entries, list):
        seen_names: set[str] = set()
        for index, entry in enumerate(entries):
            validate_entry(entry, index, route_by_category)
            if isinstance(entry, dict) and isinstance(entry.get("name"), str):
                name = entry["name"]
                require(name not in seen_names, f"duplicate entry name '{name}'")
                seen_names.add(name)

    return report()


def report() -> int:
    if errors:
        print(f"catalog validation failed with {len(errors)} error(s):", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1
    print(f"catalog ok: {INDEX.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
