# Mechanics Catalog Part 2: Chapters 9 to 12 (32 Refactorings)

Mechanics-first reference with safety traps, exceptions, and exact page anchors from *Refactoring (2nd Edition)*.

## Chapter 9: Organizing Data (5)

### Split Variable (240)

- **When:** A non-accumulator variable is assigned more than once for different meanings, or an input parameter is reassigned.
- **When NOT:** Loop counters or genuine accumulators (`result += ...`).
- **Mechanics:** 1) Rename variable at first declaration and mark immutable (`const`/`final`) -> 2) Update references up to second assignment -> 3) Declare new variable at second assignment -> 4) Test -> 5) Repeat for each reassignment.
- **Trap:** Reassigning a parameter passed by reference vs. value confuses callers; always split reassigned parameters into a local temp first.
- **Inverse:** None cataloged.

### Rename Field (244)

- **When:** A record or class field name obscures domain meaning.
- **When NOT:** Field is part of a published external JSON/DB schema without a migration adapter.
- **Mechanics:** 1) If record is widely accessed, `Encapsulate Record (162)` first -> 2) Rename private field -> 3) Update internal references and accessors -> 4) Test.
- **Trap:** Renaming a raw property on serialized DTOs breaks external API consumers or persisted data.
- **Inverse:** Self-inverse.

### Replace Derived Variable with Query (248)

- **When:** A mutable field stores a value that can be computed directly from other source data.
- **When NOT:** Source data is immutable (derived fields on immutable transform records are safe) or profiling proves caching is required.
- **Mechanics:** 1) Identify all update points of derived variable (use `Split Variable (240)` if needed) -> 2) Create query function computing the value -> 3) `Introduce Assertion (302)` verifying stored variable equals query result -> 4) Test -> 5) Switch readers to query -> 6) Remove stored field and its updates -> 7) Test.
- **Trap:** Skipping the equality assertion hides subtle mismatches when one update site had different logic.
- **Inverse:** None cataloged.

### Change Reference to Value (252)

- **When:** A small nested object is easier to reason about as an immutable value (e.g., Money, TelephoneNumber, DateRange).
- **When NOT:** Conceptual entity updates must be shared across multiple owners (e.g., Customer, Order).
- **Mechanics:** 1) Ensure candidate class is immutable (`Remove Setting Method (331)` on all fields; updates return new instances) -> 2) Implement value-based equality (`equals`/hash) -> 3) Test.
- **Trap:** Treating a mutable object as a value object without removing setters causes aliasing corruption.
- **Inverse:** `Change Value to Reference (256)`.

### Change Value to Reference (256)

- **When:** Multiple copies of the same conceptual entity (e.g., Customer) must reflect updates everywhere.
- **When NOT:** Object is a pure value with no shared identity.
- **Mechanics:** 1) Create a repository/registry for the entity -> 2) Ensure constructor has access to lookup key -> 3) Change host constructors to fetch/register canonical instance from repository -> 4) Test.
- **Trap:** Leaving some construction sites creating detached copies splits entity state.
- **Inverse:** `Change Reference to Value (252)`.

## Chapter 10: Simplifying Conditional Logic (6)

### Decompose Conditional (260)

- **When:** Complex conditional expression and branch bodies obscure business rules.
- **When NOT:** Condition and branches are already trivial one-liners.
- **Mechanics:** 1) `Extract Function (106)` on the condition -> 2) `Extract Function (106)` on the `then` branch -> 3) `Extract Function (106)` on the `else` branch -> 4) Test after each.
- **Trap:** Extracting a condition that mutates state hides side effects inside a predicate name.
- **Inverse:** None cataloged.

### Consolidate Conditional Expression (263)

- **When:** A sequence of conditional checks produces the exact same outcome.
- **When NOT:** **Conditions have side effects** or represent genuinely independent business concepts that only happen to return the same value by coincidence.
- **Mechanics:** 1) **Confirm all conditions are side-effect-free first** -> 2) Combine sequential checks with `||` (or nested checks with `&&`) -> 3) Test -> 4) `Extract Function (106)` to name the unified predicate -> 5) Test.
- **Trap:** Short-circuit evaluation of `&&` / `||` skips side effects in later conditions that previously ran.
- **Inverse:** None cataloged.

