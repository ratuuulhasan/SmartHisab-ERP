import tarfile
from copy import deepcopy
from io import BytesIO

import pytest

from scripts.encrypted_recovery import MEMBERS, recover, unpack
from scripts.recovery_drill import compare, files


@pytest.mark.parametrize("field", ["tables", "sequences", "media"])
def test_recovery_rejects_drift(field):
    saved = {"tables": {"orders": [3, "original"]}, "sequences": {"orders_id_seq": [4, True]},
             "media": {"owner/a": "original"}}
    copy = deepcopy(saved)
    compare(copy, saved)
    copy[field].clear()
    with pytest.raises(RuntimeError, match=field):
        compare(copy, saved)


@pytest.mark.parametrize("change", ["changed", "missing", "extra", "renamed"])
def test_recovery_private_tree(tmp_path, change):
    root = tmp_path / "private"
    with pytest.raises(RuntimeError, match="root"):
        files(root)
    root.mkdir()
    (root / "other").mkdir()
    path = root / "proof"
    path.write_bytes(b"sample")
    (root / "other" / "proof").write_bytes(b"second")
    saved = {"tables": {}, "sequences": {}, "media": files(root)}
    assert set(saved["media"]) == {"proof", "other/proof"}
    if change == "changed":
        path.write_bytes(b"change")
    elif change == "missing":
        path.unlink()
    elif change == "extra":
        (root / "extra").write_bytes(b"sample")
    else:
        path.rename(root / "moved")
    with pytest.raises(RuntimeError, match="media"):
        compare({**saved, "media": files(root)}, saved)


def bundle(names, link=False):
    data = BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        for name in names:
            info = tarfile.TarInfo(name)
            if link and name == "media.tar":
                info.type = tarfile.SYMTYPE
                info.linkname = "database.dump"
            archive.addfile(info)
    return data.getvalue()


@pytest.mark.parametrize("names,link", [
    (MEMBERS[:-1], False),
    ((*MEMBERS, "extra"), False),
    ((*MEMBERS[:-1], "../cutoff"), False),
    ((*MEMBERS[:-1], MEMBERS[0]), False),
    (MEMBERS, True),
])
def test_encrypted_layout_rejected_before_writes(tmp_path, names, link):
    with pytest.raises(ValueError, match="layout"):
        unpack(bundle(names, link), tmp_path / "out")
    assert not list(tmp_path.iterdir())


def test_bundle_never_overwrites_existing_target(tmp_path):
    existing = tmp_path / "database.dump"
    existing.write_bytes(b"preserve")
    with pytest.raises(FileExistsError):
        unpack(bundle(MEMBERS), tmp_path)
    assert existing.read_bytes() == b"preserve"


def test_encrypted_digest_precedes_decryption(tmp_path):
    def unexpected(*args, **kwargs):
        pytest.fail("Decryption attempted before checksum validation")

    with pytest.raises(ValueError, match="checksum"):
        recover((unexpected, None), b"incomplete", "0" * 64, tmp_path / "out")
    assert not list(tmp_path.iterdir())
