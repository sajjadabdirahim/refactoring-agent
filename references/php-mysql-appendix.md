# PHP 8.2+ and MySQL 8 Adaptation Appendix

Practical mappings for applying *Refactoring (2nd Edition)* (written in JavaScript) to PHP 8.2+ and MySQL 8 codebases, including shared-hosting environments.

## 1. Language Idiom Mappings (JS -> PHP 8.2+)

| Fowler JS Pattern | PHP 8.2+ Equivalent | Critical Gotchas & Notes |
|---|---|---|
| Nested named functions (`Extract Function (106)`) | `private` methods on a class, or `Replace Function with Command (337)` | PHP has no nested named functions; avoid deep anonymous closures when `private` methods or a Command class read cleaner |
| `Object.assign({}, record)` (`Combine Functions into Transform (149)`) | `readonly class` DTO (PHP 8.2+) or `readonly` properties (PHP 8.1+) | `readonly` is **shallow**: top-level properties cannot be reassigned, but mutable objects stored inside them can still be mutated |
| `Remove Setting Method (331)` & `Change Reference to Value (252)` | `public readonly` constructor-promoted properties | Shallow immutability still requires value objects or cloning for nested mutable members |
| `Encapsulate Collection (170)` | Private `array` + typed `add*()`/`remove*()` + copy-on-get / clone-on-set | PHP arrays are copy-on-write, but **object elements inside remain references**; `readonly` is shallow, so clone mutable object elements or make them immutable value objects |
| `Replace Type Code with Subclasses (362)` / `Polymorphism (272)` | Backed `enum` + **indirect** delegate/strategy object (or `interface` + concrete classes + factory) | **PHP 8.1+ `enum`s cannot be subclassed.** Always take Fowler's **indirect** path (pp. 366-368): pair the enum with a polymorphic delegate/interface rather than attempting direct inheritance |
| `Replace Loop with Pipeline (231)` | `array_values(array_filter(...))`, `array_map(...)`, `array_reduce(...)` | **P0 Trap:** PHP `array_filter()` **preserves array keys** (unlike JS `.filter()`). A gapped array `json_encode()`s as a JSON **object** (`{"0":...,"2":...}`) instead of a JSON **array** (`[...]`), silently breaking API shape. Always wrap filtered lists in `array_values(...)` when sequential indexing or JSON array output matters |
| `Introduce Assertion (302)` | **Load-bearing invariant:** explicit `if (!$cond) { throw new \LogicException('...'); }`. **Dev-only documentation:** `assert(...)` | **P0 Trap:** Never map load-bearing invariants to PHP `assert()`. With `zend.assertions = -1` (common prod/shared-hosting default), `assert()` is compiled out completely and `ini_set()` cannot re-enable it at runtime |
| `Clock.today` seam (p. 109) | PSR-20 `Psr\Clock\ClockInterface` | Inject `SystemClock` in prod and `FrozenClock` in PHPUnit tests |

## 2. Testing & Characterization in PHP

- **Framework:** Use PHPUnit with fresh fixtures in `protected function setUp(): void` (never static/shared mutable fixtures across tests).
- **Approval / Characterization Tests:** For legacy HTML/text/JSON outputs, assert exact string/JSON snapshots (`assertSame` / `assertJsonStringEqualsJsonString`) against golden fixtures before refactoring.
- **Static Safety Gate:** Run PHPStan (level 6+) or Psalm alongside PHPUnit after each step to catch signature mismatches, dead code, and type-narrowing regressions early.

## 3. MySQL 8 Expand-Contract on Shared Hosting

Shared hosting typically disallows `pt-online-schema-change` and `gh-ost`. Execute Expand-Contract (`references/protocols.md`) safely using a version-gated MySQL 8 DDL strategy and batched PHP migrations:

1. **Version Gate (Mandatory First Step):** Run `SELECT VERSION();` before choosing DDL clauses.
   - `ALGORITHM=INSTANT` for `ADD COLUMN ... AFTER some_col` is only supported in **MySQL >= 8.0.29**.
   - On **MySQL 8.0.12 to 8.0.28**, `ALGORITHM=INSTANT` only works for **end-of-table** `ADD COLUMN` (no `AFTER` clause).
   - If `INSTANT` is unavailable or unsupported for the table/column shape, use explicit `ALGORITHM=INPLACE, LOCK=NONE` so the statement **fails fast** instead of silently taking a blocking table copy lock.
2. **Expand:**
   - End-of-table (safe across MySQL 8.0.12+): `ALTER TABLE bookings ADD COLUMN client_phone VARCHAR(32) NULL, ALGORITHM=INSTANT;`
   - Positional `AFTER` (only if `SELECT VERSION()` >= 8.0.29): `ALTER TABLE bookings ADD COLUMN client_phone VARCHAR(32) NULL AFTER client_tel, ALGORITHM=INSTANT;`
   - Fallback if `INSTANT` fails: `ALTER TABLE bookings ADD COLUMN client_phone VARCHAR(32) NULL, ALGORITHM=INPLACE, LOCK=NONE;`
3. **Dual-Write + Batched Backfill:**
   - Wrap writes to both `old_col` and `new_col` inside the same PDO transaction (`beginTransaction()` / `commit()`).
   - Backfill historical rows in small primary-key chunks (500-1,000 rows per batch with `WHERE id > :lastId AND new_col IS NULL ORDER BY id LIMIT 1000`) to avoid lock timeouts.
4. **Migrate Readers:** Deploy code reading `COALESCE(new_col, old_col)` -> verify zero nulls -> switch reads strictly to `new_col`.
5. **Contract:** Stop writing to `old_col` -> wait through rollback window -> drop `old_col` with explicit `ALGORITHM=INSTANT` (>= 8.0.29) or `ALGORITHM=INPLACE, LOCK=NONE`.
