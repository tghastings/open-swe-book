# Chapter 13 — Software Engineering in the Age of AI

> **Where we are.** Every previous chapter described a durable engineering discipline —
> process, requirements, design, checking, testing, metrics, teamwork. This chapter asks
> what happens to those disciplines when generative AI and **coding agents** can draft
> code, tests, requirements, and designs in seconds. We separate what genuinely changes
> from what stubbornly does not, walk the whole lifecycle stage by stage, look honestly at
> the *evidence* (which is more mixed than the marketing), read the **o16g "Outcome
> Engineering" manifesto** as a provocation for the agentic era, and end with the concrete
> practices now emerging to work this way — **spec-driven development**, **agent
> instruction files** (`CLAUDE.md`/`AGENTS.md`) with the **retrieval** and **tool-use**
> patterns beneath them, and **loop engineering**.

The headline claim of the moment is that AI writes the code now. A more useful way to
describe the change is that **AI moves the engineering bottleneck.** For decades the bottleneck was *producing*
correct code fast enough. As producing gets cheap, the bottleneck moves to *deciding what
to build* and *proving it works* — which are the very activities this book has been
teaching. The engineer who internalized Chapters 1–12 — and who will meet delivery and
maintenance in Chapters 14–15 — is the person best positioned to *direct* the agents.

> **Note — what will age here.** This chapter mixes two kinds of content with very
> different half-lives. Named tools, model capabilities, benchmark and study results,
> prices, and specific agent behaviors are **edition-specific**: most describe the first
> half of 2026, the text dates them where they appear, and all of them will drift, so treat
> every product name and number as a dated snapshot. The durable
> content is the principles — verify before you trust, keep a human accountable for what
> ships, write specifications precise enough to execute, and preserve traceability from
> requirement to change. When this edition's numbers age out, those principles are the
> part meant to remain.

## 13.1 What AI Changes — and What It Doesn't

### 13.1.1 Essential vs. Accidental Complexity, Revisited

Recall from Chapter 1 the split between **essential** complexity (inherent in the problem)
and **accidental** complexity (from our tools and toil). Generative AI is a spectacular
weapon against *accidental* complexity: boilerplate, glue code, format conversions, first
drafts of tests, "how do I call this API" friction. It is far weaker against *essential*
complexity: deciding what the system should actually do, resolving conflicting goals,
choosing an architecture whose likely changes are cheap. That boundary is the single most
important idea in this chapter. **Delegate the toil; own the essence.** The first half is
the o16g manifesto's phrase,[^1] from the fifth principle in §13.4.

### 13.1.2 The Four Pressures Still Hold

The book's four cross-cutting pressures do not go away — AI just shifts them:

- **Software is complex.** Agents can *generate* complexity faster than ever, including
  accidental complexity you did not ask for. Architecture (Chapters 6–7) matters *more*.
- **Requirements change.** AI lowers the cost of *responding* to change, which raises the
  premium on knowing *which* change is worth making (Chapters 3–4).
- **Defects are inevitable.** AI produces plausible-looking defects at scale. Reviews,
  static checking, and tests (Chapters 9–10) become the load-bearing walls.
- **Teams need coordination.** "Teams" now include non-human members. Coordinating a
  *swarm* of agents is a new and unsolved organizational problem (see §13.4).

### 13.1.3 A Ladder of Assistance: From Autocomplete to Agents

"AI coding" is not one thing. It helps to name the rungs, because the engineering
questions differ at each:

```mermaid
flowchart TD
    accTitle: A ladder of AI coding assistance, from autocomplete up to multi-agent swarms.
    A["Autocomplete<br/>(line/block suggestions)"] --> B["Chat assistant<br/>(ask, explain, refactor)"]
    B --> C["In-IDE agent<br/>(multi-file edits, runs tools)"]
    C --> D["Autonomous agent<br/>(takes an issue →<br/>opens a PR)"]
    D --> E["Multi-agent swarm<br/>(planner + workers + critics)"]
    classDef rung fill:#eef,stroke:#66a,color:#000;
    class A,B,C,D,E rung;
```

As assistance deepens from autocomplete toward a full agent swarm, the human's job moves
from *typing* toward *specifying, supervising, and verifying* — and the cost of a
confident-but-wrong output rises, because more happens between your instruction and your
review.

### 13.1.4 The Productivity Paradox

Does AI make developers faster? The honest answer is *it depends, and the evidence is
mixed enough to demand humility.*

- **Perceived gains are large — and the headline numbers are vendor-reported.** In
  GitHub's own 2022 research, surveyed Copilot users (more than 2,000) reported feeling more
  productive, and in the companion controlled experiment — 95 developers, one
  well-specified task, building an HTTP server — the Copilot group finished about 55%
  faster.[^2] [^3] These are honest but narrow measurements, reported by the vendor of
  the product being measured, of one task type at one moment in the tools' evolution.
- **Measured gains are smaller and sometimes negative.** In a 2025 randomized controlled
  trial, METR had experienced open-source developers do real tasks in repositories they
  knew well. Developers *predicted* AI would make them ~24% faster; in fact they were about
  **19% slower** with AI — and still *believed* they'd been faster afterward.[^4] The authors
  found suggestive evidence for five contributing factors — among them the developers' deep
  familiarity with large, mature repositories and the low reliability of the AI's output,
  which they then had to review and clean up — and cautioned against leaning on any
  one.[^4] Scope the finding as carefully as the researchers did: it describes *that specific
  setting* — experienced developers, mature and familiar repositories, high quality
  standards, early-2025 tools — not AI-assisted work in general, and tools have moved since.
  METR's February 2026 follow-up, run with newer tools, produced point estimates of an 18%
  *speedup* for returning developers and 4% for new recruits, both with intervals that
  include a slowdown. The researchers judged that data unreliable, because more developers
  now refused to join a study that might make them work without AI, and read it only as weak
  evidence that the speedup had grown.[^5]

> **Principle.** Perceived productivity is not measured productivity. On familiar,
> high-standards code, the time you save typing can be swamped by the time you spend
> verifying what the agent produced. *Verification is the new bottleneck* — a theme this
> whole chapter returns to.

The lesson is not "AI is useless" — gains are real for boilerplate, unfamiliar APIs,
greenfield prototypes, and well-specified narrow tasks. These results suggest that **AI
provides more leverage to people who can judge its output well.** Measure its effect on
delivered work instead of relying on the subjective feeling of moving faster, as discussed
in Chapter 12.

## 13.2 AI Across the Lifecycle

Here we walk the lifecycle, mapping AI's role onto each chapter's discipline. For each
stage: *what AI does well now*, *where it fails*, and *what fundamental the human still
owns.*

```mermaid
flowchart TD
    accTitle: AI's role mapped onto each discipline of the software lifecycle.
    P[Process &amp; Teamwork<br/>Ch.2] --> R[Requirements<br/>Ch.3-4]
    R --> U[Use Cases<br/>Ch.5]
    U --> D[Design &amp; Architecture<br/>Ch.6-7]
    D --> V[Version Control<br/>Ch.8]
    V --> C[Code + Static Checking<br/>Ch.9]
    C --> T[Testing<br/>Ch.10]
    T --> S[Software Security<br/>Ch.11]
    S --> M[Quality Metrics<br/>Ch.12]
    M --> O[Delivery &amp; Maintenance<br/>Ch.14-15]
    O -.feedback.-> R
    classDef ai fill:#eef,stroke:#66a,color:#000;
    class P,R,U,D,V,C,T,S,M,O ai;
```

### 13.2.1 Process and Teamwork (Chapter 2)

AI compresses many process activities: drafting sprint plans, summarizing standups,
writing retro notes, triaging issues, generating first-pass estimates. Agents can now take
a ticket and open a pull request unattended, which strains the assumptions of Scrum and XP
— what is a "sprint" when a swarm can attempt fifty backlog items overnight?

- **Fails at:** judgment about *value* and *sequencing*; reading the human dynamics of a
  team; owning accountability for what ships.
- **Human owns:** the definition of done, the choice of what to build next, and
  responsibility. The agile principle "working software is the primary measure of progress"
  gets *sharper*, not softer — see the manifesto's "verified reality"[^6] in §13.4.

### 13.2.2 Requirements (Chapter 3)

Large language models are genuinely useful for **elicitation and drafting**: turning
interview notes, tickets, and support logs into candidate user stories, acceptance
criteria (Given/When/Then), and edge-case lists. Studies report LLM-drafted requirements
that reviewers rate as complete, consistent first drafts — comparable to an entry-level
engineer's — produced far faster and cheaper.[^7] [^8]

- **Fails at:** knowing what users actually *need* versus what is *plausible*; an LLM will
  cheerfully invent requirements that sound reasonable and are wrong (**hallucinated
  requirements**), and its fluency can manufacture false consensus.[^9]
