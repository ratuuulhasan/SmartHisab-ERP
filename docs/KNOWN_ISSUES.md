# Open issues
|ID|Impact|Resolution evidence|
|---|---|---|
|K-001 (resolved locally)|Authenticated PostgreSQL 19.0 role, schema migrations and isolation constraints verified.|Reproduce from a fresh cluster with scripts/check_postgres.py. Hosting credentials and TLS remain staging checks under K-002.|
|K-002|Hosting provider capabilities and capacity are unknown.|Confirm Python/Passenger, PostgreSQL connectivity/TLS, cron, private storage and backup access before staging.|
|K-003|Live provider accounts, printer hardware, tax treatment and legal text have no acceptance evidence.|Record sandbox and hardware results, commercial/legal review and applicable release limitations.|
|K-004|Windows sandbox and interactive user use different Git ownership identities.|Use a per-command safe.directory for this exact trusted workspace when crossing identities. Keep global Git settings unchanged.|
|K-005|Production settings deliberately leave HSTS preload disabled. Django deploy check emits security.W021.|The hosting owner must verify domain and subdomain policy before opting into browser preload.|
|K-006|Password links tested with local test mail. SMTP delivery and proxy configuration depend on the host.|Complete a staging password reset over HTTPS with the production email sender.|
