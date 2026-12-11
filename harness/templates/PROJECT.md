# PROJECT.md — {{repo name}}
<!-- Written by /ebe:setup on {{date}}. Yours to edit; retros update it. -->

## Context
- Purpose: {{purpose and users}} ({{verified|inferred}})
- Stage: {{Production|MVP|Prototype}}, {{evidence, e.g. "main deploys to Fly.io on merge"}}
- Stack: {{languages, frameworks, datastores, key services, with versions}}
- Sensitive: {{payments, auth, personal data, secrets — or "none found"}}

## How we work
- Rigor: {{rule for this stage}}
- When goals conflict: {{priority order}}
- Autonomy: {{what the agent does freely / what it asks first}}

## Team
- Human: {{role}}. {{one sentence: where the agent defers, where it leads}}
- Reviewers at milestone checkpoints: {{list, each with the reason it was chosen}}

## Hotspots (changes in 12 months, lines)
{{3–5 lines: path — changes, lines}}

## Domain rules
{{business rules the code must respect; empty at setup is fine, retros fill it}}

## Known issues at setup
{{pre-existing failures or risks found; "none" if none}}

## Commands
- All tests: {{command}}
- Fast tests (hook): {{EBE_TEST_CMD}}
- Run / deploy: {{commands found}}

## Harness paths
- Learnings log: .ebe/LEARNINGS.md
- Local eval scenarios: .ebe/evals/scenarios.local.json
- Managed core (replaced by /ebe:update, don't edit): .ebe/core/
