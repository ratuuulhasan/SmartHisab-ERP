"""Offline completeness check only. Never enrolls a customer or approves a release."""
import argparse
import csv
from datetime import date
from hashlib import file_digest
from pathlib import Path
import re

FIELDS = "gate role sha256 environment store reviewer reviewed_on evidence decision".split()
CHECKS = {
    "F05": ("security",), "F07": ("finance",), "F01": ("operations", "legal"),
    "F03": ("operations",), "F02": ("finance",), "F11": ("operations",),
    "F09": ("finance",), "F10": ("operations",), "F13": ("qa",), "F14": ("qa",),
    "F08": ("product",), "F12": ("product",),
    "F15": ("security", "finance", "operations", "release"), "STORE": ("owner", "release"),
}
REQUIRED = {(gate, role) for gate, roles in CHECKS.items() for role in roles}


def reference(value):
    return (re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{1,63}", value)
            and value.lower() not in {"na", "none", "pending", "unknown", "tbd"})


def outstanding(stream, digest, today):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != FIELDS:
        raise ValueError
    seen, recorded, contexts = set(), set(), set()
    for row in reader:
        pair = row["gate"], row["role"]
        if None in row or None in row.values() or pair not in REQUIRED or pair in seen:
            raise ValueError
        seen.add(pair)
        if not all(reference(row[k]) for k in ("environment", "store", "reviewer", "evidence")):
            continue
        contexts.add((row["environment"], row["store"]))
        if row["sha256"] != digest or row["decision"] != "reviewed":
            continue
        reviewed = date.fromisoformat(row["reviewed_on"])
        if reviewed.isoformat() == row["reviewed_on"] and reviewed <= today:
            recorded.add(pair)
    if len(contexts) > 1:
        raise ValueError
    return sorted(REQUIRED - recorded)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("register", type=Path)
    args = parser.parse_args()
    try:
        with args.archive.open("rb") as source:
            digest = file_digest(source, "sha256").hexdigest()
        with args.register.open(encoding="utf-8-sig", newline="") as stream:
            missing = outstanding(stream, digest, date.today())
    except (ValueError, OSError, csv.Error):
        print("HOLD. Check inputs, duplicate rows, context and dates privately.")
        return 2
    if missing:
        print(f"HOLD. {len(missing)} outstanding review references.")
        for gate, role in missing:
            print(gate, role)
        return 1
    print("HOLD. References present. Verify evidence, decisions and written authorization manually.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
