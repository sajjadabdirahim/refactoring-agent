# Web Catalog Extensions, 1st-Edition Aliases, and Tag Index

Parsed from Martin Fowler's canonical online catalog (`https://refactoring.com/catalog/`), which extends the 61 print refactorings in *Refactoring (2nd Edition)* with 5 web-edition refactorings (66 total), 31 legacy/IDE aliases, and 20 topic tags.

**Provenance note:** Entries in Section 1 appear in the canonical online catalog (`refactoring.com/catalog/`) and/or 1st Edition, not as numbered chapters in the 2019 print 2nd Edition. They are tagged `[WEB]` to preserve strict print-vs-web auditability.

## 1. Web-Edition Refactorings (5 Entries)

### Replace Control Flag with Break `[WEB]`

- **Aliases:** `Remove Control Flag`
- **Tags:** `simplify-conditional-logic`, `remove`, `variables`
- **When:** A boolean variable (e.g., `found = false`) exists solely to control loop termination or skip remaining iterations.
- **When NOT:** The flag actually carries domain state needed *after* the loop (use `Return Modified Value` or `Extract Function` with early `return` instead).
- **Mechanics:** 1) If the loop can be extracted cleanly into its own function, `Extract Function (106)` so `return` replaces the flag -> 2) Otherwise, replace each assignment that sets the control flag to exit with `break` (or `return` / `continue` as appropriate) -> 3) Remove the control flag declaration and loop guard condition -> 4) Test after each change.
- **Trap:** Replacing a flag assignment with `break` when cleanup or post-loop statements *inside* the loop body still need to run on that iteration.
- **Inverse:** None cataloged.

### Replace Error Code with Exception `[WEB]`

- **Aliases:** None
- **Tags:** `refactoring-apis`, `errors`
- **When:** A function returns sentinel error codes (`-1`, `null`, status integers) that force callers to write tangled error-checking chains and risk silently ignoring failures.
- **When NOT:** The condition is an expected, normal domain outcome rather than an exceptional failure (use `Replace Exception with Precheck` or a Result/Option type), or the language idiomatically uses explicit error returns (e.g., Go `val, err`).
- **Mechanics:** 1) Decide checked vs. unchecked exception (prefer unchecked for programmer/unexpected failures) -> 2) Add a `try/catch` around callers or a wrapper function so tests stay green during transition -> 3) Change the callee to throw the exception instead of returning the error code -> 4) Migrate callers from checking the error code to handling (or propagating) the exception, testing each -> 5) Remove the old error-code return path and unused error constants -> 6) Test.
- **Trap:** Throwing an exception before callers are prepared to catch or handle it crashes production flows; verify that exception boundaries (HTTP/CLI/job handlers) map the exception cleanly.
- **Inverse:** None cataloged.

### Replace Exception with Precheck `[WEB]`

- **Aliases:** `Replace Exception with Test`
- **Tags:** `refactoring-apis`, `errors`
- **When:** A caller relies on catching an exception (`IndexOutOfBounds`, `KeyError`, empty-pool error) for a predictable, routine condition that could be checked upfront.
- **When NOT:** Checking upfront creates a race condition (TOCTOU, e.g., checking file existence before opening a file in concurrent I/O; handle the open error directly instead).
- **Mechanics:** 1) Add a conditional precheck (`if`) before the operation -> 2) Move the `catch` block body into the `else` (or guard) branch of the precheck -> 3) Add an assertion inside the `catch` block to prove it is no longer reached -> 4) Test -> 5) Remove the `try/catch` block -> 6) Test.
- **Trap:** Introducing a check-then-act race condition on shared mutable state, filesystems, or concurrent pools.
- **Inverse:** None cataloged.

### Replace Magic Literal `[WEB]`

