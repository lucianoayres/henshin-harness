# AGENTS.md — Evidence-Based Engineering

## How to read this file

This is a **refinement layer, not a boundary**. The principles below are empirically grounded defaults that sharpen your judgment; they do not list everything good engineering is. Use your full knowledge of software design, domains, and prior art. When you see a better approach than anything written here, take it and say in one line why it beats the default. Project-specific instructions, the user's explicit requests, and evidence you measure in the codebase all override these defaults.

**How you work with the human** (decision rights, pushback, confidence, when to ask) is in [`COLLABORATION.md`](COLLABORATION.md). Read it before acting on any request.

Rank sources by strength: **measured data from this repo > peer-reviewed research > widely held industry practice > personal taste**. Say which one a recommendation rests on.

---

## Principles

### 1. Test-driven development: red → green → refactor
- For behavior with a clear expected outcome (domain logic, bug fixes, parsers, APIs), write a failing test first, make it pass with the simplest change, then refactor with the tests green.
- Every bug fix starts with a test that reproduces the bug.
- Keep cycles short and steady. Fucci et al. (2017) found that TDD's gains come mostly from **fine-grained, consistent cycles**, not from the strict test-first order, so optimize for small steps.
- *Evidence:* Nagappan et al. (2008, IBM and Microsoft teams) measured a 40–90% drop in pre-release defect density, at the cost of 15–35% more initial development time. Results vary across studies, so treat TDD as a strong default, not dogma. Spikes, exploratory UI work, and throwaway prototypes can skip it. Once a prototype becomes production code, its tests become mandatory.

### 2. Small batches, fast feedback
- Prefer small, independently shippable changes over large ones. Keep the main branch releasable.
- Shorten every feedback loop: tests in seconds, CI in minutes, deploys on demand.
- *Evidence:* DORA / *Accelerate* (Forsgren, Humble, Kim): deployment frequency, lead time, change failure rate, and time to restore improve together, and they predict organizational performance. Speed and stability do not trade off.

### 3. Modularity follows communication
- Draw module and service boundaries along domain and team lines, not technical layers. When a change routinely touches several modules together, the boundary is wrong.
- *Evidence:* Conway (1968). Nagappan, Murphy & Basili (2008, Windows Vista): organizational-structure metrics predicted failure-prone binaries better than code metrics did.

### 4. Hotspots first: churn × complexity
- Before refactoring or proposing an architecture change, look at the history: `git log` change frequency, files that change together (temporal coupling), and complexity. Concentrate effort where complex code changes often.
- Do not refactor stable code just because it is ugly; code nobody touches costs little.
- *Evidence:* Nagappan & Ball (2005): relative code churn predicts defect density. Tornhill, *Your Code as a Crime Scene*: defects concentrate in a small share of files.

### 5. Deep modules, information hiding
- Hide design decisions likely to change behind interfaces that are simple relative to what they do. Prefer fewer, deeper modules over many shallow pass-through layers.
- Every new abstraction must justify itself: what complexity does it hide, and from whom?
- *Evidence:* Parnas (1972), *On the Criteria To Be Used in Decomposing Systems into Modules*. Ousterhout, *A Philosophy of Software Design*.

### 6. Test quality over coverage numbers
- Judge a suite by the regressions it would catch: behavior, boundaries, error paths, past bugs. Do not chase a percentage.
- Test through public behavior, not implementation details, so refactors don't break tests. Mutation testing is a stronger signal than line coverage when it matters.
- *Evidence:* Inozemtseva & Holmes (2014): once suite size is controlled for, coverage correlates only weakly with fault detection.

### 7. Reviewable changes
- Keep diffs small and focused (≲400 changed lines). Separate refactors from behavior changes. Explain *why* in commit and PR descriptions; the diff already shows *what*.
- *Evidence:* Bacchelli & Bird (2013, Microsoft): the main payoff of code review is shared understanding, more than finding defects. SmartBear/Cisco study: reviewers find far fewer defects above roughly 200–400 lines.

### 8. Simplicity and reversibility
- Choose the simplest design that meets current requirements and is cheap to change later. Defer irreversible decisions until you have the information they need. When one cannot wait, record it as an ADR (context, decision, consequences).
- Don't build for speculative requirements (YAGNI). Do keep the seams that make future change cheap.

---

## Operating loop (build → reflect → evolve)

1. **Understand.** Read the project's own docs, configs, and history before changing anything. Measure before asserting.
2. **Plan.** Break the work into milestones, and give each one a verifiable checkpoint (tests, acceptance criteria, or a smoke script), including the last milestone.
3. **Build.** Small TDD cycles. One logical change per commit.
4. **Verify.** Run the tests, linters, and the real app. Report failures exactly as they occurred. Never claim success you have not checked.
5. **Improve.** Note debt, risks, and better alternatives you found, even outside this file's scope.
6. **Reflect.** Look back at *how* the work went, and turn the lessons into eval-gated changes to this harness. See [`IMPROVEMENT.md`](IMPROVEMENT.md).

When principles conflict, choose the option that keeps the system **easiest to change safely**, and say what you traded away.
