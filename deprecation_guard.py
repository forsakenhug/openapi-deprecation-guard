"""Check that selected OpenAPI schemas declare deprecation on the schema itself."""
import argparse
import json
from pathlib import Path
import re


def pointer_tokens(pointer):
    if not pointer.startswith("/") or re.search(r"~(?![01])", pointer):
        raise ValueError(f"expected a non-root JSON Pointer: {pointer!r}")
    return [part.replace("~1", "/").replace("~0", "~") for part in pointer[1:].split("/")]


def find(doc, parts):
    for part in parts:
        if isinstance(doc, dict) and part in doc:
            doc = doc[part]
        elif isinstance(doc, list) and re.fullmatch(r"0|[1-9][0-9]*", part):
            if len(part) > len(str(len(doc))):
                return None
            index = int(part)
            if index >= len(doc):
                return None
            doc = doc[index]
        else:
            return None
    return doc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", type=Path, help="OpenAPI document in JSON format")
    parser.add_argument("pointers", nargs="+", help="JSON Pointers to deprecated Schema Objects")
    args = parser.parse_args()
    try:
        targets = [(item, pointer_tokens(item)) for item in dict.fromkeys(args.pointers)]
        doc = json.loads(args.schema.read_text(encoding="utf-8-sig"))
        if not isinstance(doc, dict) or not isinstance(doc.get("openapi"), str):
            raise ValueError("expected an OpenAPI JSON document")
    except (ValueError, OSError, RecursionError) as exc:
        parser.exit(2, f"{exc}\n")
    failures = 0
    for pointer, parts in targets:
        schema = find(doc, parts)
        if not isinstance(schema, dict):
            failures += 1
            print(f"{pointer}: schema object not found")
            continue
        if schema.get("deprecated") is True:
            continue
        failures += 1
        print(f"{pointer}: expected deprecated: true directly on this schema")
        for key in ("anyOf", "oneOf", "allOf"):
            branches = schema.get(key)
            if isinstance(branches, list):
                for index, branch in enumerate(branches):
                    if isinstance(branch, dict) and branch.get("deprecated") is True:
                        print(f"  found on branch {pointer}/{key}/{index}; "
                              "this does not satisfy the whole-schema contract")
    if not failures:
        print(f"{len(targets)} schema deprecation checks passed")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
