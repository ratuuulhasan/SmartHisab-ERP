# Phase gates

Each gate depends on its listed inputs and the preceding phase. Later roles and workflows extend the posting kernel introduced before purchase posting. A release candidate requires the full release checklist.

|Phase|Scope|Dependencies|Acceptance evidence|
|---|---|---|---|
|00|Repository baseline|Workspace access and supplied blueprint|Manifest, relative links, task references and environment probes pass.|
|01|Identity and tenancy|Phase 00 and owner instruction|Clean PostgreSQL migration, revoked membership, branch and two-business browser/API denial tests pass.|
|02|Platform and subscriptions|Identity, role and branch services|Concurrent quota requests respect limits; expiry enforces configured read/export policy; duplicate settlement credits once.|
|03|Products and prices|Tenant context and feature gates|Duplicate tenant SKU rejected; same SKU across tenants works; variant prices and printed codes resolve correctly.|
|04|Contacts, stock and buying|Products, tenant scope and approved posting contract|Receipt retry changes stock, AP and GL once; balance rebuild and concurrent receipt tests pass.|
|05|Sales and POS|Costed stock, balanced posting and open-item ledgers|Competing checkouts for last unit permit one sale; repeated key returns one invoice; shift, due and journals reconcile.|
|06|Corrections and transfers|Purchase/sale snapshots, eligible quantities and stock locks|Concurrent returns cannot exceed sold qty; transfer preserves total value; damaged return stays unavailable.|
|07|Books and statements|Posting kernel and immutable events from trading modules|Locked periods reject posts; debits equal credits; statements and subledgers reconcile on dated fixtures.|
|08|Reporting and data operations|Posted sources and scoped selectors|Tenant-filtered totals tie to journals; invalid imports identify rows; spreadsheet text stays inert.|
|09|Customer engagement|Contacts, sale/return activity and job infrastructure|Returns reverse earned benefits; concurrent redemption cannot overspend; private fields stay private.|
|10|External adapters|Outbox, posting idempotency and official provider specifications|Adapter sandbox fixtures cover signatures, duplicate events, failures and eventual reconciliation; document live verification status.|
|11|Industry extensions|Core product and transaction workflows|Enabled templates exercise applicable workflow end to end; other templates retain their baseline fields and access.|
|12|Hardening|Integrated scopes and representative PostgreSQL data|Production-backend evidence covers races and isolation; security/performance/recovery findings have owners and release disposition.|
|13|Release candidate|Phase 12 evidence and compatible staging hosting|Staging deployment checks, restore reconciliation and acceptance sign-off recorded. Live deployment needs explicit authorization.|
