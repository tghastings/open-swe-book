# Chapter 15 — Maintenance and Evolution

> **Where we are.** Chapter 14 carried a verified change the last mile into production and
> taught you to keep it flowing — pipelines, progressive deployment, containers, names,
> certificates, and the DORA evidence that delivery performance matters. This chapter is
> about everything after the celebration: the years a successful system spends being
> fixed, adapted, extended, and refactored, usually by people who did not write it.

Deployment begins the longest phase of a successful system's life. Most professional
effort goes into **evolving** systems that have been in production for years, not into
building new ones — and this chapter is about the code you will inherit.

The industry has names for that work, three of them from E. Burton Swanson's 1976
taxonomy.[^1] **Corrective maintenance** fixes defects. **Adaptive maintenance** responds to
a changing environment — a new OS version, a deprecated API, a new regulation — where the
code did nothing wrong but the world moved. **Perfective maintenance**, in Swanson's
scheme, covered the features and improvements users keep asking a living system for. The
current maintenance standard, ISO/IEC/IEEE 14764:2022, splits that category: **additive
maintenance** adds functionality, while perfective maintenance keeps the improvements to
existing behavior, performance, maintainability, and documentation. The standard also
names **preventive maintenance**, which it defines narrowly as finding and fixing latent
faults before they cause failures. Many teams stretch that label to cover refactoring and
debt paydown, the work that keeps structure healthy so the other kinds stay affordable
(the standard files such work under perfective).[^2] A widely cited historical rule of
thumb places maintenance, taken together, at roughly 60 percent of a system's lifetime cost,
within a range of about 40 to 80 percent — the share varies substantially by system, by
organization, and by what gets classified as maintenance, but on average it is the larger
part.[^3] Read that number again: at 60 percent, the phase this book spent fourteen
chapters preparing you for is the *minority* of the money, which is reason enough to treat
evolving code as the main event of an engineering career rather than the cleanup after it.

Meir Lehman, who studied how large systems changed over many releases, stated the
dynamics as **laws of software evolution**.[^4] Two of them frame this chapter. *Continuing
change*: a program used in the real world must keep changing, or it becomes progressively
less useful. *Increasing complexity*: as a program changes, its structure deteriorates and
its complexity grows, unless someone does work to maintain or reduce it. Lehman scoped the
laws to programs embedded in a changing world, not to every small utility. For any system
with real users, they make a sound working assumption: change will keep coming, and the
code gets harder to change unless you budget for keeping it clean.

## 15.1 What Makes Code Legacy

Colloquially, "legacy" means old. The working definition this chapter uses is different:
**legacy code is code without tests** — or, in its more visceral form, *code you are
afraid to change*. Age is incidental. A module written last month with no tests, no
documentation, and one departed author is legacy; a fifteen-year-old module with a
thorough suite is not, because the suite makes change far safer. The defining property is that
*the system's actual behavior is not pinned down anywhere except in the code itself* —
so any change might break something, you cannot know what, and you cannot know cheaply.
Fear sets in, fear breeds avoidance, avoidance means changes are bolted on in the least
invasive (and least clean) way possible, and the code gets worse precisely because
everyone is being careful. Breaking that spiral is a skill, and it starts with an
inversion of the testing you learned in Chapter 10.

The tests-first definition comes from Michael Feathers, whose *Working Effectively with
Legacy Code* (2004) also names the two primary ways to change legacy code.[^5] **Edit and
pray**: study the code, make the change, look around manually for anything you broke,
deploy, and hope. **Cover and modify**: first build tests that cover the code you must
touch, then make the change and let the tests detect any behavior you altered without
meaning to. This book has been teaching the second way all along; here it finally gets its
name. Cover-and-modify starts with a search, not an edit: locate your **change points** —
the specific places in the code where your change must actually land — because those are
the places the test coverage has to grip before you touch anything. Getting a test to grip
them usually means finding a **seam**, Feathers's term for a place where you can change
what the code does without editing the code at that spot: a parameter you can pass a fake
through, an interface you can substitute, a function you can override in a test. The next
two sections are cover-and-modify in practice.

