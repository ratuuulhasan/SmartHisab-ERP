"""Read-only post-migration checks for an isolated, operator-approved staging account."""
import argparse
import os
from pathlib import Path
import sys


class GateError(Exception):
    pass


def require(ok, message):
    if not ok:
        raise GateError(message)


def check_assets(root):
    """Compare the dedicated staging static root to collectstatic's first-match inputs."""
    from django.apps import apps
    from django.contrib.staticfiles.finders import get_finders

    expected = {}
    ignored = list(apps.get_app_config("staticfiles").ignore_patterns)
    for finder in get_finders():
        for name, storage in finder.list(ignored):
            relative = Path(getattr(storage, "prefix", None) or "") / name
            expected.setdefault(relative, Path(storage.path(name)))

    required = {"website.css", "website.js", "pos.css", "pos.js", "theme-init.js",
                "vendor/chartjs/chart.umd.min.js"}
    require(all(Path(name) in expected for name in required), "Incomplete static sources.")
    pending = [root]
    while pending:
        for entry in pending.pop().iterdir():
            require(not entry.is_symlink() and not entry.is_junction(), "Linked collected assets.")
            if entry.is_dir():
                pending.append(entry)
                continue
            source = expected.pop(entry.relative_to(root), None)
            require(source is not None and entry.is_file(), "Unexpected collected assets.")
            require(entry.stat().st_size == source.stat().st_size and entry.read_bytes() == source.read_bytes(),
                    "Stale collected assets.")
    require(not expected, "Missing collected assets.")


