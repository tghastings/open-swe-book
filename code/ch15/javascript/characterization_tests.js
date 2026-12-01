// §15.2 Characterization Tests — probe, promote the observed value, probe an edge.
// The book's step-1 probe asserts the deliberately wrong "XXX" and fails with:
//   AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
//   'E10' !== 'XXX'
// Here the probe is wrapped in assert.throws so the suite stays green.
// Run: node characterization_tests.js
const test = require("node:test");
const assert = require("node:assert/strict");

function legacyFeeCode(visitType) {                 // inherited: no docs, no tests
  const codes = { exam: "E10", lab: "L20", vaccine: "V30" };
  return Object.hasOwn(codes, visitType) ? codes[visitType] : "E10";
}

test("probe fails as intended", () => {             // the book shows the raw probe failing
  assert.throws(
    () => assert.equal(legacyFeeCode("phone"), "XXX"), // deliberately wrong
    { name: "AssertionError", actual: "E10", expected: "XXX" }
  );
});

test("unknown type bills as exam", () => {          // observed value, promoted
  assert.equal(legacyFeeCode("phone"), "E10");
});

test("empty type bills as exam", () => {            // edge probe: pinned, bug or not
  assert.equal(legacyFeeCode(""), "E10");
});
