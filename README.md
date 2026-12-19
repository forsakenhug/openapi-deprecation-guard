# OpenAPI Deprecation Guard

Fail a CI job if a generated OpenAPI schema drops a required `deprecated: true` annotation from a field or places it only on a union branch.

```sh
python deprecation_guard.py openapi.json /components/schemas/Example/properties/old
python -m unittest -v
```

Pass one or more JSON Pointers to schemas your API explicitly marks deprecated. Exit 0 means every selected schema carries the literal annotation, 1 means at least one assertion failed, and 2 means invalid input. A deprecated branch can be intentional, so the guard does not flag branch-only annotations on unlisted fields. It never rewrites the document, follows references, or tries to infer which fields are deprecated. This is a targeted CI check, not a full OpenAPI linter.

Python 3.10+, no dependencies. Feed it your generator's JSON output. If you already run a configurable OpenAPI linter such as Spectral, a custom rule can enforce the same intent.