### Replace Nested Conditional with Guard Clauses (266)

- **When:** Deeply nested `if/else` ladders bury the normal path behind unusual/edge-case checks.
- **When NOT:** **Both legs of an `if/else` are equally normal behavior** (keep `if/else` to give both branches equal visual weight, p. 267).
- **Mechanics:** 1) Pick outermost abnormal check -> 2) Replace with early `return` guard clause (inverting condition if needed) -> 3) Test -> 4) Repeat for remaining abnormal checks -> 5) Consolidate guard clauses returning identical results.
- **Trap:** Flattening two symmetric normal branches obscures the either/or business rule.
- **Inverse:** None cataloged.

### Replace Conditional with Polymorphism (272)

- **When:** Repeated `switch` / `if-else` dispatches on type, or a base logic has distinct specialized variants.
- **When NOT:** A single isolated, simple conditional that is unlikely to grow.
- **Mechanics:** 1) Create classes and a factory function (`Replace Constructor with Factory Function (334)`) if not present -> 2) Move conditional function into superclass -> 3) Pick one subclass, override method with its branch -> 4) Put a temporary error trap in superclass for that branch and test -> 5) Repeat for all subclasses -> 6) Leave default behavior on superclass or make it throw `"subclass responsibility"` -> 7) Test.
- **Trap:** Leaving fallback logic silently running in the superclass when a subclass was meant to override it.
- **Inverse:** None cataloged.

### Introduce Special Case (289)

- **When:** Multiple places check for the same special value (e.g., `"unknown"`, `null`, missing customer) and do the same fallback.
- **When NOT:** Only one place checks the special value.
- **Mechanics:** 1) Add `isUnknown` (or special-case predicate) returning `false` on the normal subject -> 2) Create Special Case class/record (immutable) returning `true` and safe default behaviors (nested objects get their own special-case objects) -> 3) **`Extract Function (106)` on the special-case check first** (with a trap for unexpected values) -> 4) Introduce Special Case object at one source/caller -> 5) Migrate callers one at a time using the extracted predicate, testing each -> 6) Flip the source to return the Special Case object -> 7) Inline/remove obsolete checks and combine special-case behavior into the Special Case class -> 8) Test.
- **Trap:** Flipping the source to return the Special Case object before migrating callers causes a big-bang cutover. Mutating a Special Case object corrupts shared defaults.
- **Inverse:** None cataloged.

### Introduce Assertion (302)

- **When:** Code relies on an implicit assumption about valid program state (programmer invariant).
- **When NOT:** Never use for validating expected external/user input errors; removing assertions must not change valid program behavior.
- **Mechanics:** 1) Identify assumed true condition -> 2) Add assertion stating it explicitly -> 3) Do NOT add unit tests specifically to catch assertion failures (assertions are themselves checks, p. 98).
- **Trap:** Putting side effects inside an assertion expression or using assertions for user-facing validation.
- **Inverse:** None cataloged.

## Chapter 11: Refactoring APIs (10)

### Separate Query from Modifier (306)

- **When:** A function both returns a value and causes an observable side effect.
- **When NOT:** Concurrency requires an atomic pop-and-return operation.
- **Mechanics:** 1) Copy function and name it as a query -> 2) Remove side effects from the query -> 3) Static check -> 4) Find each caller: if it uses the return value, call the query, then call the original modifier on the next line -> 5) Test after each -> 6) Remove return value from the modifier -> 7) Test -> 8) Deduplicate shared work between query and modifier.
- **Trap:** Running the modifier before the query when the modifier alters the state the query needs.
- **Inverse:** None cataloged.

### Parameterize Function (310)

- **When:** Two or more functions perform similar logic differing only by literal values.
- **When NOT:** Functions represent distinct business concepts that merely share a number by coincidence.
- **Mechanics:** 1) Pick one function -> 2) Add parameter via `Change Function Declaration (124)` -> 3) Replace literal with parameter -> 4) Update callers to pass literal -> 5) Switch callers of sibling functions to parameterized function -> 6) Delete obsolete sibling functions and test.
- **Trap:** Over-parameterizing distinct concepts into a tangled multi-mode function.
- **Inverse:** `Remove Flag Argument (314)`.

