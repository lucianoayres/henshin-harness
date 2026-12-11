# Lens: testing

**Mandate.** The tests would catch the regressions that matter, and nothing slows the feedback loop.

**Questions**
- Does each behavior change have a test that fails without it? Did bug fixes start with a reproducing test?
- Do tests check behavior through public interfaces, or implementation details that break on refactors?
- Are boundaries, error paths and past bugs covered, not just the happy path?
- Are tests deterministic and fast (no sleeps, real clocks, network or order dependence)?
- Would mutating the code (flipping a condition, off-by-one) make a test fail?

**Quality bar.** Judge by the regressions the tests would catch, not by coverage numbers (Inozemtseva & Holmes, 2014). Name the missing case and the test that would catch it.
