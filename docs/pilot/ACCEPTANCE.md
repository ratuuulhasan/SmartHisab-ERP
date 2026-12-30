# Pilot acceptance checklist

UI-33.34 · 30 December 2026 · [Pilot entry review](../UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

Phase 22.10 · **Entry blocked.** Review the [assessment](../PHASE_22_10_PILOT.md) before creating a restricted [store record](STORE_RECORD.md). No customer gate below was signed. Keep PT09 synthetic.

**Current decision — HOLD.** Complete a private copy for the candidate and for each store. Use an evidence ID, reviewer role and date for every decision. Never convert a blank to a pass. Proposed thresholds require agreement before use.

Candidate commit _____ · Environment _____ · Store alias _____ · Dates _____ · Decision owner _____

## Entry before customer data

- [ ] F01. Written staging authorization, named host, TLS and private routing, proxy trust, legal and retention review, supported offer, verified contact channels, monitoring and cron recovery tested.
- [ ] F02. Every included provider has settlement evidence. Unsupported integrations are disabled, excluded from the written scope and independently checked.
- [ ] F03. Tenant-scoped export reviewed for completeness and exclusion of other tenants. Encrypted off-host database and matching files restored within approved time and data-loss limits.
- [ ] F05. Warehouse rights, revocation, privileged MFA, session expiry, browser cache and export/print controls verified. A single-warehouse proposal alone does not clear this gate.
- [ ] F07. Finance reviewer signs opening valuation, tax, discounts, tender mapping, landed costs, returns, expenses and variance policy.
- [ ] F11. Approved host sustains expected peaks within written latency, error, memory and connection limits. External-client access reviewed or disabled.
- [ ] F15. All remaining audit items have verified closure or a signed scope exclusion with technical enforcement. No unresolved critical or high security exposure. Independent security, finance and operations approval on the exact build.
- [ ] Owner consent, approved fields, cutoff, fallback, staff shifts, support contacts, incident drill, device and language checks complete. Separate written authorization for this business recorded.

Entry decision _____ · Evidence _____ · Release owner _____ · Independent reviewers _____

## Daily continuation

- [ ] All postings accounted for once, with zero unexplained money, stock, open-item or journal differences. All shifts closed and reviewed.
- [ ] No unresolved privacy, duplicate-payment or integrity incident. Backup, job and alert status checked.
- [ ] Daily worksheet signed. If any check fails, hold affected activity and use the incident procedure.

## Exit and expansion

- [ ] Five consecutive reconciled trading days per store proposed. All agreed scenarios observed, or an approved scope change and documented limitation recorded. Synthetic evidence stays separate.
- [ ] Zero open critical/high incidents, no missing evidence or unresolved financial variance. Lower issues have owners and agreed dates.
- [ ] Owner and cashier feedback collected voluntarily. Support handoff, access removal, exports and retention actions recorded.
- [ ] Owner, finance, security and operations individually sign the review. Record hold, extend, withdraw or recommend a separate release review.

Exit decision _____ · Evidence _____ · Reviewer roles and dates _____ · Next review _____

A pilot decision never grants wider release authority. [Return to plan](../PILOT_TEST_PLAN.md)
