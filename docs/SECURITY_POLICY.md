# Security policy for evaluation

Internal draft · No supported public release or public response-time commitment has been approved.

## Report a concern privately

Stop affected activity. Do not access more records, repeat a payment or test other businesses. Use the verified incident contact agreed during onboarding. If available, an owner can open a private ticket through Subscription and support. Without a verified contact, halt enrollment and escalate through the designated release owner. Do not post customer records, reproduction material or credentials in public issues, chat or Git.

Provide a build identifier, time with timezone, affected role, observed behavior, possible impact and a protected evidence reference. Never send a password, reset link, token, OTP, card data, customer list or database dump. A suspected exposure or financial integrity failure triggers [incident response](pilot/INCIDENT_RESPONSE.md) immediately.

## Handling and release gates

The incident lead restricts access, preserves encrypted evidence and assigns security and finance reviewers as applicable. Reproduce only in an authorized isolated environment with synthetic data. Record the correction, independent review, regression tests, credential rotation if applicable and residual risk. Communicate verified impact privately through the customer liaison. The designated privacy lead obtains qualified advice on notifications.

Keep tenant and platform access separate. Require individual identities, least privilege, reviewed warehouse access and privileged MFA before customer use. Verify secure configuration, encrypted recovery, dependency review, log redaction and alerting on the actual host. Current gaps remain in the [security audit](SECURITY_AUDIT.md). No unresolved critical or high security exposure may be accepted for commercial release. Review supported versions, disclosure channel and response commitments before publishing this policy.