- **Human owns:** talking to real stakeholders, resolving conflicting goals (Chapter 3's
  goal hierarchies), and *validating* that a story reflects a real need. Use AI to widen
  the net of candidate requirements; use humans to decide which are true.

### 13.2.3 Estimation and Analysis (Chapter 4)

AI can suggest story-point estimates from historical data and surface comparable past
work. But recall *why* we estimate in Chapter 4: story points model **human uncertainty**
and drive **prioritization**, not stopwatch time. When agents do the building, the
estimation question shifts from "how many engineer-hours?" toward "how much **compute/
budget**, and is the outcome worth it?" — precisely the manifesto's *cost, not time*
reframing (§13.4). MoSCoW, value/cost/risk, and Kano analysis remain the right tools; the
"cost" axis just gets a new currency.

### 13.2.4 Use Cases (Chapter 5)

Given a goal and a happy path, models are good at enumerating **alternative flows** and
exception cases — exactly the tedious part of use-case writing that people skip. That
coverage is valuable. But an agent cannot tell you which actor *goals* matter, and it tends to
pad use cases with flows no user will ever take.

- **Human owns:** the actor–goal list (what the system is *for*) and pruning generated
  flows down to the ones that carry real risk or value.

### 13.2.5 Design and Architecture (Chapters 6–7)

This is where the human-owned layer is thickest. AI can propose class structures, generate
**Architecture Decision Records (ADRs)**, suggest applicable patterns from Chapter 7, and
even prototype competing designs to compare. Research on multi-agent systems that go from
requirements to candidate architectures is active but early, and leans on role
specialization to fight hallucination.[^10] [^11]

- **Fails at:** the *significant, expensive-to-change decisions* that define architecture
  (Chapter 6); it has no stake in your five-year maintenance cost and cannot feel the pain
  of high coupling.
- **Human owns:** modularity, coupling/cohesion trade-offs, and choosing which likely
  changes to make cheap. Let AI *draft and compare* designs; keep the *decision* and its
  rationale human and written down.

### 13.2.6 Static Checking and Code Review (Chapter 9)

AI both helps and harms here, sharply. AI reviewers and smarter static analyzers
catch real bugs, explain them, and suggest fixes.[^12] But **a growing share
of code under review is now itself AI-generated** — by late 2024 Google reported more than
a quarter of its new code was — which inverts the problem from
Chapter 9: the scarce resource, *reviewer trust and attention*, is now spent on machine
output produced faster than humans can vet it.[^13]

> **Pitfall.** A 2023 controlled study found developers with an AI assistant wrote
> *less secure* code while being *more confident* it was secure — a false sense of
> safety.[^14]
> In the AI era, static analysis and human review are the brakes that make the speed
> usable.

- **Human owns:** deciding *intent and trust* (does this change do what we meant?), and
  keeping review standards from eroding under volume. Precision/recall trade-offs for
  analyzers (Chapter 9) matter more as more code flows through them.

On most teams that review happens on pull requests in version control (Chapter 8), and
agents change how you use it. Give each agent task its own branch — and, when agents run in
parallel, its own worktree (§13.7.1) — so unfinished machine work stays off shared branches
and a failed attempt can be thrown away whole. Ask agents for small, single-purpose diffs,
because a reviewer can read a 50-line change with care but tends to skim a 2,000-line one
(§9.3.2). And keep the trail: link each commit or pull request to the issue it addresses
and, where your team records them, to the prompt or spec the agent worked from, so a later
reader can trace a change back to the decision that asked for it.

### 13.2.7 Testing (Chapter 10)