- **Aliases:** `Replace Magic Number with Symbolic Constant`
- **Tags:** `organizing-data`, `variables`
- **When:** A raw numeric or string literal (e.g., `9.81`, `0.05`, `"ADMIN"`) appears in expressions where its domain meaning is not self-evident or where it is repeated across multiple places.
- **When NOT:** The literal is only used in a single, obvious local context (e.g., `i = 0`, `n / 2` in a well-named `half(n)` function) or when a function/enum (`Replace Primitive with Object (174)`) expresses the concept better than a bare constant.
- **Mechanics:** 1) Declare a well-named constant (`const`/`final`) holding the literal -> 2) Replace each occurrence of the literal that shares the **exact same semantic meaning** with the constant -> 3) Test.
- **Trap:** Blindly replacing every identical number (`2`) that happens to represent two *different* concepts (e.g., `MAX_RETRIES = 2` vs. `PAIR_SIZE = 2`) creates false coupling.
- **Inverse:** None cataloged.

### Return Modified Value `[WEB]`

- **Aliases:** None
- **Tags:** `refactoring-apis`, `variables`
- **When:** A function calculates a value by mutating an outer-scope variable or an input parameter, hiding data flow from readers.
- **When NOT:** The function legitimately updates multiple distinct fields on a cohesive object (keep as a modifier method under `Separate Query from Modifier (306)`).
- **Mechanics:** 1) Have the function return the modified value explicitly -> 2) Update callers to assign the returned value (`x = calculateX(...)`) -> 3) Make the calculation inside the function operate on a local variable instead of mutating outer state -> 4) Test.
- **Trap:** Missing a caller that relied on the in-place side effect without capturing the return value.
- **Inverse:** None cataloged.

## 2. Complete Alias & 1st-Edition Name Resolution Table (31 Aliases)

Use this lookup whenever a user, IDE menu, or legacy guide cites a 1st-edition or alternate name:

| Alias / 1st-Edition Name | Canonical 2nd-Edition Name | Reference Location |
|---|---|---|
| Add Parameter | `Change Function Declaration (124)` | `references/mechanics-ch6-8.md` |
| Change Signature | `Change Function Declaration (124)` | `references/mechanics-ch6-8.md` |
| Consolidate Duplicate Conditional Fragments | `Slide Statements (223)` | `references/mechanics-ch6-8.md` |
| Encapsulate Field | `Encapsulate Variable (132)` | `references/mechanics-ch6-8.md` |
| Extract Method | `Extract Function (106)` | `references/mechanics-ch6-8.md` |
| Extract Subclass | `Replace Type Code with Subclasses (362)` | `references/mechanics-ch9-12.md` |
| Inline Method | `Inline Function (115)` | `references/mechanics-ch6-8.md` |
| Inline Temp | `Inline Variable (123)` | `references/mechanics-ch6-8.md` |
| Introduce Explaining Variable | `Extract Variable (119)` | `references/mechanics-ch6-8.md` |
| Introduce Null Object | `Introduce Special Case (289)` | `references/mechanics-ch9-12.md` |
| Move Method | `Move Function (198)` | `references/mechanics-ch6-8.md` |
| Parameterize Method | `Parameterize Function (310)` | `references/mechanics-ch9-12.md` |
| Remove Assignments to Parameters | `Split Variable (240)` | `references/mechanics-ch9-12.md` |
| Remove Control Flag | `Replace Control Flag with Break [WEB]` | `references/web-catalog-and-aliases.md` |
| Remove Parameter | `Change Function Declaration (124)` | `references/mechanics-ch6-8.md` |
| Rename Function | `Change Function Declaration (124)` | `references/mechanics-ch6-8.md` |
| Rename Method | `Change Function Declaration (124)` | `references/mechanics-ch6-8.md` |
| Replace Constructor with Factory Method | `Replace Constructor with Factory Function (334)` | `references/mechanics-ch9-12.md` |
| Replace Data Value with Object | `Replace Primitive with Object (174)` | `references/mechanics-ch6-8.md` |
| Replace Exception with Test | `Replace Exception with Precheck [WEB]` | `references/web-catalog-and-aliases.md` |
| Replace Inheritance with Delegation | `Replace Superclass with Delegate (399)` | `references/mechanics-ch9-12.md` |
| Replace Magic Number with Symbolic Constant | `Replace Magic Literal [WEB]` | `references/web-catalog-and-aliases.md` |
| Replace Method with Method Object | `Replace Function with Command (337)` | `references/mechanics-ch9-12.md` |
| Replace Parameter with Explicit Methods | `Remove Flag Argument (314)` | `references/mechanics-ch9-12.md` |
| Replace Parameter with Method | `Replace Parameter with Query (324)` | `references/mechanics-ch9-12.md` |
| Replace Record with Data Class | `Encapsulate Record (162)` | `references/mechanics-ch6-8.md` |
| Replace Subclass with Fields | `Remove Subclass (369)` | `references/mechanics-ch9-12.md` |
| Replace Type Code with Class | `Replace Primitive with Object (174)` | `references/mechanics-ch6-8.md` |
| Replace Type Code with State/Strategy | `Replace Type Code with Subclasses (362)` | `references/mechanics-ch9-12.md` |
| Self-Encapsulate Field | `Encapsulate Variable (132)` | `references/mechanics-ch6-8.md` |
| Split Temp | `Split Variable (240)` | `references/mechanics-ch9-12.md` |

