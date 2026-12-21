# Two-step verification · Phase 22.3

## Sign in and enroll

1. Use the official HTTPS origin or the local loopback demo. Sign in at /accounts/login/. Staff and superusers can sign in with a password alone until they enroll or an active business membership requires MFA. For optional setup open /accounts/mfa/ and confirm your password. Enroll privileged accounts before live use to reduce the risk of password compromise. Existing sessions lose access when the policy applies or when platform privileges change.
2. On first enrollment, use an authenticator app to scan the QR code or enter its setup key. Keep the key and QR image private. The server generates the image locally. Enter the current six-digit code within five minutes. Allow the app to show a fresh code before using it again.
3. Save the eight recovery codes offline in a secure location, separately from your password and device. The confirmation screen displays them once. Each works once after entering your password. Select Continue.
4. Ordinary users may enroll under Security at /accounts/mfa/ after confirming their password. Once paired, the account always requires a second factor. There is no password-only disable button.

An owner with MFA enabled can open the correct business and go to Security. Check the business name, choose whether to require MFA for active members and confirm the password. This requires team write access. A requirement from any active membership applies at account login before business selection. Removing a policy leaves existing devices enrolled. Business owners cannot reset other users' devices or override staff policy.

First enrollment relies on the existing password and possession of the newly paired authenticator. It does not independently prove the account holder's identity. During the first rollout, restrict access to trusted operators, verify each privileged user's identity and oversee enrollment before opening the host. Review newly promoted accounts the same way.

## Lost device

- With a recovery code, sign in using your password, select **Replace my authenticator after verification**, enter a recovery code and pair a new device. Save the new codes. The old authenticator remains valid until the replacement is confirmed. If still in possession of your device, use Security to start the same process.
- With no device or codes, contact verified support. Do not send passwords, QR images, setup keys or existing recovery codes. A password reset changes credentials and invalidates pending verification. It never removes MFA.
- An authorized host operator must independently establish account ownership, confirm the account ID against a restricted incident record and follow the organization's recovery approvals. Use a private interactive terminal without recording or output redirection. Run `python manage.py reset_mfa USER_ID --ticket CASE-509` with the correct numeric ID and case reference. Never put a secret or customer name in the reference.
- Deliver the temporary code by a verified private channel. Issuance invalidates earlier session proofs and prior emergency codes. The 15-minute code requires a valid password and can only initiate replacement. The user must confirm a new authenticator before entry. The recovery command never removes the original factor. An expired or interrupted recovery may require a new issue. Review FactorEvent records and reconcile the operating-system account with the support ticket. Shell access and identity review remain operational trust boundaries.

## Deployment and key custody

Install the pinned requirements, including PyOTP 2.12.5. Generate a dedicated random MFA_MASTER_KEY using `python -c "import secrets; print(secrets.token_urlsafe(64))"` in a private terminal. Keep it outside Git and the web root, separate from DJANGO_SECRET_KEY. Inject the same stable value into WSGI, command-line and scheduled environments. Configure development too. The isolated test launcher creates a disposable key automatically.

Before upgrade, stop application traffic and jobs. Back up the database, protect matching keys separately and run `python manage.py migrate --plan`, `python manage.py migrate --noinput`, `python manage.py migrate --check` and deployment checks. Restart all processes together. Keep server and device clocks synchronized. Test both fresh sign-in and an old password-only session before granting access.

The MFA key, a per-enrollment random UUID and user ID derive the authenticator secret via domain-separated HMAC-SHA256. TOTP uses PyOTP's six digits and 30-second interval with one adjacent step either side. Only a strictly newer counter is accepted. Recovery values are 128-bit random codes stored as keyed digests. The database stores no plaintext authenticator or recovery code. Protect database snapshots, the master key and session storage. Losing or silently changing the key invalidates devices and recovery digests. An exposure requires an incident response and controlled re-enrollment. There is no transparent key rotation.

Never restore an old backup into service without reviewing replay counters, recovery usage and grant changes after its cutoff. Invalidate sessions and re-enroll affected users before reopening. Earlier builds ignore MFA. Keep them offline during rollback. Prefer a forward repair and test against an isolated restore.

## Request and test contract

A password creates a pending challenge for an enrolled or required account. Its server session binds the user, password state, factor version and expiry. No authenticated identity is created until confirmation. The request middleware checks the current requirement and session proof. Verification locks the user and factor in PostgreSQL, consumes a fresh time step or recovery digest atomically and logs the result. The throttle allows six attempts per account in a ten-minute window with an additional shared source limit. Successful attempts also consume the allowance. Review proxy addressing on staging.

See [API contract](API_SPEC.md) for session clients. Use `python scripts/check_postgres.py --mfa`, `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py`. The Chrome test pairs a synthetic operator with a locally generated code. It does not verify a physical device, hosted proxy, trusted recovery channel or administrator identity process.

References include [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238.html), [PyOTP](https://github.com/pyauth/pyotp) and [OWASP MFA guidance](https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html).
