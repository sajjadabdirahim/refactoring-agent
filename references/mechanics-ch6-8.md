# Mechanics Catalog Part 1: Chapters 6 to 8 (29 Refactorings)

Mechanics-first reference with safety traps, exceptions, and exact page anchors from *Refactoring (2nd Edition)*.

## Chapter 6: A First Set of Refactorings (11)

### Extract Function (106)

- **When:** Semantic distance between *what* a fragment does and *how* it does it; comments explaining a block.
- **When NOT:** Cannot give it a clearer name than the code itself, or too many locals are reassigned.
- **Mechanics:** 1) Create function named after intent -> 2) Copy fragment -> 3) Pass unmodified out-of-scope locals as params; move declaration inside if only used locally; return single reassigned local -> 4) Compile -> 5) Replace fragment with call -> 6) Test -> 7) Search for duplicates (`Replace Inline Code with Function Call (222)`).
- **Trap:** If >1 local variable is reassigned in the fragment, **abort extraction**; apply `Split Variable (240)` or `Replace Temp with Query (178)` first.
- **Inverse:** `Inline Function (115)`.

### Inline Function (115)

- **When:** Body is as clear as the name; excessive delegation; gathering badly factored functions before re-extracting.
- **When NOT:** Method is polymorphic (overridden in subclasses), recursive, or has complex multiple returns.
- **Mechanics:** 1) Confirm non-polymorphic -> 2) Find all callers -> 3) Replace each call with body (fitting args), testing after each -> 4) Remove definition.
- **Trap:** Inlining an overridden method breaks polymorphism silently. For tricky bodies, move one line at a time via `Move Statements to Callers (217)`.
- **Inverse:** `Extract Function (106)`.

### Extract Variable (119)

- **When:** Complex expression needs naming to reveal intent or aid debugging.
- **When NOT:** Name applies across a whole class/object (use `Extract Function (106)` / getter instead).
- **Mechanics:** 1) Confirm expression is side-effect-free -> 2) Declare immutable variable (`const`/`final`) set to expression -> 3) Replace occurrences one by one, testing each.
- **Trap:** Extracting an expression with side effects changes evaluation timing or count.
- **Inverse:** `Inline Variable (123)`.

### Inline Variable (123)

- **When:** Variable name adds no clarity over the expression, or temp blocks another refactoring.
- **When NOT:** RHS has side effects or variable is reassigned.
- **Mechanics:** 1) Confirm RHS is side-effect-free -> 2) Make variable immutable and test to prove single assignment -> 3) Replace references with RHS, testing each -> 4) Remove declaration and test.
- **Trap:** Inlining a mutated or impure expression duplicates side effects or alters value.
- **Inverse:** `Extract Variable (119)`.

### Change Function Declaration (124)

- **When:** Renaming a function or adding/removing/adjusting parameters to improve software "joints."
- **When NOT:** Never use Simple Mechanics on published interfaces or polymorphic methods with many callers.
- **Mechanics (Simple):** 1) If removing param, confirm unused -> 2) Change declaration -> 3) Update all callers -> 4) Test. (Separate renames from param changes.)
- **Mechanics (Migration):** 1) Refactor body if needed -> 2) `Extract Function (106)` with temp name -> 3) Adjust params on new function (add assertion if dynamic language) -> 4) Test -> 5) `Inline Function (115)` old function into callers gradually (or pause + deprecate for published APIs; see `references/protocols.md`) -> 6) Rename back -> 7) Test.
- **Trap:** Changing name and params in one shot makes failures hard to diagnose; missing a polymorphic sibling breaks dispatch.
- **Inverse:** Self-inverse.

### Encapsulate Variable (132)

- **When:** Mutable data with scope wider than a single function; before moving or renaming widely accessed data.
- **When NOT:** Immutable constants or tiny local temps.
- **Mechanics:** 1) Create getter/setter functions -> 2) Static check -> 3) Replace references one by one (test each) -> 4) Restrict variable visibility -> 5) Test -> 6) For record values, return a copy or apply `Encapsulate Record (162)`.
- **Trap:** Encapsulating the reference alone does not stop callers from mutating fields inside a returned object/array.
- **Inverse:** None cataloged.

### Rename Variable (137)

- **When:** Variable name obscures intent, especially persistent fields or wide-scope variables.
- **When NOT:** Published variable referenced from external codebases you cannot edit.
- **Mechanics:** 1) If wide scope and mutable, `Encapsulate Variable (132)` first -> 2) If constant, declare new name copying old and migrate gradually -> 3) Replace all references -> 4) Test.
- **Trap:** Text search/replace in dynamic languages can rename unrelated symbols with the same identifier.
- **Inverse:** Self-inverse.

