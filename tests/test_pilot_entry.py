from datetime import date
from io import StringIO
from pathlib import Path
import sys

import pytest

from scripts import check_pilot_entry as entry

TODAY = date(2026, 12, 30)
DIGEST = "a" * 64
TEMPLATE = Path(__file__).resolve().parents[1] / "docs/pilot/ENTRY_TEMPLATE.csv"


def register():
    lines = TEMPLATE.read_text(encoding="utf8").splitlines()
    return lines[0] + "\n" + "".join(
        line.rstrip(",") + f",{DIGEST},lab,shop,reviewer,2026-12-30,fixture,reviewed\n"
        for line in lines[1:]
    )


def check(value):
    return entry.outstanding(StringIO(value), DIGEST, TODAY)


def test_blank_and_filled_template():
    assert set(check(TEMPLATE.read_text())) == entry.REQUIRED
    assert not check(register())


@pytest.mark.parametrize("old,new", [
    (DIGEST, "b" * 64), ("2026-12-30", "2026-12-31"), ("reviewed", "failed"),
    ("fixture", ""), ("reviewer", "TBD"), ("fixture", "=formula"),
])
def test_incomplete_review(old, new):
    header, rows = register().split("\n", 1)
    assert check(header + "\n" + rows.replace(old, new, 1)) == [("F05", "security")]


@pytest.mark.parametrize("old,new", [
    ("lab", "other"), ("shop", "other"), ("F05,security", "F07,finance"),
    ("F05", "F99"), ("gate", "other"), ("fixture", "extra,field"),
])
def test_invalid_register(old, new):
    with pytest.raises(ValueError):
        check(register().replace(old, new, 1))


def test_cli_never_grants_entry(tmp_path, monkeypatch, capsys):
    from hashlib import sha256

    archive = tmp_path / "fixture.zip"
    archive.write_bytes(b"fixture")
    record = tmp_path / "private.csv"
    monkeypatch.setattr(sys, "argv", ["check", str(archive), str(record)])
    record.write_text(register().replace(DIGEST, sha256(b"fixture").hexdigest())
                      .replace("2026-12-30", "2025-01-01"))
    assert entry.main() == 0
    archive.write_bytes(b"changed")
    assert entry.main() == 1
    record.write_text("private-value")
    assert entry.main() == 2
    output = capsys.readouterr().out
    assert output.count("HOLD") == 3
    assert "private-value" not in output and "fixture" not in output
