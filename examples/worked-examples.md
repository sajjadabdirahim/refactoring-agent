# Worked Examples (Full Multi-Step Arcs)

Three non-trivial arcs demonstrating Two Hats discipline, mechanics traps, and the step-log output contract.

## Example 1: Ch. 1 Full Loop-Split Arc (Removing `volumeCredits` Temp)

Goal: Extract `totalVolumeCredits()` from a multi-purpose loop without breaking behavior or leaving duplicated side effects.

### Before

```javascript
function statement(invoice, plays) {
  let totalAmount = 0;
  let volumeCredits = 0;
  let result = `Statement for ${invoice.customer}\n`;
  for (let perf of invoice.performances) {
    volumeCredits += volumeCreditsFor(perf);
    result += `  ${playFor(perf).name}: ${usd(amountFor(perf))} (${perf.audience} seats)\n`;
    totalAmount += amountFor(perf);
  }
  result += `Amount owed is ${usd(totalAmount)}\n`;
  result += `You earned ${volumeCredits} credits\n`;
  return result;
}
```

### Step-by-Step Execution Log

```text
Hat: REFACTOR | Step 1: Split Loop (227) [copy loop + eliminate duplicated side effects] | tests: npm test -> 6/6 passing | checkpoint: c1001a
Hat: REFACTOR | Step 2: Slide Statements (223) [verify 4 interference rules; move `let volumeCredits = 0` next to loop] | tests: npm test -> 6/6 passing | checkpoint: c1002b
Hat: REFACTOR | Step 3: Extract Function (106) [extract `totalVolumeCredits()`] | tests: npm test -> 6/6 passing | checkpoint: c1003c
Hat: REFACTOR | Step 4: Inline Variable (123) [inline `volumeCredits` into template string] | tests: npm test -> 6/6 passing | checkpoint: c1004d
```

### After

```javascript
function statement(invoice, plays) {
  let totalAmount = 0;
  let result = `Statement for ${invoice.customer}\n`;
  for (let perf of invoice.performances) {
    result += `  ${playFor(perf).name}: ${usd(amountFor(perf))} (${perf.audience} seats)\n`;
    totalAmount += amountFor(perf);
  }
  result += `Amount owed is ${usd(totalAmount)}\n`;
  result += `You earned ${totalVolumeCredits()} credits\n`;
  return result;

  function totalVolumeCredits() {
    let result = 0;
    for (let perf of invoice.performances) {
      result += volumeCreditsFor(perf);
    }
    return result;
  }
}
```

*Why it worked:* Notice Step 1 removed `result += ...` and `totalAmount += ...` from the second loop immediately so no output lines or totals were doubled.

---

## Example 2: Published-API Migration Mechanics (`Change Function Declaration (124)`)

Goal: Change a published function `inNewEngland(aCustomer)` to take a `stateCode` string without breaking external callers atomically (Ch. 6, pp. 129-130).

### Before

```javascript
export function inNewEngland(aCustomer) {
  return ["MA", "CT", "ME", "VT", "NH", "RI"].includes(aCustomer.address.state);
}
```

### Step-by-Step Execution Log

```text
Hat: REFACTOR | Step 1: Extract Variable (119) [extract `stateCode`] | tests: npm test -> 12/12 passing | checkpoint: d2001a
Hat: REFACTOR | Step 2: Extract Function (106) [create `inNewEnglandByState(stateCode)`] | tests: npm test -> 12/12 passing | checkpoint: d2002b
Hat: REFACTOR | Step 3: Inline Variable (123) + mark old `inNewEngland` @deprecated | tests: npm test -> 12/12 passing | checkpoint: d2003c
```

### Published Transition State (Safe to Ship)

```javascript
/** @deprecated Use inNewEnglandByState(stateCode) instead. */
export function inNewEngland(aCustomer) {
  return inNewEnglandByState(aCustomer.address.state);
}

export function inNewEnglandByState(stateCode) {
  return ["MA", "CT", "ME", "VT", "NH", "RI"].includes(stateCode);
}
```

*Next phase:* Migrate internal callers one by one; remove `inNewEngland` only after external consumers migrate.

---

## Example 3: MySQL 8 Expand-Contract Column Rename (`bookings.client_tel` -> `bookings.client_phone`)

Goal: Rename a live production column with zero downtime on shared hosting.

### Pre-Flight Version Gate

```sql
SELECT VERSION();
```

Use end-of-table `ADD COLUMN ... ALGORITHM=INSTANT` on MySQL 8.0.12-8.0.28 (`AFTER` with `INSTANT` requires >= 8.0.29). Fall back to `ALGORITHM=INPLACE, LOCK=NONE` to fail fast rather than blocking.

### Release 1 (Expand + Dual-Write)

```sql
-- Safe across MySQL 8.0.12+ (end-of-table INSTANT)
ALTER TABLE bookings
  ADD COLUMN client_phone VARCHAR(32) NULL,
  ALGORITHM=INSTANT;
```

```php
// Application write path (within PDO transaction)
$stmt = $pdo->prepare(
    'UPDATE bookings SET client_tel = :phone, client_phone = :phone WHERE id = :id'
);
$stmt->execute(['phone' => $phone, 'id' => $bookingId]);
```

Run batched backfill in chunks of 1,000 rows until `SELECT COUNT(*) FROM bookings WHERE client_phone IS NULL` returns `0`.

### Release 2 (Migrate Readers)

Switch all `SELECT` queries to read `COALESCE(client_phone, client_tel)`, verify zero nulls, then read `client_phone` strictly.

### Release 3 (Contract)

Stop writing `client_tel`, confirm zero errors over rollback window, then drop with explicit online DDL:

```sql
-- Use ALGORITHM=INSTANT on MySQL >= 8.0.29, else ALGORITHM=INPLACE, LOCK=NONE
ALTER TABLE bookings
  DROP COLUMN client_tel,
  ALGORITHM=INPLACE, LOCK=NONE;
```