### Introduce Parameter Object (140)

- **When:** Same group of 2-3+ data items repeatedly travels together across function signatures.
- **When NOT:** Parameters only coincide once by accident.
- **Mechanics:** 1) Create cohesive class/record (prefer value object) -> 2) Test -> 3) Add new object param via `Change Function Declaration (124)` -> 4) Update callers to pass object -> 5) Switch body to read from object -> 6) Remove old params and test.
- **Trap:** Using a dumb mutable map instead of a proper class misses the chance to attract behavior (Feature Envy).
- **Inverse:** None cataloged.

### Combine Functions into Class (144)

- **When:** A group of functions operates closely on a common body of data (often passed as shared arguments).
- **When NOT:** Data is purely read-only and never mutated downstream (consider `Combine Functions into Transform (149)`).
- **Mechanics:** 1) `Encapsulate Record (162)` on common data -> 2) `Move Function (198)` for each operating function into the class -> 3) Extract shared logic into methods.
- **Trap:** Moving functions without encapsulating the underlying record first leaves split ownership.
- **Inverse:** None cataloged.

### Combine Functions into Transform (149)

- **When:** Multiple derived calculations run on the same read-only input record.
- **When NOT:** **Do NOT use if source data is mutated later**; cached derived fields will go stale (use `Combine Functions into Class (144)` instead).
- **Mechanics:** 1) Create transform function that deep/shallow copies input record -> 2) Pick one calculation, move into transform, store on enriched record -> 3) Switch callers to read enriched field -> 4) Test -> 5) Repeat.
- **Trap:** Mutating the input record in place instead of cloning corrupts caller state.
- **Inverse:** None cataloged.

### Split Phase (154)

- **When:** One chunk of code handles two distinct concerns in sequence (e.g., parsing + calculation, calculation + formatting).
- **When NOT:** The two concerns are tightly interleaved with back-and-forth state updates.
- **Mechanics:** 1) `Extract Function (106)` on second phase -> 2) Test -> 3) Introduce intermediate data structure param to phase two -> 4) Test -> 5) Move phase-one inputs/calculations into intermediate structure one by one, removing redundant params from phase two -> 6) `Extract Function (106)` on phase one -> 7) Test.
- **Trap:** Passing mutable shared references instead of an immutable intermediate data structure couples the phases back together.
- **Inverse:** None cataloged.

## Chapter 7: Encapsulation (9)

### Encapsulate Record (162)

- **When:** Mutable raw record/hash/JSON structure passed around and mutated directly.
- **When NOT:** Immutable result record (e.g., `Split Phase` output) with simple read-only fields.
- **Mechanics:** 1) `Encapsulate Variable (132)` holding the record -> 2) Wrap raw record in a class with raw-data getter -> 3) Test -> 4) Create functions returning the class instance -> 5) **Migrate writers first** (add setters/updaters on class and switch all write sites) -> 6) **Prove completeness** by returning a deep copy or read-only proxy from the raw getter and running tests -> 7) Migrate readers to class accessors -> 8) Remove raw getter.
- **Trap:** Migrating readers before writers or skipping the deep-copy/read-only proof leaves hidden mutation paths bypassing the class.
- **Inverse:** None cataloged.

### Encapsulate Collection (170)

- **When:** A class exposes a raw mutable collection (array/list/set) via getter or setter.
- **When NOT:** Collection is genuinely immutable by language type.
- **Mechanics:** 1) `Encapsulate Variable (132)` if not encapsulated -> 2) Add explicit `add`/`remove` mutators -> 3) **Also `Remove Setting Method (331)` on the collection setter, or clone the incoming collection inside the setter** -> 4) Migrate callers from direct mutation to `add`/`remove` -> 5) Change getter to return a defensive copy or read-only proxy -> 6) Test.
- **Trap:** Leaving a raw setter (`set items(list) { this._items = list; }`) lets callers re-alias and mutate the internal collection from outside.
- **Inverse:** None cataloged.

### Replace Primitive with Object (174)

- **When:** A primitive (string/number) grows formatting, validation, comparison, or unit rules ("stringly typed").
- **When NOT:** Primitive truly has no behavior beyond plain storage.
- **Mechanics:** 1) `Encapsulate Variable (132)` -> 2) Create value class wrapping primitive -> 3) Static check -> 4) Change setter to instantiate class, getter to return unwrapped value -> 5) Test -> 6) Rename getter to reflect primitive (`...String`), add object getter, and move domain behavior into class.
- **Trap:** Mutating the new object in place instead of treating it as a value object introduces aliasing bugs.
- **Inverse:** None cataloged.

