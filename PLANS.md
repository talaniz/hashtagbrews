# Hashtag Brews Build Plan

## Delivery Ledger

| Milestone | Branch | Status | Gate Evidence |
| --- | --- | --- | --- |
| M0 Delivery Harness | `codex/phase-00-delivery-harness` | Complete | Merged to `main` at `f7bf1fa`; post-merge CI passed |
| Post-M0 Governance | `codex/post-m0-governance` | Merged | [PR 11](https://github.com/talaniz/hashtagbrews/pull/11), [main CI passed](https://github.com/talaniz/hashtagbrews/actions/runs/33221019667) at `35473db` |
| M0.5 AIDD adoption and baseline | `codex/phase-00-5-aidd-baseline` | Complete | [PR 12](https://github.com/talaniz/hashtagbrews/pull/12), [main CI passed](https://github.com/talaniz/hashtagbrews/actions/runs/52617732090) at 955b2ab |
| M1 Security and accounts | `codex/m1-security-accounts` | Complete | [PR 13](https://github.com/talaniz/hashtagbrews/pull/13), [main CI](https://github.com/talaniz/hashtagbrews/actions/runs/52630226855) passed at 2441211 |
| M2 Platform modernization | `codex/m2-platform-modernization` | Complete | [PR #14](https://github.com/talaniz/hashtagbrews/pull/14) · [main CI](https://github.com/talaniz/hashtagbrews/actions/runs/52637448317) at 28a4328 |
| M3 PostgreSQL search | `codex/m3-postgresql-search` | Complete · [PR 15](https://github.com/talaniz/hashtagbrews/pull/15) · [main CI](https://github.com/talaniz/hashtagbrews/actions/runs/52642543835) | [Search parity and rollback](harness/tests.md#m3-verification) |
| M4 Ingredient inventory | `codex/m4-ingredient-inventory` | In progress | Private stock tracking |
| **STOP after M4** | Separate Python repository | Existing wortmath project, owner checkpoint required | No application work until checkpoint cleared |
| M5 Library integration | From accepted M4 | Pending library checkpoint | Versioned dependency |
| M6 Recipe management | From accepted M5 | Pending M5 | Private recipe workflow |
| M7 Responsive HTMX UI | From accepted M6 | Pending M6 | Accessible browser flows |
| M8 MVP release readiness | From accepted M7 | Pending M7 | Release rehearsal |

## Approved Product Direction

The hybrid MVP lets homebrewers track their own ingredients and build private recipes. This plan supersedes the inventory-only sequencing on local branch `codex/phase-01-inventory-mvp` and the earlier recipe-first order. The database remains a reusable ingredient catalogue. Personal stock is separate from catalogue entries.

### Milestone outcomes and evidence

- **M0.5** Adopt AIDD, reconcile the roadmap and reproduce the deterministic baseline. See [contracts](harness/contracts.json). No application changes.
- **M1** Inspect `4bb779f` in the second checkout against the accepted base before selectively reusing changes and tests. Verify method, CSRF, ownership and redirect boundaries, session logout, account recovery privacy and the account flows below. Retain sanitized rotation evidence.
- **M2** Select supported Python, Django and PostgreSQL versions. Rehearse migrations and rollback on disposable data, compare row counts and run dependency checks. Establish headless browser coverage for authentication and ingredient flows before UI redesign. Isolate legacy search compatibility until M3.
- **M3** Compare both search implementations on fixed queries, filters, ordering and pagination. Demonstrate writes without Elasticsearch, rehearse fallback and remove the old dependency only after parity. Update CI accordingly.
- **M4** Verify two users can add, adjust and remove their own stock with explicit quantities and units. Test invalid amounts, persistence and cross-account denial. No formulation math.
- **M5** Pin a released library version. Verify adapter inputs, outputs, unit handling and errors against reference fixtures. Keep formulas out of Django.
- **M6** Exercise create, save, reopen, duplicate, archive and history with inventory-linked ingredients. Verify isolation between accounts and compare displayed calculations with library results.
- **M7** Exercise the screens below on mobile and desktop. Capture screenshots and keyboard, focus, contrast, loading and error checks.
- **M8** Finish the login hero, rehearse deployment, backup restoration and rollback, rerun security and browser checks and record the release decision. Publication requires destination authorization.

### Mandatory library checkpoint

After M4 acceptance, stop Hashtag Brews development and design the standalone library with the owner. Agree on name, public API, licensing and distribution before implementation. Use a separate repository and AIDD lifecycle. Require typed, framework-independent Python, minimal dependencies, explicit units, documented sources, independently verified fixtures with tolerances, semantic versions and pip installation.

| Library milestone | Deliverable |
| --- | --- |
| L0 | Project, packaging and test foundation |
| L1 | Measurements and unit conversions |
| L2 | Gravity, attenuation and alcohol |
| L3 | Hop utilization and bitterness |
| L4 | Beer color |
| L5 | Mash, efficiency and volumes |
| L6 | Recipe formulation and scaling |
| L7 | Validation, documentation and initial release |

Resume at M5 only after recording the accepted library release, installation proof, reference test results and owner confirmation to resume. No library implementation is part of M0.5 through M4.

### Product requirements

- Private recipe-creator MVP: owner-scoped recipes, reusable ingredients, batch and process settings, notes, duplicate/archive/history, and core OG, FG, ABV, IBU, color, and batch-size calculations.
- PostgreSQL native ingredient search replaces Elasticsearch after staged parity validation. The public contract is `IngredientSearchService.search(query, types, filters, sort, page)`.
- Django + HTMX provides the modern responsive application experience. The design handoff includes recipe library, recipe builder, ingredient search, recipe detail, and auth/onboarding screens.
- Authentication includes self-service registration, administrator-created accounts, secure login/logout, and privacy-preserving forgotten-password/reset-password flows.
- The login hero is a photorealistic backyard-wedding beer cheers, framed upward with hands, arms, and glasses only; no faces, logos, text, or watermarks. The interface must preserve form contrast and a usable mobile crop.

## Branch And Gate Policy

- Start each feature branch from the accepted `main` merge commit of the prior milestone. Do not stack unmerged milestone branches.
- Each milestone has exactly one end-of-milestone merge gate. The criteria below are evaluated together at that gate; they do not create additional approvals or phase boundaries.
- Every gate requires a clean worktree, focused diff, targeted tests, applicable security/dependency/secret scans, an independent review record under `harness/code_review/` using the role-specific names below, reviewer approval, merge to `main`, and post-merge verification.
- Review records are append-only. No unaccepted P0/P1 finding may cross a gate; P2/P3 findings need an explicit resolution or approved deferral.
- Every code-bearing pull request receives independent staff-level code review. Any executable or behavior-affecting change receives security review; tests, scripts, CI, dependencies, configuration, migrations, commands, and executable operational instructions are in scope.
- Before a milestone gate, an E2E phase review covers the complete phase diff and acceptance evidence. Low-risk work may use the same reviewer for separate code and security passes; complex, security-sensitive, or data-affecting work uses distinct reviewers, and security review remains distinct from E2E phase review.
- Use append-only records named `phase-XX-<title>-code.md`, with `-security.md` and `-e2e.md` where required. The main task records each finding as resolved, deferred, or cancelled as out of scope; no scope expansion is implicit. P0/P1 blocks the gate. P2/P3 deferrals require explicit gate approval.
- Documentation/comments-only pull requests are exempt only when no executable or behavior-affecting content is included. Embedded commands, scripts, CI snippets, dependency/configuration changes, or operational instructions require security review.
- Apply a two-hour default timebox to non-core environment, remote-service, credential, third-party, and flaky-infrastructure blockers. At the limit, stop and report attempts, evidence, impact, options, and a recommendation; extend only with a user decision recorded here or in conversation.
- GitHub Actions runs migrations and the deterministic Django test suite against PostgreSQL and, until M3 retirement, Elasticsearch on pull requests, pushes to `main`, and manually dispatched bootstrap runs. Legacy Selenium functional tests move to the M2 browser-modernization acceptance suite.
- Scope exception: credential removal and automated secret scanning were pulled forward from M1 to unblock the M0 remote CI push. Credential rotation remains an external M1 acceptance action and must be evidenced without recording secret material.
- The native Google Doc planning brief is created only after the M0 gate is accepted, using this file as its source of truth.

## Deferred Scope

- Equipment profiles, fermentation monitoring, commerce, public recipe discovery and sharing.
- Vendor inventory, ordering, and brew-day workflow.
- Water chemistry, carbonation, and advanced style-fit scoring.

## M0 Acceptance Evidence

- Branch starts from the `main` migration baseline commit `63a69b45bf80cc58125710baffc49b93bef1153f`.
- Root `AGENTS.md` defines security, quality, and milestone gate requirements.
- Root `PLANS.md` captures branch sequence, product decisions, deferred scope, and gate evidence.
- `harness/code_review/phase-00.md` records the M0 review and establishes the required review format for later phases.
- `.github/workflows/tests.yml` establishes the baseline GitHub Actions test job.
- Deprecated Travis configuration and obsolete settings containing tracked credentials are removed; GitHub Actions runs a working-tree secret scan.
- Local test bootstrap is documented with Python 3.9, a project virtual environment, and disposable PostgreSQL 10/Elasticsearch 5.6 services in `docker-compose.test.yml`.
- On 2026-08-28, `homebrewdatabase.tests` and `accounts.tests` passed: 65 tests, 0 failures. The legacy Selenium suite requires Firefox and `geckodriver`; its aggregate-run stability remains an M2 browser-modernization risk.
- Remote CI passed on commit `6518865`: the SHA-pinned Gitleaks scan and Django test jobs both succeeded. The final M0 review has no code/config findings; the gate approver accepted deferral of external credential rotation to M1.
- Legacy Selenium functional tests remain outside GitHub Actions. M2 will baseline their state and choose a modern headless browser-test approach before changing them.
- M0 merged to `main` through pull request #10 on 2026-08-28. Its post-merge GitHub Actions run passed on `f7bf1fa`.

## M1 evidence

The accepted M0.5 tree matches the reviewed revision. Reused the ownership checks, test cases and POST logout pattern from 4bb779f without changing the other checkout. Django LoginView replaces manual authentication. Recovery uses the stored recipient, neutral responses and single-use links. See [verification](harness/tests.md).

GitHub reported eight critical Dependabot records for four advisories across Django and urllib3 (125/123, 99/98, 97/96 and 8/7). No dependency fixes claimed. Prioritize supported versions and recheck alerts in M2. Keep the legacy stack isolated. No production deployment.

M0 recorded old Django signing keys and PostgreSQL credentials in obsolete Travis and local settings. The approved M1-4 scope below governs verification. Never include values in evidence.

### Development and CI clarification

The owner confirmed the site never launched in production. Local database password reuse is uncertain. The two running project PostgreSQL containers and one unstarted container had no historical password match in their startup configuration. Startup configuration alone could not establish live role retirement.

GitHub Actions is the sole project CI workflow. The secret scan and Django jobs passed on main at 955b2ab. Removed the empty unreferenced Travis settings module. Repository webhook state is separate from tracked configuration.

### M1-4 owner decision, 2026-12-29

The owner approved verification of known development credentials as sufficient for M1. Unknown historical copies remain an accepted residual risk. This replaces the earlier request for a blanket retirement attestation. Investigate and rotate any additional active credentials discovered later.

Both running project database logins were rotated after backups. New TCP and Django connections succeeded, with unchanged public table counts. The restarted preview generated a fresh Django signing key. Eight preview routes passed. GitHub Actions uses separate disposable settings. See the [security review](harness/code_review/phase-01-accounts-security.md).

### Devin review follow-up

Coordinate with Pixel for each Hashtag Brews PR. The delivery thread owns triage, fixes and verification. Share the PR and reviewed revision with Pixel, reconcile each finding and record any remaining disagreement. Check comments and unresolved threads after every new review, including after marking ready. A successful Devin status only indicates that analysis completed. Keep changes in draft during fixes, repeat affected reviews and CI and leave merge to Pixel under delegated authority.

PR 13 at 57f47e9 had four findings. Regression tests reproduced all four before changes. The revised login and registration forms preserve password whitespace. Inactive login failures use the same message as unknown accounts. Anonymous logout leaves session state intact. Catalogue actions depend on database ownership even when search metadata is stale. A follow-up fixed whitespace-only signup. All five threads were resolved before M1 acceptance.

## M2 platform modernization

M1 accepted at 2441211e38c8e85249a45f3c2da8f3178fd39c8c. Its tree matches ac8d639dc2ec65a3da1bbcd87458b76635f5439d. All 86 tests and independent reviews passed. Five Devin threads resolved. Pixel confirmed the post-merge run and authorized M2 in the [coordination thread](https://delightful-devrel.slack.com/archives/C0CV50AQW2Z/p1798584753788049).

The starting Dependabot snapshot contains 142 records across two manifests, including 8 critical and 46 high. Record counts include duplicated requirements. Verify installed versions separately and check default-branch alerts again after merge.

Target Python 3.13, Django 5.2 LTS and PostgreSQL 17. Keep the legacy search service isolated through M2. M3 owns search replacement. Leave existing development databases untouched. Pixel owns merge after matching independent reviews, CI and Devin checks. Stop after M4.

Initial local M2 verification passed 86 deterministic tests and one headless Chrome workflow. The disposable PostgreSQL 10 → 17 rehearsal and restore to 10 preserved the owner join and one row in each of the four seeded tables. The first restore failed on the public schema. [Verification notes](harness/tests.md#m2-verification) record the recovery. Both Python manifests passed pip-audit after refreshing idna. CI and review results must be checked on the published revision. The legacy Firefox suite is outside the new headless gate.

### M2 review checkpoint

[PR #14](https://github.com/talaniz/hashtagbrews/pull/14) was draft and unmerged on 2026-12-29 at implementation revision `5dbc261628c4070378f40e859e3acc8858724353`. [CI](https://github.com/talaniz/hashtagbrews/actions/runs/52636172427), staff, security, milestone and E2E reviews passed on that revision. No open independent Codex findings. Recheck GitHub for the current head before acting on this snapshot.

| Criterion | Evidence at the checkpoint | Remaining verification |
| --- | --- | --- |
| M2-1 Runtime | 89 deterministic tests passed on Python 3.13, Django 5.2 and PostgreSQL 17 | Confirm CI on the final revision |
| M2-2 Dependencies | Both Python locks audited clean, secret scan passed | Verify final audit and compare Dependabot alerts after merge. Elasticsearch 5.6 is isolated until M3 |
| M2-3 Data | Synthetic upgrade and rollback preserved counts and ownership. Profile migration reversed and reapplied successfully | Confirm the migration regression remains green |
| M2-4 Browser | Headless Chrome passed login, creation, refresh, logout and anonymous access | Verify final browser artifact and offline report |

Three Devin threads were open at this checkpoint. All fixes are in 5dbc261. [Legacy deletion](https://github.com/talaniz/hashtagbrews/pull/14#discussion_r5092276875) now cascades through both profile tables. [Registration](https://github.com/talaniz/hashtagbrews/pull/14#discussion_r5092276990) accepts case-distinct names and rejects exact duplicates. [Search transport](https://github.com/talaniz/hashtagbrews/pull/14#discussion_r5092277117) ignores environment proxies. Require current-head Devin follow-up and zero outstanding threads before merge.

Pixel holds delegated merge authority. Codex owns fixes, verification and the final evidence handoff in the existing Slack thread. Repeat independent reviews, CI and Devin review on each changed head. Wait for Pixel's merge, main CI, alert reconciliation and accepted gate before M3. **Mandatory stop after M4.** No M5 or brewing calculations until the standalone library checkpoint is cleared and the owner explicitly authorizes resumption.

## M3 implementation checkpoint

Pixel accepted M2 at 28a4328 with all 142 baseline alerts fixed. The [M3 comparison](harness/tests.md#m3-verification) and rollback passed 26/26 cases before retirement. Plain-word search uses deterministic ordering and PostgreSQL as the only data store. No outstanding findings at implementation checkpoint. Confirm all four [criteria](harness/contracts.json), audits, independent reviews, Actions and exact-head Devin clearance. Record findings and validate fixes before [Pixel handoff](harness/state.md). Pixel alone verifies and merges. Await green main CI and Pixel acceptance before M4. **Mandatory stop after verified M4** for the standalone brewing library.

Independent review of c733359 identified P2 unbounded comment vectors and P3 missing pagination after invalid forms. Both reproduced and resolved. Full comments remain stored, with a 16,000-character search prefix. All 95 tests passed. Chrome passed three times after waiting for navigation and result text. Exact-head rechecks and Pixel handoff remain required.

### M3 Devin follow-up

At 93d9043 all four independent reviews and [CI](https://github.com/talaniz/hashtagbrews/actions/runs/52640995922) passed. [Devin found lost search context](https://github.com/talaniz/hashtagbrews/pull/15#discussion_r5092591956) on invalid edits. Returned to draft. Reproduced on all three catalogues and preserved query and page through modal links, POST actions and retry links. Repeat exact-head reviews, Actions and Devin verification. Merge remains with Pixel.

## M4 delivery

[Pixel accepted M3](https://delightful-devrel.slack.com/archives/C0CV50AQW2Z/p1798589592794999) at 19804323abd8e74c94346224512d66c3884a7fb8. Devin's edit finding was resolved and PR 15 merged. See [M4 contract](harness/contracts.json), [decisions](harness/build_plan.md) and [verification](harness/tests.md#m4-verification). All four criteria are mandatory. Pixel verifies the exact reviewed head and alone merges. Confirm main CI, acceptance and the local delivery packet, then stop. The separate wortmath project already exists. No M5, library work or AIDD changes.

### M4 review history

At 9858e1e the inventory tests, 100-test regression, rollback rehearsal and Chrome workflows passed. Independent staff and milestone reviews found offscreen catalogue links before Selenium auto-scrolled. Security approved. Correct F3 by moving Add next to the name and checking layout before interaction on every catalogue. Retain failures and revised captures under the external M4 evidence directory.

[Draft PR 16](https://github.com/talaniz/hashtagbrews/pull/16) at 0316e42 passed independent staff, security, milestone and E2E assessment. Both reports of the same layout finding are resolved. Repeat exact-head verification and validate the evaluation and PR summary after these records. See the PR for current dispositions. Pixel retains merge authority.

### M4 tablet correction

At 5d0b3af independent reviewers and Actions passed. [Devin identified tablet overlap](https://github.com/talaniz/hashtagbrews/pull/16#discussion_r5117752738). Chrome reproduced a 101px fixed header obscuring a heading starting at 70px. Apply compact navigation on all tablet pages, truncate long display names and hide the two unimplemented placeholder links at the small Bootstrap breakpoint. Keep inventory visible. Added real Chrome assertions at 768, 991 and 992px. Reconfirm all reviews and provider results on the corrective revision.