### Remove Flag Argument (314)

- **When:** Callers pass a **literal** boolean, enum, or string solely to pick which internal branch runs.
- **When NOT:** **Callers pass a dynamic/data-driven variable** (e.g., `isRush` from user input or DB); keep the parameterized function for data-driven callers (p. 315, 317).
- **Mechanics:** 1) Create explicit functions for each literal value (if internal dispatch is tangled, create thin wrapper functions around the original rather than duplicating logic) -> 2) Replace each *literal* call site with the explicit function, testing each -> 3) If no data-driven callers remain, remove the original flag-taking function.
- **Trap:** Removing the original function when data-driven callers still exist forces callers to write ugly `if (flag) fnA() else fnB()` wrappers.
- **Inverse:** `Parameterize Function (310)`.

### Preserve Whole Object (319)

- **When:** Caller extracts several values from an object just to pass them individually into a function.
- **When NOT:** You intentionally want to keep the callee decoupled from the whole object's type.
- **Mechanics:** 1) Create new function taking the whole object -> 2) Delegate old function to new function (or migrate via `Change Function Declaration (124)`) -> 3) Update callers one by one, testing each -> 4) Remove old function.
- **Trap:** Creating unwanted module coupling when the callee belongs in a generic utility layer.
- **Inverse:** `Change Function Declaration (124)` (passing properties).

### Replace Parameter with Query (324)

- **When:** Callee can easily compute or obtain a parameter's value itself without adding unwanted coupling.
- **When NOT:** Obtaining the value inside the callee introduces a hidden global/external dependency or breaks referential transparency.
- **Mechanics:** 1) `Extract Function (106)` on parameter calculation at caller if needed -> 2) Replace parameter reference inside body with call to query -> 3) Test -> 4) Remove parameter via `Change Function Declaration (124)` -> 5) Test.
- **Trap:** Making a pure function impure by pulling in hidden mutable state.
- **Inverse:** `Replace Query with Parameter (327)`.

### Replace Query with Parameter (327)

- **When:** A function reaches out to a global, singleton, or unwanted dependency inside its body.
- **When NOT:** Callers would have to thread the same trivial dependency through many layers.
- **Mechanics:** 1) `Extract Variable (119)` for the query call -> 2) `Extract Function (106)` on the rest of the body taking that variable as a param -> 3) `Inline Variable (123)` -> 4) `Inline Function (115)` old function into callers -> 5) Rename new function back -> 6) Test.
- **Trap:** Pushing too much responsibility onto callers when dependency belongs inside the object.
- **Inverse:** `Replace Parameter with Query (324)`.

### Remove Setting Method (331)

- **When:** A field should only be set at construction time and remain immutable afterward.
- **When NOT:** Object legitimately mutates that field during its lifecycle.
- **Mechanics:** 1) Ensure constructor accepts and sets the value (using `Change Function Declaration (124)` if needed) -> 2) Update callers to pass value at construction -> 3) Remove setter call sites -> 4) Inline setter into constructor and delete setter -> 5) Test.
- **Trap:** Leaving a subclass or deserializer depending on the removed setter.
- **Inverse:** None cataloged.

### Replace Constructor with Factory Function (334)

- **When:** Creation needs a descriptive name, must return a subclass/polymorphic instance, or needs pooling/caching.
- **When NOT:** Standard constructor is clear and never needs subclassing or naming variants.
- **Mechanics:** 1) Create factory function calling constructor -> 2) Replace constructor calls with factory calls, testing each -> 3) Restrict constructor visibility if language supports it.
- **Trap:** Passing a type-code literal to a single factory when separate named factories (`createEngineer(name)`) are cleaner.
- **Inverse:** None cataloged.

### Replace Function with Command (337)

- **When:** A complex function needs undo, lifecycle hooks, or easier decomposition of many interacting locals/helpers.
- **When NOT:** Plain function is already simple and readable.
- **Mechanics:** 1) Create empty class named after function -> 2) `Move Function (198)` into class (e.g., `execute()`) -> 3) Convert params/locals into fields initialized in constructor -> 4) Decompose `execute()` via `Extract Function (106)` -> 5) Test.
- **Trap:** Turning simple functions into one-method classes creates Java-style bloat (Lazy Element).
- **Inverse:** `Replace Command with Function (344)`.

