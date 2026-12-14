# Final Report — [Team / Project Name]

> **How to use this template.** Copy this file into your repository (for example,
> `docs/final-report.md`), delete these instruction blockquotes, and replace every _italic
> prompt_ with your own content. This is your capstone artifact and the main thing you are
> assessed on — see
> [Appendix A, §A.5](../chapters/appendix-a-team-project/#a5-comprehensive-final-report). It
> should tie the whole course together: requirements (Ch. 3–5), architecture (Ch. 6–7),
> process (Ch. 2), testing (Ch. 10), and metrics (Ch. 12). Reward comes from working
> software, real engineering evidence, and honest reflection.

| Field | Value |
|-------|-------|
| Team | _…_ |
| Members | _…_ |
| Date | _YYYY-MM-DD_ |
| Repository | _URL_ |
| How to run / try it | _URL or steps_ |
| Demo | _link to video, if any_ |

## 1. Problem and users

_What problem did you set out to solve, and for whom? How did that understanding evolve
from the proposal to now? Name your real user(s) and stakeholders (Chapters 1, 3)._

## 2. Users and requirements

_The requirements you ultimately built. Present the final, prioritized user stories / use
cases, and be honest about what changed since the proposal and why (Chapters 3–5)._

| Priority | User story / use case | Delivered? | Notes |
|----------|-----------------------|-----------|-------|
| Must | _…_ | Yes / Partial / No | _…_ |
| Should | _…_ | | |
| Could | _…_ | | |

- **What changed since the proposal, and why:** _…_

## 3. Architecture

_Describe the system's structure and the reasoning behind it (Chapters 6–7). Discuss key
design decisions in the vocabulary of cohesion, coupling, and patterns, and the trade-offs
you accepted._

_Diagram placeholder — paste a current Mermaid diagram or link to `assets/diagrams/…`:_

```mermaid
flowchart TD
    accTitle: Placeholder architecture diagram: a client calls application logic, which uses domain modules over a data store and calls external services.
    A[Client / UI] --> B[Application logic]
    B --> C[Domain modules]
    C --> D[(Data store)]
    B --> E[External services]
```

- **Major components and responsibilities:** _…_
- **Key decisions and trade-offs:** _…_
- **Patterns used, and why:** _…_

## 4. Process used

_How you actually worked (Chapter 2) — not the idealized version. Your iterations, cadence,
board, standups, and where your process adapted mid-project._

- **Process and cadence:** _…_
- **What worked / what you changed:** _…_
- **Tools:** _repo, board, CI_

## 5. Testing and quality metrics

_Your test strategy and the evidence behind your quality claims (Chapters 10 and 12)._

- **Test strategy:** _unit / integration / end-to-end; black-box and white-box (Ch. 10)_
- **Coverage achieved:** _target vs. actual_
- **Defect data:** _found, fixed, open; where they clustered_
- **Release cutoff:** _the tag that marks the release you measure — by default your final
  sprint tag (an earlier sprint tag gives a longer window); name the tag and its date_
- **Observation window:** _the period after the cutoff in which a defect counts as found
  after release, for example from the tag to this report's due date_
- **Defect-removal efficiency (§12.4.2):** _defects found before the cutoff ÷ (those +
  defects found after it, within the window), with both raw counts. If the window is too
  short or the counts too small to support a figure, write "not estimable" and give the
  reason_
- **Chart:** _at least one chart of your project data — for example velocity per sprint,
  defects opened vs. closed, or coverage over time — with one sentence on what it shows_
- **Analysis:** _what the numbers mean — descriptive statistics, trends, and raw counts
  first; inferential claims like a confidence interval (§12.8) only if your sample
  justifies them (Ch. 12). Don't cherry-pick a single flattering figure_
- **Limitations / threats to validity:** _what your numbers cannot support — small
  samples, definitions that changed mid-project, observations that aren't independent_

| Metric | Value | What it tells us |
|--------|-------|------------------|
| Test coverage | _…_ | _…_ |
| Velocity (per iteration) | _…_ | _…_ |
| Open / closed defects | _…_ | _…_ |
| Defect-removal efficiency | _… or "not estimable"_ | _…_ |
| _other_ | _…_ | _…_ |

### DORA delivery metrics (optional)

_Fill this in only if your deploy log supports it (§14.7.4). State how you defined a
deployment and a failure, and the period measured. Any metric your log cannot support:
"not estimable," with the reason._

| Metric | Value | Source and period |
|--------|-------|-------------------|
| Deployment frequency | _…_ | _…_ |
| Change lead time (median) | _…_ | _…_ |
| Change fail rate | _…_ | _…_ |
| Failed-deployment recovery time | _…_ | _…_ |
| Deployment rework rate | _…_ | _…_ |

### Repository scorecards (§A.6)

_Both scorecards — the run at the start of the final phase and the run before the demo —
and what changed between them._

| Item | First run | Second run |
|------|-----------|------------|
| Date and commit | _…_ | _…_ |
| Overall grade | _…_ | _…_ |
| Scorecard | _link_ | _link_ |

- **Findings fixed:** _…_
- **Findings not fixed, and why:** _…_
- **Findings refuted with evidence the tool could not see:** _…_

## 6. Results

_What works, what does not, and how you know — measured against the "definition of done"
from your proposal. Be specific and evidence-based._

- **Goals met:** _…_
- **Goals not met, and why:** _…_
- **Evidence:** _screenshots, logs, test output, user feedback_

## 7. Retrospective

_The honest lessons. What surprised you, where estimates were wrong, what you would do
differently. Write for the next team — the most valuable sentences begin "if we did this
again, we would…". Insight is rewarded here, not spin._

- **What went well:** _…_
- **What went poorly:** _…_
- **What we'd do differently:** _…_
- **Biggest lesson about software engineering:** _…_

## 8. AI use and provenance

_Where and how AI assisted the work, per the running log your README kept all term
(Chapter 13, §13.2.11): the kinds of tasks you delegated and — most importantly — how each
AI-assisted change was verified (tests, review) before it shipped. One honest paragraph plus the log link beats a list of tools._

- **README AI log:** _link_
- **What we delegated vs. owned:** _…_
- **How we verified AI-assisted changes:** _…_

## 9. Individual contributions

_A fair account of who did what, backed by your running log and version-control history.
Keep it factual._

| Member | Primary responsibilities | Notable contributions | Rough share |
|--------|--------------------------|-----------------------|-------------|
| _…_ | _…_ | _…_ | _…%_ |
| _…_ | _…_ | _…_ | _…%_ |

- **Notes on collaboration:** _how work was divided and reviewed; how conflicts or
  imbalances were handled_

## 10. Appendix (optional)

_Links to the proposal, your status or sprint reports, the backlog, and any supporting
data or diagrams._
