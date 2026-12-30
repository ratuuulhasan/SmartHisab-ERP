"""Local, synthetic recovery exercise. Invoked by check_postgres recovery modes only."""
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


def drill(run, env, root, *, keys=None, scheduled=False):
    source, destination = root / "media", root / "restored"
    source.mkdir()
    archive, dump = root / "media.tar", root / "database.dump"
    manifest = root / "manifest.json"
    env.pop("RECOVERY_DECRYPTED", None)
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
    if scheduled:
        check(keys is not None, "Scheduled test requires temporary keys")
        output = root / "backups"
        output.mkdir(mode=0o700)
        env["BACKUP_ROOT"] = str(output)
        public = root / "public"
        public.mkdir()
        env["BACKUP_DOCUMENT_ROOT"] = str(public)
        repo = Path(__file__).resolve().parents[1]
        with (root / "revision").open("xb") as out:
            run("git", "-c", "safe.directory=" + repo.as_posix(), "rev-parse", "HEAD", stdout=out)
        env["RELEASE_COMMIT"] = (root / "revision").read_text().strip()
        with (root / "register").open("xb") as out:
            run(sys.executable, "manage.py", "shell", "--verbosity", "0", "-c",
                "import os; from django.conf import settings; from django.core.management import call_command; "
                "settings.MEDIA_ROOT = os.path.join(os.environ['RECOVERY_FIXTURE_ROOT'], 'media'); "
                "call_command('backup_snapshot', writes_paused=True)", stdout=out)
        record = json.loads((root / "register").read_bytes())
        sealed, register = output / record["file"], record["sha256"]
        check(list(output.iterdir()) == [sealed] and digest(sealed) == register, "Snapshot register mismatch")
        components = ()
    else:
        run("pg_dump", "--format=custom", "--no-owner", "--no-acl", "--file", dump, "phase_one")
        with tarfile.open(archive, "x") as tar:
            tar.add(source, arcname=".")
        components = (archive, dump, manifest)
    if keys:
        if __package__:
            from .encrypted_recovery import MEMBERS, negative_checks, recover, seal
        else:
            from encrypted_recovery import MEMBERS, negative_checks, recover, seal
    if keys and not scheduled:
        repo = Path(__file__).resolve().parents[1]
        with (root / "revision").open("xb") as out:
            run("git", "-c", "safe.directory=" + repo.as_posix(), "rev-parse", "HEAD", stdout=out)
        with (root / "contents").open("xb") as out:
            run("pg_restore", "--list", dump, stdout=out)
        with (root / "migrations").open("xb") as out:
            run(sys.executable, "manage.py", "showmigrations", "--plan", stdout=out)
        (root / "cutoff").write_text(cutoff.isoformat(), encoding="ascii")
        components = tuple(root / name for name in MEMBERS)
        sealed, register = seal(root, keys)
    hashes = {p.name: digest(p) for p in components}
    backup_seconds = perf_counter() - start

    # Model a known recovery gap without destroying the source.
    stage("later")
    if keys:
        negative_checks(keys, sealed, register)
    failure = perf_counter()
    workspace = root
    if keys:
        workspace = root / "decrypted"
        recover(keys, sealed.read_bytes(), register, workspace, scheduled=scheduled)
        dump, archive = workspace / dump.name, workspace / archive.name
        if scheduled:
            check((workspace / "revision").read_text() == env["RELEASE_COMMIT"], "Wrong revision")
            check((workspace / "cutoff").read_text() == record["cutoff"], "Wrong cutoff")
            check("[X]" in (workspace / "migrations").read_text(), "No migration evidence")
            hashes["contents"] = digest(workspace / "contents")
        else:
            env["RECOVERY_DECRYPTED"] = "1"
    for name, expected in hashes.items():
        check(digest(workspace / name) == expected, "Backup component changed")
    if keys:
        with (root / "recovered-contents").open("xb") as out:
            run("pg_restore", "--list", dump, stdout=out)
        check(digest(root / "recovered-contents") == hashes["contents"], "Restored catalog mismatch")
        print("PASS encrypted bundle", sealed.stat().st_size, "bytes,",
              "six scheduled components" if scheduled else "all seven components verified", flush=True)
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
