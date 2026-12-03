# Discovery register

Working register derived from the Chuochance New System Build Plan. No policy is treated as approved until the accountable owner and evidence are recorded here.

## Decisions requiring approval

| Topic | Decision needed | Accountable owner | State |
| --- | --- | --- | --- |
| Eligibility | Applicant residency, education levels, location rules, repeat applications, incomplete submissions, exceptions | Program owner | Open |
| Scoring | Whether scores determine eligibility, triage, or recommendations; criteria, weights, evidence, tie-breaks, appeals | Program owner / committee | Open |
| Awards | Amount rules, partial awards, allocation limits, commitment point, budget treatment | Finance / program leadership | Open |
| Guest route | Whether guests remain supported, correction/resume behavior, credential lifetime and duplicate handling | Service owner / privacy lead | Open |
| Documents | Required evidence, allowed formats and sizes, access roles, retention and deletion | Privacy/legal / program owner | Open |
| Notifications | Email/SMS events, delivery failures, support owner, accessible alternatives | Operations owner | Open |
| Migration | Years and records to move, document scope, legacy read-only plan, reconciliation threshold | Sponsor / records owner / IT | Open |
| Residency evidence | Accepted Nakuru residency documents and any office/school verification process | Program owner | Open |
| External schools | Accepted enrollment evidence and verification workflow | Program owner | Open |
| Principal portal | Visible fields; view-only versus enrollment confirmation or mismatch flag | Program owner / privacy lead | Open |
| Payments | Verified school account process, bank batch controls, cheque payee/collector rules, failures and reissue | Finance | Open |
| Operations | Volume, peak load, outage/recovery targets, backup retention, hosting and support coverage | Sponsor / IT | Open |

## Confirmed technical direction

- Database: MySQL 8.0, as specified by the project owner. The project is pinned to Django 5.2 LTS, which supports MySQL 8.0.11 and higher. Confirm the exact MySQL patch level before migrations.

## Working sessions and outputs

Schedule sessions with applicant/community representatives, bursary staff, finance, program leadership, privacy/security, IT, and operations. Capture the normal path and offline exceptions from period setup through application, review, decision, notification, payment, appeal, reconciliation, and retention.

Before policy-dependent workflow implementation, produce and approve:

- Signed requirements and policy rules, including explicit open items
- User journeys and process maps
- Role and permission matrix, including school and period scoping
- Domain data dictionary and state transition definitions
- Threat/privacy review and retention schedule
- Migration scope and legacy archive decision
- Prioritized backlog, service targets, and pilot acceptance measures

## Build guardrails

- Keep workflow state separate from award outcome and payment state.
- Keep the applicant submission receipt separate from the award/disbursement notice.
- Never trust applicant-entered external-school details or payment account details without the approved verification process.
- Enforce ownership and role checks on server endpoints and document downloads.
- Record corrections and decisions as history; do not erase submitted evidence or silently alter a decision.
- Use masked or synthetic development data until approved data handling and retention rules exist.
