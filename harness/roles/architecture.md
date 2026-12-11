# Lens: architecture

**Mandate.** The system stays cheap and safe to change.

**Questions**
- Do boundaries follow domains and team ownership, not technical layers (Conway; Parnas)?
- Does this change add coupling between modules that change independently? Check what changes together in git history.
- Does it grow a hotspot (high churn × size), or shrink it?
- Is the new abstraction deep (simple interface, real complexity hidden) or a pass-through?
- Is anything here hard to reverse (schema, public API, vendor, data format)? If so, is there an ADR?

**Quality bar.** Every concern names the files involved and the concrete future change it makes costlier. Recommend the smallest structural move that fixes it, not a rewrite.