### Replace Command with Function (344)

- **When:** A Command object does not need command flexibility and is simpler as a plain function.
- **When NOT:** Command actively uses state across lifecycle stages, undo, or heavy internal decomposition.
- **Mechanics:** 1) `Extract Function (106)` on command creation + execution -> 2) `Inline Function (115)` on helpers inside `execute()` -> 3) Move constructor params into `execute()` via `Change Function Declaration (124)` -> 4) `Inline Function (115)` `execute()` into caller function -> 5) Delete command class and test.
- **Trap:** Leaving behind unused command fields or factory wrappers.
- **Inverse:** `Replace Function with Command (337)`.

## Chapter 12: Dealing with Inheritance (11)

### Pull Up Method (350)

- **When:** Subclasses contain identical (or parameterizable) methods.
- **When NOT:** Methods only look similar superficially but evolve for different domain reasons.
- **Mechanics:** 1) **Make subclass method bodies identical first** (e.g., via `Parameterize Function (310)` or *Form Template Method* [web edition, referenced p. 351]) -> 2) **Verify every method/field referenced in the body exists on the superclass** (if a helper differs per subclass, leave a superclass trap throwing `"subclass responsibility"`) -> 3) Copy method to superclass -> 4) Static check -> 5) Delete one subclass copy and test -> 6) Repeat for remaining subclasses.
- **Trap:** Pulling up slightly divergent methods silently unifies behavior that should have stayed distinct.
- **Inverse:** `Push Down Method (359)`.

### Pull Up Field (353)

- **When:** Subclasses define and use the same field in the same way.
- **When NOT:** Fields share a name by coincidence with different meanings.
- **Mechanics:** 1) Inspect all uses to confirm identical meaning -> 2) Rename fields to match if needed -> 3) Create field in superclass (protected/accessible) -> 4) Delete subclass fields -> 5) Test.
- **Trap:** Shadowing a private superclass field in languages with lexical private fields.
- **Inverse:** `Push Down Field (361)`.

### Pull Up Constructor Body (355)

- **When:** Subclass constructors share common initialization statements.
- **When NOT:** Initialization order depends on subclass-specific state not yet set before `super()`.
- **Mechanics:** 1) Define superclass constructor if missing -> 2) `Slide Statements (223)` to move common statements immediately after `super()` -> 3) Move common statements into superclass constructor, passing needed args -> 4) Test -> 5) If common statements must run *after* subclass setup, extract a `finishConstruction()` method and pull that up instead.
- **Trap:** Calling an overridden subclass method from inside the superclass constructor before subclass fields are initialized.
- **Inverse:** None cataloged.

### Push Down Method (359)

- **When:** A superclass method is relevant to only one or a few subclasses.
- **When NOT:** Callers invoke the method polymorphically via the superclass interface.
- **Mechanics:** 1) Copy method into every subclass that needs it -> 2) Remove method from superclass -> 3) Test -> 4) Remove from any subclass that does not need it -> 5) Test.
- **Trap:** Breaking polymorphic callers that expect the method on the base type.
- **Inverse:** `Pull Up Method (350)`.

### Push Down Field (361)

- **When:** A superclass field is used only by one or a few subclasses.
- **When NOT:** Superclass methods still depend on the field.
- **Mechanics:** 1) Declare field in all subclasses that need it -> 2) Remove field from superclass -> 3) Test -> 4) Remove from subclasses that do not use it -> 5) Test.
- **Trap:** Leaving superclass constructor initializing a field that no longer exists on the superclass.
- **Inverse:** `Pull Up Field (353)`.

### Replace Type Code with Subclasses (362)

