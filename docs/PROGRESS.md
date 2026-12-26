# Jana-Nidhi Progress Tracker

| Phase | Name | Status | Audit Gate | Report |
|---|---|---|---|---|
| 0 | Foundation & Skeleton | Complete (Pending Audit) | [phase-0-audit.md](audits/phase-0-audit.md) | [phase-0.md](phase-reports/phase-0.md) |
| 1A | Core Database, Seed & Deterministic Engine | Complete (Pending Audit) | [phase-1a-audit.md](audits/phase-1a-audit.md) | [phase-1a.md](phase-reports/phase-1a.md) |
| 1B | Landing, Wizard & Basic Results UI | Complete (Pending Audit) | [phase-1b-audit.md](audits/phase-1b-audit.md) | [phase-1b.md](phase-reports/phase-1b.md) |
| 2A | SAW Ranking, Assistant & Bilingual Explainability | Complete (Pending Audit) | [phase-2a-audit.md](audits/phase-2a-audit.md) | [phase-2a.md](phase-reports/phase-2a.md) |
| 2B | Full Results UI, Filters, Kannada & Accessibility | Complete (Pending Audit) | [phase-2b-audit.md](audits/phase-2b-audit.md) | [phase-2b.md](phase-reports/phase-2b.md) |
| 3A | Admin Auth, CRUD API & Reminders Scheduler | Complete (Pending Audit) | [phase-3a-audit.md](audits/phase-3a-audit.md) | [phase-3a.md](phase-reports/phase-3a.md) |
| 3B | Admin Panel UI & Rule Builder | Complete (Pending Audit) | [phase-3b-audit.md](audits/phase-3b-audit.md) | [phase-3b.md](phase-reports/phase-3b.md) |
| 4 | Polish, Additional Personas, Performance & Docs | Pending | - | - |
| 5 | Deployment, MySQL Verification & Demo Prep | Pending | - | - |

## Open Issues & Notes
- **TODO (Ganga Kalyana)**: `KA_GANGA_KALYANA` is currently `is_active = false` and `verification_status = "unverified"` (`"Awaiting official guidelines"`). Once official guidelines are provided for each Karnataka development corporation (SC, ST, OBC, Minority, Vishwakarma), split into separate scheme rows with their exact rules.
- **Note (Translations Migration)**: Legacy `*_en` / `*_kn` columns on `schemes`, `attributes`, `documents`, and `eligibility_rules` are kept as deprecated during the two-step migration; drop them in a future Alembic batch migration.
- **Phase 6 Report**: [phase-6.md](phase-reports/phase-6.md)
- **Phase 7A Report**: [phase-7a.md](phase-reports/phase-7a.md)
