"""Local only. Exercise an extracted staging tree using a temporary TLS PostgreSQL cluster."""
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile


def rehearse(root, tmp):
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "PATH", "SYSTEMROOT", "COMSPEC", "PATHEXT", "TEMP", "TMP", "USERPROFILE", "HOME",
        "APPDATA", "LOCALAPPDATA", "SYSTEMDRIVE", "WINDIR", "LANG", "LC_ALL"}}
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = str(sock.getsockname()[1])
    env.update(PGHOST="127.0.0.1", PGPORT=port, PGUSER="cluster_owner",
               PGDATABASE="postgres", PGPASSWORD=secrets.token_urlsafe(36),
               PGSSLMODE="verify-full", PGSSLROOTCERT=str(tmp / "server.crt"),
               DJANGO_SETTINGS_MODULE="config.settings.production",
               DJANGO_SECRET_KEY=secrets.token_urlsafe(64), MFA_MASTER_KEY=secrets.token_urlsafe(64),
               DJANGO_ALLOWED_HOSTS="staging.invalid", EMAIL_HOST="sink.invalid",
               DEFAULT_FROM_EMAIL="test@staging.invalid",
               DJANGO_STATIC_ROOT=str(tmp / "assets"), DJANGO_PRIVATE_MEDIA_ROOT=str(tmp / "private"))
    for name in ("private", "public_html"):
        (tmp / name).mkdir(mode=0o700)

    def run(*args, cwd=tmp, env_override=None, **kwargs):
        return subprocess.run(args, env={**env, **(env_override or {})}, cwd=cwd, check=True, text=True, **kwargs)

    def manage(*args):
        run(sys.executable, "manage.py", *args, cwd=root)

    def verify(expected=None, **overrides):
        result = subprocess.run([sys.executable, "-m", "scripts.check_staging",
            "--host", "staging.invalid", "--database", "stage_test", "--pg-host", "127.0.0.1",
            "--mail-sink", "sink.invalid", "--document-root", str(tmp / "public_html")],
            env={**env, **overrides}, cwd=root, capture_output=True, text=True)
        if expected:
            if result.returncode == 0 or expected not in result.stderr:
                raise RuntimeError("Expected rejection missing for " + expected)
            print("PASS rejected", expected, flush=True)
        else:
            print(result.stdout, flush=True)
            if result.returncode:
                raise RuntimeError(result.stderr)

    (tmp / "tls.cnf").write_text(
        "[req]\ndistinguished_name=dn\nprompt=no\nx509_extensions=ext\n"
        "[dn]\nCN=127.0.0.1\n[ext]\nsubjectAltName=IP:127.0.0.1\nbasicConstraints=CA:TRUE\n",
        encoding="ascii")
    run(os.environ.get("OPENSSL_BIN", "openssl"), "req", "-x509", "-newkey", "rsa:2048",
        "-nodes", "-keyout", "server.key", "-out", "server.crt", "-days", "1", "-config", "tls.cnf")
    (tmp / "server.key").chmod(0o600)
    initial = tmp / "initial"
    initial.write_text(env["PGPASSWORD"], encoding="ascii")
    data = tmp / "pg"
    run("initdb", "-D", data, "-U", env["PGUSER"], "--auth=scram-sha-256",
        "--encoding=UTF8", "--locale=C", f"--pwfile={initial}")
    initial.unlink()
    with (data / "postgresql.conf").open("a", encoding="ascii") as conf:
        conf.write("\nssl=on\nssl_cert_file='../server.crt'\nssl_key_file='../server.key'\n")
    run("pg_ctl", "-D", data, "-l", tmp / "server.log", "-w", "-o", f"-h 127.0.0.1 -p {port}", "start")
    try:
        migration, runtime = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        run("psql", "-X", "-v", "ON_ERROR_STOP=1", input=
            f"CREATE ROLE migrator LOGIN PASSWORD '{migration}';\n"
            f"CREATE ROLE runtime LOGIN PASSWORD '{runtime}';\n"
            "CREATE DATABASE stage_test OWNER migrator;\n", stderr=subprocess.PIPE)
        env.update(PGDATABASE="stage_test", PGUSER="migrator", PGPASSWORD=migration)
        wrong_name = subprocess.run(["psql", "-X", "-w", "-c", "SELECT 1"], cwd=tmp, capture_output=True,
            env={**env, "PGHOSTADDR":"127.0.0.1", "PGHOST":"wrong.invalid", "LC_ALL":"C"}, text=True)
        if not wrong_name.returncode or "does not match" not in wrong_name.stderr:
            raise RuntimeError("Expected PostgreSQL hostname verification failure")
        print("PASS rejected incorrect certificate hostname", flush=True)
        manage("check", "--deploy")
        manage("migrate", "--noinput", "--verbosity", "0")
        manage("collectstatic", "--noinput")
        run("psql", "-X", "-v", "ON_ERROR_STOP=1", input="""
            REVOKE CREATE ON SCHEMA public FROM PUBLIC;
            GRANT USAGE ON SCHEMA public TO runtime;
            GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO runtime;
            GRANT USAGE ON ALL SEQUENCES IN SCHEMA public TO runtime;
        """)
        env.update(PGUSER="runtime", PGPASSWORD=runtime)
        verify("migration history and session privileges")
        run("psql", "-X", "-v", "ON_ERROR_STOP=1", "-c",
            "REVOKE INSERT, UPDATE, DELETE ON django_migrations FROM runtime",
            env_override={"PGUSER":"migrator", "PGPASSWORD":migration})
        verify("Staging host mismatch", DJANGO_ALLOWED_HOSTS="other.invalid")
        verify("Mail sink mismatch", EMAIL_HOST="unexpected.invalid")
        verify("PostgreSQL target", PGDATABASE="unexpected")
        verify("Close registration", DJANGO_ENROLLMENT_APPROVAL="unexpected")
        verify("remove delivery and provider connections", BKASH_SANDBOX_APP_KEY="fixture-only")
        verify("dedicated release", DJANGO_PRIVATE_MEDIA_ROOT=str(tmp / "public_html"))
        verify("restricted runtime role", PGUSER="migrator", PGPASSWORD=migration)
        # Break only copies of this rehearsal's temporary assets.
        assets = tmp / "assets"
        stale = shutil.copytree(assets, tmp / "stale")
        script = stale / "theme-init.js"
        script.write_bytes(b" " * script.stat().st_size)
        verify("Stale collected assets", DJANGO_STATIC_ROOT=str(stale))
        missing = shutil.copytree(assets, tmp / "missing", ignore=shutil.ignore_patterns("theme-init.js"))
        verify("Missing collected assets", DJANGO_STATIC_ROOT=str(missing))
        extra = shutil.copytree(assets, tmp / "extra")
        (extra / "unexpected.txt").write_text("synthetic", encoding="ascii")
        verify("Unexpected collected assets", DJANGO_STATIC_ROOT=str(extra))
        verify()
        manage("migrate", "--check")
        # Only on this empty, isolated cluster with mock delivery. check_staging stays read-only.
        for job in (
            "schedule_subscription_expiry --limit 200",
            "schedule_subscription_renewals --limit 200",
            "schedule_expenses",
            "job_health --record",
            "run_engagement_jobs --limit 100",
            "run_integration_jobs --refresh --limit 100",
            "expire_signups",
            "expire_demos",
            "send_subscription_reminders --limit 50",
            "clearsessions",
        ):
            manage(*job.split())
            print("PASS runtime cron", job, flush=True)
        manage("shell", "-c",
               "from apps.subscriptions.models import HealthSample\n"
               "if not HealthSample.objects.filter(kind='monitor', count=0).exists():\n"
               "    raise RuntimeError('Missing clean monitoring sample')\n"
               "print('PASS recorded empty-queue monitoring heartbeat')")

        run("psql", "-X", "-v", "ON_ERROR_STOP=1", input="""
            BEGIN;
            INSERT INTO django_session (session_key, session_data, expire_date)
                VALUES ('stage-test', 'synthetic', now());
            UPDATE django_session SET expire_date=now() WHERE session_key='stage-test';
            DELETE FROM django_session WHERE session_key='stage-test';
            ROLLBACK;
        """)
        print("PASS runtime session writes in a rolled-back transaction", flush=True)
        print("PASS isolated TLS rehearsal with separate database roles", flush=True)
    finally:
        run("pg_ctl", "-D", data, "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="smarthisab-stage-") as directory:
        rehearse(Path.cwd(), Path(directory))
