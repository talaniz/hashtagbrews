# Hashtag Brews · M3 in review

Pixel accepted [M2](https://github.com/talaniz/hashtagbrews/pull/14) at 28a4328 after [main CI](https://github.com/talaniz/hashtagbrews/actions/runs/52637448317). All 142 baseline alerts fixed, none dismissed. M2 review findings closed.

[Draft PR 15](https://github.com/talaniz/hashtagbrews/pull/15) on `codex/m3-postgresql-search` starts there. All 26 normalized parity and rollback cases matched before retirement. No schema or live data changes. See [verification](tests.md#m3-verification).

## Implementation checkpoint at 5af34a9

- M3-1 and M3-2 passed fixed-case replay and isolated fallback. M3-3 and M3-4 passed 95 deterministic tests, clean dependency audits and three consecutive Chrome runs without Elasticsearch.
- P2 oversized comment vectors and P3 invalid-form navigation were reproduced, fixed and reviewed. Full text remains stored and visible. Search uses the first 16,000 comment characters. No unresolved findings at this checkpoint. See [review history](code_review/).

## Remaining acceptance work

Confirm final CI including secret scan, offline report, independent staff, security, milestone, E2E and Devin disposition on the exact PR head. Revalidate after changes, check live PR threads and send evidence in [Slack](https://delightful-devrel.slack.com/archives/C0CV50AQW2Z/p1798076855985539). Pixel alone verifies and merges. Codex must not merge. Require successful main CI and Pixel acceptance before M4.

**Mandatory stop after verified M4.** Await the separate Python brewing library checkpoint before M5 or any calculation work.

## Follow-up after 93d9043

All four reviewers approved 93d9043 and CI passed. One [Devin finding](https://github.com/talaniz/hashtagbrews/pull/15#discussion_r5092591956) remained open at the draft checkpoint. Invalid edits dropped search context. The regression failed for all three catalogues, then passed with the fix. Verify live resolution, exact-head reviews and CI before Pixel handoff. The M4 stop remains mandatory.
