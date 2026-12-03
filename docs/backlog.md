# Initial implementation backlog

Items follow the phases in the approved build plan. Policy-dependent items stay blocked until their owners approve the underlying rules.

## Phase 0 — Sponsor and discovery

- [ ] Name sponsor and product owner.
- [ ] Hold discovery sessions with applicants, bursary staff, finance, leadership, privacy/security, IT, and operations.
- [ ] Resolve or explicitly defer each item in `discovery-register.md` with an owner and evidence.
- [ ] Set migration scope, legacy read-only/archive approach, service targets, and success measures.
- [ ] Prioritize release-one workflows and acceptance criteria.

## Phase 1 — Product and service design

- [ ] Validate applicant, staff, finance, auditor, and principal journeys.
- [ ] Approve period/school scoped role and permission matrix.
- [ ] Define data dictionary, workflow transitions, decision history, and payment state model.
- [ ] Complete threat/privacy review and retention design.
- [ ] Design repeatable migration and reconciliation plan.

## Phase 2 — Technical foundation

- [x] Create a minimal Django project scaffold with environment-based settings and local-only development secret.
- [x] Select MySQL as the project database and configure Django's MySQL backend with a pinned driver.
- [ ] Confirm the MySQL/MariaDB server version, provision environments and application credentials, and validate charset, engine, timezone tables, backups, and restore.
- [ ] Add CI and dependency vulnerability review.
- [ ] Configure deployment secrets, HTTPS proxy, logging, monitoring, and error reporting.
- [ ] Configure backups and demonstrate restore in staging.
- [ ] Demonstrate repeatable staging deployment and rollback.

## Later phases

Identity and administration, intake, review and decisions, school portal, disbursement, reporting, migration/pilot, launch, and stabilization remain future work as described in the source plan. Do not encode disputed rules to make these items appear complete.
