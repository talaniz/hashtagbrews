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

## M3 verification

Use [the isolated PostgreSQL setup](../README.md#local-tests). The deterministic suite replays [26 captured cases](../homebrewdatabase/tests/catalog_baseline.json) using the 39 synthetic records defined in LegacyParity. Each key gives type, query, exact filters, order and page. Values are ordered primary keys. Empty searches, absent terms, comments, names, type-specific fields, both sort directions and a second page are covered. CatalogSearch also checks same-name ties, mixed types, immediate CRUD visibility, invalid inputs, escaped output and links. CatalogControls verifies ownership. Chrome logs in, creates Cascade, searches for an absent word then a comment, logs out and checks public visibility.

### Comparison and boundaries

Before retiring the dependency, the isolated M2 client queried Elasticsearch 5.6.16 on loopback port 59200 using the original views' query_string fields and all 13 hits per type as the maximum fixture population. Applied exact filters, name order and ten-row pages to the complete hit sets in the comparison harness because M2 exposed only the default first ten results. PostgreSQL 17 returned identical ordered IDs in 26/26 cases. An early probe included yeast flocculation by mistake. Excluding it to match the M2 view corrected the comparison. The regression suite verifies that exclusion.

IngredientSearchService.search accepts plain words (up to 200 characters and 20 whitespace-separated terms) with OR semantics across terms, using PostgreSQL simple full-text configuration. Search includes the first 16,000 characters of comments to bound vector size. The full text remains stored and visible. This is fixed-case parity. Tokenization of punctuation, advanced Elasticsearch operators and relevance order are outside it. The default order is name, then type and primary key. Service callers can select hop, grain or yeast, filter on country, grain_type or lab/yeast_type/yeast_form respectively, and reverse name order. Catalogue pages expose query and page. No schema changes. Measure larger catalogues before adding indexes since vectors are computed at query time.

### Fallback rehearsal

Keep writes paused for a real cutover or rollback and preserve a database backup. Return to the accepted M2 tree at 28a4328 with its pinned environment and an isolated empty legacy search instance. Keep it private. The three old push commands recreate mappings destructively, so only target new, empty indexes. Reindex every current PostgreSQL row by type and primary key, using the M2 save-hook document fields and current username. Refresh indexes, compare counts and rerun the matrix before serving traffic. Never restore stale search data over PostgreSQL.

Rehearsed on the disposable 39-row PostgreSQL database with the archived M2 tree and disposable indexes only. Recreated mappings, repopulated all documents from PostgreSQL and repeated the comparison. Baseline, comparison and fallback files were byte-identical (SHA-256 91d1ae6f81c2b710e1168ec503afacb52f9c20258091ba21a14f19aae518b769). Removed the isolated search container before running the replacement suite. No production rollout or rollback was performed.

## M4 verification

Use README isolated setup and a disposable PostgreSQL 17 service with Django 5.2, Python 3.13 and Chrome. Never target developer databases. Run python manage.py test homebrewdatabase.tests.test_inventory then the full deterministic and headless commands from README. Retain the named contract artifacts outside Git with revision, failures, correction history and independent evaluator.

- M4-1. With a synthetic owner and all three catalogue types, add, list, set a new balance, reauthenticate and remove. Verify stored decimals and row counts with fresh PostgreSQL reads. Retain the walkthrough and persistence log.
- M4-2. Check duplicates, zero and maximum, reject blank, excessive precision, unsupported units, fractional packages, malformed and negative values without changes. Compare catalogue before and after. Check migration drift. On disposable data migrate from 0018, seed and back up stock, reverse to 0018 and verify unchanged catalogue, migrate forward and restore stock. In service prefer reverting code and retaining the additive table. Never reverse a populated table without a verified restorable backup and paused writes.
- M4-3. Independent sessions for Alice, Bob and anonymous visitors. No foreign names, counts or mutations through list, search, detail or forged owner fields. Foreign IDs behave like missing rows. Missing CSRF rejected and GET never writes.
- M4-4. Exercise desktop and phone-width Chrome with seeded data. Inspect screenshots, browser recording, keyboard navigation, focus, labels, contrast, wrapping, empty results, invalid feedback, combined filters and clear action. Require usable controls without horizontal page scrolling. Retain actual dimensions and inspection results.
- Coordinator fixes failures in scope and repeats affected tests. Unrun checks block readiness. Apply AGENTS.md timebox and finding rules. Keep independent review records, clean diff, dependency audit, secret scan, CI logs and exact-head Devin results. Have a fresh E2E reviewer inspect both offline outputs. After Pixel merges, compare merged tree, verify main CI and obtain acceptance before final packet and stop.
