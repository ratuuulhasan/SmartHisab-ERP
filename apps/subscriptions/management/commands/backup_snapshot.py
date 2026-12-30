"""Coordinated encrypted snapshot for a drained host. Never schedules or restores itself."""
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
from uuid import uuid4

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import connection


def require(condition, reason):
    if not condition:
        raise CommandError(reason)


def media_filter(item):
    require(item.isfile() or item.isdir(), "Unsupported private media entry.")
    return item


def snapshot():
    db = connection.settings_dict
    require(connection.vendor == "postgresql", "PostgreSQL required.")
    recipient = os.environ.get("BACKUP_RECIPIENT", "")
    revision = os.environ.get("RELEASE_COMMIT", "")
    require(re.fullmatch(r"[0-9a-fA-F]{40}|[0-9a-fA-F]{64}", recipient), "Use a full recovery fingerprint.")
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "Provide the deployment commit.")
    folder = Path(os.environ.get("BACKUP_ROOT", ""))
    media = Path(settings.MEDIA_ROOT)
    require(folder.is_absolute() and folder.is_dir() and media.is_absolute() and media.is_dir(),
            "Provide private absolute backup and media directories.")
    folder = folder.resolve()
    public = Path(os.environ.get("BACKUP_DOCUMENT_ROOT", ""))
    require(public.is_absolute() and public.is_dir(), "Provide the actual absolute document root.")
    for other in (media, settings.STATIC_ROOT, settings.BASE_DIR, public):
        other = Path(other).resolve()
        require(not (folder.is_relative_to(other) or other.is_relative_to(folder)),
                "Separate backup storage from public, application, static and private media trees.")
    require(os.name == "nt" or not folder.stat().st_mode & 0o077, "Restrict the backup directory to its owner.")
    require(all(db[k] for k in ("HOST", "NAME", "USER")), "Explicit database target required.")
    ssl = db["OPTIONS"].get("sslmode")
    require(ssl == "verify-full" or (settings.DEBUG and db["HOST"] == "127.0.0.1"),
            "Require verified PostgreSQL TLS outside local development.")
    base = {k: v for k, v in os.environ.items() if k.upper() in {
        "PATH", "HOME", "TEMP", "TMP", "APPDATA", "LOCALAPPDATA", "SYSTEMROOT", "WINDIR", "USERPROFILE"}}
    pg = dict(base, PGHOST=db["HOST"], PGPORT=str(db["PORT"] or 5432), PGUSER=db["USER"],
              PGDATABASE=db["NAME"], PGPASSWORD=db["PASSWORD"], PGSSLMODE=ssl, PGCONNECT_TIMEOUT="10")
    if db["OPTIONS"].get("sslrootcert"):
        pg["PGSSLROOTCERT"] = db["OPTIONS"]["sslrootcert"]
    home = os.environ.get("BACKUP_GNUPGHOME")
    require(home, "Provide a dedicated recovery public keyring.")
    cutoff = datetime.now(timezone.utc)
    name = f"snapshot-{cutoff:%Y%m%dT%H%M%SZ}-{uuid4().hex}.tar.gpg"
    with tempfile.TemporaryDirectory(dir=folder, prefix=".working-") as tmp:
        work = Path(tmp)

        def run(argv, env, output, source=subprocess.DEVNULL):
            with output.open("xb") as stream:
                subprocess.run(argv, env=env, stdin=source, stdout=stream, stderr=subprocess.DEVNULL,
                               check=True, timeout=3600)

        (work / "revision").write_text(revision, encoding="ascii")
        (work / "cutoff").write_text(cutoff.isoformat(), encoding="ascii")
        with (work / "migrations").open("x", encoding="utf-8") as out:
            call_command("showmigrations", "--plan", stdout=out, no_color=True)
        run(["pg_dump", "--no-password", "--format=custom", "--no-owner", "--no-acl"], pg, work / "database.dump")
        run(["pg_restore", "--list", str(work / "database.dump")], base, work / "contents")
        with tarfile.open(work / "media.tar", "x") as tar:
            tar.add(media, arcname=".", filter=media_filter)
        with tempfile.TemporaryFile(dir=work) as payload:
            with tarfile.open(fileobj=payload, mode="w") as tar:
                for member in ("database.dump", "media.tar", "contents", "migrations", "revision", "cutoff"):
                    tar.add(work / member, arcname=member, recursive=False)
            payload.seek(0)
            sealed = work / "sealed"
            run([os.environ.get("GPG_BIN", "gpg"), "--no-options", "--homedir", home, "--batch",
                 "--no-tty", "--no-autostart", "--no-auto-key-retrieve", "--disable-dirmngr",
                 "--trust-model", "always", "--recipient", recipient, "--encrypt"], base, sealed, payload)
        require(sealed.stat().st_size > 0, "Missing encrypted output.")
        sealed.chmod(0o600)
        with sealed.open("rb") as stream:
            digest = file_digest(stream, "sha256").hexdigest()
        # Link only a complete ciphertext, failing if a destination already exists.
        os.link(sealed, folder / name)
    return {"file": name, "sha256": digest, "cutoff": cutoff.isoformat(), "revision": revision}


class Command(BaseCommand):
    help = "Create a local encrypted backup after external write and job drain. No offsite verification."

    def add_arguments(self, parser):
        parser.add_argument("--writes-paused", action="store_true")

    def handle(self, *args, **options):
        require(options["writes_paused"], "Pause and drain all writers and cron before running this command.")
        try:
            result = snapshot()
        except CommandError:
            raise
        except Exception:
            raise CommandError("Snapshot failed. Check storage, database tools and public recovery key.") from None
        self.stdout.write(json.dumps(result, sort_keys=True))
