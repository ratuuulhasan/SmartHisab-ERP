# Open issues

- K-017. Phase 10 uses credential-free provider doubles. WooCommerce installation and webhook activation, Stripe test-account capture, courier addresses/rates/labels/tracking, real SMS/SMTP delivery and cPanel scheduling await provider-hosted testing. There is no live HTTP transport for WooCommerce, Stripe or a carrier. Mock payment reconciliation supports BDT receipt balances. Automatic fulfilment, platform subscription settlement and bank posting are outside the simulation.
- K-018. WooCommerce publication supports whole-unit stock and requires a supported fulfilment mapping for combos. The worker refreshes explicitly mapped products. Provider volume limits, backlog retention and end-to-end latency require staging measurements.

- K-015. On December 12 the suite verified the local email transport, simulated SMS dispatch, opt-outs and ambiguous delivery handling. Live SMTP delivery, SMS provider acceptance, delivery receipts, cPanel cron timing and privacy/consent wording need staging review. A worker crash or ambiguous provider response requires operator reconciliation. Messages already accepted by a provider cannot be recalled by a later unsubscribe. Links contain unsubscribe credentials and must be redacted from proxy logs.
- K-016. Gift cards are BDT, branch-issued and convertible to named customer store credit. Cash issuance uses back-office cash. Commissions are accruals; payroll and payout processing belong to separate work. Pre-upgrade custom accounts that conflict with reserved codes 2210, 2220, 5210 or 5220 require chart review. A secret rotation can only reproduce an issued card code while the original key is configured as a Django fallback. The recipient's original code remains redeemable.

- K-014. CSV/XLSX imports cover new products and first variants, up to 500 rows and 2 MiB per upload. Report exports are rendered synchronously. Size large historical exports on the target cPanel host before commercial rollout. Bengali/English coverage in this phase targets reporting, import and shared navigation; some earlier operational screens and validation text remain English. Physical print output, assistive-technology acceptance and production-volume limits require staging.

- K-013. Phase 07 reconciles one BDT Bank control balance per branch against manually entered statements. The first statement starts from zero and includes the opening deposit. Subsequent statements continue the previous closing balance. Separate external bank accounts, automated feeds and statutory filing require additional scope or review. Finalized statements and period locks are permanent. Confirm branch mappings, opening balances, reporting volume and operating procedures in staging.

- K-012. Bank refunds are manual records. Confirm provider settlement outside the ERP before recording a bank refund. Quarantined quantity and recoverable value are recorded on the return lines. A subsequent quarantine repair or disposal workflow is outside Phase 06. Cross-branch transfers are received from the destination branch. After receipt, initiate a separately approved transfer for stock that physically moves back.

- K-011. POS records cash and manually acknowledged bank/card payments in BDT. Browser printing and PDF output can be exercised locally. Each physical thermal printer, driver, roll length and scanner still needs a device test. Live acquiring, fiscal certification and returns have separate acceptance gates. Count discrepancies are retained for review.

- K-009. Phase 04 supports BDT, stock-unit receipts, same-supplier freight and manually recorded Cash/Bank payments. External bank settlement, supplier returns, period locking and tax configuration have separate phase gates. Staging performance at peak purchase volume has not been measured.
- K-010. The development profile now requires PostgreSQL environment variables. Verification uses disposable clusters. An existing development database requires its owner's connection settings before applying migrations there. Historical SQLite files are preserved.
Phase 02 recovery reconciled the stale Phase 01 handover with the working tree and local migration recorder. The interrupted terminal result could not be recovered. Replacement test runs are recorded in PROJECT_STATUS.md.

- K-007. Production cron cadence, backlog monitoring and bank reconciliation procedures require staging/operator validation. Manual receipt approval records the operator's decision. Payment-provider verification belongs to Phase 10.
- K-008. Storage-byte and usage-unit limits have a transactional metering service and tests. Future upload and transaction modules must call it when they produce billable usage. The owner export currently contains Phase 01 workspace configuration.

|ID|Impact|Resolution evidence|
|---|---|---|
|K-007|Phase 03 browser label output is verified on Chrome with digital decoding. Printer margins, thermal contrast and physical scanner compatibility remain unverified.|Record printer and scanner models and verify actual A4 and 58 mm output under K-003 before advertising device compatibility.|
|K-001 (resolved locally)|Authenticated PostgreSQL 19.0 role, schema migrations and isolation constraints verified.|Reproduce from a fresh cluster with scripts/check_postgres.py. Hosting credentials and TLS remain staging checks under K-002.|
|K-002|Hosting provider capabilities and capacity are unknown.|Confirm Python/Passenger, PostgreSQL connectivity/TLS, cron, private storage and backup access before staging.|
|K-003|Live provider accounts, printer hardware, tax treatment and legal text have no acceptance evidence.|Record sandbox and hardware results, commercial/legal review and applicable release limitations.|
|K-004|Windows sandbox and interactive user use different Git ownership identities.|Use a per-command safe.directory for this exact trusted workspace when crossing identities. Keep global Git settings unchanged.|
|K-005|Production settings deliberately leave HSTS preload disabled. Django deploy check emits security.W021.|The hosting owner must verify domain and subdomain policy before opting into browser preload.|
|K-006|Password links tested with local test mail. SMTP delivery and proxy configuration depend on the host.|Complete a staging password reset over HTTPS with the production email sender.|