- **When:** A type code drives conditional behavior or type-specific fields.
- **When NOT:** Type code is mutable at runtime or the class already has an inheritance hierarchy; use **indirect inheritance** instead.
- **Mechanics (Direct: immutable type, no existing hierarchy):** 1) Self-encapsulate type code field -> 2) Create subclass per type overriding type getter -> 3) Create factory (`Replace Constructor with Factory Function (334)`) mapping type code to subclass -> 4) Test -> 5) Remove type code field and validate -> 6) Apply `Push Down Method (359)` and `Replace Conditional with Polymorphism (272)`.
- **Mechanics (Indirect: mutable type or existing subclasses, pp. 366-368):** 1) `Replace Primitive with Object (174)` on the type code -> 2) Apply Direct mechanics to the *type object* instead of the host class, so the host holds a swappable polymorphic type delegate.
- **Trap:** Using direct subclassing on a mutable type code makes changing an object's type impossible without recreating the object.
- **Inverse:** `Remove Subclass (369)`.

### Remove Subclass (369)

- **When:** A subclass does too little to justify its existence.
- **When NOT:** Subclass carries growing polymorphic behavior.
- **Mechanics:** 1) `Replace Constructor with Factory Function (334)` -> 2) Move subclass-type checks into superclass -> 3) Add type field to superclass -> 4) Update factory to return superclass instances -> 5) `Push Down` / `Pull Up` remaining behavior and delete subclass -> 6) Test.
- **Trap:** Deleting a subclass still referenced by `instanceof` checks elsewhere.
- **Inverse:** `Replace Type Code with Subclasses (362)`.

### Extract Superclass (375)

- **When:** Two classes share similar fields and behavior that belong to a common concept.
- **When NOT:** Shared code is better expressed via composition (`Extract Class (182)`).
- **Mechanics:** 1) Create empty superclass and make originals extend it -> 2) Test -> 3) Apply `Pull Up Constructor Body (355)`, `Pull Up Method (350)`, and `Pull Up Field (353)` one by one -> 4) Examine remaining methods for common parts (`Extract Function (106)` + `Pull Up Method (350)`).
- **Trap:** Forcing an inheritance relationship between unrelated concepts just for code reuse (creates Refused Bequest).
- **Inverse:** `Collapse Hierarchy (380)`.

### Collapse Hierarchy (380)

- **When:** A subclass and superclass have become too similar to justify two classes.
- **When NOT:** Separate types represent distinct domain contracts expected to diverge.
- **Mechanics:** 1) Pick which class to remove -> 2) Use `Pull Up` or `Push Down` to move all fields/methods into the survivor -> 3) Update references to the removed class -> 4) Delete empty class and test.
- **Trap:** Breaking external type checks or serialization expecting the removed class name.
- **Inverse:** `Extract Superclass (375)`.

### Replace Subclass with Delegate (381)

- **When:** Single inheritance is maxed out (varying along >1 axis), type needs to change at runtime, or subclass is too tightly coupled to parent internals.
- **When NOT:** Simple, single-axis, immutable hierarchy where subclassing is cleaner.
- **Mechanics:** 1) If many callers instantiate subclass directly, `Replace Constructor with Factory Function (334)` -> 2) Create empty delegate class accepting host **back-reference** (and subclass-only constructor data) -> 3) Add delegate field on host -> 4) Initialize delegate in factory/host -> 5) Move subclass methods to delegate one by one, updating host methods to dispatch to delegate if present -> 6) **Handle `super` calls carefully:** extract base logic into a separate helper or pass base result into delegate (naive delegation back to host causes **infinite recursion**, pp. 386-388) -> 7) For multiple subclasses, `Extract Superclass (375)` for the delegate family (p. 395) -> 8) Switch factory to return host with delegate and delete subclasses -> 9) Test.
- **Trap:** Naive `this._host.method()` inside a delegate method that the host itself delegates to causes **infinite recursion**.
- **Inverse:** None cataloged.

### Replace Superclass with Delegate (399)

- **When:** A subclass inherits from a superclass solely for code reuse while violating the superclass's conceptual interface (Refused Bequest, e.g., `Stack extends List`).
- **When NOT:** Subclass genuinely honors the superclass interface (Liskov substitutability holds).
- **Mechanics:** 1) Add field in subclass referencing a superclass instance (initialized in constructor) -> 2) Create forwarding methods on subclass for every superclass method used by clients -> 3) Test -> 4) Remove `extends Superclass` declaration -> 5) Update remaining internal `super.` calls to use the delegate field -> 6) Test.
- **Trap:** Forgetting callers that relied on polymorphic assignment (`Superclass x = new Subclass()`).
- **Inverse:** None cataloged.
