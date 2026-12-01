# Chapter 10 — Exercises

Exercises are graded by depth: **[warm‑up]** checks understanding, **[analysis]** asks
you to reason. Several exercises require *actual work* — drawing a graph,
deriving values, or constructing a test set — not just prose. Show the work, not only the
answer.

## Concepts

1. **[warm‑up]** In one sentence each, state the *selection*, *adequacy*, and *oracle*
   problems from §10.1.1, then give a concrete example of a function for which the oracle
   problem is genuinely hard (you can produce inputs but cannot easily say what the right
   output is).

2. **[warm‑up]** Explain why "we ran the app and it looked fine" fails as a stopping rule,
   and rewrite it as a proper test-adequacy criterion for a function that validates email
   addresses.

3. **[warm‑up]** For the `apply_discount` function in §10.2.1, classify each of these as an
   *exact-value*, *property*, or *cross-check* oracle: (a) `assert apply_discount(100, 50)
   == 50`; (b) `assert apply_discount(p, 0) == p` for every price `p >= 0` given in whole
   cents; (c) comparing the result against last year's pricing engine. Which is strongest for
   this function, and why?

4. **[warm‑up]** Give one defect that a *unit* test cannot catch but an *integration* test
   can, and one that an *integration* test cannot catch but a *system* test can. Explain
   the difference in scope that makes each blind spot exist.

## Analysis

5. **[analysis]** A teammate proudly reports "95% statement coverage." Describe two
   distinct ways the code could still contain a serious, easily-triggered defect despite
   that number. For each, name the coverage criterion (from §10.3 or §10.5) that would have
   forced a test to exercise it.

6. **[analysis]** Explain, with a two-test example of your own construction, why 100%
   *condition* coverage does not imply 100% *decision* coverage. Then give a different
   two-test example showing the reverse (100% decision, less than 100% condition). (See
   §10.5.1 — but use a decision *other* than `A || B`, and treat conditions as truth-table
   inputs, as that section does.)

7. **[analysis]** A team has inverted the testing pyramid into an "ice-cream cone": 200
   slow end-to-end tests and 30 unit tests. Describe three concrete symptoms they will
   experience and the refactoring of their test strategy you would recommend, with
   justification tied to the cost-of-defect argument in §10.2.4.

8. **[analysis]** Combinatorial (pairwise) testing "reduces 27 runs to 9" in §10.6. Under
   what circumstance does a pairwise suite *provably* miss a defect? Construct a small
   three-parameter example where the bug appears only under a specific three-way
   combination, and state what coverage strength you would need to guarantee that some test
   exercises it.

## Do the work

9. **[analysis]** *Draw a CFG and give branch-coverage tests.* Consider:

   ```generic
   function fizzbuzz(n)
     if n % 15 = 0 then
       return "FizzBuzz"
     else if n % 3 = 0 then
       return "Fizz"
     else if n % 5 = 0 then
       return "Buzz"
     else
       return n as text
     end if
   end function
   ```

   ```go
   func fizzbuzz(n int) string {
   	if n%15 == 0 {
   		return "FizzBuzz"
   	} else if n%3 == 0 {
   		return "Fizz"
   	} else if n%5 == 0 {
   		return "Buzz"
   	} else {
   		return strconv.Itoa(n)
   	}
   }
   ```

   ```java
   static String fizzbuzz(int n) {
     if (n % 15 == 0) {
       return "FizzBuzz";
     } else if (n % 3 == 0) {
       return "Fizz";
     } else if (n % 5 == 0) {
       return "Buzz";
     } else {
       return String.valueOf(n);
     }
   }
   ```

   ```javascript
   function fizzbuzz(n) {
     if (n % 15 === 0) {
       return "FizzBuzz";
     } else if (n % 3 === 0) {
       return "Fizz";
     } else if (n % 5 === 0) {
       return "Buzz";
     } else {
       return String(n);
     }
   }
   ```

   ```python
   def fizzbuzz(n):
     if n % 15 == 0:
       return "FizzBuzz"
     elif n % 3 == 0:
       return "Fizz"
     elif n % 5 == 0:
       return "Buzz"
     else:
       return str(n)
   ```

   ```ruby
   def fizzbuzz(n)
     if n % 15 == 0
       "FizzBuzz"
     elsif n % 3 == 0
       "Fizz"
     elsif n % 5 == 0
       "Buzz"
     else
       n.to_s
     end
   end
   ```

   ```typescript
   function fizzbuzz(n: number): string {
     if (n % 15 === 0) {
       return "FizzBuzz";
     } else if (n % 3 === 0) {
       return "Fizz";
     } else if (n % 5 === 0) {
       return "Buzz";
     } else {
       return String(n);
     }
   }
   ```

   (a) Draw the control-flow graph (Mermaid or by hand), labeling each decision node and
   each edge. (b) Give the minimum number of test inputs that achieves 100% **branch
   coverage**, list the input and expected output for each, and (c) state which branch
   edges each test covers. (d) Does your suite also achieve 100% statement coverage? Argue
   why, referencing the subsumption relationship from §10.3.2.

10. **[analysis]** *Derive boundary values.* A spec states: *`assign_grade(score)` accepts
    an integer `0..100`; it returns `"A"` for `90..100`, `"B"` for `80..89`, `"C"` for
    `70..79`, and `"F"` for `0..69`; any score outside `0..100` is rejected with an
    error.* (a)
    List the equivalence classes (valid and invalid). (b) For every boundary in the spec,
    give the below/at/above triple of values and the expected result for each. (c) Then
    write a buggy one-line guard or comparison (e.g., `>=` vs `>`) and identify exactly
    which of your boundary tests would catch it.

11. **[analysis]** *Construct an MC/DC test set.* Consider the decision
    `D = A && (B || C)` (note: different from the worked example). (a) Build the full 8-row
    truth table with a `D` column. (b) Find an independence pair for each of A, B, and C
    (two rows differing only in that condition, with `D` flipping). (c) Take the union to
    give a minimal MC/DC suite and confirm it has N + 1 = 4 tests (or explain why this
    decision needs a different count). (d) State, for each test in your final set, which
    condition(s) it helps prove independent.

12. **[analysis]** *Path counting.* For the classify-and-sum function in §10.3.1, you
    argued full path coverage is impossible. Now take a *loop-free* function with three
    independent `if` statements in sequence (write one — e.g., applying three optional
    surcharges). (a) How many distinct paths does it have? (b) How many tests for branch
    coverage? (c) Explain the exponential-vs-linear gap and what it implies about when path
    coverage is worth attempting.

13. **[analysis]** *Test the test* (§10.1.5). Take one test from the `apply_discount`
    suite in §10.2.1 (or another test you have written that has always passed). Introduce
    the smallest deliberate defect the test should detect, run the test, and record three
    things: whether it fails, whether it fails *for the expected reason*, and whether any
    unrelated tests fail first. Restore the implementation afterward. If the test stayed green, it was not testing what you thought — strengthen it
    and repeat the experiment until a real defect turns it red for the right reason.

14. **[analysis]** *Debug with a test first* (§10.1.7). A user reports that
    `median([4, 1, 3, 2])` returns `2` while the documentation promises the upper median.
    (a) Write the smallest failing test that reproduces the report, and say what it
    asserts. (b) State two competing hypotheses about the cause and, for each, one
    observation that would rule it out. (c) Which property from §10.1.4 would have caught
    this defect on generated inputs, and why do order independence and "the result is one
    of the inputs" both miss it? (d) Where does the test live after the fix, and what does
    it protect against?