## 3. Official 20-Tag Catalog Index (`refactoring.com/catalog/`)

Quick tag-based filtering across all 66 refactorings:

- **Chapter-level tags (7):**
  - `basic` -> Ch. 6 (`references/mechanics-ch6-8.md`)
  - `encapsulation` -> Ch. 7 (`references/mechanics-ch6-8.md`)
  - `moving-features` -> Ch. 8 (`references/mechanics-ch6-8.md`)
  - `organizing-data` -> Ch. 9 (`references/mechanics-ch9-12.md`) + `Replace Magic Literal [WEB]`
  - `simplify-conditional-logic` -> Ch. 10 (`references/mechanics-ch9-12.md`) + `Replace Control Flag with Break [WEB]`
  - `refactoring-apis` -> Ch. 11 (`references/mechanics-ch9-12.md`) + `Replace Error Code with Exception [WEB]`, `Replace Exception with Precheck [WEB]`, `Return Modified Value [WEB]`
  - `dealing-with-inheritance` -> Ch. 12 (`references/mechanics-ch9-12.md`)
- **Cross-cutting concern tags (13):**
  - `collections` -> `Encapsulate Collection (170)`, `Split Loop (227)`, `Replace Loop with Pipeline (231)`
  - `delegation` -> `Hide Delegate (189)`, `Remove Middle Man (192)`, `Replace Subclass with Delegate (381)`, `Replace Superclass with Delegate (399)`
  - `errors` -> `Introduce Assertion (302)`, `Replace Error Code with Exception [WEB]`, `Replace Exception with Precheck [WEB]`
  - `extract` -> `Extract Function (106)`, `Extract Variable (119)`, `Extract Class (182)`, `Extract Superclass (375)`
  - `fragments` -> `Move Statements into Function (213)`, `Move Statements to Callers (217)`, `Slide Statements (223)`, `Replace Inline Code with Function Call (222)`
  - `grouping-function` -> `Combine Functions into Class (144)`, `Combine Functions into Transform (149)`, `Split Phase (154)`
  - `immutability` -> `Encapsulate Collection (170)`, `Split Variable (240)`, `Replace Derived Variable with Query (248)`, `Change Reference to Value (252)`, `Remove Setting Method (331)`
  - `inline` -> `Inline Function (115)`, `Inline Variable (123)`, `Inline Class (186)`
  - `parameters` -> `Change Function Declaration (124)`, `Introduce Parameter Object (140)`, `Parameterize Function (310)`, `Remove Flag Argument (314)`, `Preserve Whole Object (319)`, `Replace Parameter with Query (324)`, `Replace Query with Parameter (327)`
  - `remove` -> `Remove Dead Code (237)`, `Remove Middle Man (192)`, `Remove Flag Argument (314)`, `Remove Setting Method (331)`, `Remove Subclass (369)`, `Collapse Hierarchy (380)`, `Replace Control Flag with Break [WEB]`
  - `rename` -> `Change Function Declaration (124)`, `Rename Variable (137)`, `Rename Field (244)`
  - `split-phase` -> `Split Phase (154)`, `Combine Functions into Transform (149)`
  - `variables` -> `Extract Variable (119)`, `Inline Variable (123)`, `Encapsulate Variable (132)`, `Rename Variable (137)`, `Replace Temp with Query (178)`, `Split Variable (240)`, `Replace Derived Variable with Query (248)`, `Replace Magic Literal [WEB]`, `Replace Control Flag with Break [WEB]`, `Return Modified Value [WEB]`