### Replace Temp with Query (178)

- **When:** A temporary variable holds a calculated value that complicates `Extract Function (106)` or is reused across methods.
- **When NOT:** **Do NOT use if the temp is a snapshot** whose underlying inputs change later (e.g., `oldAddress`), or if the expression has side effects.
- **Mechanics:** 1) Confirm temp is assigned once and **yields the exact same value on every subsequent use** -> 2) Confirm expression is side-effect-free (if not, apply `Separate Query from Modifier (306)` first) -> 3) Make temp read-only and test -> 4) `Extract Function (106)` on RHS -> 5) Test -> 6) `Inline Variable (123)` on temp -> 7) Test.
- **Trap:** Converting a snapshot variable or impure calculation into a query silently changes values or repeats side effects.
- **Inverse:** None cataloged.

### Extract Class (182)

- **When:** A class has grown too large or has a cohesive subset of fields/methods (often sharing prefixes/suffixes) that change together.
- **When NOT:** Subset has no clear identity or behavior of its own.
- **Mechanics:** 1) Decide split responsibility -> 2) Create new class -> 3) Instantiate link in old class constructor -> 4) `Move Field (207)` one by one (test each) -> 5) `Move Function (198)` one by one (test each) -> 6) Narrow interfaces on both classes.
- **Trap:** Exposing the extracted class as a mutable reference when it should be a value object (`Change Reference to Value (252)`).
- **Inverse:** `Inline Class (186)`.

### Inline Class (186)

- **When:** A class no longer pulls its weight, or before re-splitting two classes differently.
- **When NOT:** Class represents a distinct, evolving domain boundary.
- **Mechanics:** 1) Add forwarding methods/fields on target class -> 2) Switch callers to target -> 3) `Move Function (198)` and `Move Field (207)` into target -> 4) Delete empty source class and test.
- **Trap:** Leaving orphaned references to the old class type in `instanceof` checks or factories.
- **Inverse:** `Extract Class (182)`.

### Hide Delegate (189)

- **When:** Clients navigate `a.getB().doX()` (Message Chains), coupling to intermediate structure.
- **When NOT:** Server class is already becoming a bloated forwarding shell (Middle Man).
- **Mechanics:** 1) Create delegating method on server for each delegate method -> 2) Adjust clients to call server -> 3) Test after each -> 4) Remove delegate getter if no clients remain -> 5) Test.
- **Trap:** Over-applying on every link in a chain creates Middle Man smell.
- **Inverse:** `Remove Middle Man (192)`.

### Remove Middle Man (192)

- **When:** Half or more of a class's methods simply forward calls to a delegate.
- **When NOT:** Encapsulation boundary is actively hiding unstable internal structure.
- **Mechanics:** 1) Create getter for delegate -> 2) For each client use of a forwarding method, replace with `server.delegate.method()`, testing each -> 3) Delete unused forwarding methods.
- **Trap:** Exposing a mutable internal delegate without intending clients to mutate it.
- **Inverse:** `Hide Delegate (189)`.

### Substitute Algorithm (195)

- **When:** A clearer, simpler, or library-backed algorithm achieves the exact same behavior.
- **When NOT:** Tests do not cover edge cases and boundary inputs of the original algorithm.
- **Mechanics:** 1) Decompose original function so the algorithm to swap is isolated -> 2) Prepare thorough tests -> 3) Replace body with new algorithm -> 4) Run full tests.
- **Trap:** Subtle edge-case drift (sorting stability, rounding, empty input, `NaN`) when swapping without boundary tests.
- **Inverse:** None cataloged.

## Chapter 8: Moving Features (9)

### Move Function (198)

- **When:** A function references elements of another module/class more than its own (Feature Envy), or needs better context.
- **When NOT:** Function intentionally separates varying behavior (e.g., Strategy/Visitor).
- **Mechanics:** 1) Examine all elements referenced by function in current context -> 2) Check if polymorphic (subclasses/superclasses) -> 3) Copy function to target context and adapt references/params -> 4) Static check -> 5) Turn source function into delegating wrapper -> 6) Test -> 7) `Inline Function (115)` on source (or retain if published API).
- **Trap:** Moving a method overridden in subclasses breaks dispatch; forgetting bound `this` context in dynamic languages.
- **Inverse:** Self-inverse.

### Move Field (207)

- **When:** A field is consistently passed alongside or mutated by another structure, or during `Extract Class (182)`.
- **When NOT:** Moving breaks ownership invariants or creates circular references.
- **Mechanics:** 1) Ensure source field is encapsulated (`Encapsulate Variable (132)`) -> 2) Test -> 3) Create field and accessors on target -> 4) Static check -> 5) Ensure source can reference target -> 6) Adjust source accessors to delegate to target -> 7) Test -> 8) Remove source field and test.
- **Trap:** Moving a field that has shared vs. per-instance semantics without checking aliasing (`Change Value to Reference (256)`).
- **Inverse:** Self-inverse.

