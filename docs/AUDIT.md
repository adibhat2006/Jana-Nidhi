# JANA-NIDHI: Audit File

> Save as `docs/AUDIT.md`. The builder agent reads it before every phase and fills `docs/audits/phase-N-audit.md` at the end. You then run an independent audit with the Auditor prompt in a **fresh chat** so the auditor does not share the builder's assumptions.

## 1. How the Audit Works
1. Builder finishes a phase, copies the Report Template (section 6) to `docs/audits/phase-N-audit.md`, and fills every line with **evidence** (command output or file and line references). "Looks fine" is not evidence.
2. You run the Auditor prompt (section 5) in a new chat. The auditor is read-only for source code and writes only its report.
3. Severity: **Blocker** (wrong eligibility result, data loss, security hole, app does not run), **Major** (missing acceptance item, failing test, accessibility failure, hard-coded strings, privacy leak), **Minor** (style, docs, small UX).
4. Gate: a phase passes only when there are **zero open Blockers or Majors**. Minors are logged with an owner.
5. Re-audit after fixes. Tag the commit `phase-N-done` only after the gate passes.

## 2. Global Invariants (check at EVERY phase)
| ID | Check | How to verify |
|---|---|---|
| G1 | Stack matches AGENTS.md; no unapproved dependencies | Compare requirements.txt and package.json to the approved list |
| G2 | Eligibility is deterministic, with no ML/LLM/randomness in `engine/` | grep for `random`, `openai`, `anthropic`, `sklearn`; read engine files |
| G3 | Missing answers give UNKNOWN, never FAIL | Unit tests exist and pass; run one manual `/match` with a partial profile |
| G4 | `engine/` has no framework or DB imports | `grep -rE "sqlalchemy|fastapi" backend/app/engine` returns nothing |
| G5 | Ranking never changes eligibility | Test: removing ranking leaves the same eligible set |
| G6 | No scheme criterion stored as a column | Review models.py and migrations |
| G7 | No fabricated real scheme data; samples labelled | Query `schemes`: every row is `is_sample=1` unless added by the team with `source_url` and `last_verified_on` |
| G8 | Stateless matching; no PII stored or logged | Read /match code; log test; DB has no user-profile table |
| G9 | No hard-coded UI strings | grep JSX for literal text; compare en.json and kn.json key sets |
| G10 | No secrets in the repo | `git log -p \| grep -iE "secret\|password\|api_key"`; confirm .env is ignored |
| G11 | All tests, linters and formatters pass | `pytest`, `black --check`, `ruff check`, `npm run lint`, `npm test` |
| G12 | Fresh-clone run works from README | Follow README in a clean folder |
| G13 | Disclaimer visible on results and detail pages | Visual check in both languages |
| G14 | Phase report and PROGRESS.md updated | Files exist and are current |

## 3. Phase Gates

### Phase 0 gate
- [ ] Backend starts; `/health` pings the DB for real (stop the DB and confirm it reports failure).
- [ ] Frontend shows backend status through the dev proxy.
- [ ] Language toggle works and persists in sessionStorage.
- [ ] Alembic initialised and bound to the models Base.
- [ ] `.env.example` present; `.env` ignored.
- [ ] Runs on SQLite; `DATABASE_URL` switch for MySQL is documented.
- [ ] G1, G10, G11, G12, G14 pass.

### Phase 1A gate
- [ ] `alembic upgrade head` from an empty DB succeeds; seed is idempotent (run twice, row counts unchanged).
- [ ] 5 personas; each has 5 core and 3 to 5 specific questions in order, bilingual.
- [ ] Every operator tested incl. boundary values; between uses an inclusive range.
- [ ] UNKNOWN propagation tested for AND and OR groups.
- [ ] Scheme with zero rules is eligible; inactive, wrong-state and expired schemes are excluded; rolling deadlines allowed.
- [ ] Invalid persona gives 404; wrong type or enum value gives 422.
- [ ] At least 8 golden tests, each with expected scheme codes written by hand.
- [ ] `engine/` coverage >= 90 percent (`pytest --cov=app/engine`).
- [ ] G2 to G8 pass.

### Phase 1B gate
- [ ] All 5 personas complete the flow end to end.
- [ ] "Prefer not to say" removes the key from answers (not null, not 0).
- [ ] Income ranges map to documented numeric values; the boundary choice is explained in a comment.
- [ ] Refresh mid-wizard keeps answers; changing persona clears incompatible answers.
- [ ] Loading, empty and error states exist for each request.
- [ ] Sample banner and disclaimer shown.
- [ ] E2E passes; G9, G13 pass.

### Phase 2A gate
- [ ] SAW values lie in [0,1]; all-equal benefits give 0.5 benefit score; no division by zero with a single scheme.
- [ ] Expired schemes never ranked; ties deterministic.
- [ ] Weights come from the database and are normalised.
- [ ] `next_question` resolves at least one scheme in a test; tie-break rule verified.
- [ ] Detail and explain endpoints return bilingual reasons; nothing stored.
- [ ] Golden tests assert exact ranked order with arithmetic shown.
- [ ] G2 to G5 re-verified.

### Phase 2B gate
- [ ] Every screen works in English and Kannada; no missing-key console warnings.
- [ ] `docs/kn-review.md` lists all uncertain Kannada strings for a fluent reviewer.
- [ ] Filter chips filter correctly and counts are right.
- [ ] Follow-up flow changes results visibly.
- [ ] External links use `rel="noopener noreferrer"`.
- [ ] Print view readable; Lighthouse accessibility >= 90 on Landing, Wizard, Results (scores recorded).
- [ ] Keyboard-only run-through completed.

