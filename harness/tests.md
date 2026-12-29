# M0.5 verification

- B1 compares the ledger, library checkpoint and README with the approved hybrid sequence. M4 ends application work until the external library is accepted. M5 integrates it.
- B2 uses AIDD 0.9.0 with Python 3.11 or newer. Run the workflow module with the absolute repository path and the onboard preview and validate-contracts subcommands. Expect no missing files or conflicts and a valid contract. Parse both agent profiles as TOML. Profile presence alone does not prove delegation.
- B3 uses the [deterministic suite](../README.md#local-test-setup). Wait for PostgreSQL availability and a non-red Elasticsearch cluster before testing. Use disposable services only. Where ports conflict, match the temporary Compose host port to a temporary copy of the test settings and leave tracked settings unchanged.

On the 35473db application tree, Python 3.9.6, PostgreSQL 10 on loopback port 55432 and Elasticsearch 5.6.16 on 9200, the first run had 50 connection errors during search startup. After green cluster health, all 65 tests passed in 26.785 seconds without application changes. Legacy Selenium remains deferred to M2. No UI or backend behavior changed.

# M1 verification

Run the README deterministic suite with disposable services after search health is green. The initial focused tests failed on missing routes, missing fields, ownership, redirects and logout. Two additional tests reproduced case-variant email delivery and a mail outage returning an error. The integrated run passed 81 tests.

- M1-1 checks anonymous access, non-owner GET and POST, owner operations and missing CSRF across hops, grains and yeast.
- M1-2 covers registration, Django admin creation, missing login fields, internal redirects, external fallback and POST logout. The live HTTP test uses a real session and CSRF cookie.
- M1-3 compares unknown, inactive and active responses, delivery failures, stored recipients, password replacement and token reuse. Inspect the login and recovery screens. Only the in-memory email backend was tested. Synchronous mail timing may differ. Deployment requires trusted hosts, HTTPS and working mail delivery.
- M1-4 verifies both known database rotations, Django reconnection, the fresh preview signing key and separate CI configuration. See the owner decision in PLANS.md. Never copy secret material into a test or report.

### M1 live HTTP regression

[Run 52621333736](https://github.com/talaniz/hashtagbrews/actions/runs/52621333736) passed 59 ingredient tests but the account walkthrough lost its connection after login before the cross-owner GET. The test now requests a fresh connection per request, preserves session cookies, asserts the second user's login and closes its sessions. No retry or assertion bypass. Verify both suites on GitHub Actions using the updated revision.

[Run 52621751072](https://github.com/talaniz/hashtagbrews/actions/runs/52621751072) reproduced the disconnect despite the close header. Django 2.0.1 advertises HTTP/1.1 but handles one request per socket. The walkthrough now creates a separate Requests pool for each exchange and transfers cookies explicitly. Each call is bounded and the original HTTP assertions remain required.

## M2 verification

1. Follow the [local test setup](../README.md#local-tests). Run `manage.py check`, `manage.py makemigrations --check --dry-run` and both deterministic suites. Confirm no missing migrations and no failures. The baseline was 86 tests at ac8d639. Preserve the M1 ownership and account regressions.
2. Compare the 142 pre-change Dependabot records with both lock files. Check a clean install with `uv pip check` and audit each lock with pip-audit. An initial compile retained idna 2.6. Upgrading the lock resolved that finding. A Python audit does not cover the legacy search container. Verify default-branch alerts again after merge.
3. Rehearse on disposable databases only. Apply the M1 migrations at 2441211 on PostgreSQL 10, create one synthetic user and one owned hop, grain and yeast using bulk creation without indexing. Record counts and the names joined by owner. Take a custom-format pg_dump. Restore it into a newly created scratch database on PostgreSQL 17 with pg_restore and apply M2 migrations. Restore the unchanged archive to a second fresh PostgreSQL 10 scratch database to prove backup recovery. Never clean a source database. The initial restore conflicted with the public schema. Use `--clean --if-exists --exit-on-error` only on the new empty restore targets. Compare all four counts and joined names across the three copies. Keep original services untouched. A real rollback also requires stopping writes and reconciling any post-cutover changes.
4. Run the headless test separately after the deterministic suite. Verify login through the UI, hop creation and persistence after refresh, logout, anonymous read access and absence of mutation controls. Inspect the screenshot. The legacy Firefox suite was not run. Its deprecated Selenium API calls require a separate port.

### M2 Devin follow-up

The first restored data set had no legacy registration profile. Adding a synthetic profile reproduced the blocked user deletion. Apply, reverse and reapply the accounts migration on the restored scratch copy. Delete the synthetic account through the Django ORM and confirm both the profile and supervised child disappear while the seeded owner remains. Fresh installations have neither legacy table. The PostgreSQL regression creates both relations inside a rolled-back transaction.

Check case-distinct signup and exact duplicate rejection. Check that search transport ignores environment proxy settings. Both focused regressions failed before correction and passed afterward.