### Move Statements into Function (213)

- **When:** Identical statements always execute immediately before/after every call to a function.
- **When NOT:** Statements only apply to *some* callers.
- **Mechanics:** 1) `Slide Statements (223)` so repeated lines are adjacent to the call -> 2) If single caller, cut-paste into function and test -> 3) If multiple callers, `Extract Function (106)` on one call + statements with temp name -> 4) Switch other callers to temp function -> 5) `Inline Function (115)` old function -> 6) Rename temp back -> 7) Test.
- **Trap:** Folding caller-specific side effects into a shared function breaks other callers.
- **Inverse:** `Move Statements to Callers (217)`.

### Move Statements to Callers (217)

- **When:** Part of a function begins varying across callers while the rest stays common.
- **When NOT:** All callers still need the exact same behavior.
- **Mechanics:** 1) Simple case: cut-paste lines to callers and test -> 2) Complex case: `Extract Function (106)` on the *staying* lines with temp name -> 3) `Inline Function (115)` original function into callers -> 4) Rename temp back -> 5) Test.
- **Trap:** Missing a caller in dynamic languages leaves partial behavior.
- **Inverse:** `Move Statements into Function (213)`.

### Replace Inline Code with Function Call (222)

- **When:** Inline logic duplicates an existing library or domain function.
- **When NOT:** Inline code differs in edge cases (e.g., null handling, locale, rounding) from the existing function.
- **Mechanics:** 1) Replace inline code with call to existing function -> 2) Test boundary cases.
- **Trap:** Subtle semantic differences between manual code and library helpers.
- **Inverse:** `Inline Function (115)`.

### Slide Statements (223)

- **When:** Grouping related declarations and statements together to improve readability or prepare for `Extract Function (106)`.
- **When NOT:** Sliding crosses any of the 4 interference barriers.
- **Mechanics:** 1) Identify target position -> 2) **Verify the 4 interference rules** for every line being crossed:
  - Fragment cannot reference a variable declared in crossed lines.
  - Crossed lines cannot reference a variable declared in the fragment.
  - Fragment cannot modify any variable/state referenced by crossed lines.
  - Crossed lines cannot modify any variable/state referenced by the fragment (including I/O or hidden side effects).
  3) Move fragment -> 4) Test.
- **Trap:** Sliding past a hidden mutation or side effect silently reorders program behavior.
- **Inverse:** Self-inverse.

### Split Loop (227)

- **When:** A single loop calculates two or more unrelated things; usually followed by `Extract Function (106)` on each loop.
- **When NOT:** Do not skip for unmeasured perf fears; only re-fuse loops *after* profiling proves a bottleneck.
- **Mechanics:** 1) Copy the loop verbatim -> 2) **ELIMINATE DUPLICATED SIDE EFFECTS** (remove each unrelated responsibility and any duplicate writes/appends/sends so each loop does exactly one job) -> 3) Test -> 4) `Extract Function (106)` on each resulting loop.
- **Trap:** Step 2 is where behavior breaks: leaving a write, charge, append, or email inside both loops causes double execution. Copying is an intermediate state, never the end state.
- **Inverse:** None cataloged (re-fusing is a profiled performance optimization).

### Replace Loop with Pipeline (231)

- **When:** Imperative loop filters, maps, or reduces a collection and language supports clear pipelines.
- **When NOT:** Loop has complex early exits (`break` with side effects) or mutation across iterations that obscures a pipeline.
- **Mechanics:** 1) Create collection variable -> 2) Convert loop behaviors one by one into pipeline ops (`filter`, `map`, `slice`, `reduce`), testing after each -> 3) Remove old loop -> 4) Clean up / inline collection variable if appropriate.
- **Trap:** Accidentally keeping a `continue`/`break` branch unmapped or mutating external state inside `map`.
- **Inverse:** None cataloged.

### Remove Dead Code (237)

- **When:** Code is unreachable or unused (including code called only by obsolete tests).
- **When NOT:** Code is invoked via reflection, dynamic dispatch, framework conventions, or external published callers.
- **Mechanics:** 1) Verify no dynamic/external references -> 2) Delete dead code (and obsolete tests that exist only for it) -> 3) Test.
- **Trap:** Deleting reflection-loaded handlers or framework hooks. Rely on version control for history, never commented-out code.
- **Inverse:** None cataloged.
