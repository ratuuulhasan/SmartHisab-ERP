"""UI-31 repository evidence. Run python -m scripts.ui_inventory [--check]."""
import csv
import io
import os
from pathlib import Path
import re
import sys
from collections import Counter

from scripts.control_inventory import inventory

ROOT = Path(__file__).resolve().parents[1]
# Include form helpers not matched by the historical Phase 15 inventory.
EXTRA = re.compile(r"{{\s*[\w.]+(?:\|shop_form|\.as_(?:p|table|ul|div))\s*}}|"
                   r"<(?:details|dialog|option)\b[^>]*>|{%\s*url\s+.*?%}", re.S)


def controls():
    for path, line, kind, fragment in inventory():
        if kind not in {"if", "elif", "else", "empty", "bound-form"}:
            yield path, line, kind, fragment
    for path in sorted((ROOT / "static").rglob("*.js")):
        if "vendor" in path.parts:
            continue
        for line, source in enumerate(path.read_text(encoding="utf8").splitlines(), 1):
            for match in re.finditer(r"\.(on[a-z]+)\s*=(?!=)", source):
                yield path.relative_to(ROOT).as_posix(), line, match[1], source.strip()[:200]
    for path in sorted((ROOT / "templates").rglob("*.html")):
        source = path.read_text(encoding="utf8")
        for match in EXTRA.finditer(source):
            tag = match.group()
            kind = ("form-render" if tag.startswith("{{") else "url" if tag.startswith("{%")
                    else re.match(r"<(\w+)", tag)[1])
            yield (path.relative_to(ROOT).as_posix(), source.count("\n", 0, match.start()) + 1,
                   kind, " ".join(tag.split())[:200])


def routes(resolver, prefix="", namespace=""):
    from django.urls import URLResolver

    for entry in resolver.url_patterns:
        pattern = prefix + str(entry.pattern)
        if isinstance(entry, URLResolver):
            group = namespace + (entry.namespace + ":" if entry.namespace else "")
            yield from routes(entry, pattern, group)
        else:
            # DRF decorates function views. Prefer the specific class name to WrappedAPIView.
            view = getattr(entry.callback, "cls", None)
            handler = entry.lookup_str
            if view and getattr(view, "__name__", "") != "WrappedAPIView":
                handler = view.__module__ + "." + view.__name__
            yield "/" + pattern, namespace + entry.name if entry.name else "", handler


def write(name, header, rows):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow("'" + x if isinstance(x, str) and x.startswith(("=", "+", "-", "@"))
                        else x for x in row)
    path = ROOT / "docs" / ("UI_31_" + name + ".csv")
    if "--check" in sys.argv:
        if path.read_text(encoding="utf8") != output.getvalue():
            raise SystemExit(f"Stale evidence: {path.name}")
    else:
        path.write_text(output.getvalue(), encoding="utf8", newline="")
    print(name, len(rows))


def check_matrix():
    import ast

    with (ROOT / "docs/UI_31_FEATURES.csv").open(encoding="utf8", newline="") as source:
        matrix = list(csv.DictReader(source))
    areas = [f"{i:02d}" for i in range(1, 41)] + list("ABCDEFGHIJ")
    if [row["Check ID"] for row in matrix] != [f"{area}.{j}" for area in areas for j in (1, 2, 3)]:
        raise SystemExit("Expected three checks per area, in catalogue order")
    definitions = {}
    for row in matrix:
        status = row["UI-31 status"]
        refs = row["Evidence pointer (tests/ unless stated)"].split(" | ")
        if status not in {"Verified locally", "Partial", "Missing", "Unverified", "Excluded", "Failed"}:
            raise SystemExit(f"Unclassified check {row['Check ID']}")
        if status == "Verified locally" and refs == ["-"]:
            raise SystemExit(f"Missing evidence {row['Check ID']}")
        for ref in refs:
            if ref in {"-", "UI-30 scripts/browser_smoke.mjs"}:
                continue
            module, test = ref.split("::")
            if module not in definitions:
                tree = ast.parse((ROOT / "tests" / module).read_text(encoding="utf8"))
                definitions[module] = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
            if test not in definitions[module]:
                raise SystemExit(f"Unknown test {ref}")
    print("Feature references", len(matrix), Counter(row["UI-31 status"] for row in matrix))


def main():
    import django
    from django.apps import apps
    from django.urls import get_resolver

    # Metadata only. No credentials, fixtures, migrations or database queries.
    os.environ.update(DJANGO_SETTINGS_MODULE="config.settings.development", PGHOST="127.0.0.1",
                      PGPORT="1", PGUSER="inventory", PGDATABASE="inventory", PGPASSWORD="")
    django.setup()
    items = sorted(controls())
    write("CONTROLS", ("Source", "Line", "Kind", "Static candidate only"), items)
    print(Counter(item[2] for item in items))
    paths = list(routes(get_resolver()))
    write("ROUTES", ("Pattern", "Name", "Handler"), paths)
    if "--check" in sys.argv:
        check_matrix()
    print("API", sum(p.startswith("/api/") for p, _, _ in paths))
    names = {name for _, name, _ in paths if name}
    literal, dynamic = set(), 0
    for path, line, kind, fragment in items:
        if kind != "url":
            continue
        token = fragment.split()[2]
        if not re.fullmatch(r"""['"][\w:-]+['"]""", token):
            dynamic += 1
            continue
        if token[1:-1] not in names:
            raise SystemExit(f"Unknown route {token} at {path}:{line}")
        literal.add(token[1:-1])
    print("Distinct literal URL names", len(literal), "dynamic tags", dynamic)
    tables = sorted((model._meta.label, model._meta.db_table,
                     ", ".join(field.name for field in model._meta.local_fields))
                    for model in apps.get_models() if model.__module__.startswith("apps."))
    write("MODELS", ("Model", "Database table", "Declared local fields"), tables)


if __name__ == "__main__":
    main()
