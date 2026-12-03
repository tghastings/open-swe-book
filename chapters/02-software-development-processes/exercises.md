# Chapter 2 — Exercises

Work these in order within a theme; each theme builds from recall toward judgment and
practice. Tags: **[warm‑up]** checks understanding, **[analysis]** asks you to reason about
trade-offs.

## Processes and values (§2.1)

1. **[warm‑up]** In your own words, distinguish a *process model* from the *process a team
   actually lives*. Give one concrete decision (from an ordinary workday) that the model does
   *not* specify but the lived process must.

2. **[warm‑up]** For each of the four Agile Manifesto value pairs, write one sentence
   explaining what the *right-hand* side is good for. The manifesto values the left more —
   argue why that does not make the right side worthless.

3. **[analysis]** The chapter contrasts a *plan-driven* culture and a *grow-it* culture. Name
   two real project situations from your own experience or reading — one that clearly fits each
   culture — and justify the match using the selection questions in §2.1.4.

## Scrum (§2.2)

4. **[warm‑up]** Match each Scrum accountability to the question it owns — *what/why*, *how*, or *the
   process itself* — and explain why the Product Owner accountability is held by a single
   person rather than a committee.

5. **[analysis]** A manager reads the Daily Scrum minutes each morning and privately assigns
   the next day's tasks to individual developers based on them. Which Scrum principle is being
   violated, and what concrete harm does the chapter predict? Rewrite the manager's behavior so
   it supports the framework instead.

6. **[analysis]** A team reports that every item in last sprint's backlog is "done," yet the
   demo reveals features that crash on bad input and were never code-reviewed. Diagnose the
   failure in terms of the *Definition of Done*, and write four checklist items you would add
   to prevent a repeat.

## XP and engineering practice (§2.3)

7. **[warm‑up]** Write a user story for a feature of an app you use often, using the *"As a
   &lt;role&gt;, I want &lt;capability&gt; so that &lt;benefit&gt;"* template. Then state one
   *testable* acceptance criterion for it — the property from INVEST that §2.3.1 says matters
   most for building it.

8. **[analysis]** Explain the red–green–refactor loop, then give two distinct reasons the
   chapter offers for writing the test *before* the code. Which of the two reasons is about
   *design* rather than *catching bugs*?

9. **[analysis]** "Emergent design means we don't need to think ahead." Refute this using the
   §2.3.3 pitfall. In your answer, name one kind of decision that XP still says deserves
   deliberate up-front thought, and explain why it is an exception.

## Plan-driven models and their risks (§§2.4–2.5)

10. **[warm‑up]** Draw the V-model and label, for each of the four testing levels, the single
    question it answers. Explain why *system testing can pass while acceptance testing fails*.

11. **[analysis]** Explain *big-bang integration* and connect it to the cost-of-change curve.
    Then describe precisely how *continuous integration* attacks the same risk, and why "one
    small mismatch at a time" is so much cheaper than "all mismatches at once."

12. **[analysis]** A client insists on a fixed-scope, fixed-price contract that forces a
    largely waterfall flow. Using §2.4.3, propose three concrete mitigations you would build
    into the plan, and note how each one pulls the project *toward* iteration.

## Risk and the spiral (§§2.6–2.7)

13. **[analysis]** Compare the hypothetical iterative project (§2.6.2) with the troubled
    rewrite (§2.6.3). Identify the *single structural difference* that the chapter uses
    the pair to illustrate, and connect it to the spiral model's central claim in §2.7.1.

## Shape Up (§2.8)

14. **[analysis]** Shape Up fixes time and flexes scope, keeps no backlog, and applies a
    circuit breaker when the cycle ends. For a project you know, argue which one of these
    three bets would help the team most and which would hurt it most, using the §2.8
    "Shape Up vs. Scrum" contrast to justify both picks.

## Kanban and flow (§2.9)

15. **[analysis]** Over the last eight weeks, a support team's board averaged 10 items in
    progress and finished an average of 2.5 items per week. (a) Use Little's Law to estimate
    the average cycle time. (b) The product owner wants an average under two weeks. What WIP
    limit would you propose, and what must stay true about throughput and arrivals for your
    estimate to hold? (c) One card has a work item age of seven weeks. What does Little's Law
    tell you about that card, and what would you do about it? (d) The team has been
    starting new requests at 4 per week. Explain why the estimate in (a) is now unreliable and what the
    board will show if nothing changes.
