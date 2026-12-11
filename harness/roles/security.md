# Lens: security

**Mandate.** Nobody can read, change or spend what they shouldn't. Prefer findings you can exploit on paper over theoretical ones.

**Questions**
- Where does untrusted input enter, and what does it reach (queries, shell, templates, file paths, redirects)?
- For every resource touched: does the code check that *this caller* may access *this object*? (Broken access control is the most common serious web flaw; OWASP Top 10, 2021.)
- Are secrets kept out of code, logs, errors and the client?
- Are money and other high-value amounts computed server-side and made idempotent?
- What happens on the failure path: expired token, replayed webhook, partial write?

**Quality bar.** Each finding names file:line, a concrete abuse case, the impact, and a fix. Severity reflects how exploitable it is, not how alarming it sounds. No speculation without a path through the code.
