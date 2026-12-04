"""Migrate and test a fresh, loopback-only PostgreSQL cluster with local PostgreSQL tools."""
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix="smarthisab-pg-") as temp:
        data = Path(temp) / "data"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = str(sock.getsockname()[1])
        env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=port, PGUSER="cluster_owner",
                   PGDATABASE="postgres", PGPASSWORD=secrets.token_urlsafe(36),
                   DJANGO_SETTINGS_MODULE="config.settings.development")

        def run(*args, **kwargs):
            subprocess.run(args, check=True, cwd=ROOT, env=env, **kwargs)

        pwfile = Path(temp) / "initial-password"
        pwfile.write_text(env["PGPASSWORD"], encoding="ascii")
        run("initdb", "-D", data, "-U", env["PGUSER"], "--auth=scram-sha-256",
            "--encoding=UTF8", "--locale=C", f"--pwfile={pwfile}")
        pwfile.unlink()
        run("pg_ctl", "-D", data, "-l", Path(temp) / "postgres.log", "-w", "-o",
            f"-h 127.0.0.1 -p {port}", "start")
        try:
            password = secrets.token_hex(32)
            run("psql", "-X", "-v", "ON_ERROR_STOP=1", input=
                f"CREATE ROLE phase_one LOGIN CREATEDB PASSWORD '{password}';", text=True)
            run("createdb", "-O", "phase_one", "phase_one")
            env.update(PGDATABASE="phase_one", PGUSER="phase_one", PGPASSWORD=password)
            run("psql", "-X", "-c", "SELECT current_user, current_database(), version()")
            run(sys.executable, "manage.py", "migrate", "--noinput")
            run(sys.executable, "manage.py", "migrate", "--check")
            run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
            run(sys.executable, "-m", "pytest", "-q")
        finally:
            run("pg_ctl", "-D", data, "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    main()
