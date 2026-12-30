from io import BytesIO
from zipfile import ZipFile

import pytest

from scripts.check_commercial_package import ASSETS, NOTICES, ROOT, verify


@pytest.fixture
def files():
    return {
        name: (ROOT / name).read_bytes() if name.endswith(".ttf")
        else (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
        for name in (*ASSETS, *NOTICES, "requirements.txt", "docs/THIRD_PARTY.md")
    }


def check(files):
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    with ZipFile(buffer) as archive:
        return verify(archive)


def test_commercial_source_inventory(files):
    pins, installed = check(files)
    assert pins >= installed > 0


@pytest.mark.parametrize("name", ASSETS[:2])
def test_archive_conversion_changes_distributed_digest(files, name):
    files[name] = files[name].replace(b"\n", b"\r\n")
    with pytest.raises(ValueError, match="Unrecorded digest"):
        check(files)


@pytest.mark.parametrize("name", NOTICES)
def test_blank_notice_rejected(files, name):
    files[name] = b""
    with pytest.raises(ValueError, match="Missing or changed file"):
        check(files)