### Phase 3A gate
- [ ] A test enumerates every `/admin` route and proves 401 without a valid token.
- [ ] Expired and tampered JWTs are rejected.
- [ ] No default admin password in code; passwords are hashed.
- [ ] Rule validation rejects: bad operator for type, `between` without 2 items, enum value outside options, unknown attribute.
- [ ] Scheme created via the API appears in `/match` with no code change.
- [ ] Reminders are idempotent; fake-clock tests prove it; failures do not crash the scheduler.
- [ ] Rate limiting present on login and reminders (limitation documented).
- [ ] No secrets in logs or responses; G10 pass.

### Phase 3B gate
- [ ] Token not stored in localStorage; 401 logs the admin out.
- [ ] Invalid rule combinations cannot be saved and show clear messages.
- [ ] Rule builder produces the same JSON the API tests use (round-trip test).
- [ ] "Test rules" panel matches engine output.
- [ ] Admin routes absent from public navigation.
- [ ] Browser notification denied state handled gracefully.
- [ ] Admin E2E passes.

### Phase 4 gate
- [ ] Women and Low-Income added as data only (`git diff` shows no engine changes).
- [ ] Axe/Lighthouse >= 90; keyboard-only and screen-reader labels verified; contrast AA.
- [ ] Read-aloud falls back gracefully when no Kannada voice exists.
- [ ] Privacy notice present; log test proves answers are not logged; security headers set.
- [ ] 200-scheme performance test: `/match` p95 < 500 ms; indexes documented.
- [ ] Error and offline screens in both languages.
- [ ] DATA_ENTRY_GUIDE and ADMIN_GUIDE exist and use an invented example.
- [ ] No open Blocker/Major from earlier phases.

### Phase 5 gate
- [ ] `docker compose up` works from a clean clone.
- [ ] Test suite passes on MySQL at least once.
- [ ] CORS limited to the real frontend origin; JWT settings secure; no secrets in images or repo.
- [ ] DEPLOY.md followed successfully by someone who did not write it.
- [ ] Demo script rehearsed twice; backup recording exists.
- [ ] Final Pre-Demo Audit (section 4) passes.

## 4. Final Pre-Demo Audit
**Data truth**
- [ ] If real schemes are shown: each has `source_url`, `last_verified_on`, and a second-person sign-off recorded.
- [ ] No sample data appears in the production demo unless the banner is visible and the audience is told.
- [ ] Spot-check 10 schemes against their official pages: amounts, age and income limits, deadlines, documents.
**Correctness**
- [ ] Re-run all golden tests and 5 hand-made profiles per persona, comparing against official criteria.
- [ ] Boundary profiles (income exactly at limit, age exactly at threshold) behave as the official rule states.
**Resilience**
- [ ] Demo works with the network off (local backup) and after a cold start of the hosted backend.
- [ ] Admin credentials for the demo are not the development ones.
**Presentation**
- [ ] PPT claims match the product (personas, endpoints, stack, weights described as tunable assumptions).
- [ ] Known limitations slide is honest: sample or limited data, in-memory rate limiting, Kannada review status.

## 5. Auditor Prompt (paste in a FRESH chat)
```
You are an independent code auditor for the Jana-Nidhi project. Do NOT modify source code or tests. You may only run read-only commands, run the test suite, and create docs/audits/phase-N-independent-audit.md.

Read AGENTS.md and docs/AUDIT.md. Audit Phase N:
1. Run the Global Invariants G1 to G14 and the Phase N gate checklist. For each item give PASS or FAIL with evidence (command and output, or file:line). Do not accept the builder's own audit as evidence; re-verify.
2. Run: pytest -q, black --check, ruff check, npm run lint, and the frontend and E2E tests. Paste summaries.
3. Try to break it: send malformed /match bodies, empty answers, extreme numbers, wrong enum values, a persona/state combination with no schemes; try admin routes without a token. Report behaviour.
4. Hunt specifically for: UNKNOWN treated as FAIL, boundary off-by-one errors, expired schemes shown, ranking altering eligibility, hard-coded strings, missing Kannada keys, secrets or PII in code or logs, and tests that assert nothing meaningful.
5. Compare the builder's phase report against reality and list every discrepancy.

Output the report using the Report Template in docs/AUDIT.md, with findings sorted by severity (Blocker, Major, Minor), each with: ID, location, evidence, why it matters, and a suggested fix. End with a verdict: GATE PASSED or GATE FAILED, plus the exact list of items blocking the gate.
```

## 6. Report Template (copy to `docs/audits/phase-N-audit.md`)
```
# Phase N Audit
Date: ____   Auditor: builder / independent   Commit: ____

## Summary
Verdict: PASSED / FAILED     Blockers: _   Majors: _   Minors: _

## Global Invariants
| ID | Result | Evidence |
|----|--------|----------|
| G1 | | |
...

## Phase Gate Checklist
| Item | Result | Evidence |
|------|--------|----------|

## Commands Run
(command, then result summary)

## Findings
| ID | Severity | Location | Evidence | Why it matters | Suggested fix | Status |
|----|----------|----------|----------|----------------|---------------|--------|

## Discrepancies between report and reality
-

## Notes and accepted Minor items (with owner)
-
```
