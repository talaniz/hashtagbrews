# M4 private ingredient inventory

## Development practices

Specification, TDD, Feature-driven delivery

## Acceptance criteria

- M4-1 · Manage private stock across sessions

- M4-2 · Preserve catalogue and quantity integrity

- M4-3 · Isolate stock by authenticated owner

- M4-4 · Find and manage stock on desktop and mobile

## Build phases

1. F1 · Stock model and valid balances (M4-2).

2. F2 · Owner-scoped add, list, edit and removal (M4-1, M4-3) depend on F1.

3. F3 · Catalogue links, stock search and browser workflows (M4-4) depend on F2.

## Decisions and recovery

A user owns many independent stock rows. Resolve a real catalogue record on add and snapshot its name, type and source ID. Renames and deletions never erase or silently change private balances. This avoids exposing another user's stock through deletion restrictions. The tradeoff is that saved names can become stale. Account deletion cascades to its own stock. No catalogue writes.

Duplicates represent separate supplies. Adjustments set the absolute balance. Zero means depleted, removal is explicit. Store up to nine integer and three fractional digits, no rounding. Use g, kg, oz or lb for grain and hops and whole packages for yeast. No conversions. Use [verification and recovery](tests.md#m4-verification) and [weighted criteria](contracts.json). All checks feed one merge decision.
