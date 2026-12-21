"""Inventory authored templates and JS. Each match is a review candidate, not a test pass."""
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HTML = re.compile(r"<(nav|a|form|input|button|select|textarea|summary)\b[^>]*>|"
                  r"{%\s*(if|elif|else|empty)\b.*?%}|{{\s*[\w.]*form[\w.]*\s*}}", re.I | re.S)
JS = re.compile(r"\b(addEventListener|confirm|requestSubmit|fetch|createElement|showModal)\s*\(")


def inventory():
    for folder, suffix, pattern in (("templates","*.html",HTML), ("static","*.js",JS)):
        for path in sorted((ROOT/folder).rglob(suffix)):
            if "vendor" in path.parts:
                continue
            text = path.read_text(encoding="utf8")
            for match in pattern.finditer(text):
                line = text.count("\n",0,match.start()) + 1
                kind = next((v for v in match.groups() if v), "bound-form")
                fragment = match.group() if pattern is HTML else text[match.start():].splitlines()[0]
                yield path.relative_to(ROOT).as_posix(), line, kind, " ".join(fragment.split())[:200]


if __name__ == "__main__":
    rows = list(inventory())
    with (ROOT/"docs"/"CONTROL_INVENTORY.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["Source","Line","Kind","Source fragment"])
        writer.writerows(rows)
    print(len(rows), "source matches in", len(set(row[0] for row in rows)), "files")
