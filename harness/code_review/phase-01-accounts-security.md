# M1 security review

Branch `codex/m1-security-accounts`, range `955b2ab77dd185a6ad7654096efb9c50dd5c962b..b553c4f6026c23c4ba4b726b5852d08d0d4914f6`.

Scope covers accounts forms, views, URLs, templates and tests, ingredient views, navbar and ownership tests, PLANS.md and harness contracts, plan, state and verification.

Independent reviewer `/root/security` approved the implementation. Checked owner lookups, form fields, CSRF, redirect handling, logout and recovery. No additional permission or database changes. Diff checks passed. No P0–P3 findings. The reviewer did not rerun the suite. Coordinator runs passed 81 tests twice including live HTTP and in-memory email. No external email or production deployment tested.

The milestone remains open pending historical credential retirement evidence and final reviews. Synchronous reset timing and legacy dependency risks remain documented. No new deferrals.

## M1-4 follow-up, 2026-12-29

The owner accepted the known development scope and residual risk of unknown historical copies. Both known PostgreSQL login passwords changed. Django reconnected on both ports and the restarted preview generated a fresh signing key. No production deployment existed. Current CI uses separate settings. The earlier hold on missing blanket confirmation is superseded by this decision, subject to independent reassessment.
