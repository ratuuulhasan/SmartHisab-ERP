# Open issues
|ID|Impact|Resolution evidence|
|---|---|---|
|K-001|The local PostgreSQL listener responded, but application-role credentials, server version and migration rights are unverified.|In Phase 01 provision an isolated development/test database and run authenticated version and migration checks.|
|K-002|Hosting provider capabilities and capacity are unknown.|Confirm Python/Passenger, PostgreSQL connectivity/TLS, cron, private storage and backup access before staging.|
|K-003|Live provider accounts, printer hardware, tax treatment and legal text have no acceptance evidence.|Record sandbox and hardware results, commercial/legal review and applicable release limitations.|
|K-004|Windows sandbox and interactive user use different Git ownership identities.|Use a per-command safe.directory for this exact trusted workspace when crossing identities. Keep global Git settings unchanged.|