## 15.2 Characterization Tests

Chapter 10's tests were built from a *specification*: the oracle
([§10.1.4](../10-testing/#1014-test-oracles-evaluating-the-response-to-a-test)) told you
what the right answer *should* be. Legacy code has no trustworthy spec — the comments
lie, the documentation describes version 2, and the original requirements are three
pivots old. So you flip the direction of inference. A **characterization test** documents
what the code *actually does now*: you call the function with an input, observe the
output, and write that observation down as the expected value. The running system itself
becomes the oracle.

This feels like cheating — you are asserting the code does whatever it does, bugs
included. But the test's job is to **pin down current behavior**, not to verify
correctness, so that your upcoming changes cannot alter it *unknowingly*. Users, and other
code, may well depend on the current behavior, strange corners and all. The practical
loop: write a test with a deliberately wrong expected value, run it, read the actual
value from the failure message, and promote that actual value into the assertion. Probe
the edges — empty inputs, nulls, boundary values — until you have a net of pinned
behavior around everything your change might disturb. When a characterization test
exposes something that is plainly a bug, resist fixing it in the same breath: record it,
finish building the net, and change behavior as its own deliberate, separately reviewed
step. One commit should refactor *or* fix, never ambiguously both.

Applied to a fee-code lookup inherited with the clinic scheduler, the loop leaves this
trail:

```generic
function legacy_fee_code(visit_type)   // inherited: no docs, no tests
  codes <- { "exam": "E10", "lab": "L20", "vaccine": "V30" }
  if visit_type is a key in codes then
    return codes[visit_type]
  end if
  return "E10"                          // default when the type is unknown
end function

// Step 1 was this probe, run once and then rewritten as the first test below:
//   test probe_unknown_type
//     assert legacy_fee_code("phone") = "XXX"    // deliberately wrong
//   FAILED: legacy_fee_code("phone") = "E10", not "XXX"

test unknown_type_bills_as_exam              // observed value, promoted
  assert legacy_fee_code("phone") = "E10"

test empty_type_bills_as_exam                // edge probe: pinned, bug or not
  assert legacy_fee_code("") = "E10"
```

```go
func legacyFeeCode(visitType string) string { // inherited: no docs, no tests
	codes := map[string]string{"exam": "E10", "lab": "L20", "vaccine": "V30"}
	return cmp.Or(codes[visitType], "E10")
}

// Step 1 was this probe, run once and then rewritten as the first test below:
//	func TestProbeUnknownType(t *testing.T) {
//		if got := legacyFeeCode("phone"); got != "XXX" { // deliberately wrong
//			t.Errorf(`legacyFeeCode("phone") = %q, want "XXX"`, got)
//		}
//	}
//	FAILED: legacyFeeCode("phone") = "E10", want "XXX"

func TestUnknownTypeBillsAsExam(t *testing.T) { // observed value, promoted
	if got := legacyFeeCode("phone"); got != "E10" {
		t.Errorf("got %q", got)
	}
}

func TestEmptyTypeBillsAsExam(t *testing.T) { // edge probe: pinned, bug or not
	if got := legacyFeeCode(""); got != "E10" {
		t.Errorf("got %q", got)
	}
}
```

```java
import static org.junit.jupiter.api.Assertions.assertEquals;
import org.junit.jupiter.api.Test;
import java.util.Map;

class FeeCodeCharacterization {
  static String legacyFeeCode(String visitType) {   // inherited: no docs, no tests
    return Map.of("exam", "E10", "lab", "L20", "vaccine", "V30")
        .getOrDefault(visitType, "E10");
  }

  // Step 1 was this probe, run once and then rewritten as the first test below:
  //   @Test void probeUnknownType() {
  //     assertEquals("XXX", legacyFeeCode("phone"));    // deliberately wrong
  //   }
  //   FAILED: org.opentest4j.AssertionFailedError: expected: <XXX> but was: <E10>

  @Test void unknownTypeBillsAsExam() {             // observed value, promoted
    assertEquals("E10", legacyFeeCode("phone"));
  }

  @Test void emptyTypeBillsAsExam() {               // edge probe: pinned, bug or not
    assertEquals("E10", legacyFeeCode(""));
  }
}
```

```javascript
const test = require("node:test");
const assert = require("node:assert/strict");

function legacyFeeCode(visitType) {                 // inherited: no docs, no tests
  const codes = { exam: "E10", lab: "L20", vaccine: "V30" };
  return Object.hasOwn(codes, visitType) ? codes[visitType] : "E10";
}

// Step 1 was this probe, run once and then rewritten as the first test below:
//   test("probe unknown type", () => {
//     assert.equal(legacyFeeCode("phone"), "XXX");  // deliberately wrong
//   });
//   FAILED: AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
//   'E10' !== 'XXX'

test("unknown type bills as exam", () => {          // observed value, promoted
  assert.equal(legacyFeeCode("phone"), "E10");
});

test("empty type bills as exam", () => {            // edge probe: pinned, bug or not
  assert.equal(legacyFeeCode(""), "E10");
});
```

```python
def legacy_fee_code(visit_type):                    # inherited: no docs, no tests
  return {"exam": "E10", "lab": "L20", "vaccine": "V30"}.get(visit_type, "E10")

# Step 1 was this probe, run once and then rewritten as the first test below:
#   def test_probe_unknown_type():
#     assert legacy_fee_code("phone") == "XXX"      # deliberately wrong
#   FAILED: AssertionError: assert 'E10' == 'XXX'

def test_unknown_type_bills_as_exam():              # observed value, promoted
  assert legacy_fee_code("phone") == "E10"

def test_empty_type_bills_as_exam():                # edge probe: pinned, bug or not
  assert legacy_fee_code("") == "E10"
```

```ruby
require "minitest/autorun"

def legacy_fee_code(visit_type)                     # inherited: no docs, no tests
  { "exam" => "E10", "lab" => "L20", "vaccine" => "V30" }.fetch(visit_type, "E10")
end

class TestFeeCode < Minitest::Test
  # Step 1 was this probe, run once and then rewritten as the first test below:
  #   def test_probe_unknown_type
  #     assert_equal "XXX", legacy_fee_code("phone")  # deliberately wrong
  #   end
  #   FAILED: Expected: "XXX"  Actual: "E10"

  def test_unknown_type_bills_as_exam               # observed value, promoted
    assert_equal "E10", legacy_fee_code("phone")
  end

  def test_empty_type_bills_as_exam                 # edge probe: pinned, bug or not
    assert_equal "E10", legacy_fee_code("")
  end
end
```

```typescript
import test from "node:test";
import assert from "node:assert/strict";

function legacyFeeCode(visitType: string): string {  // inherited: no docs, no tests
  const codes: Record<string, string> =
    { exam: "E10", lab: "L20", vaccine: "V30" };
  return Object.hasOwn(codes, visitType) ? codes[visitType] : "E10";
}

// Step 1 was this probe, run once and then rewritten as the first test below:
//   test("probe unknown type", () => {
//     assert.equal(legacyFeeCode("phone"), "XXX");   // deliberately wrong
//   });
//   FAILED: AssertionError [ERR_ASSERTION]: Expected values to be strictly equal:
//   'E10' !== 'XXX'

test("unknown type bills as exam", () => {           // observed value, promoted
  assert.equal(legacyFeeCode("phone"), "E10");
});

test("empty type bills as exam", () => {             // edge probe: pinned, bug or not
  assert.equal(legacyFeeCode(""), "E10");
});
```

Characterizing assumes you can find your way around, and with an inherited codebase that
takes a deliberate workflow. Read what the previous team left behind first — the tests
above all: a passing test is executable documentation that stays synchronized with the
behavior it actually checks, though what it checks may be incomplete or no longer what
anyone intends. Then read any design
documents. On documentation, note the distinction: an architecture description
([§6.5](../06-design-and-architecture/#65-describing-system-architecture)) is the *formal*
design artifact, but tests, commit history, and mockups are living *informal*
documentation, and agile teams weight the informal kind heavily because it stays closer
to the code. Next, generate a class or dependency diagram — most languages have
tools that extract one — to see the shape of the system before you dive into any single
file. Then get the application and its test suite running *locally*, against a cloned or
fixture copy of the database, before touching anything: a system you cannot run is a
system you cannot characterize. Only then write characterization tests at your intended
change points, and begin.

Modern tooling has also shifted the *comprehension* half of legacy work. Understanding
what a gnarly function actually does — the prerequisite for characterizing it — has always
been the slowest, loneliest part of the job. AI assistants
([§13.2](../13-ai-across-the-lifecycle/#132-ai-across-the-lifecycle)) are genuinely strong
here: summarizing an unfamiliar module, proposing what a function's edge cases might be,
drafting candidate characterization tests for you to verify against the running code. The
verification discipline of Chapter 13 still governs — an AI's *account* of legacy behavior
is a hypothesis, and the running system remains the only oracle — but as a hypothesis
generator for code no living person understands, it removes a real bottleneck.

## 15.3 Refactoring Under Green Tests

With behavior pinned, you can refactor. Chapter 2 introduced **refactoring** inside the
red–green–refactor loop
([§2.3.2](../02-software-development-processes/#232-testing-make-it-central-to-development)):
improving the design of existing code without changing its behavior, protected by green
tests. Legacy work follows the same feedback loop, but it begins by *building* the green
net around existing behavior first. Because the code is difficult to change safely, the
team must apply the loop more cautiously. The craft is to move in steps so small that each one is obviously
behavior-preserving — *Rename Variable*, *Extract Function*, *Inline Variable*, *Move
Function* — running the suite after every step. If the bar goes red, the *last* step is the first
suspect; undo it and take a smaller one. Named, cataloged refactoring moves (Fowler's catalog is
the standard reference) matter because each has known mechanics and known traps; a
sequence of safe moves composes into a transformation you would never dare attempt as one
leap.[^6]

Where should you aim the moves? **Code smells** are surface symptoms that *suggest* — not
prove — a deeper design problem: a long method, a large class that does too many things, a
stretch of duplicated code, **magic numbers** (unexplained literals like `65` scattered
through the logic), deeply nested conditionals, a long parameter list. A smell is a prompt
to look closer, not a verdict; sometimes the long method really is the clearest way to
write that logic. For functions in particular, a compact health checklist is **SOFA**, from
Fox and Patterson's *Engineering Software as a Service*: keep each function **S**hort,
doing **O**ne thing, taking **F**ew arguments, and written at a single level of
**A**bstraction.[^7] Some smells can even be measured: cyclomatic
complexity counts the independent decision paths through a function — built on the
control-flow analysis of [Chapter 10](../10-testing/#1031-control-flow-graphs) — turning
"this method feels tangled"
into a number a pipeline can watch.

The named moves map onto the smells; the names below are the ones in Fowler's online
catalog, so you can look up each one's mechanics. Beyond renaming, extracting, inlining, and
moving: **Replace Magic Literal** (`speed > SPEED_LIMIT` explains itself; `speed > 65`
does not); **Replace Nested Conditional with Guard Clauses** — early returns for the
exceptional cases — to flatten deeply nested conditionals; **Extract Class**, splitting a
large class along clusters of fields and methods that change together; **Replace Temp with
Query**, turning a scattered computed variable into one well-named method; and **Introduce
Parameter Object**, bundling arguments that always travel together into a single type that
can then attract the behavior that uses it. Duplication has no single move of its own. You
remove it with *Extract Function* (or *Pull Up Method* across sibling classes), applying
Chapter 6's DRY principle, while staying alert for code that merely *looks* similar but
serves different purposes.

The clinic scheduler's booking check shows two of those smells at once:

```generic
function can_book(patient, slot, booked_today)
  if patient is present then
    if slot.open then
      if booked_today < 8 then      // magic number: daily booking cap
        return true
      else
        return false
      end if
    else
      return false
    end if
  else
    return false
  end if
end function
```

```go
func canBook(patient *Patient, slot Slot, bookedToday int) bool {
	if patient != nil {
		if slot.Open {
			if bookedToday < 8 {
				return true
			} else {
				return false
			}
		} else {
			return false
		}
	} else {
		return false
	}
}
```

```java
static boolean canBook(Patient patient, Slot slot, int bookedToday) {
  if (patient != null) {
    if (slot.open()) {
      if (bookedToday < 8) {
        return true;
      } else {
        return false;
      }
    } else {
      return false;
    }
  } else {
    return false;
  }
}
```

```javascript
function canBook(patient, slot, bookedToday) {
  if (patient != null) {
    if (slot.open) {
      if (bookedToday < 8) {
        return true;
      } else {
        return false;
      }
    } else {
      return false;
    }
  } else {
    return false;
  }
}
```

```python
def can_book(patient, slot, booked_today):
  if patient is not None:
    if slot.open:
      if booked_today < 8:
        return True
      else:
        return False
    else:
      return False
  else:
    return False
```

```ruby
def can_book(patient, slot, booked_today)
  if !patient.nil?
    if slot.open
      if booked_today < 8
        true
      else
        false
      end
    else
      false
    end
  else
    false
  end
end
```

```typescript
interface Patient {
  id: string;
}

interface Slot {
  open: boolean;
}

function canBook(patient: Patient | null, slot: Slot, bookedToday: number): boolean {
  if (patient != null) {
    if (slot.open) {
      if (bookedToday < 8) {
        return true;
      } else {
        return false;
      }
    } else {
      return false;
    }
  } else {
    return false;
  }
}
```

Apply *Replace Magic Literal* to the `8`, run the suite, apply *Replace Nested
Conditional with Guard Clauses*, run it again — the tests stay green after each move:

```generic
MAX_DAILY_BOOKINGS <- 8

function can_book(patient, slot, booked_today)
  if patient is absent then return false
  if not slot.open then return false
  return booked_today < MAX_DAILY_BOOKINGS
end function
```

```go
const maxDailyBookings = 8

func canBook(patient *Patient, slot Slot, bookedToday int) bool {
	if patient == nil {
		return false
	}
	if !slot.Open {
		return false
	}
	return bookedToday < maxDailyBookings
}
```

```java
static final int MAX_DAILY_BOOKINGS = 8;

static boolean canBook(Patient patient, Slot slot, int bookedToday) {
  if (patient == null) return false;
  if (!slot.open()) return false;
  return bookedToday < MAX_DAILY_BOOKINGS;
}
```

```javascript
const MAX_DAILY_BOOKINGS = 8;

function canBook(patient, slot, bookedToday) {
  if (patient == null) return false;
  if (!slot.open) return false;
  return bookedToday < MAX_DAILY_BOOKINGS;
}
```

```python
MAX_DAILY_BOOKINGS = 8

def can_book(patient, slot, booked_today):
  if patient is None:
    return False
  if not slot.open:
    return False
  return booked_today < MAX_DAILY_BOOKINGS
```

```ruby
MAX_DAILY_BOOKINGS = 8

def can_book(patient, slot, booked_today)
  return false if patient.nil?
  return false unless slot.open
  booked_today < MAX_DAILY_BOOKINGS
end
```

```typescript
const MAX_DAILY_BOOKINGS = 8;

function canBook(patient: Patient | null, slot: Slot, bookedToday: number): boolean {
  if (patient == null) return false;
  if (!slot.open) return false;
  return bookedToday < MAX_DAILY_BOOKINGS;
}
```

Legacy code adds a chicken-and-egg problem the catalog alone cannot solve: the worst code
cannot be tested without refactoring (dependencies are hard-wired, everything talks to the
database) and cannot be safely refactored without tests. To break the cycle, make only the
*enabling* changes required to add a test: add a parameter (*Change Function Declaration*)
or extract an interface
around a hard-wired dependency so a test double can replace it (Chapter 10). Stop once the
behavior can be tested, then proceed under that protection.

## 15.4 Repository Stewardship

The habit of leaving a repository better than you found it is sometimes called the **Boy
Scout Rule**.[^8] It does not mean perfecting every file you open or disguising a rewrite
inside an ordinary change. Repository stewardship extends responsibility beyond the feature
or defect named in the ticket to the condition of the surrounding system.

Small improvements compound just as small shortcuts do. A clearer name reduces the cost of
the next reading. A characterization test protects the next modification. Removing a stale
comment prevents the next engineer from trusting a false explanation. Simplifying one
tangled branch makes the next defect easier to isolate. None transforms the system alone,
but repeated across a team and over years, they determine whether the repository becomes
easier or harder to change.

The guardrails are the same as the rest of this chapter: understand the behavior before
changing it, protect it with tests, work in small steps, and keep each change coherent
enough to review and reverse. Improve the code you already have reason to touch. Record
larger problems instead of pretending they can be repaired safely on the side. This is the
review-time principle of [§9.3](../09-static-checking/#93-code-reviews-check-intent-and-trust)
turned into a daily working habit — deliver the change you were asked for, and leave the
system better prepared for the change that comes next.

## 15.5 Technical Debt

The economics underneath all of this has a name. **Technical debt** is the metaphor for
the future cost incurred when you take a shortcut today: like financial debt, it lets you
move faster *now* in exchange for **interest** — and the interest is that *every future
change to that code costs more* than it would have.[^9] The metaphor's precision is its
virtue. Debt is a *deal*, not simply "bad code" — and sometimes the deal is a good one.
**Deliberate debt** is a conscious trade — "we hard-code the tax rule to make the pilot;
we log a ticket to generalize it" — the engineering equivalent of a startup loan, rational
whenever learning fast matters more than building clean, *provided you track it and
service it*.[^10] **Inadvertent debt** is the debt you run up through shortcuts you never knew
you took — from inexperience, from requirements that shifted under a once-correct design, or
from Chapter 1's crunch pitfall, where scope silently absorbed through overtime gets paid
for later in weakened structure. Nobody chose it, so nobody tracks it, so it compounds.

Unmanaged, debt's interest payments consume a team's entire capacity: each feature takes
longer, which raises pressure, which invites new shortcuts, which raises interest again.
The management is not "never borrow" — it is to borrow knowingly, keep the debts visible
(a debt register in the backlog, reviewed like any other work), and pay down principal
where you actually pay interest: the high-churn code you touch weekly, not the ugly module
nobody has opened in years. Refactoring (§15.3) is the repayment mechanism, and the
pipeline ([§14.2](../14-delivery/#142-continuous-integration-pipelines)) is what makes
repayment safe enough to do continuously.

## 15.6 Strangler Fig versus Big-Bang Rewrite

What about a system so far gone that the team wants to start over? Chapter 2's troubled
browser rewrite
([§2.6.3](../02-software-development-processes/#263-a-troubled-project)) showed how a
**big-bang rewrite** concentrates risk: you discard the accumulated knowledge embedded in
code that handles a thousand edge cases, you run two systems (one frozen, one imaginary)
for the duration, and the new system's first real validation comes at the end, all at
once. The delivery-era alternative is the **strangler fig** pattern, named for the fig
that grows around a host tree, roots itself, and gradually replaces the host it envelops.[^11]
You place an interception layer — a routing facade — in front of the legacy system, then
peel off one capability at a time: build the new implementation, route that slice of
traffic to it, verify it in production (a canary, [§14.3.2](../14-delivery/#1432-deployment-strategies), at the granularity of a
feature), and retire the old code path. At every moment, you have one *working* system —
part old, part new — and every increment of the rewrite is validated by real use within
weeks of being written. The rewrite becomes a sequence of small, mostly reversible deployments
instead of one giant irreversible bet: the whole argument of Chapter 14, applied to the
biggest change a team ever makes.

Routing requests through the facade is usually the easy part. **Data** is harder: while
old and new paths run side by side, they typically share records, so either both read and
write one schema (and every schema change must suit both, the expand–contract discipline
of [§14.3.4](../14-delivery/#1434-rollback-versus-roll-forward)) or each keeps its own
store and something must synchronize them and decide which copy is authoritative. The other
common failure is the **stalled migration**: the easy slices move, the hard core never
does, priorities shift, and the team now maintains the legacy system, the new one, and the
facade between them indefinitely. Plan the hard slices early, track how much traffic still
reaches the old code, and count a slice as done only when its old path is deleted.

## 15.7 Conclusion

Evolution is where Chapter 6's "design for change" either pays its dividend or collects
its debt: systems built with seams, interfaces, and tests bend under years of change;
systems without them become the legacy code someone else must characterize, strangle, and
replace. The chapter's working sequence is practical: preserve current behavior with
characterization tests, refactor while the tests remain green, address technical debt
deliberately, and use incremental replacement when a rewrite is justified. Underneath all of it runs the habit of §15.4 — steward the repository, leaving it
a little better prepared for the next change than you found it. Chapter 14's compression
was a rule about *making* change — keep it small, keep its path to users automatic;
this chapter adds the long-run corollary: **keep the code changeable** — because the one
certainty about a successful system is that it will have to change for longer than anyone
who built it expects.

---

### Sources

[^1]: E. Burton Swanson, *The Dimensions of Maintenance*, Proceedings of the 2nd International Conference on Software Engineering (ICSE), pp. 492–497 (1976). [en.wikipedia.org](https://en.wikipedia.org/wiki/E._Burton_Swanson).

[^2]: ISO/IEC/IEEE, *ISO/IEC/IEEE 14764:2022 — Software engineering — Software life cycle processes — Maintenance* (2022). [webstore.iec.ch](https://webstore.iec.ch/en/publication/73715).

[^3]: Robert L. Glass, *Frequently Forgotten Fundamental Facts about Software Engineering* (IEEE Software, 2001). [doi.org](https://doi.org/10.1109/MS.2001.922739).

[^4]: M. M. Lehman, *Programs, Life Cycles, and Laws of Software Evolution*, Proceedings of the IEEE 68(9), pp. 1060–1076 (1980). [doi.org](https://doi.org/10.1109/PROC.1980.11805).

[^5]: Michael Feathers, *Working Effectively with Legacy Code* (Prentice Hall, 2004). [informit.com](https://www.informit.com/store/working-effectively-with-legacy-code-9780131177055).

[^6]: Martin Fowler, *Catalog of Refactorings*. [refactoring.com](https://refactoring.com/catalog/).

[^7]: Armando Fox and David Patterson, *Engineering Software as a Service: An Agile Approach Using Cloud Computing*, 2nd ed., ch. 9, "Software Maintenance"; PDF free from the book site. [saasbook.info](https://saasbook.info/).

[^8]: Robert C. Martin, *The Boy Scout Rule*, in Kevlin Henney (ed.), *97 Things Every Programmer Should Know* (O'Reilly, 2010) — the widely cited one-page statement of the rule: "Always check a module in cleaner than when you checked it out." The collection is released under a Creative Commons license. [github.com/97-things/97-things-every-programmer-should-know](https://github.com/97-things/97-things-every-programmer-should-know/tree/master/en/thing_08).

[^9]: Ward Cunningham, *The WyCash Portfolio Management System* (OOPSLA experience report, 1992). [c2.com](http://c2.com/doc/oopsla92.html).

[^10]: Martin Fowler, *Technical Debt Quadrant* (bliki, October 14, 2009) — the source of the deliberate/inadvertent distinction. [martinfowler.com](https://martinfowler.com/bliki/TechnicalDebtQuadrant.html).

[^11]: Martin Fowler, *Strangler Fig* (bliki; rewritten August 22, 2024; first posted as "Strangler Application," June 29, 2004). [martinfowler.com](https://martinfowler.com/bliki/StranglerFigApplication.html).

---

- **Key takeaways** are summarized above in §15.7.
- Continue to the [Exercises](exercises.md).
- Go deeper with the [Open Resources](resources.md) for this chapter.
