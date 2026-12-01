// Chapter 15, exercise 2 (§15.2) — the inherited, undocumented norm_code, TypeScript variant.
// null plays Python's None (s == null also covers undefined, a missing argument);
// RangeError plays ValueError; the Unicode property regex plays str.isalnum
// (nonempty, all letters/numbers); [...s] counts characters (code points), not
// UTF-16 units. The string | null return type states the missing-input contract
// the JavaScript variant only implies.
// Run: node --experimental-strip-types norm_code.ts
import assert from "node:assert/strict";

function normCode(s: string | null, strict: boolean = false): string | null {
  if (s == null) return strict ? null : "";
  s = s.trim().toUpperCase().replaceAll("-", "");
  if ([...s].length > 8) s = [...s].slice(0, 8).join("");
  if (strict && !/^[\p{L}\p{N}]+$/u.test(s)) throw new RangeError(s);
  return s || (strict ? null : "");
}

// characterization pins, matching the Python original's observed behavior
assert.equal(normCode(null), "");
assert.equal(normCode(null, true), null);
assert.equal(normCode(" ab-12 "), "AB12");
assert.equal(normCode("abcdefghij"), "ABCDEFGH");   // truncated to 8
assert.equal(normCode("a!b"), "A!B");               // lenient keeps the junk
assert.throws(() => normCode("a!b", true), { name: "RangeError", message: "A!B" });
assert.throws(() => normCode("", true), RangeError); // empty fails isalnum too
assert.equal(normCode("  "), "");
assert.equal(normCode("--------"), "");
assert.equal(normCode("é𝐀1234567"), "É𝐀123456");  // truncates by character
assert.equal(normCode("x½", true), "X½");           // any Unicode number counts
console.log("all characterization pins hold");
