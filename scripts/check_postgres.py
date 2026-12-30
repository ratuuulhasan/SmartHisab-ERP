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
                   PGDATABASE="postgres", MFA_MASTER_KEY=secrets.token_urlsafe(64), PGPASSWORD=secrets.token_urlsafe(36),
                   DJANGO_SETTINGS_MODULE="config.settings.development")

        if any(flag in sys.argv for flag in ("--recovery", "--encrypted-recovery", "--snapshot-recovery", "--workforce-review", "--export-review", "--access-review", "--finance-review", "--performance", "--hot-paths", "--api-review", "--deployment-review", "--billing-review", "--browser", "--owner-session", "--navigation-ui", "--device-ui", "--audit")):
            # A libpq service profile or host address must not redirect the disposable drill.
            for key in ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE", "PGOPTIONS"):
                env.pop(key, None)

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
            if "--owner-session" in sys.argv:
                name = "owner_session_" + secrets.token_hex(8)
                run("createdb", "-O", "phase_one", name)
                env.update(PGDATABASE=name, DJANGO_SECRET_KEY=secrets.token_urlsafe(48))
                run(sys.executable, "-c", "from scripts.check_browser import main; main(manual=True)")
                return
            scheduled = "--snapshot-recovery" in sys.argv
            if "--recovery" in sys.argv or "--encrypted-recovery" in sys.argv or scheduled:
                if __package__:
                    from .recovery_drill import drill
                else:
                    from recovery_drill import drill
                if "--encrypted-recovery" in sys.argv or scheduled:
                    if __package__:
                        from .encrypted_recovery import test_keys
                    else:
                        from encrypted_recovery import test_keys
                    with test_keys(env if scheduled else None) as keys:
                        drill(run, env, Path(temp), keys=keys, scheduled=scheduled)
                else:
                    drill(run, env, Path(temp))
                env["PGDATABASE"] = "phase_one"
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_recovery_drill.py",
                    "tests/test_release_gates.py::test_portable_data_is_scoped_and_media_matches",
                    "tests/test_platform_health.py::test_recovery_reports_and_staleness")
                return
            if "--stock-losses" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_stock_losses.py",
                    "tests/test_corrections.py", "tests/test_industry.py", "tests/test_operational_reports.py",
                    "tests/test_warehouse_access.py", "tests/test_accounting_controls.py", "tests/test_language_ui.py")
                return
            if "--shop-wallets" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_shop_wallets.py",
                    "tests/test_pos.py", "tests/test_corrections.py", "tests/test_accounting.py",
                    "tests/test_accounting_controls.py", "tests/test_recurring.py",
                    "tests/test_money_ui.py", "tests/test_release_gates.py::test_portable_data_is_scoped_and_media_matches")
                return
            if "--monitoring" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short",
                    "tests/test_monitoring.py", "tests/test_platform_health.py", "tests/test_operational_reports.py",
                    "tests/test_maintenance.py", "tests/test_contracts.py", "tests/test_integrations.py",
                    "tests/test_engagement.py", "tests/test_recurring.py", "tests/test_subscription_sandbox.py",
                    "tests/test_subscription_portal.py")
                return
            if "--maintenance" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short",
                    "tests/test_maintenance.py", "tests/test_platform_workflows.py", "tests/test_bkash.py",
                    "tests/test_integrations.py", "tests/test_engagement.py",
                    "tests/test_recurring.py", "tests/test_subscription_sandbox.py",
                    "tests/test_subscription_portal.py::test_maintenance_and_expired_read_policy",
                    "tests/test_signup.py", "tests/test_acquisition.py::test_demo_denies_signed_in_and_maintenance")
                return
            if "--ui33" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_engagement.py",
                    "tests/test_overview.py", "tests/test_operational_reports.py")
                return
            if "--wallets" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_bkash.py",
                    "tests/test_subscription_sandbox.py", "tests/test_manual_checkout.py")
                return
            if "--health" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_platform_health.py",
                    "tests/test_operational_reports.py", "tests/test_subscriptions.py")
                return
            if "--recurring" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_recurring.py")
                return
            if "--purchase-regression" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "--tb=short",
                    "tests/test_purchase_vat.py", "tests/test_trading.py", "tests/test_purchases_ui.py",
                    "tests/test_corrections.py", "tests/test_accounting.py", "tests/test_accounting_controls.py",
                    "tests/test_reporting.py", "tests/test_operational_reports.py", "tests/test_business_simulation.py")
                return
            if "--purchase-vat" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_purchase_vat.py")
                return
            if "--feature-audit" in sys.argv:
                from collections import Counter
                from xml.etree import ElementTree

                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "manage.py", "migrate", "--noinput", "--verbosity", "0")
                run(sys.executable, "manage.py", "migrate", "--check")
                report = Path(temp) / "results.xml"
                try:
                    suites = sorted((ROOT / "tests").glob("test_*.py"))
                    run(sys.executable, "-m", "pytest", "-qs", "--tb=short", "--junitxml", report,
                        *suites, "tests/phase22_acceptance.py")
                finally:
                    # Only aggregate outcomes leave the disposable database directory.
                    if report.is_file():
                        outcomes = Counter()
                        for case in ElementTree.parse(report).iter("testcase"):
                            status = next((node.tag for node in case
                                           if node.tag in {"error", "failure", "skipped"}), "passed")
                            module = case.get("classname", "collection").removeprefix("tests.").split(".")[0]
                            outcomes[module, status] += 1
                        for (module, status), count in sorted(outcomes.items()):
                            print("FEATURE_TEST", module, status, count)
                return
            if "--feature-recheck" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "--tb=short",
                    "tests/test_manual_checkout.py", "tests/test_phase14_release.py",
                    "tests/test_website.py", "tests/test_cms.py", "tests/test_acquisition.py",
                    "tests/test_mfa.py")
                return
            if "--regression" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_phase22_regression.py")
                return
            if "--accounting" in sys.argv:
                # Exercise the reversible guards only on this disposable database.
                for target in ("0003", "0002", "0003"):
                    run(sys.executable, "manage.py", "migrate", "accounting", target, "--noinput")
                print("PASS accounting 0003 migration round trip", flush=True)
                run(sys.executable, "-m", "pytest", "-q", "tests/test_accounting_controls.py",
                    "tests/test_accounting.py", "tests/test_variance_review.py")
                return
            if "--mfa" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_mfa.py", "tests/test_identity.py", "tests/test_contracts.py",
                    "tests/test_website.py")
                return
            if "--warehouse" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_warehouse_access.py", "tests/test_tenants.py")
                return
            if "--release-gates" in sys.argv:
                run(sys.executable, "-m", "pytest", "-qs", "tests/test_release_gates.py", "tests/test_operational_reports.py", "tests/test_staff_production.py",
                    "tests/test_reporting.py", "tests/test_subscriptions.py", "tests/test_signup.py",
                    "tests/test_integrations.py", "tests/test_warehouse_access.py", "tests/phase22_acceptance.py")
                return
            if "--overview" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_overview.py", "tests/test_reporting.py",
                    "tests/test_warehouse_access.py")
                return
            if "--final-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_language_ui.py",
                    "tests/test_industry.py", "tests/test_integrations.py", "tests/test_support_analytics.py",
                    "tests/test_staff_ui.py", "tests/test_warehouse_access.py", "tests/test_reporting.py",
                    "tests/test_overview.py", "tests/test_onboarding.py", "tests/test_history.py",
                    "tests/test_subscription_portal.py", "tests/test_mfa.py", "tests/test_corrections.py")
                return
            if "--polish-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_staff_ui.py",
                    "tests/test_tenants.py", "tests/test_warehouse_access.py", "tests/test_reporting.py",
                    "tests/test_overview.py", "tests/test_onboarding.py")
                return
            if "--cards" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_cards.py",
                    "tests/test_shop_wallets.py", "tests/test_pos.py", "tests/test_corrections.py",
                    "tests/test_accounting.py", "tests/test_accounting_controls.py",
                    "tests/test_warehouse_access.py", "tests/test_business_date.py", "tests/test_money_ui.py",
                    "tests/test_release_gates.py::test_portable_data_is_scoped_and_media_matches")
                return
            if "--business-date" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_business_date.py",
                    "tests/test_onboarding.py", "tests/test_pos.py", "tests/test_corrections.py",
                    "tests/test_accounting.py", "tests/test_overview.py", "tests/test_shop_wallets.py")
                return
            if "--woo" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_integrations.py",
                    "tests/test_warehouse_access.py", "tests/test_pos.py", "tests/test_maintenance.py")
                return
            if "--timeline" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_customer_timeline.py",
                    "tests/test_engagement.py", "tests/test_warehouse_access.py", "tests/test_pos.py",
                    "tests/test_corrections.py", "tests/test_accounting.py")
                return
            if "--retention" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_retention.py",
                    "tests/test_subscription_portal.py", "tests/test_manual_checkout.py",
                    "tests/test_support_analytics.py", "tests/test_subscription_sandbox.py", "tests/test_subscriptions.py")
                return
            if "--api-review" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-qs", "--tb=short", "tests/test_api_review.py",
                    "tests/test_phase15_audit.py::test_ledger_delivery_observations",
                    "tests/test_contracts.py", "tests/test_reporting.py", "tests/test_warehouse_access.py",
                    "tests/test_identity.py", "tests/test_pos.py", "tests/test_export_review.py",
                    "tests/performance_local.py::test_hot_paths", "tests/performance_local.py::test_inventory_formats")
                return
            if "--billing-review" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-v", "--tb=short", "tests/test_billing_review.py", "tests/test_cms.py",
                    "tests/test_manual_checkout.py", "tests/test_subscriptions.py", "tests/test_subscription_portal.py",
                    "tests/test_support_analytics.py", "tests/test_retention.py", "tests/test_release_gates.py",
                    "tests/test_subscription_sandbox.py::test_manual_only_with_stale_sandbox_config",
                    "tests/phase22_acceptance.py")
                return
            if "--workforce-review" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-v", "--tb=short", "tests/test_staff_production.py",
                    "tests/test_engagement.py", "tests/test_accounting_controls.py",
                    "tests/test_operational_reports.py::test_reporting_cutoffs_and_supplier_group")
                return
            if "--finance-review" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-v", "--tb=short", "tests/test_finance_review.py",
                    "tests/test_operational_reports.py::test_reporting_cutoffs_and_supplier_group",
                    "tests/test_stock_losses.py", "tests/test_overview.py::test_expiry_window_and_feature",
                    "tests/test_purchase_vat.py", "tests/test_accounting.py", "tests/test_accounting_controls.py",
                    "tests/test_corrections.py", "tests/test_cards.py", "tests/test_shop_wallets.py",
                    "tests/test_recurring.py", "tests/test_variance_review.py", "tests/test_pos.py")
                return
            if "--export-review" in sys.argv or "--access-review" in sys.argv:
                access_tests = ("tests/test_tenants.py", "tests/test_identity.py", "tests/test_mfa.py",
                                "tests/test_api_review.py", "tests/test_receipt_access.py") if "--access-review" in sys.argv else ()
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-v", "--tb=short", "tests/phase22_acceptance.py",
                    "tests/test_export_review.py", "tests/test_owner_portability.py", *access_tests,
                    "tests/test_warehouse_access.py", "tests/test_reporting.py",
                    "tests/test_recurring.py", "tests/test_shop_wallets.py", "tests/test_overview.py",
                    "tests/test_release_gates.py::test_portable_data_is_scoped_and_media_matches",
                    "tests/test_subscriptions.py::test_expiry_without_cron_and_independent_export",
                    "tests/test_support_analytics.py::test_private_ticket_roundtrip",
                    "tests/test_manual_checkout.py")
                return
            if "--release-scope" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_release_gates.py",
                    "tests/test_manual_checkout.py", "tests/test_subscription_portal.py",
                    "tests/test_subscription_sandbox.py", "tests/test_bkash.py", "tests/test_integrations.py",
                    "tests/test_platform_health.py", "tests/test_business_date.py", "tests/test_onboarding.py")
                return
            if "--portal-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_subscription_portal.py",
                    "tests/test_manual_checkout.py", "tests/test_support_analytics.py",
                    "tests/test_subscription_sandbox.py", "tests/test_subscriptions.py")
                return
            if "--setup-ui" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_onboarding.py",
                    "tests/test_warehouse_access.py", "tests/test_catalogue.py", "tests/test_trading.py",
                    "tests/test_signup.py", "tests/test_industry.py", "tests/test_business_simulation.py")
                return
            if "--device-ui" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-v", "--tb=short", "tests/test_receipt_access.py",
                    "tests/test_history.py", "tests/test_onboarding.py", "tests/test_pos.py",
                    "tests/test_warehouse_access.py", "tests/test_language_ui.py")
                return
            if "--navigation-ui" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-v", "--tb=short", "tests/test_ui_navigation.py",
                    "tests/test_staff_ui.py", "tests/test_language_ui.py", "tests/test_website.py",
                    "tests/test_cms.py", "tests/test_inventory_ui.py", "tests/test_people_ui.py",
                    "tests/test_money_ui.py", "tests/test_purchases_ui.py", "tests/test_tenants.py",
                    "tests/test_warehouse_access.py")
                return
            if "--staff-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_staff_ui.py", "tests/test_tenants.py",
                    "tests/test_warehouse_access.py", "tests/test_overview.py", "tests/test_subscriptions.py")
                return
            if "--operator-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_subscriptions.py",
                    "tests/test_manual_checkout.py", "tests/test_subscription_portal.py",
                    "tests/test_support_analytics.py", "tests/test_mfa.py")
                return
            if "--money-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_money_ui.py", "tests/test_accounting.py",
                    "tests/test_accounting_controls.py", "tests/test_reporting.py", "tests/test_warehouse_access.py")
                return
            if "--people-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_people_ui.py", "tests/test_history.py",
                    "tests/test_purchases_ui.py", "tests/test_accounting.py", "tests/test_pos.py",
                    "tests/test_trading.py", "tests/test_warehouse_access.py")
                return
            if "--inventory-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_inventory_ui.py", "tests/test_catalogue.py",
                    "tests/test_trading.py", "tests/test_warehouse_access.py", "tests/test_corrections.py")
                return
            if "--purchases" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_purchases_ui.py")
                return
            if "--report-checks" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_pos.py", "tests/test_history.py", "tests/test_purchases_ui.py", "tests/test_trading.py", "tests/test_reporting.py",
                    "tests/test_phase18.py", "tests/test_phase15_audit.py", "tests/test_contracts.py",
                    "tests/test_subscriptions.py", "tests/test_warehouse_access.py")
                return
            if "--hot-paths" in sys.argv:
                run(sys.executable, "-m", "pytest", "-qs", "tests/performance_local.py::test_hot_paths")
                return
            if "--performance" in sys.argv or "--repeat-ten" in sys.argv:
                env["PERF_REPEAT_TEN"] = "1" if "--repeat-ten" in sys.argv else "0"
                run(sys.executable, "-m", "pytest", "-qs", "tests/performance_local.py::test_local_capacity")
                return
            if "--simulation" in sys.argv:
                run(sys.executable, "-m", "pytest", "-qs", "tests/test_business_simulation.py")
                return
            if "--language-ui" in sys.argv:
                run(sys.executable, "manage.py", "check")
                run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_language_ui.py",
                    "tests/test_cards.py", "tests/test_pos.py", "tests/test_stock_losses.py", "tests/test_shop_wallets.py",
                    "tests/test_corrections.py", "tests/test_variance_review.py",
                    "tests/test_accounting.py", "tests/test_industry.py", "tests/test_cms.py",
                    "tests/test_identity.py", "tests/test_warehouse_access.py")
                return
            if "--variant-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_variant_stock.py",
                    "tests/test_pos.py", "tests/test_catalogue.py", "tests/test_warehouse_access.py")
                return
            if "--cashier-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_pos.py", "tests/test_history.py",
                    "tests/test_business_simulation.py", "tests/test_warehouse_access.py")
                return
            if "--brand-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_website.py", "tests/test_cms.py")
                return
            if "--demo-ui" in sys.argv:
                run(sys.executable, "-m", "pytest", "-q", "tests/test_acquisition.py")
                return
            if "--browser" in sys.argv:
                run(sys.executable, "-c", "from scripts.check_browser import main; main()")
                return
            run("psql", "-X", "-c", "SELECT current_user, current_database(), version()")
            # Exercise the upgrade path on the disposable database before creating the fresh pytest DB.
            run(sys.executable, "manage.py", "migrate", "tenants", "0003", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.authentication.models import User\n"
                "from apps.tenants.models import Business, Branch, Membership\n"
                "u = User.objects.create_user('upgrade@example.invalid')\n"
                "for active in (True, False):\n"
                "    b = Business.objects.create(name='Phase 01 fixture', owner=u, active=active)\n"
                "    Membership.objects.create(business=b, user=u)\n"
                "    Branch.objects.create(business=b, name='Existing outlet')\n"
                "    from apps.tenants.models import Role\n"
                "    Role.objects.create(business=b,name='Legacy cashier',grants=['pos.sell'])\n"
                "    Role.objects.create(business=b,name='Legacy accountant',grants=['books.view'])")
            run(sys.executable, "manage.py", "migrate", "catalogue", "0002", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.catalogue.models import Product, Unit, Variant\n"
                "from apps.tenants.models import Business\n"
                "b = Business.objects.get(active=True)\n"
                "u = Unit.objects.create(business=b, name='Each', dimension='count')\n"
                "p = Product.objects.create(business=b, name='Existing goods', kind='simple', unit=u)\n"
                "Variant.objects.create(business=b, product=p, sku='UPGRADE', barcode='001234', retail=25)")
            run(sys.executable, "manage.py", "migrate", "trading", "0002", "--noinput")
            run(sys.executable, "manage.py", "migrate", "subscriptions", "0006", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.subscriptions.models import Account, Coverage, Price\n"
                "from apps.tenants.models import Branch, Membership\n"
                "from apps.catalogue.models import Variant\n"
                "from apps.trading.models import Balance, Document\n"
                "assert Variant.objects.get(sku='UPGRADE').barcode == '001234'\n"
                "assert not Balance.objects.exists() and not Document.objects.exists()\n"
                "assert set(Account.objects.values_list('state', flat=True)) == {'legacy','suspended'}\n"
                "assert Coverage.objects.filter(kind='legacy',edition__sellable=False).count() == 2\n"
                "assert Branch.objects.count() == Membership.objects.count() == 2 and not Price.objects.exists()\n"
                "print('PASS Phase 01 upgrade: both workspaces, memberships, branches and suspension preserved')")
            run(sys.executable, "manage.py", "shell", "-c",
                "from uuid import uuid4\n"
                "from decimal import Decimal\n"
                "from django.utils import timezone\n"
                "from django.db import transaction\n"
                "from apps.catalogue.models import Variant\n"
                "from apps.tenants.models import Branch, Warehouse\n"
                "from apps.trading.models import Document, PostingEvent\n"
                "from apps.trading.services import entry\n"
                "from apps.trading.models import Balance\n"
                "from django.db import connection\n"
                "from django.db.migrations.executor import MigrationExecutor\n"
                "old=MigrationExecutor(connection).loader.project_state([('trading','0002_ledger_integrity')]).apps\n"
                "Movement=old.get_model('trading','Movement')\n"
                "v=Variant.objects.get(sku='UPGRADE'); b=v.business; branch=Branch.objects.get(business=b)\n"
                "with transaction.atomic():\n"
                "    w=Warehouse.objects.create(business=b, branch=branch, name='Prior stockroom')\n"
                "    from apps.tenants.models import BranchAccess, Membership\n"
                "    from apps.authentication.models import User\n"
                "    worker=User.objects.create_user('legacy-worker@example.invalid')\n"
                "    member=Membership.objects.create(user=worker,business=b)\n"
                "    BranchAccess.objects.create(business=b,branch=branch,membership=member)\n"
                "    d=Document.objects.create(business=b, branch=branch, warehouse=w, actor=b.owner, "
                "key=uuid4(), digest='a'*64, operation='opening', date=timezone.localdate(), total=12)\n"
                "    Balance.objects.create(business=b,warehouse=w,variant=v,qty=3,value=12)\n"
                "    Movement.objects.create(business_id=b.pk,document_id=d.pk,warehouse_id=w.pk,variant_id=v.pk,qty=3,value=12,unit_cost=4); entry(d,'Stock','Opening equity',12)\n"
                "    PostingEvent.objects.create(business=b, document=d)")
            run(sys.executable, "manage.py", "migrate", "pos", "0002", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.trading.models import Balance, Document, PostingEvent\n"
                "from apps.pos.models import Receipt, Shift\n"
                "d=Document.objects.get(operation='opening'); balance=Balance.objects.get(variant__sku='UPGRADE')\n"
                "assert balance.qty==d.movements.values_list('qty',flat=True).get()==3 and balance.value==d.journal.get().amount==12\n"
                "assert PostingEvent.objects.filter(document=d).exists() and not Receipt.objects.exists() and not Shift.objects.exists()\n"
                "print('PASS Phase 04 upgrade: opening stock, ledger, journal and event preserved')")
            run(sys.executable, "manage.py", "shell", "-c",
                "from uuid import uuid4\n"
                "from decimal import Decimal\n"
                "from django.db import connection, transaction\n"
                "from django.db.migrations.executor import MigrationExecutor\n"
                "from apps.pos.models import Register, Shift\n"
                "from apps.trading.models import Document, PostingEvent\n"
                "from apps.trading.services import entry\n"
                "from apps.trading.models import Balance\n"
                "old=MigrationExecutor(connection).loader.project_state([('pos','0002_posting_integrity')]).apps\n"
                "old_receipt=old.get_model('pos','Receipt')\n"
                "Movement=old.get_model('trading','Movement')\n"
                "d=Document.objects.get(operation='opening'); variant_id=Movement.objects.get(document_id=d.pk).variant_id\n"
                "with transaction.atomic():\n"
                "    register=Register.objects.create(business=d.business,warehouse=d.warehouse,name='Prior till')\n"
                "    shift=Shift.objects.create(business=d.business,register=register,cashier=d.actor)\n"
                "    sale=Document.objects.create(business=d.business,branch=d.branch,warehouse=d.warehouse,actor=d.actor,operation='sale',key=uuid4(),digest='b'*64,date=d.date,total=25)\n"
                "    Balance.objects.filter(warehouse=d.warehouse,variant_id=variant_id).update(qty=2,value=8)\n"
                "    Movement.objects.create(business_id=d.business_id,document_id=sale.pk,warehouse_id=d.warehouse_id,variant_id=variant_id,qty=-1,value=-4,unit_cost=4); entry(sale,'Cost of goods sold','Stock',4); entry(sale,'Receivables','Sales',25); entry(sale,'Cash','Receivables',25)\n"
                "    old_receipt.objects.create(business_id=d.business_id,document_id=sale.pk,shift_id=shift.pk,number='PRIOR-1',cash=25,snapshot={'lines':[{'variant':variant_id,'qty':'1','net':'25.00','tax':'0.00','stock':[{'variant':variant_id,'qty':'1','cost':'4.00'}]}]})\n"
                "    PostingEvent.objects.create(business=d.business,document=sale)")
            run(sys.executable, "manage.py", "migrate", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.pos.models import Receipt\n"
                "from apps.trading.models import Balance\n"
                "from apps.corrections.models import Request\n"
                "from apps.tenants.models import WarehouseAccess\n"
                "grant=WarehouseAccess.objects.get()\n"
                "assert grant.warehouse.name=='Prior stockroom' and grant.assignment.membership.user.email=='legacy-worker@example.invalid'\n"
                "print('PASS existing branch assignment inherited prior warehouse')\n"
                "from apps.tenants.models import Role\n"
                "assert Role.objects.filter(name='Legacy cashier',grants=['pos.sell','pos.print']).count()==2\n"
                "assert Role.objects.filter(name='Legacy accountant',grants=['books.view']).count()==2\n"
                "print('PASS Legacy receipt access preserved for existing sellers only')\n"
                "r=Receipt.objects.get(number='PRIOR-1'); b=Balance.objects.get(variant__sku='UPGRADE')\n"
                "assert r.cash==25 and r.credit==0 and r.snapshot['lines'][0]['stock'][0]['cost']=='4.00'\n"
                "assert b.qty==2 and b.value==8 and r.document.journal.count()==3 and not Request.objects.exists()\n"
                "print('PASS Phase 05 upgrade: prior receipt, original costs, drawer tender and stock preserved')\n"
                "from apps.accounting.reports import report\n"
                "from apps.tenants.context import resolve\n"
                "ctx=resolve(r.document.actor,{'business':r.business_id,'branch':r.document.branch_id})\n"
                "args=(r.document.date,r.document.date)\n"
                "assert report(ctx,'profit',*args)[0]['rows'][-1][-1]==21\n"
                "assert report(ctx,'stock',*args)[1]['rows']==[(8,8,0)]\n"
                "assert report(ctx,'cash',*args)[0]['rows'][-1][-1]==25\n"
                "print('PASS Financial reports read pre-accounting POS and stock entries without rewriting history')\n"
                "from apps.catalogue.models import ProductImport\n"
                "dashboard=dict(report(ctx,'dashboard',*args)[0]['rows'])\n"
                "assert dashboard=={'Net sales':25,'Net purchases':0,'Net profit':21,'Closing stock value':8,'Gross margin':21,'Expenses excluding cost of goods':0,'Customer due':0,'Supplier due':0}\n"
                "assert not ProductImport.objects.exists()\n"
                "print('PASS Phase 08 migration preserves historical dashboard totals and starts with empty import history')\n"
                "from apps.engagement.models import Benefit, Publication, Delivery\n"
                "assert not Benefit.objects.exists() and not Publication.objects.exists() and not Delivery.objects.exists()\n"
                "print('PASS Phase 09 upgrade preserves historical postings without retroactive awards, publication or deliveries')\n"
                "from apps.integrations.models import Connection, Job\n"
                "assert not Connection.objects.exists() and not Job.objects.exists()\n"
                "print('PASS Phase 10 upgrade requires explicit connection setup')\n"
                "from apps.industry.models import Settings, Trace, Tracking\n"
                "assert not Settings.objects.exists() and not Trace.objects.exists() and not Tracking.objects.exists()\n"
                "print('PASS Phase 11 upgrade preserves stock without inventing identifiers or enabling modules')")
            run(sys.executable, "manage.py", "migrate", "--check")
            run(sys.executable, "manage.py", "check")
            run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
            deployment_review = "--deployment-review" in sys.argv
            if "--audit" in sys.argv or deployment_review:
                run(sys.executable, "manage.py", "shell", "-c",
                    "from scripts.audit_restore import media_fixture; media_fixture(create=True)")
                archive = Path(temp) / "upgrade.dump"
                run("pg_dump", "-Fc", "-f", archive, "phase_one")
                run("pg_restore", "--list", archive, stdout=subprocess.DEVNULL)
                run("createdb", "phase_restore")
                run("pg_restore", "--exit-on-error", "--single-transaction", "-d", "phase_restore", archive)
                env["PGDATABASE"] = "phase_restore"
                run(sys.executable, "manage.py", "migrate", "--check")
                for job in ("schedule_subscription_expiry", "schedule_subscription_renewals",
                            "run_engagement_jobs", "run_integration_jobs", "send_subscription_reminders",
                            "reconcile_subscription_sandbox"):
                    run(sys.executable, "manage.py", job, "--limit", "1")
                for job in ("expire_signups", "expire_demos"):
                    run(sys.executable, "manage.py", job)
                print("PASS eight cron commands on isolated restore", flush=True)
                if "--rollback" in sys.argv or deployment_review:
                    from zipfile import ZipFile
                    prior = Path(temp) / "previous"
                    bundle = Path(temp) / "previous.zip"
                    run("git", "-c", f"safe.directory={ROOT.as_posix()}", "archive", "--format=zip",
                        "-o", bundle, "576b62ea9762294576827b271d5f652e07bdb566" if deployment_review
                        else "82779211925495de8621644269b71f5addf3a7cb")
                    with ZipFile(bundle) as source:
                        source.extractall(prior)
                    for args in (["migrate", "--check"], ["shell", "-c",
                            "from apps.pos.models import Receipt; from apps.trading.models import Balance; "
                            "assert Receipt.objects.get(number='PRIOR-1').document.total == 25; "
                            "assert Balance.objects.get(variant__sku='UPGRADE').value == 8"]):
                        subprocess.run([sys.executable, "manage.py", *args], cwd=prior, env=env, check=True)
                    version = "UI-33.21" if deployment_review else "Phase 12"
                    print(f"PASS prior {version} code reads restored invoice and inventory", flush=True)
                run(sys.executable, "manage.py", "shell", "-c", "from scripts.audit_restore import verify; verify()")
                env["PGDATABASE"] = "phase_one"
                production = dict(env, DJANGO_SETTINGS_MODULE="config.settings.production",
                                  DJANGO_STATIC_ROOT=str(Path(temp) / "staticfiles"),
                                  DJANGO_PRIVATE_MEDIA_ROOT=str(Path(temp) / "private"),
                                  DJANGO_TRUST_PROXY_HTTPS="0", DJANGO_HSTS_SUBDOMAINS="0",
                                  DJANGO_SECRET_KEY=secrets.token_urlsafe(64), DJANGO_ALLOWED_HOSTS="audit.invalid",
                                  EMAIL_HOST="smtp.invalid", DEFAULT_FROM_EMAIL="audit@example.invalid")
                subprocess.run([sys.executable, "manage.py", "check", "--deploy"], env=production, cwd=ROOT, check=True)
                subprocess.run([sys.executable, "manage.py", "collectstatic", "--noinput"],
                               env=production, cwd=ROOT, check=True)
                subprocess.run([sys.executable, "-m", "scripts.check_release"], env=production, cwd=ROOT, check=True)
            if deployment_review:
                run(sys.executable, "-m", "pytest", "-q", "--tb=short", "tests/test_platform_health.py",
                    "tests/test_recovery_drill.py", "tests/test_release_gates.py", "tests/test_maintenance.py")
                return
            run(sys.executable, "-m", "pytest", "-q")
        finally:
            run("pg_ctl", "-D", data, "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    main()
