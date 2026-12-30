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


def test_snapshot_requires_drain_and_private_paths(tmp_path, settings, monkeypatch):
    from django.core.management import call_command
    from django.core.management.base import CommandError

    with pytest.raises(CommandError, match="drain"):
        call_command("backup_snapshot")
    media = tmp_path / "media"
    media.mkdir(mode=0o700)
    settings.MEDIA_ROOT = media
    monkeypatch.setenv("BACKUP_ROOT", str(media))
    monkeypatch.setenv("BACKUP_DOCUMENT_ROOT", str(tmp_path))
    monkeypatch.setenv("RELEASE_COMMIT", "1" * 40)
    monkeypatch.setenv("BACKUP_RECIPIENT", "partial")
    with pytest.raises(CommandError, match="fingerprint"):
        call_command("backup_snapshot", writes_paused=True)
    monkeypatch.setenv("BACKUP_RECIPIENT", "A" * 40)
    with pytest.raises(CommandError, match="Separate"):
        call_command("backup_snapshot", writes_paused=True)
    assert not list(media.iterdir())


def test_snapshot_rejects_linked_media():
    from django.core.management.base import CommandError
    from apps.subscriptions.management.commands.backup_snapshot import media_filter

    for kind in (tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE):
        item = tarfile.TarInfo("private")
        item.type = kind
        with pytest.raises(CommandError, match="Unsupported"):
            media_filter(item)


def test_scheduled_layout_cannot_supply_its_own_review_manifest(tmp_path):
    with pytest.raises(ValueError, match="layout"):
        unpack(bundle(MEMBERS), tmp_path / "out", scheduled=True)
    assert not list(tmp_path.iterdir())


def test_failed_encryption_keeps_previous_archive(tmp_path, settings, monkeypatch):
    from django.core.management import call_command
    from django.core.management.base import CommandError
    from apps.subscriptions.management.commands import backup_snapshot as backup

    for name in ("media", "private", "public"):
        (tmp_path / name).mkdir(mode=0o700)
    settings.MEDIA_ROOT = tmp_path / "media"
    settings.DEBUG = True
    target = tmp_path / "private"
    previous = target / "known-good.tar.gpg"
    previous.write_bytes(b"keep")
    monkeypatch.setenv("BACKUP_DOCUMENT_ROOT", str(tmp_path / "public"))
    monkeypatch.setenv("BACKUP_ROOT", str(target))
    monkeypatch.setenv("RELEASE_COMMIT", "1" * 40)
    monkeypatch.setenv("BACKUP_RECIPIENT", "A" * 40)
    monkeypatch.setenv("BACKUP_GNUPGHOME", "test-only")
    monkeypatch.setenv("GPG_BIN", "test-gpg")
    monkeypatch.setattr(backup, "call_command", lambda *a, **kw: None)
    calls = []

    def fake_run(argv, **kwargs):
        calls.append(argv[0])
        kwargs["stdout"].write(b"partial")
        if argv[0] == "test-gpg":
            assert "PGPASSWORD" not in kwargs["env"]
            raise OSError("private-error-marker")

    monkeypatch.setattr(backup.subprocess, "run", fake_run)
    with pytest.raises(CommandError, match="Snapshot failed") as error:
        call_command("backup_snapshot", writes_paused=True)
    assert calls == ["pg_dump", "pg_restore", "test-gpg"]
    assert "private-error-marker" not in str(error.value)
    assert list(target.iterdir()) == [previous] and previous.read_bytes() == b"keep"
