"""Local, synthetic recovery exercise. Invoked by check_postgres --recovery only."""
from datetime import datetime, timezone
from hashlib import file_digest, sha256
from pathlib import Path
from time import perf_counter
import json
import os
import sys
import tarfile


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def files(root):
    check(root.is_dir() and not root.is_symlink(), "Missing media root")
    result = {}
    for path in root.rglob("*"):
        check(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)(),
              "Media links are not supported")
        if not path.is_dir():
            check(path.is_file(), "Unexpected media type")
            result[path.relative_to(root).as_posix()] = digest(path)
    return result


def compare(actual, expected):
    for key in ("tables", "sequences", "media"):
        check(actual[key] == expected[key], f"Recovery mismatch in {key}")


def snapshot(root):
    from django.db import connection

    result = {"tables": {}, "sequences": {}, "media": files(root)}
    quote = connection.ops.quote_name
    with connection.cursor() as cursor:
        cursor.execute("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        for name, in cursor.fetchall():
            # Canonical rows include the binary fields. Only hashes leave the process.
            cursor.execute(f'SELECT to_jsonb(t)::text AS row FROM public.{quote(name)} t ORDER BY 1')
            h = sha256()
            for row, in cursor:
                h.update(row.encode() + b"\n")
            result["tables"][name] = [cursor.rowcount, h.hexdigest()]
        cursor.execute("SELECT sequencename FROM pg_sequences WHERE schemaname = 'public'")
        for name, in cursor.fetchall():
            cursor.execute(f"SELECT last_value, is_called FROM public.{quote(name)}")
            result["sequences"][name] = list(cursor.fetchone())
    return result


def drill(run, env, root):
    source, destination = root / "media", root / "restored"
    source.mkdir()
    archive, dump = root / "media.tar", root / "database.dump"
    manifest = root / "manifest.json"
    env["RECOVERY_FIXTURE_ROOT"] = str(root)
    env["DJANGO_SECRET_KEY"] = os.urandom(48).hex()
    env["RECOVERY_LOGIN"] = os.urandom(24).hex()

    def stage(name):
        run(sys.executable, "manage.py", "shell", "-c",
            f"from scripts.recovery_fixture import stage; stage('{name}')")

    run(sys.executable, "manage.py", "migrate", "--noinput", "--verbosity", "0")
    run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
    stage("seed")
    cutoff = datetime.now(timezone.utc)
    start = perf_counter()
    stage("snapshot")
    run("pg_dump", "--format=custom", "--no-owner", "--no-acl", "--file", dump, "phase_one")
    with tarfile.open(archive, "x") as tar:
        tar.add(source, arcname=".")
    hashes = {p: digest(p) for p in (archive, dump, manifest)}
    backup_seconds = perf_counter() - start

    # Model a known recovery gap without destroying the source.
    stage("later")
    failure = perf_counter()
    for path, expected in hashes.items():
        check(digest(path) == expected, "Backup component changed")
    run("createdb", "phase_restore")
    run("pg_restore", "--exit-on-error", "--single-transaction", "--no-owner", "--no-acl",
        "--dbname=phase_restore", dump)
    destination.mkdir()
    with tarfile.open(archive) as tar:
        check(all(item.isfile() or item.isdir() for item in tar), "Unsupported archive member")
        tar.extractall(destination, filter="data")
    restored = perf_counter()
    env["PGDATABASE"] = "phase_restore"
    run(sys.executable, "manage.py", "migrate", "--check")
    run(sys.executable, "manage.py", "check")
    stage("verify")
    print("PASS synthetic recovery", json.dumps({
        "cutoff_utc": cutoff.isoformat(), "backup_s": round(backup_seconds, 3),
        "cutoff_age_s": round(failure - start, 3), "restore_s": round(restored - failure, 3),
        "through_validation_s": round(perf_counter() - failure, 3),
        "database_bytes": dump.stat().st_size, "media_bytes": archive.stat().st_size,
    }), flush=True)
