# Execution Protocols (Single Source of Truth)

Consolidated operational protocols from *Refactoring (2nd Edition)* so rules are never duplicated or contradictory across files.

## 1. Commit Cadence & Revert-on-Red (Ch. 1, pp. 8-9, 21)

- After **every** green refactoring step, make a private local commit (e.g., `git commit -am "wip: Split Loop (227)"`).
- If a test turns red and the root cause is not spotted within seconds, immediately **revert to the last green commit** (`git checkout -- .` / `git reset --hard`) and redo the step in smaller increments.
- Before pushing to a shared repository, squash private micro-commits into clean, meaningful commits.

## 2. Published Interface Migration Mechanics (Ch. 2, p. 57; Ch. 6, pp. 126-128)

Use whenever callers live outside the current repository/team or cannot all be updated atomically:

1. Keep the old function/method signature intact.
2. `Extract Function (106)` on the body to create the new desired function (using a temporary name only if the name stays identical while parameters change).
3. Have the old function forward directly to the new function (passing default values if adding a parameter).
4. Mark the old declaration as `@deprecated` (or language equivalent) and test.
5. Migrate callers gradually over time, testing each.
6. Remove the old forwarding wrapper only once you are confident all callers have migrated (or retain permanently if external public contract requires it).

## 3. Long-Term Refactoring: Branch by Abstraction (Ch. 2, pp. 53-54)

Use when replacing a library, splitting a shared component, or untangling deep dependencies over weeks without halting feature delivery:

1. Introduce an abstraction layer (interface/adapter) in front of the current implementation.
2. Incrementally migrate callers to the new abstraction via small, always-green commits (Continuous Integration / trunk-based, daily integration).
3. Build the new implementation behind the same abstraction (use feature toggles if needed).
4. Switch traffic/wiring to the new implementation and verify.
5. Remove the old implementation (and the abstraction if no longer needed).

## 4. Database Refactoring: Expand-Contract / Parallel Change (Ch. 2, p. 61)

Never rename or drop a production column/table in a single release. Sequence across multiple safe releases:

1. **Expand:** Add the new column/table alongside the old one (nullable or defaulted); deploy without reading it yet.
2. **Dual-Write:** Update application write paths to write to *both* old and new columns atomically (within the same transaction) and run a batched backfill script for historical rows.
3. **Migrate Readers:** Switch application reads to the new column; monitor and verify parity in production.
4. **Contract:** Stop writing to the old column, wait through a rollback safety window, then drop the old column in a final migration.

## 5. Branching & Continuous Integration (Ch. 2, pp. 58-59)

- Long-lived feature branches fight refactoring by creating semantic merge conflicts (VCS merges text, not renamed symbols).
- Integrate with mainline daily (Trunk-Based Development / CI) using short-lived branches and feature toggles for incomplete features.

## 6. Performance Profiling Protocol (Ch. 2, pp. 64-67)

- Follow the **90% rule:** most execution time sits in a small fraction of code; constant micro-optimization wastes effort and degrades readability.
- **Procedure:** 1) Finish refactoring cleanly first -> 2) Run a profiler to measure real hot spots (never speculate) -> 3) Optimize *only* measured hot spots in small tested steps -> 4) Re-profile after each step -> 5) Revert any optimization that does not produce a measurable gain.
- *Exception:* Hard real-time systems (e.g., medical/avionics) use explicit per-component time/memory budgeting.
