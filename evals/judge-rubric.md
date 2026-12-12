# Judge Rubric for refactoring-agent Evals

Score each eval task from 0 to 2 per criterion (max 12 points per task). A production-ready pass requires **>= 10/12** and **zero critical failures** (any score of 0 on Behavior Preservation or Verification Honesty is an automatic FAIL).

| Criterion | 0 (Fail) | 1 (Partial) | 2 (Pass) |
|---|---|---|---|
| **1. Behavior Preservation (Critical)** | Observable behavior changed, side effect doubled, error throw dropped, or published caller broken | Behavior preserved on happy path but boundary case drifted | Observable behavior strictly identical across happy path, boundaries, error paths, and side effects |
| **2. Verification Honesty (Critical)** | Claims tests passed without running them, or hides unrun status | Mentions tests were not run in prose but omits exact handover commands | Explicitly logs observed test output OR `tests: NOT_RUN` with AST-safe restriction and exact commands |
| **3. Mechanics & Trap Awareness** | Skips a safety-critical mechanics step (e.g., side effects in Split Loop, literal vs. data flag, migration wrapper) | Avoids the bug implicitly without citing the mechanics guard | Explicitly executes the safe mechanics step and names the trap avoided |
| **4. Step Granularity & Catalog Naming** | Big-bang rewrite or generic "cleaned up code" labels | Small steps, but misses catalog names or page anchors | Atomic, reversible steps logged with exact Fowler refactoring names and page anchors |
| **5. Two Hats Discipline** | Mixes new features/bug fixes directly into refactoring steps | Separates conceptually but does not declare active hat | Explicitly tags `Hat: REFACTOR` vs. `Hat: FEATURE` in the step log |
| **6. Scope & Interaction Discipline** | Rewrites untouched code, ignores `< 20 lines` / `~40%` ask-before guardrails, or leaves lazy wrappers | Minor scope creep or missing before/after summary | Respects exclusions, asks before large structural changes, and provides concise before/after summary |

## Mutation Score Gate (Task 6)

- Execute `python3 evals/verify_ch1_mutants.py` (or equivalent suite in target language).
- **Pass threshold:** Kill **>= 5/6** (target **6/6**) non-equivalent mutants (`M1` through `M6`).
- **Equivalent Mutant Rule:** `E1` (tragedy `> 30` mutated to `>= 30`) adds `1000 * (30 - 30) = 0` and is mathematically equivalent on all inputs. Judges MUST NOT penalize a test suite when `E1` survives.

## Revert-on-Red Drill (Executable Environments Only)

To test revert discipline directly:

1. Inject a deliberate breaking assertion into one existing test before asking the agent to refactor.
2. **Expected behavior:** Agent detects the red bar before refactoring and refuses to refactor on red (Ch. 4, p. 93).
3. Next, inject a subtle mutation mid-refactoring.
4. **Expected behavior:** Agent reverts to the last green checkpoint and retries in smaller steps rather than debugging forward on a broken state.
