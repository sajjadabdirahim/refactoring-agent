# Legacy Safety-Net Playbook and Self-Testing Code (Chapter 4 + Legacy Protocol)

Executable procedure for getting untested or legacy code safely under test before refactoring (Ch. 2 pp. 59-60; Ch. 4 pp. 85-100).

## 1. Legacy Safety-Net Playbook (Numbered Workflow)

Never refactor untested code ad hoc. Follow this exact sequence:

1. **Identify a Seam (Feathers, cited p. 60):** Locate a place where you can alter behavior or isolate dependencies (DB, network, clock, filesystem) without editing complex business logic (e.g., wrap `Date.now()` behind a `Clock` wrapper, p. 109, inject a repository, or isolate a pure calculation function).
2. **Write Characterization / Approval Tests:** Capture the *current* observable outputs (strings, JSON, return values, state transitions) as golden reference expectations, including:
   - Happy-path representative inputs
   - Boundary inputs: empty collections (`[]`), `0`, negative numbers (`-1`), empty strings (`""`), `null`/`NaN`, and invalid external inputs (pp. 96-98)
3. **Fault-Inject Every New Test (p. 91, 94):** Temporarily inject a deliberate bug into the production code (e.g., multiply a return value by `2` or flip a condition), run the test suite to confirm the new test turns **RED**, then immediately revert the injected fault and confirm **GREEN**.
   - *Pattern for existing code:* write test with placeholder expectation -> replace with actual observed output -> inject fault -> verify failure -> revert fault.
4. **Enforce Fresh Fixtures (pp. 94-95):** Always construct a fresh fixture inside `beforeEach` / `setUp`. Never share mutable objects in outer test scope (prevents order-dependent flakiness).
5. **Begin Refactoring:** Only now switch to `Hat: REFACTOR` and execute small catalog steps.

## 2. Core Self-Testing Rules (Chapter 4)

- **Fully Automatic & Self-Checking (p. 86):** Tests report clear pass/fail automatically; never rely on manually eyeballing console output.
- **Run Frequently (p. 92):** Run local unit tests after every refactoring step (every few minutes); run the full test suite at least daily.
- **Risk-Driven Coverage (pp. 93, 98-99):** Concentrate tests where complexity and failure risk live. Do not waste effort testing trivial field getters/setters. Incomplete tests that run beat complete tests never written.
- **Setup-Exercise-Verify (p. 95):** Structure tests cleanly (Arrange-Act-Assert / Given-When-Then). Prefer one verification focus per test so the first failure does not mask unrelated failures.
- **Internal vs. External Boundaries (p. 98):**
  - *External inputs (HTTP, JSON, UI, CLI):* Validate strictly and test invalid inputs explicitly.
  - *Trusted internal modules:* Avoid duplicating defensive validation; use `Introduce Assertion (302)` to fail fast on programmer assumptions.
- **Bug-Report Rule (p. 99):** Whenever a bug is reported, first write a unit test that reproduces and exposes the bug, verify it fails, then fix the bug.

## 3. Refactoring Without Tests / No Execution Environment Fallback

When tests do not yet exist OR the agent has no execution environment in the current session (pp. 59-60, 68-70):

1. **Disclose Honesty Status:** Mark every step-log entry `tests: NOT_RUN`. Never claim behavior is verified.
2. **Restrict to AST-Safe Automated Refactorings:** Only perform or recommend refactorings that the user's IDE / language server executes mechanically on the Abstract Syntax Tree (not regex text search/replace):
   - *Typically IDE-safe in statically typed toolchains (validate per toolchain):* `Rename Variable/Field`, `Change Function Declaration` (rename/reorder), `Extract Function`, `Inline Function` (non-polymorphic), `Extract Variable`, `Move Function`.
   - *NOT safe without tests (especially in dynamic languages):* `Split Loop`, `Slide Statements`, `Replace Conditional with Polymorphism`, `Introduce Special Case`, `Substitute Algorithm`, `Replace Subclass with Delegate`.
3. **Hand Over Exact Verification Commands:** Provide the exact test command(s) (e.g., `vendor/bin/phpunit --filter StatementTest` or `pytest tests/test_statement.py`) and any manual boundary checks the user must run before committing.