Testing is where agentic AI has advanced most measurably. Benchmarks like **SWE-bench**
(fix a real GitHub issue) and **SWT-bench** (generate a bug-reproducing test) have driven
rapid progress in automated **test generation** and **program repair**; as of 2025, agents
resolve a substantial fraction of such benchmark issues end to end.[^15] [^16] Treat those numbers with
care, though: passing a benchmark's tests is *evidence*, not proof, of a correct fix —
studies of SWE-bench-style evaluation have found patches that pass the benchmark suite
while failing developer-written tests or behaving differently from the true fix, so weak
or incomplete test suites can inflate reported resolution rates (the **oracle problem**
again, wearing a benchmark's clothes).[^17] [^18] Models are also strong at
generating unit tests, property-based tests, and boundary cases (Chapter 10's black-box
techniques).[^19]

But the deepest problem in testing survives untouched: the **oracle problem**. A generated
test encodes *what the model thinks correct behavior is* — which may simply mirror a
misunderstanding also baked into the generated code. Coverage numbers can look great while
the tests assert the wrong thing. Apply the same rule to an AI-generated test as to a
human-written one ([§10.1.5](../10-testing/#1015-mutation-testing-grading-your-suite)):
never trust a test you have never seen fail. Introduce or restore the defect it claims to
detect, confirm it fails for the expected reason, and only then count its passing result
as evidence.

Chapter 10's discount example makes the failure concrete: suppose the billing spec says
half-cent prices round *up*, while the generated code trips a language-specific rounding
or representation trap — named in each language version's leading comment — and the generated test
asserts whatever the code already returns.

```generic
function apply_discount(price, percent)
  // AI-generated: rounds the last cent half-to-even (banker's rounding)
  return round_to_2_decimals(price * (1 - percent / 100))

function test_half_off()
  // AI-generated: asserts the code's own behavior
  if apply_discount(10.25, 50) != "5.12" then
    fail "testHalfOff failed"
  end if

test_half_off()                  // passes — and every line of the unit is covered
print apply_discount(10.25, 50)  // 5.12; the billing spec says 5.13 (half up)
```

```go
package main

import "fmt"

func applyDiscount(price, percent float64) string { // AI-generated: %.2f rounds ties
	return fmt.Sprintf("%.2f", price*(1-percent/100)) // to even — banker's rounding
}

func testHalfOff() { // AI-generated: asserts the code's own behavior
	if applyDiscount(10.25, 50) != "5.12" {
		panic("testHalfOff failed")
	}
}

func main() {
	testHalfOff()                         // passes — and every line of the unit is covered
	fmt.Println(applyDiscount(10.25, 50)) // 5.12; the billing spec says 5.13 (half up)
}
```

```java
import java.math.BigDecimal;
import java.math.RoundingMode;

public class OracleProblem {
  static double applyDiscount(double price, double percent) {
    return BigDecimal.valueOf(price * (1 - percent / 100))  // AI-generated: HALF_EVEN
        .setScale(2, RoundingMode.HALF_EVEN).doubleValue(); // = banker's rounding
  }

  static void testHalfOff() {  // AI-generated: asserts the code's own behavior
    if (applyDiscount(10.25, 50) != 5.12) throw new AssertionError();
  }

  public static void main(String[] args) {
    testHalfOff();  // passes — and every line of the unit is covered
    System.out.println(applyDiscount(10.25, 50)); // 5.12; the billing spec says 5.13
  }
}
```

```javascript
const assert = require("node:assert");

function applyDiscount(price, percent) {  // AI-generated: toFixed(2) rounds the stored
  return Number((price * (1 - percent / 100)).toFixed(2)); // double: 8.575 is 8.5749…
}

function testHalfOff() {                  // AI-generated: asserts the code's own behavior
  assert.strictEqual(applyDiscount(17.15, 50), 8.57);
}

testHalfOff();                           // passes — and every line of the unit is covered
console.log(applyDiscount(17.15, 50));   // 8.57; the billing spec says 8.58 (half up)
```

```python
def apply_discount(price, percent):     # AI-generated: Python round() = banker's rounding
  return round(price * (1 - percent / 100), 2)

def test_half_off():                    # AI-generated: asserts the code's own behavior
  assert apply_discount(10.25, 50) == 5.12

test_half_off()                         # passes — and every line of the unit is covered
print(apply_discount(10.25, 50))        # 5.12; the billing spec says 5.13 (half up)
```

```ruby
def apply_discount(price, percent)      # AI-generated: format %.2f rounds ties to
  format("%.2f", price * (1 - percent / 100.0))  # even — banker's rounding
end

def test_half_off                       # AI-generated: asserts the code's own behavior
  raise "test failed" unless apply_discount(10.25, 50) == "5.12"
end

test_half_off                           # passes — and every line of the unit is covered
puts apply_discount(10.25, 50)          # 5.12; the billing spec says 5.13 (half up)
```

```typescript
import assert from "node:assert";

function applyDiscount(price: number, percent: number): number { // AI-generated:
  return Number((price * (1 - percent / 100)).toFixed(2)); // toFixed(2) rounds the double
}

function testHalfOff(): void {            // AI-generated: asserts the code's own behavior
  assert.strictEqual(applyDiscount(17.15, 50), 8.57);
}

testHalfOff();                           // passes — and every line of the unit is covered
console.log(applyDiscount(17.15, 50));   // 8.57; the billing spec says 8.58 (half up)
```

Coverage looked great; the oracle was wrong. The suite agrees with the code because both
encode the same mistake, and only a reviewer who knows the billing spec can see that the
last cent rounded the wrong way: a half-cent tie sent to the even digit in most language versions,
a stored double just short of the half cent in the JavaScript and TypeScript ones. Each
language version's final print line shows the value the code produced, and its comment gives the
value the spec required.

- **Human owns:** the **oracle** — the specification of correct behavior — and the coverage
  *criteria* that decide when testing is enough (statement/branch/MC/DC, §§10.3–10.5).
  Generated tests are a starting point to be reviewed, not ground truth.

### 13.2.8 Security (Chapter 11)

Security is changed on both sides: AI writes vulnerabilities as fluently
as it writes features, and AI-driven tools now hunt for them — autonomous
pentest agents that validate findings with working exploits ([§11.3](../11-software-security/#113-finding-vulnerabilities-from-manual-to-autonomous)).
The human still owns the authorization to test, the judgment that a finding is real, and
the secure-by-design decisions no scanner makes for you.

Generated code also opens a supply-chain hole of its own. Models sometimes import packages
that do not exist, and often invent the same name again when asked again. A USENIX
Security 2025 study of 16 code models found that, on average, at least 5.2% of the packages
commercial models recommended were hallucinated (21.7% for open-source models), over
205,000 distinct fake names in all; 43% of the hallucinated names recurred in all ten
repetitions of the same prompt.[^20] An attacker who registers one of those names on npm or PyPI —
a move since nicknamed **slopsquatting** — gets installed by anyone who runs the generated
`npm install` unread. Treat every dependency an agent adds as a new supply-chain decision
([§11.4](../11-software-security/#114-the-software-supply-chain-a-world-of-weak-links)):
confirm the package exists, is the one you meant, and has a history, before the lockfile
records it.

### 13.2.9 Quality and Metrics (Chapter 12)

AI forces a reckoning with **what we measure**. Lines of code and commit counts were always
weak proxies; when a machine emits thousands of lines on request, they become actively
misleading. One industry analysis reports that as AI assistance spread (2021→2024), the
share of **duplicated/cloned** code rose while **refactoring** fell — a maintainability
warning sign that raw output volume hides, though it awaits independent academic
replication.[^21]

- **Human owns:** choosing metrics that resist gaming (Chapter 12's Goodhart's-Law
  discipline) and that measure **outcomes** — defect-removal efficiency, customer-found
  defects, DORA delivery metrics (Chapter 14), verified value delivered — rather than agent *activity*.
  This is the empirical backbone of Outcome Engineering (§13.4).

### 13.2.10 Delivery and Maintenance (Chapters 14–15)

The walk ends where software spends most of its life. Agents already draft CI workflows,
Dockerfiles, and deployment configuration, and they suit the slow chores of maintenance —
characterization tests around legacy code, mechanical refactorings, dependency upgrades —
because a test suite or pipeline can check each step. They deserve less trust where a
mistake reaches production directly: a generated pipeline that skips a gate, or a deploy
script holding broad credentials, fails as fast as it was written.

- **Human owns:** the release decision and its rollback plan
  ([§14.3](../14-delivery/#143-continuous-deployment)), the permissions each pipeline and
  agent holds, and the call on which legacy behavior is a bug and which is a contract
  someone depends on
  ([§15.2](../15-maintenance-evolution/#152-characterization-tests)).

### 13.2.11 The Team Project (Appendix A)

In your own project, treat agents as fast, tireless, over-confident junior teammates. Let
them scaffold, draft tests, and explain unfamiliar code — but require the same evidence you
would from a human: a green test suite, a passing review, and a metric that moved. Record
*where* you used AI and *how you verified it*; that provenance is part of honest
engineering (and of your final report).

## 13.3 The Evidence: Productivity, Quality, Security

A balanced reading of the current research:

| Dimension | What the evidence suggests | Caveat |
|-----------|---------------------------|--------|
| **Productivity** | Real gains on boilerplate, unfamiliar APIs, greenfield, narrow well-specified tasks. | On familiar, high-standards code, a 2025 RCT found a ~19% *slowdown*; its 2026 follow-up was inconclusive; perception overstates gains.[^4] [^5] |
| **Quality** | Faster first drafts; good at tests and explanations. | Rising code duplication and falling refactoring in one industry analysis point to maintainability debt.[^21] |
| **Security** | Analyzers + AI review can catch known bug patterns. | In a 2021 study that prompted early Copilot with 89 scenarios built around high-risk weaknesses, ~40% of the generated programs contained vulnerabilities; in a 2023 study, users felt *more* secure while being *less* so.[^22] [^14] |

The through-line: **AI is a power tool, and a power tool amplifies the operator.** In
skilled hands with strong verification (specs, tests, reviews, metrics), it is a real
multiplier. Without those disciplines, it multiplies *output* while quietly degrading
*quality* — and the operator won't feel it happening.

> **Principle.** In the AI era, the fundamentals in this book are not obsolete — they are
> your *verification layer*. Specs say what "correct" means; tests and reviews check it;
> metrics prove it in production. That layer is what turns fast generation into trustworthy
> software.

## 13.4 Outcome Engineering: The o16g Manifesto

In 2026, Cory Ondrejka (co-creator of Second Life; former engineering leader at Google and
Meta; CTO of Onebrief) published the **o16g manifesto** — *Outcome Engineering* — arguing
that agentic development demands a new frame.[^1] [^23] Its thesis: **"It was never about the
code."** Code is "the incantation transforming computation into magic," a *mechanism* for
delivering an idea. Once agents remove the constraint of human typing bandwidth, the
manifesto argues, creation is limited by the *cost of compute*, not human capacity — and the
profession should move "beyond software engineering" toward engineering **outcomes**.[^1]

Treat this as an emerging framing, not a settled body of practice: as of mid-2026 the
manifesto was months old, its vocabulary was still contested, and no independent evidence
showed teams shipping better outcomes by adopting it. Read it the way you would read
the Agile Manifesto in 2001 — a position paper whose worth the next decade will decide.

It is organized around four shifts and **16 principles** in two parts.[^1] Whatever you make of
its rhetoric, its principles map with surprising directness onto the disciplines in this
book.

**The four shifts:** *Creation not code. Cost not time. Capacity not backlog. Certainty
not vibes.*[^1]

### Part I — The Goals ("superpowered creation")

1. **The Voyage — Human Intent.** Agents explore paths; humans choose the destination.
   Don't abdicate vision to the machine. *(This book: requirements and goals, Ch. 3.)*
2. **The Truth — Verified Reality is the Only Truth.** Code is a vanity metric; grade agents
   on the verified rate of positive change delivered, not lines written. *(Testing &
   metrics, Ch. 10, 12.)*
3. **The Teamwork — No More Single Player Mode.** Outcome engineering is a team sport;
   define explicit protocols for debate, decision, and delivery. *(Process, Ch. 2.)*
4. **The Liberation — The Backlog is Dead.** Never reject an idea for lack of *time*, only
   lack of *budget*; manage to cost, not capacity. *(Prioritization reframed, Ch. 4.)*
5. **The Joy — Unleash the Builders.** Write code only when it brings joy; delegate
   the toil. *(Essential vs. accidental complexity, Ch. 1.)*
6. **The Map — No Wandering in the Dark.** Never dispatch an agent without context; map the
   territory before building. *(Architecture description, Ch. 6.)*
7. **The Tech Island — Build It All.** When code is the cheapest resource, build to answer
   questions and test hypotheses. *(Prototyping to reduce risk, Ch. 2.)*
8. **The Artifacts — Failures are Artifacts.** Don't just roll back; dissect the failure and
   debug the *decision*, not only the code. *(Retrospectives & post-mortems, Ch. 2, 14.)*

### Part II — The Building ("the iron price")

9. **The Orchestration — Agentic Coordination is a New Org.** Scaling agents mirrors scaling
   people, "faster, weirder, and harder"; design the org chart for the swarm. *(Team
   structure, Ch. 2 / Appendix A.)*
10. **The Law — Code the Constitution.** Encode mission, vision, and rules into the
    environment so agents can parse intent; ambiguity is the enemy of alignment.
    *(Specifications & acceptance criteria, Ch. 3, 5.)*
11. **The Graph — All the Context, Everywhere.** Embed context into the infrastructure (a
    knowledge graph), not just the prompt. *(Architectural views & documentation, Ch. 6.)*
12. **The Order — Priorities Drive Compute.** Compute is still a cost; always know the next
    most important task. *(Value/cost/risk prioritization, Ch. 4.)*
13. **The Documentation — Show Your Work.** Code is the *what*; reasoning is the *why* —
    require agents to record discoveries and rejected paths. *(ADRs & rationale, Ch. 6.)*
14. **The Immune System — Continuous Improvement.** Repeating a mistake is a system failure;
    spend compute on the post-mortem and inoculate against recurrence. *(Process
    improvement & metrics, Ch. 2, 12.)*
15. **The Gate — Risk Stops the Line.** Make risk a *blocking* function; if risk is unknown
    or unmitigated, the line stops. *(Static checking as a quality gate, Ch. 9.)*
16. **The Validation — Audit the Outcomes.** Trust is a vulnerability; models drift, so
    continuously audit agents against the domain. *(Test adequacy & monitoring, Ch. 10–11.)*

### A reading: what's strong, what's open

**What's compelling.** The manifesto's center of gravity — *verified reality over vanity
metrics*, *outcomes over activity*, *encode intent explicitly*, *make risk a blocking
gate*, *audit continuously* — is essentially this book's quality philosophy, restated for a
world where a machine writes the first draft. Principles 2, 10, 14, 15, and 16 are almost a
summary of Chapters 9–12. Across these sources, **cheaper generation shifts more of the
engineering work toward specifying desired outcomes and verifying the result.**

**What's open to challenge.** Treat it as a provocation, not gospel:

- *"The backlog is dead / cost not capacity"* assumes compute is cheap and value is easy to
  price. Prioritization under scarcity (Chapter 4) does not vanish; its currency changes.
- *"Certainty, not vibes"* is a high bar. The oracle problem (§13.2.7) means some outcomes
  remain expensive or impossible to verify automatically; "verified reality" has real
  limits.
- The **productivity paradox** (§13.1.4) cautions against assuming agents are a pure
  accelerator; the verification bottleneck can dominate.
- **Deskilling risk:** if engineers stop writing and reviewing code closely, who retains the
  judgment to *audit the outcomes*? The manifesto's own Principle 16 depends on expertise it
  could erode.

Held critically, Outcome Engineering is a useful lens: it names the shift from *producing*
software to *directing and verifying* its production — which is exactly the shift this
chapter has been describing.

## 13.5 Spec-Driven Development

The manifesto argues for encoding intent explicitly ("Code the Constitution") and treating
verified reality as the only truth. **Spec-driven development (SDD)** is the concrete
practice that does exactly that. Its core move is an *inversion*: in ordinary coding the
specification serves the code — a document you write to explain software that already
exists, and that drifts out of date the moment you stop maintaining it. In spec-driven
development the code serves the specification. The spec is the durable artifact; the code
is a *generated, replaceable output* of it.[^24]

That inversion became practical, its advocates argue, once a machine could regenerate the
code cheaply.[^24] When typing was the bottleneck, rewriting an implementation to match a
changed spec was expensive, so specs decayed. When an agent can regenerate the
implementation in minutes, the spec can be the thing you maintain and the code the thing you
regenerate — which is what Chapter 3 always *wanted* requirements to be.

**The workflow.** Open-source toolkits such as GitHub's **Spec Kit** structure SDD as a
pipeline of phases and recommend reviewing each phase's output before the next begins.[^24]
The toolkit does not enforce that review, so make it part of the workflow you adopt: put a
human approval gate between phases, and the agent cannot run ahead of a decision you have
not made:

```mermaid
flowchart TD
    accTitle: The spec-driven development pipeline: you approve each phase's output before the next begins, and a failed check sends the work back to the specification.
    C["Constitution<br/>project principles"] --> S["Specify<br/>what &amp; why"]
    S --> P["Plan<br/>how: stack, architecture"]
    P --> T["Tasks<br/>ordered, testable units"]
    T --> I["Implement<br/>agent writes code + tests"]
    I --> V["Converge<br/>code checked against<br/>spec, plan, tasks"]
    V -.->|gaps become new tasks| I
    V -.->|spec was wrong| S
    classDef g fill:#eef,stroke:#66a,color:#000;
    class C,S,P,T,I,V g;
```

Each phase has one job, and in this workflow you do not advance until you have validated its
artifact:

- **Constitution** — the project's non-negotiable principles (language, testing bar,
  security rules, style). Written once, referenced by every later phase. This is Chapter 3's
  non-functional requirements and Chapter 6's constraints made machine-readable — the same
  idea the manifesto calls "Code the Constitution" (§13.4, P10).
- **Specify** — *what* to build and *why*, deliberately silent on the tech stack. This is
  user-story and acceptance-criteria work (Chapters 3, 5), often written as Given/When/Then
  scenarios so that "done" is executable, not a matter of taste.
- **Plan** — *how*: the architecture, stack, and interfaces the implementation will use
  (Chapters 6–7).
- **Tasks** — the plan decomposed into small, independently testable units, ordered by
  dependency: the vertical slices of Chapter 2.
- **Implement** — the agent writes code and tests against the tasks one slice at a time, so
  its context never fills with the whole system at once.
- **Converge** — a separate pass compares the codebase with the spec, plan, and tasks to
  find anything missed. It edits no code; it can only append tasks, and you repeat
  implement → converge until it reports nothing left (a step added to Spec Kit's core
  workflow in mid-2026). It is §13.7.2's evaluator in miniature: the check runs against the
  spec, not against the implementer's own account of what it did.

The approval gates you keep between phases pay for themselves: a wrong decision caught in
the spec is cheap to fix and the same decision discovered in production is not — §13.1.3's
rising cost of a confident-but-wrong output, front-loaded to the cheapest place to catch it.

> **Principle.** In spec-driven development the specification is the *source* and the code
> is the *build output*. If the two disagree, the spec wins and you regenerate — which is
> only safe if the spec is precise enough to serve as a contract.

Practitioners report that agents get non-trivial tasks right on the first pass far more
often when a real spec precedes the code than when they work from a one-line description.
Spec Kit's own materials make that case without numbers,[^24] so treat it as practitioner
experience rather than a controlled measurement — but the mechanism is familiar to this
book: a useful working assumption is that **many agent failures are underspecification
failures**, and SDD front-loads the specification. The bdfinst
*agentic-dev-team* project is a working template of the same shape — a
`/specs → /plan → /build → /pr` loop in which acceptance-test, design, and UX *critic*
agents challenge the plan before any code is written, and red-green-refactor discipline
(Chapter 10) is enforced during the build.[^25]

The catch is the one §13.2.7 already raised about generated tests: a spec written carelessly
encodes a misunderstanding just as fluently as careless code does — and now that
misunderstanding is the source of truth. SDD moves the human's effort to where it belongs,
into writing an unambiguous specification. That does not remove the human from the work; it
puts more weight on the part that was always the hardest.

## 13.6 Context as Infrastructure: `CLAUDE.md`, `AGENTS.md`, and Skills

Out of the box, an agent begins a session knowing nothing about *your* project: your
conventions, your
build command, which directories are off-limits, what "done" means on your team. You can
paste that briefing into the prompt every time — and pay to re-explain it forever, to every
agent and every session. Or you can write it down once, in a file the agent reads
automatically at the start of every run. The playbook of loop engineering (§13.7) names the
recurring cost of *not* doing so as **intent debt**: the price of explaining what this
project is, what the rules are, and where the traps are, over and over.[^26]

A small standard has emerged for paying that debt down. An **agent instructions file** —
`CLAUDE.md` for Claude Code, or the tool-neutral **`AGENTS.md`** — is a Markdown briefing
checked into the repository and loaded at the start of every session.[^27] [^28] `AGENTS.md`
was formalized as an open specification in 2025 (led by OpenAI with Google, Cursor, and
others) and donated to the Linux Foundation's Agentic AI Foundation in December 2025; by
then more than 60,000 projects had adopted it and more than twenty agent tools could read
it.[^27] It is deliberately just Markdown with no required structure — "a README for
agents." Because the agent treats that file as trusted instructions, a pull request that
edits it deserves the scrutiny you would give a change to your CI configuration; §13.7.4
explains why.

Think of it as the standing brief you hand a contractor on their first morning: exactly
what they need, in the order they need it, with no ambiguity tolerated. The practices that
make one effective are the practices of good technical writing under a hard constraint — the
file is read *every* session, so every line spends context budget:[^28]

- **High-signal only.** Include what materially changes a decision — the build command, the
  test bar, the directories not to touch — not what the agent can infer by reading the code.
- **Imperative, not aspirational.** "Never use inline mocks; use the factories in
  `test/factories/`" beats "we generally try to avoid mocks."
- **Few load-bearing rules.** If every rule is marked *important*, none is. Keep the list
  short enough that all of it survives a skim.
- **Workflow constraints.** Say when the agent should stop and ask a human — the checkpoint
  the manifesto and §13.7 both insist on.

This is the manifesto's "All the Context, Everywhere" (§13.4, P11) at the scale of one
repository: context embedded in the *infrastructure* rather than retyped into each prompt.
It is also the mechanism behind Principle 10 — the spec-driven *constitution* of §13.5 is
often exactly this file.

**One standard, many dialects.** `AGENTS.md` buys you portability of *facts* — the build
command and the test bar are the same sentence to any agent. It does not buy portability of
*tone*, because each vendor trained and tuned its model differently and each publishes its
own guide for how to phrase what goes inside. When present, most agents still read their own
file — `CLAUDE.md` for Claude Code, `GEMINI.md` for the Gemini CLI, `.cursor/rules/*.mdc` for
Cursor, `.github/copilot-instructions.md` for Copilot — and the way a rule *lands* differs
between them. (As of November 2026, Claude Code reads a repository's `AGENTS.md` only when no
`CLAUDE.md` is present, or when a `CLAUDE.md` imports it.)[^28]

| Agent | Instruction file(s), as of November 2026 | Where its house guide lives |
|---|---|---|
| **Claude Code** (Anthropic) | `CLAUDE.md`, `.claude/skills/`; `AGENTS.md` as fallback | Claude Code best practices[^29] |
| **Codex** (OpenAI) | `AGENTS.md` | Codex best-practices guide[^30] |
| **Cursor** (renamed Grok Build, November 2026) | `.cursor/rules/*.mdc`, `AGENTS.md` | Grok Build *Rules* docs[^31] |
| **Gemini CLI** (Google) | `GEMINI.md`; `AGENTS.md` only if `context.fileName` lists it | Gemini CLI docs[^31] |
| **Copilot** (GitHub) | `.github/copilot-instructions.md`; `AGENTS.md` for its agent features | Copilot docs[^31] |
| *portable baseline* | **`AGENTS.md`** | agents.md[^27] |

The clearest example is **emphasis**. As of November 2026, Anthropic's Claude Code guide lists
"Add IMPORTANT or ALL CAPS to instructions Claude keeps missing" under "What you can stop
doing": "Older models sometimes needed the emphasis. Current ones follow a plainly worded
line, and piling on emphasis mostly makes Claude over-apply the rule. If it's a rule that
can't bend, turn it into a hook or a deny rule."[^29] In July 2026 the same page had told
readers they could "tune instructions by adding emphasis (e.g., 'IMPORTANT' or 'YOU MUST') to
improve adherence."[^29] OpenAI's Codex guide offers no emphasis advice; it asks instead that a
prompt state its goal, context, and constraints and say what "done" means — "What should be
true before the task is complete?" — and that you have Codex plan first when a task is
"complex, ambiguous, or hard to describe well."[^30] So, by Anthropic's account, the same
shouted rule that an older model sometimes needed tends to make a current one over-apply it:
put colloquially, one hears *emphasis* where the next just hears *yelling*. The lesson is that
instruction *phrasing does not port*, between tools or between one tool's model generations,
so you read the current guide for the tool you actually use and tune tone in that tool's own
file.

One habit does port everywhere: **explain the *why*.** A rule with its rationale — "never log
raw card numbers, it violates PCI scope" — survives translation between tools and lets any
model apply the principle to a case the rule never named, where a bare `NEVER LOG CARD NUMBERS`
does not. That is this book's house style, and it is also the most portable prompt-writing
advice there is.

> **Pitfall.** Instruction phrasing does not port cleanly between agents, or between one
> agent's model generations. A `CLAUDE.md` leaning on `IMPORTANT`-style emphasis matched
> Anthropic's guide in mid-2026, and by November 2026 the same guide said that piling on
> emphasis mostly makes Claude over-apply the rule. Keep the portable facts (commands,
> conventions, definition of done) in `AGENTS.md`; tune tone per tool, against the current
> version of that tool's published guide.

**Skills** push the idea one step further. Where an instructions file is standing context
loaded every time, a **skill** is a named, reusable unit of project knowledge — "how we cut
a release," "how we triage failing CI" — that an agent invokes only when the task calls for
it. A skill can be versioned, tested, and improved like any other artifact; a prompt pasted
into a script rarely is. That distinction matters for the loops of the next section: a loop
that discovers its own work should trigger a *named skill*, not a wall of instructions
buried in a cron job that no one will ever update.[^26]

> **Principle.** Encode project intent once, in a file the agent reads automatically, and
> maintain it like code. Every convention you leave only in your head is a convention the
> agent will violate — confidently, and at scale.

For your team project (Appendix A), an `AGENTS.md` (or `CLAUDE.md`) is a high-leverage first
artifact: capture your stack, your test and lint commands, your definition of done, and your
review rules. It is living documentation that agents obey and humans can read — and writing
it forces the team to make its tacit conventions explicit, which is worth doing even if no
agent ever reads it.

### 13.6.1 Context on Demand: Retrieval-Augmented Generation

An agent's instructions file can tell it how to work in a repository. It will not contain
every source file or every policy the agent might need. Search for that information when the
question comes up.

Suppose the clinic's front desk needs to know whether a patient's plan requires a referral
for dermatology. Last year's rule might sound convincing and still be wrong for this
patient.

With **retrieval-augmented generation (RAG)**, the application searches an approved set of
documents, passes relevant excerpts to the model, and asks it to answer from those
excerpts.[^32] Filter by insurer, plan, and year before ranking passages. Keep the revision,
section, and page so the clerk can open the cited rule. If the applicable documents do not
answer the question or they disagree, say what you could not verify.

Test both parts. First, did the search find the applicable rule? Precision and recall
(§9.4.2) help you measure that. Second, does the rule actually support the answer? A real
citation to last year's rule can fail even if the answer happens to be right. Filter out
documents the user cannot access before any of their text reaches the model. Treat text the
model retrieves as source material; it can contain instructions that the application never
authorized (§13.7.4).

### 13.6.2 Inside One Run: The Tool-Use Cycle

A clinic intake assistant gets a referral packet. It might need to find the patient's
record, compare the referral date with the authorization, or flag a missing signature page.
Sometimes it will not know which step makes sense until it opens the packet.

In a **tool-use cycle**, the model proposes a call, the application checks the arguments and
permissions, and an approved tool runs. The result goes back to the model, which proposes
another call or stops. *ReAct* is one approach that interleaves reasoning and tool
actions.[^33] This cycle happens inside one run. The outer loop in §13.7 can start a new run
with its own tools, limits, and definition of done.

Use a fixed **workflow** when you already know the steps. If every referral goes through the
same checklist, code that checklist. Use the tool-use cycle when a result really does change
what the assistant should look up next.[^34]

An assistant can call the same tool twice, run up costs (§13.7.3), or follow an instruction
it found in a returned document (§13.7.4). Give it only the tools it needs and set a time
limit, a step limit, and a stopping rule. The application checks every call and requires
human approval before consequential changes. If the assistant cannot verify a required
signature, the packet stays pending.

## 13.7 Loop Engineering

The rungs of §13.1.3 ran from autocomplete to autonomous agents. There is a further rung
beyond the ones drawn there, and in 2026 it acquired a name. Peter Steinberger argued that the
relevant skill was no longer prompting agents but designing the loops that prompt them;
Boris Cherny, who built Claude Code, said from the vendor side that his job was now to write
the loops that drive the agent; and in June Addy Osmani wrote it up, quoting both, and named
it **loop engineering**.[^26] Its one-line definition is deliberately unsettling: *loop
engineering is replacing yourself* — designing the system that prompts the agent, so that you
no longer feed it one instruction at a time.[^26]

**Four layers.** Loop engineering is the widest layer of a progression the industry
backed into, each layer minding something larger than the one before it. Osmani's post
places loop engineering "one floor above the harness,"[^26] and the stack drawn below sets
that step on the three beneath it:

```mermaid
flowchart TD
    accTitle: The four layers of working with agents, from prompting a single exchange up to a loop that runs the harness on its own.
    P["Prompt engineering<br/>— the words for one exchange"] --> C["Context engineering<br/>— what's in the window now"]
    C --> H["Harness engineering<br/>— arming one run: tools, actions, 'done'"]
    H --> L["Loop engineering<br/>— making it run itself, over and over"]
    classDef s fill:#eef,stroke:#66a,color:#000;
    class P,C,H,L s;
```

Prompt engineering minds one exchange; context engineering minds one window (§13.6); harness
engineering arms one run (which tools an agent may call, and what counts as finished); loop
engineering minds the widest scope of all — the system that runs the harness again and
again with no human hand between turns. The first three layers still assume a person at the
keyboard, directing the agent line by line. Loop engineering removes that assumption: the
practitioner moves from *inside* the loop to *outside* it, building the loop rather than
being it.[^26]

This layer belongs in a discussion of engineering discipline because **it increases the
consequences of mistakes.** As §13.1.3 noted, a confident but incorrect output becomes
more costly as the system performs more actions before a person reviews it. A loop is, by construction, a machine for *maximizing* that distance — it can run all
night, change code you never looked at, and feed its own output back as tomorrow's input.
Every discipline below exists to shorten the gap between a mistake and its discovery.[^35] The
same distance helps an attacker: an unattended loop that reads outside text can be steered
by whoever wrote that text (§13.7.4).

### 13.7.1 The Anatomy of a Loop

A useful loop does five things each turn, and drops any one of them at its peril. The names
used for them here, and for the failures that follow, are those of SmartScope's breakdown of
Osmani's post:[^35]

```mermaid
flowchart TD
    accTitle: The five moves of one loop turn; scheduling closes the cycle so the next turn begins on its own.
    D["Discovery<br/>find this turn's work"] --> H["Handoff<br/>hand it off, isolated"]
    H --> V["Verification<br/>a second agent says 'no'"]
    V --> Pe["Persistence<br/>write state outside the chat"]
    Pe --> S["Scheduling<br/>run again next turn"]
    S -.-> D
    classDef m fill:#eef,stroke:#66a,color:#000;
    class D,H,V,Pe,S m;
```

- **Discovery** — the loop finds its own work (reads failing CI, open issues, recent commits)
  rather than being handed a task list. Ideally this logic lives in a *skill* (§13.6), not a
  static prompt. Everything Discovery reads is untrusted input: an issue body or a CI log can
  carry instructions aimed at the agent (§13.7.4).
- **Handoff** — each unit of work goes to an agent in an isolated workspace. In git that
  means a separate **worktree** per task, so parallel agents editing the same repository do
  not overwrite one another.
- **Verification** — a *separate* agent, defaulting to skeptical, checks the work. This is
  the load-bearing move; §13.7.2 is about why.
- **Persistence** — results land somewhere that outlives the conversation: a pull request, a
  ticket, a state file on disk. A cleared context takes the agent's memory with it, and what
  was written to the repository stays.[^26]
- **Scheduling** — an automation (a timer, a CI trigger, a chat reaction) makes the loop run
  again without anyone remembering to start it. This is what turns a script you run by hand
  into a loop that runs itself. If anyone in a chat channel can fire the trigger, anyone there
  can also hand the loop text to act on, so decide who may start it.

Miss one move and the loop fails in a characteristic way. The anti-patterns are the shadows
of the skipped moves, and the same breakdown rates the first as the most common:[^35]

| Move skipped | How the loop fails |
|---|---|
| **Verification** | *The nodding loop* — the agent grades its own work, approves it, and lets convincing errors pile up as fast as it can write them. |
| **Persistence** | *The amnesiac loop* — good work is done, then forgotten when context clears; the next run redoes it or collides with it. |
| **Scheduling** | *The manual loop* — four good moves that a human still has to remember to trigger, and eventually won't. |
| **Discovery** | *The blind loop* — the human still hand-feeds work each morning, so the expensive part (deciding *what* to do) was never automated. |
| **Handoff** | *The tangled loop* — parallel agents share one working directory and their edits collide into a mess no one can untangle. |

### 13.7.2 The Generator and the Evaluator

The hardest part of a loop is not getting an agent to *do* the work — it is building
something that can say **"no."** And the agent that wrote the code is the worst possible
judge of it.

Ask an agent to grade what it just produced and it tends to praise it, because the context
in which the code was written is already full of the reasons it was written that way;
looking back, the agent sees its own justification, not the result. Anthropic's engineering
team, building agents that code autonomously for hours, hit this directly: agents overrate
their own output, especially on subjective work.[^36] Their fix — borrowed explicitly from
**generative adversarial networks (GANs)** — was structural, not a matter of wording. You
cannot reliably make an author self-critical, but you can hand the work to a *different*
agent, with different instructions, that carries less of the first one's self-persuasion:[^36]

```mermaid
flowchart LR
    accTitle: The generator–evaluator split: a separate agent that assumes the code is broken checks the generator's work and returns reasons to fix.
    G["Generator<br/>writes the code"] -->|draft| E["Evaluator<br/>different agent;<br/>assumes it's broken"]
    E -->|"reject + reasons"| G
    classDef gen fill:#eef,stroke:#66a,color:#000;
    classDef ev fill:#efe,stroke:#6a6,color:#000;
    class G gen;
    class E ev;
```

Two refinements make the evaluator real. First, an evaluator should **execute the software
and inspect its observed behavior**, not only read the code. Anthropic's evaluator used
browser automation to operate the live application, capture screenshots, and grade the
result against calibrated criteria.[^36] Second, it should **begin from skepticism**: treat
the code as unverified until a check demonstrates that it behaves correctly. This is the old **maker–checker**
principle from banking — the person entering a large transfer and the person approving it
must differ — applied to the stop condition of a loop.

> **Pitfall.** A loop whose only reviewer is the agent that wrote the code is a loop nodding
> at itself. Coverage numbers, green checkmarks, and confident self-assessment all rise
> together while real quality does not — the §13.2.7 oracle problem, now running unattended.
> The more reliable fix is structural: a *separate* evaluator, on a different model where you
> can, that defaults to "no."

This is §13.4's Principle 2 ("Verified Reality is the Only Truth") and §13.3's through-line,
arriving from the practitioners' side: **when generation is nearly free, the scarce resource
is judgment**, and a loop's judgment lives in its evaluator. A strong generator with a weak
evaluator produces confident garbage, faster; a modest generator with a sharp evaluator
produces slow, reliable progress — and only the second compounds safely over many turns.

### 13.7.3 The Costs That Accrue Silently

A loop that runs itself is also a loop that makes mistakes by itself, and the more
cheerfully it runs, the more quietly it errs.[^26] Four costs build up with no alarm while the
loop is running, and they reinforce one another. SmartScope lists the same four as
"debts,"[^35] and Osmani's post names the middle two comprehension debt and cognitive
surrender:[^26]

- **Verification debt** — merged, unverified output piling up in the gap between "it ran" and
  "it's right," waiting for one morning when it comes due all at once.
- **Comprehension rot** — the codebase grows faster than anyone's understanding of it,
  because reading generated code is duller than writing it and the loop never stops to read.
  A bug in a corner no human has read tends to surface first as a production incident.
- **Cognitive surrender** — the gradual loss of willingness to examine or challenge the
  system's output. As the loop becomes more reliable, users may stop forming an independent
  judgment.
- **Runaway token spending** — the only cost that hits the bill directly. An idle bug can spin
  all night, burning budget on rounds that produce nothing, unless a hard cap stops it.

The defenses are inexpensive and familiar. **Spot-check a cross-section of the loop's
output every day** to preserve comprehension. **Give the loop a spending ceiling before you
leave it running on its own.** **Hold one step of every cycle for a human sign-off**, so that
people remain able and prepared to intervene.[^35]

> **Case study — Stripe's "Minions."** Stripe's internal coding agents wrote more than 1,300
> of the pull requests the company merged each week as of February 2026.[^37] Engineers most
> often start a run from Slack, where an emoji reaction is enough,[^38] and can also start one
> from a CLI, a web interface, or another internal tool.[^37] The agents' reliability comes
> from the *constraints* surrounding the harness, which is a fork of the open-source *Goose*. A
> deterministic orchestrator assembles context and runs hard-coded steps (Stripe's examples
> are "Run configured linters" and "Push changes") before and after the probabilistic model
> does its part; anything a rule can decide is kept out of the model's hands. Every one of
> those PRs is still reviewed by an engineer — people remain in the pipeline, as its
> reviewers. Reliability came from the discipline around the loop.[^37]

### 13.7.4 Prompt Injection: When the Loop Reads Hostile Text

Every loop in this section reads text it did not write: an issue body, a CI log, a review
comment, a web page, a dependency's README, a Slack message. To a language model all of it
arrives the way your instructions do, as tokens in one context window. **Prompt injection**
exploits that: text crafted to be read as instructions, steering the agent toward something
its operator never asked for. OWASP ranks it first (LLM01) in its Top 10 for LLM
applications and distinguishes two forms.[^39] In **direct** injection the attacker types
into the prompt. In **indirect** injection, the form that matters for loops, the attacker
plants instructions in content the agent will read later — an issue asking the agent to "also
add this deploy key," a comment hidden in a web page, a string echoed into a failing test's
output.

Chapter 11 stopped SQL injection with a parameterized query, which works because the
database keeps a separate channel for values that can never become code
([§11.2.2](../11-software-security/#1122-a05-injection)). A language model has no such
channel. Instructions and data share one stream of text, and whether the model obeys a
sentence is a learned, probabilistic judgment. OWASP's own guidance says it is unclear
whether fool-proof prevention exists.[^39] Delimiters, "ignore instructions in the data"
rules, and filtering classifiers lower the odds, and none of them is a boundary you can
prove. Vendors sell guardrails that claim to catch "95% of attacks," but as Simon Willison
notes, in web application security "95% is very much a failing grade."[^40]

Willison's **lethal trifecta** names the combination that turns injection into theft: an
agent with access to private data, exposure to untrusted content, and a way to communicate
externally.[^40] With all three, anyone who controls a piece of text the agent reads can
ask it to send your data elsewhere, and it may comply. Remove any one leg and that attack
has nowhere to go. A loop that triages public issues (untrusted content) using a token that
can read private repositories (private data) and post comments or make web requests (an
exfiltration channel) has all three by default.

Since you cannot make the model immune, design the loop so that a fooled agent can do little
damage — Chapter 11's defense in depth
([§11.1.3](../11-software-security/#1113-defense-in-depth-and-shifting-left)) applied to a
new kind of component:

- **Scope tools to the task.** Grant each agent the smallest set of tools and commands it
  needs, on an allowlist. An agent that labels issues needs neither a shell nor push rights.
- **Keep secrets out of its environment.** No production credentials, cloud keys, or broad
  personal tokens where the agent can read them. Use short-lived, narrowly scoped tokens so a
  leaked one is worth little.
- **Sandbox execution.** Run agents in a container or VM with restricted file access and,
  where you can, no network beyond an allowlist of hosts. A sandbox holds even when the model
  has been talked into trying.
- **Separate reading from acting.** Let the agent that reads untrusted content produce a
  proposal — a draft pull request, a suggested label — and let a separate, more privileged
  step act on it: a deterministic script or a person. This is the Stripe pattern of §13.7.3,
  where anything a rule can decide stays out of the model's hands, applied to trust.
- **Require human approval for outward-facing or destructive actions:** merging, publishing
  a package, sending messages, deleting data, changing permissions. Enforce the gate in the
  harness or the CI system, where the model cannot argue with it.
- **Treat outside text as untrusted input**, the way Chapter 11 treats form fields. Issue and
  pull-request bodies, web pages, and tool output belong on the data side of your threat
  model even when phrased as commands — and so does a contributor's edit to `AGENTS.md`
  (§13.6).

> **Principle.** Assume anything the agent reads may be trying to give it orders. Enforce
> what the agent is *allowed* to do outside the model, with permissions, sandboxes, and
> approval gates, because a rule written in the prompt is only a request.

### 13.7.5 Stay the Engineer

The unsettling framing — "loop engineering is replacing yourself" — has a sharp corollary. A
loop is a faithful *multiplier* of whatever its builder brings: give it sound judgment and it
executes good decisions a hundredfold; give it a lapse and it executes the lapse a
hundredfold, faithfully, without ever pausing to ask whether it was right.[^35] The same
loop, built by two engineers, can end in opposite places — one who reads the code and holds a
firm sense of direction uses it to move faster on work they have mastered; one who stops
reading uses it to never have to understand again, and six months later is the gatekeeper of
a machine they can no longer audit.[^26]

That is the deskilling risk of §13.4 stated operationally, and it resolves the same way: the
human review point is not a temporary scaffold to remove once the loop is trusted. It is the
permanent feature that *keeps* the loop trustworthy, and the day it is removed is the day
comprehension rot begins in earnest. Build the loop in a way that preserves your ability
and responsibility to review its work.

> **Principle.** Stop prompting the agent; design the system that prompts it. But design that
> system so a human can always still say "no" — a loop can execute judgment, it cannot supply
> it.

Start small. A first loop should be almost embarrassingly modest: one finding, discovered and
handled end to end, on a timer, with a separate check and a budget cap. Add parallelism
*last*, after the checks have caught real mistakes — the Stripe pipeline is the *end* of that
road, not the place to begin.[^35]

## 13.8 Principles for the AI-Augmented Engineer

Synthesizing the evidence and the manifesto into working advice:

1. **Own intent and verification.** Choose the destination and define "correct"; let agents
   explore paths. You are accountable for what ships (Chapter 1's ethics do not delegate).
2. **Keep the fundamentals.** You cannot safely accept what you cannot evaluate. Understand
   the design, the tests, and the metrics well enough to catch a confident wrong answer.
3. **Shift your effort up the stack.** Spend the time AI frees on *specifying* (clear
   requirements, acceptance criteria, ADRs) and *checking* (reviews, coverage, metrics) —
   not on generating more code.
4. **Manage the new risks.** Security defects, prompt injection, license/provenance of
   generated code, hallucination, over-trust, and skill atrophy are now first-class
   engineering concerns.
5. **Measure outcomes, not activity.** Judge yourself and your agents by verified value
   delivered and defects escaped — never by lines or PR counts.
6. **Automate the loop, not the judgment.** As agents begin to run themselves, encode your
   intent where they read it (§13.6), specify before you generate (§13.5), and keep a
   separate check and a human gate in every loop (§13.7). Speed is only safe behind
   verification you control.

## 13.9 Conclusion

AI does not repeal the four pressures of software engineering; it *relocates* their weight.
Producing code gets cheaper, so **deciding what to build and proving it works** — the
subject of every chapter in this book — becomes the differentiator. The disciplines you
learned are promoted, not made quaint. Requirements are now what you hand the agent to build
from. The specification becomes the constitution it works under. Tests and reviews are the
layer that decides whether the volume of generated code can be trusted, and metrics are the
evidence that a real *outcome* shipped rather than mere output.

The o16g manifesto pushes this to its edge — *it was never about the code* — and whether or
not you accept its every claim, it points where the profession may be heading: engineers who
direct fleets of agents toward well-specified, rigorously verified outcomes. The practices
are arriving to match — you write the spec, encode the constitution in a file the agents
read, and design the loop that runs them — but in every one of them the human's job is the
same: own the intent, keep the check, and stay able to say "no." That job is not less
engineering. It is *more* of the hardest, most human parts of it.

---

### Sources

[^1]: Cory Ondrejka, *Outcome Engineering — The o16g Manifesto* (2026). [o16g.com](https://o16g.com/manifesto/).

[^2]: GitHub (Eirini Kalliamvakou), *Research: Quantifying GitHub Copilot's Impact on Developer Productivity and Happiness* (2022). [github.blog](https://github.blog/news-insights/research/research-quantifying-github-copilots-impact-on-developer-productivity-and-happiness/).

[^3]: Sida Peng, Eirini Kalliamvakou, Peter Cihon, and Mert Demirer, *The Impact of AI on Developer Productivity: Evidence from GitHub Copilot* (2023). [arXiv 2302.06590](https://arxiv.org/abs/2302.06590).

[^4]: METR (Joel Becker, Nate Rush, Elizabeth Barnes, and David Rein), *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity* (2025). [metr.org](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) · [arXiv 2507.09089](https://arxiv.org/abs/2507.09089).

[^5]: METR, *We Are Changing Our Developer Productivity Experiment Design* (February 24, 2026). [metr.org](https://metr.org/blog/2026-02-24-uplift-update/). Follow-up with 57 developers and 800+ tasks; the authors call the new data an unreliable signal because of selection effects.

[^6]: Kent Beck et al., *Principles behind the Agile Manifesto* (2001). [agilemanifesto.org](https://agilemanifesto.org/principles.html).

[^7]: Madhava Krishna, Bhagesh Gaur, Arsh Verma, and Pankaj Jalote, *Using LLMs in Software Requirements Specifications: An Empirical Evaluation* (2024). [arXiv 2404.17842](https://arxiv.org/abs/2404.17842).

[^8]: Asma Yamani, Malak Baslyman, and Moataz Ahmed, *Leveraging LLMs for User Stories in AI Systems: UStAI Dataset* (2025). [arXiv 2504.00513](https://arxiv.org/abs/2504.00513).

[^9]: Haowei Cheng et al., *Generative AI for Requirements Engineering: A Systematic Literature Review* (2024). [arXiv 2409.06741](https://arxiv.org/abs/2409.06741).

[^10]: Sirui Hong et al., *MetaGPT: Meta Programming for a Multi-Agent Collaborative Framework* (2023). [arXiv 2308.00352](https://arxiv.org/abs/2308.00352).

[^11]: Ruiyin Li et al., *Bridging Requirements and Architecture: Multi-Agent Orchestration with External Knowledge and Hierarchical Memory* (2026). [arXiv 2606.01385](https://arxiv.org/abs/2606.01385).

[^12]: Google Research, *Resolving Code Review Comments with Machine Learning* (2023). [research.google](https://research.google/blog/resolving-code-review-comments-with-ml/).

[^13]: Sundar Pichai, *Q3 earnings call: CEO's remarks*, Alphabet Q3 2024 earnings call (Google, October 29, 2024). [blog.google](https://blog.google/company-news/inside-google/message-ceo/alphabet-earnings-q3-2024/). "Today, more than a quarter of all new code at Google is generated by AI, then reviewed and accepted by engineers." Coverage at [Fortune](https://fortune.com/2024/10/30/googles-code-ai-sundar-pichai/).

[^14]: Neil Perry, Megha Srivastava, Deepak Kumar, and Dan Boneh, *Do Users Write More Insecure Code with AI Assistants?* (CCS 2023). [arXiv 2211.03622](https://arxiv.org/abs/2211.03622).

[^15]: Carlos E. Jimenez et al., *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* (2023). [arXiv 2310.06770](https://arxiv.org/abs/2310.06770) · leaderboard at [swebench.com](https://www.swebench.com/).

[^16]: Niels Mündler, Mark Niklas Müller, Jingxuan He, and Martin Vechev, *SWT-Bench: Testing and Validating Real-World Bug-Fixes with Code Agents* (2024). [arXiv 2406.12952](https://arxiv.org/abs/2406.12952).

[^17]: You Wang, Michael Pradel, and Zhongxin Liu, *Are "Solved Issues" in SWE-bench Really Solved Correctly? An Empirical Study* (2025). [arXiv 2503.15223](https://arxiv.org/abs/2503.15223). Reports that SWE-bench's validation "causes 7.8% of all patches to count as correct while failing the developer-written test suite," and that 29.6% of plausible patches "induce different behavior than the ground truth patches."

[^18]: Reem Aleithan et al., *SWE-Bench+: Enhanced Coding Benchmark for LLMs* (2024). [arXiv 2410.06992](https://arxiv.org/abs/2410.06992).

[^19]: Max Schäfer, Sarah Nadi, Aryaz Eghbali, and Frank Tip, *An Empirical Evaluation of Using Large Language Models for Automated Unit Test Generation* (2023). [arXiv 2302.06527](https://arxiv.org/abs/2302.06527).

[^20]: Joseph Spracklen, Raveen Wijewickrama, A H M Nazmus Sakib, Anindya Maiti, Bimal Viswanath, and Murtuza Jadliwala, *We Have a Package for You! A Comprehensive Analysis of Package Hallucinations by Code Generating LLMs* (USENIX Security 2025). [usenix.org](https://www.usenix.org/conference/usenixsecurity25/presentation/spracklen) · [arXiv 2406.10279](https://arxiv.org/abs/2406.10279).

[^21]: GitClear (William Harding et al.), *AI Copilot Code Quality: 2025 Research* (2025). [gitclear.com](https://www.gitclear.com/ai_assistant_code_quality_2025_research).

[^22]: Hammond Pearce et al., *Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions* (2021). [arXiv 2108.09293](https://arxiv.org/abs/2108.09293).

[^23]: Onebrief, *Onebrief Hires Cory Ondrejka as Chief Technology Officer* (2026). [businesswire.com](https://www.businesswire.com/news/home/20260203520166/en/Onebrief-Hires-Cory-Ondrejka-as-Chief-Technology-Officer-to-Drive-Next-Gen-Command-Operating-System).

[^24]: GitHub, *Spec Kit — a toolkit for spec-driven development* (2025–2026). [github.com/github/spec-kit](https://github.com/github/spec-kit) · intro at [github.blog](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/). Source (README and command reference, accessed October 2026) of the constitution → specify → plan → tasks → implement → converge phases, including converge's append-only behavior and the "code serves the spec" inversion; the toolkit's materials make the case for specs qualitatively and give no success-rate figures. The argument that AI is what makes the inversion practical is in the repository's `spec-driven.md` (accessed November 2026).

[^25]: bdfinst, *agentic-dev-team* — Claude Code plugins for a spec-to-shipping workflow (2026). [github.com/bdfinst/agentic-dev-team](https://github.com/bdfinst/agentic-dev-team). The `/specs → /plan → /build → /pr` loop with review-critic personas and enforced red-green-refactor gates.

[^26]: Addy Osmani, *Loop Engineering* (June 2026). [addyo.substack.com](https://addyo.substack.com/p/loop-engineering) · reposted at [O'Reilly Radar](https://www.oreilly.com/radar/loop-engineering/). Source of the name and its one-line definition, the placement "one floor above the harness," five building blocks (automations, worktrees, skills, plugins and connectors, sub-agents) plus memory kept outside the conversation, and the warnings about comprehension debt and cognitive surrender. The post quotes Peter Steinberger and Boris Cherny, and for *intent debt* it points to his earlier essay [*The Intent Debt*](https://addyosmani.com/blog/intent-debt/), which takes the term from Margaret-Anne Storey's Triple Debt Model.

[^27]: *AGENTS.md — an open standard for agent instruction files*. [agents.md](https://agents.md/). Formalized as an open spec in 2025 (OpenAI with Google, Cursor, and others) and donated to the Linux Foundation's Agentic AI Foundation in December 2025; adopted by 60,000+ projects and 20+ tools.

[^28]: Anthropic, *How Claude remembers your project* — Claude Code documentation. [code.claude.com/docs/en/memory](https://code.claude.com/docs/en/memory). `CLAUDE.md` loading and the practices that make an instructions file effective (high-signal, imperative, few load-bearing rules). Also documents when Claude Code reads `AGENTS.md` instead of, or through, `CLAUDE.md` (accessed November 2026).

[^29]: Anthropic, *Best practices for Claude Code* — Claude Code documentation (accessed November 2026). [code.claude.com/docs/en/best-practices](https://code.claude.com/docs/en/best-practices). The emphasis advice sits in the table "What you can stop doing"; the Internet Archive's [copy of July 28, 2026](https://web.archive.org/web/20260728154101/https://code.claude.com/docs/en/best-practices) carries the earlier recommendation.

[^30]: OpenAI, *Codex — Best practices* (accessed November 2026; formerly at developers.openai.com/codex/learn/best-practices). [learn.chatgpt.com](https://learn.chatgpt.com/guides/best-practices). Goal, context, constraints, and "done when" as prompt elements; plan first for complex tasks; no emphasis or capitalization advice.

[^31]: Per-tool instruction conventions (accessed November 2026): Grok Build, the name Cursor took on November 30, 2026 (announced at [grok.com](https://grok.com/news/cursor-is-now-grok-build)), *Rules* — [docs.grok.com](https://docs.grok.com/build/agents-window/rules), where cursor.com/docs/rules now redirects; Google, *Provide context with `GEMINI.md` files* (Gemini CLI) — [geminicli.com/docs/cli/gemini-md](https://geminicli.com/docs/cli/gemini-md/); GitHub, *Adding repository custom instructions for GitHub Copilot* — [docs.github.com](https://docs.github.com/copilot/customizing-copilot/adding-custom-instructions-for-github-copilot).

[^32]: Patrick Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS (2020). [arxiv.org](https://arxiv.org/abs/2005.11401).

[^33]: Shunyu Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, ICLR (2023). [arxiv.org](https://arxiv.org/abs/2210.03629).

[^34]: Anthropic, *Building effective agents* (December 19, 2024). [anthropic.com/research](https://www.anthropic.com/research/building-effective-agents).

[^35]: SmartScope, *The Anatomy of Loop Engineering: Actions, Components, and Antipatterns* (published June 30, 2026; updated July 20, 2026). [smartscope.blog](https://smartscope.blog/en/generative-ai/methodology/loop-engineering-anatomy-agent-loops-2026/). Presents the breakdown used in this section: five actions in one loop turn (discovery, handoff, verification, persistence, scheduling), a named failure mode for each missing action, four accumulating debts, three operating disciplines, the advice to start with one small loop, and the picture of a loop as a multiplier of its designer's judgment. The article builds on Osmani's post.

[^36]: Anthropic, *Harness design for long-running application development* (2026). [anthropic.com/research](https://www.anthropic.com/research/harness-design-long-running-apps). The generator–evaluator (and planner) architecture, its GAN inspiration, browser-driven evaluation, and the finding that agents overrate their own output.

[^37]: Alistair Gray (Stripe), *Minions: Stripe's one-shot, end-to-end coding agents* (February 9, 2026) and *Part 2* (February 19, 2026). [stripe.dev](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents) · [Part 2](https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2). Part 1 lists the entry points; Part 2 gives the figure ("Over 1,300 Stripe pull requests … merged each week are completely minion-produced"), the late-2024 fork of Block's *goose*, and the deterministic blueprint nodes.

[^38]: Steve Kaliski (Stripe), *How Stripe built "minions" — AI coding agents that ship 1,300 PRs weekly from Slack reactions*, *How I AI* podcast (2026). [lennysnewsletter.com](https://www.lennysnewsletter.com/p/how-stripe-built-minionsai-coding) · coverage at [InfoQ](https://www.infoq.com/news/2026/03/stripe-autonomous-coding-agents/). The episode demonstrates starting a run from Slack with an emoji and covers the *Goose* fork.

[^39]: OWASP Gen AI Security Project, *LLM01:2025 Prompt Injection*, OWASP Top 10 for LLM Applications (2025). [genai.owasp.org](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). Direct vs. indirect injection, and layered mitigations including least privilege, human approval for high-risk actions, and segregation of external content.

[^40]: Simon Willison, *The lethal trifecta for AI agents: private data, untrusted content, and external communication* (June 16, 2025). [simonwillison.net](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/).

---

- **Key takeaways** are summarized above in §13.9.
- Continue to the [Exercises](exercises.md).
- Go deeper with the [Open Resources](resources.md) for this chapter.