def check(args):
    require(os.environ.get("DJANGO_SETTINGS_MODULE") == "config.settings.production",
            "Choose production settings explicitly.")
    from passenger_wsgi import application
    from django.conf import settings
    from django.db import connection, transaction
    from django.db.migrations.executor import MigrationExecutor
    from django.test import Client

    require(callable(application) and not settings.DEBUG and settings.SECURE_SSL_REDIRECT
            and settings.SESSION_COOKIE_SECURE and settings.CSRF_COOKIE_SECURE, "Passenger or HTTPS settings.")
    require(settings.ALLOWED_HOSTS == [args.host] and settings.PUBLIC_ORIGIN == "https://" + args.host,
            "Staging host mismatch.")
    require(settings.EMAIL_HOST == args.mail_sink and settings.EMAIL_USE_TLS, "Mail sink mismatch.")
    require(settings.REQUIRE_VERIFIED_TRIAL and settings.REQUIRE_ENROLLMENT_APPROVAL
            and not settings.ENROLLMENT_APPROVAL and not any(settings.BKASH_SANDBOX_SECRETS)
            and not settings.ENABLE_PROVIDER_SIMULATIONS and not settings.SUBSCRIPTION_SANDBOX_BUSINESS
            and not settings.SUBSCRIPTION_SANDBOX_ORIGIN
            and not any(any(values) for values in settings.SUBSCRIPTION_SANDBOX_SECRETS.values())
            and settings.ENGAGEMENT_EMAIL_ADAPTER == settings.ENGAGEMENT_SMS_ADAPTER == "mock"
            and not settings.SIGNUP_SMS_ADAPTER, "Close registration and remove delivery and provider connections.")
    db = settings.DATABASES["default"]
    require(connection.vendor == "postgresql" and db["NAME"] == args.database and db["HOST"] == args.pg_host
            and db["OPTIONS"]["sslmode"] == "verify-full", "PostgreSQL target or TLS policy mismatch.")
    root = args.document_root
    require(root.is_absolute() and root.is_dir(), "Provide the actual staging document root.")
    root = root.resolve()
    for folder in (settings.BASE_DIR, settings.MEDIA_ROOT, settings.STATIC_ROOT):
        require(folder.is_dir() and not folder.is_relative_to(root) and not root.is_relative_to(folder),
                "Use dedicated release, private and collected directories outside the document root.")
    require(os.access(settings.MEDIA_ROOT, os.W_OK), "Runtime cannot write private media.")
    check_assets(settings.STATIC_ROOT)
    print("PASS private staging configuration and complete collected asset comparison")

    with transaction.atomic(), connection.cursor() as cur:
        cur.execute("SET TRANSACTION READ ONLY")
        cur.execute("""
            SELECT current_database(), s.ssl, s.version, r.rolsuper, r.rolcreatedb, r.rolcreaterole,
                   r.rolbypassrls, r.rolreplication, has_schema_privilege(current_schema(), 'CREATE'),
                   has_database_privilege(current_database(), 'CREATE')
            FROM pg_stat_ssl s JOIN pg_roles r ON r.rolname = current_user
            WHERE s.pid = pg_backend_pid()
        """)
        row = cur.fetchone()
        require(row and row[0] == args.database and row[1] and row[2] in ("TLSv1.2", "TLSv1.3"),
                "Database identity or encrypted session check failed.")
        require(not any(row[3:]), "Use a restricted runtime role without DDL or administrative privileges.")
        cur.execute("""
            SELECT count(*), bool_and(
                NOT pg_has_role(c.relowner, 'USAGE') AND
                CASE WHEN c.relkind='S' THEN has_sequence_privilege(c.oid, 'USAGE')
                     ELSE has_table_privilege(c.oid, 'SELECT') END)
            FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
            WHERE n.nspname=current_schema() AND c.relkind IN ('r','p','S')
        """)
        count, permitted = cur.fetchone()
        require(count and permitted, "Check runtime table and sequence access and ownership.")
        cur.execute("""
            SELECT has_table_privilege('django_migrations', 'INSERT,UPDATE,DELETE,TRUNCATE'),
                   has_table_privilege('django_session','INSERT'),
                   has_table_privilege('django_session','UPDATE'),
                   has_table_privilege('django_session','DELETE')
        """)
        history_write, *session_grants = cur.fetchone()
        require(not history_write and all(session_grants), "Check migration history and session privileges.")
        executor = MigrationExecutor(connection)
        executor.loader.check_consistent_history(connection)
        require(not executor.migration_plan(executor.loader.graph.leaf_nodes()), "Pending migrations.")
        cur.execute("SELECT count(*) FROM pg_index WHERE NOT indisvalid AND indrelid IN "
                    "(SELECT oid FROM pg_class WHERE relnamespace=current_schema()::regnamespace)")
        require(cur.fetchone()[0] == 0, "Invalid database index.")
        print(f"PASS PostgreSQL {row[2]}, runtime role baseline, migration history and valid indexes")
        client = Client(HTTP_HOST=args.host)
        redirect = client.get("/robots.txt")
        require(redirect.status_code == 301 and redirect.url == settings.PUBLIC_ORIGIN + "/robots.txt",
                "Missing or incorrect HTTPS redirect.")
        response = client.get("/robots.txt", secure=True)
        require(response.status_code == 200 and (settings.PUBLIC_ORIGIN + "/sitemap.xml").encode() in response.content,
                "Check canonical origin.")
        require(response.get("Strict-Transport-Security", "").split(";")[0] == f"max-age={settings.SECURE_HSTS_SECONDS}"
                and settings.SECURE_HSTS_SECONDS > 0, "Missing HTTPS transport policy.")
        for url in ("/app/", "/platform/"):
            response = client.get(url, secure=True)
            require(response.status_code == 302 and "noindex" in response.get("X-Robots-Tag", "")
                    and "no-store" in response.get("Cache-Control", ""), "Check anonymous private route.")
    print("PASS in-process routing. Verify actual cPanel access restrictions, TLS, aliases and cron separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("host", "database", "pg-host", "mail-sink"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--document-root", type=Path, required=True)
    try:
        check(parser.parse_args())
    except GateError as exc:
        sys.exit(f"BLOCKED {exc}")
    except Exception as exc:
        sys.exit(f"BLOCKED {type(exc).__name__}. Check private host configuration and service logs.")
