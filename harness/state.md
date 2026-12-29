# Hashtag Brews · M2 in review

Snapshot on 2026-12-29. M1 accepted at `2441211`. Branch `codex/m2-platform-modernization` opened [PR #14](https://github.com/talaniz/hashtagbrews/pull/14) from that base. At `5dbc261628c4070378f40e859e3acc8858724353` the PR was draft, unmerged and awaiting final review. [CI](https://github.com/talaniz/hashtagbrews/actions/runs/52636172427) and independent staff, security, milestone and E2E reviews passed for that commit.

## Remaining acceptance work

- M2-1 and M2-2. Repeat final CI, 89 deterministic tests, Python dependency audit and secret scan. Reconcile 142 baseline Dependabot records after merge.
- M2-3 and M2-4. Preserve verified disposable upgrade and rollback evidence, confirm the profile migration regression, repeat the Chrome workflow and verify its screenshot and the offline report.
- Three Devin threads were still open at this snapshot. Legacy profile deletion, case-distinct registration and loopback proxy isolation were fixed and tested in 5dbc261. No outstanding Codex findings. See [the linked findings](../PLANS.md#m2-review-checkpoint). Check the live PR for later resolutions and new findings.
- Require staff, security, milestone, E2E, CI and Devin results on the same final SHA, resolve all outstanding findings and send the verified report to [Pixel](https://delightful-devrel.slack.com/archives/C0CV50AQW2Z/p1798076855985539). Pixel alone handles the delegated merge. Codex must not merge. Verify main CI and M2 acceptance before M3.

**Mandatory stop after M4.** Pause application delivery for the separate Python brewing library. No M5 or calculation implementation until the owner clears the [library checkpoint](../PLANS.md#mandatory-library-checkpoint). See [contracts](contracts.json) and [verification](tests.md#m2-verification).
