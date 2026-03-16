# Knowledge Capture Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Knowledge Capture Checklist                        |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist ensuring that institutional knowledge generated during a feature development cycle is captured in durable, discoverable artifacts before the feature is considered complete. Prevents knowledge loss when team members rotate or leave. |

---

## When to Use

Run this checklist after a feature has been deployed to production and validated (post-release), but before the feature's tracking ticket is closed. The feature lead owns the checklist; the engineering lead reviews. All items must pass or be marked N/A with justification.

---

## Runbooks

- [ ] **Runbook written for each feature that can fail** -- Every new feature or component that introduces a failure mode observable in production has a corresponding runbook. The runbook includes: symptom description, diagnostic steps, mitigation steps, escalation path, and rollback procedure. Verification: each new feature maps to a runbook file in `knowledge/runbooks/`; the runbook contains all five required sections with substantive content (no placeholders).
- [ ] **Existing runbooks updated** -- If the feature modifies the behavior of an existing component with a runbook, the runbook has been updated to reflect the new behavior, new failure modes, and new diagnostic steps. Verification: the runbook's "Last Updated" date is within 7 days of the release date, and the diff shows changes corresponding to the feature.
- [ ] **Runbook tested** -- At least one team member other than the author has walked through the runbook steps against a non-production environment and confirmed they are accurate and complete. Verification: the runbook contains a "Tested By" field with the tester's name and date.

## Decision Log

- [ ] **Decision log entry for non-obvious choices** -- Every architectural, design, or implementation decision that was debated, had multiple viable alternatives, or deviates from the team's default patterns has a decision log entry. The entry includes: decision ID, date, context, alternatives considered, decision made, rationale, and consequences. Verification: the feature lead has reviewed the implementation and confirmed that all non-obvious decisions are logged in `knowledge/decision-log/`; each entry has all seven required fields populated.
- [ ] **Trade-off documentation** -- Each decision log entry that involves a trade-off (performance vs. simplicity, cost vs. capability, etc.) explicitly names the trade-off dimensions and explains which side was chosen and why. Verification: entries involving trade-offs contain a "Trade-offs" section.

## Patterns Documentation

- [ ] **New patterns documented** -- If the feature introduces a reusable implementation pattern not previously documented, the pattern is written up in `knowledge/patterns/` following the standard pattern template (Problem, When to Use, Implementation, Test Requirements). Verification: any code-review comment or retrospective note referencing "we should document this pattern" has a corresponding pattern file.
- [ ] **Pattern cross-referenced from code** -- New patterns documented in `knowledge/patterns/` are referenced from the relevant code via a comment or docstring linking to the pattern file. Verification: a search of the codebase for the pattern filename returns at least one reference in a code comment.

## Anti-Patterns Documentation

- [ ] **New anti-patterns documented** -- If the feature development uncovered an approach that initially seemed reasonable but proved problematic, the anti-pattern is documented in `knowledge/anti-patterns/` following the standard anti-pattern template (What It Looks Like, Why It Happens, Why It Matters, Detection, Fix, Test). Verification: any code-review comment or retrospective note referencing "we should document this anti-pattern" has a corresponding anti-pattern file.
- [ ] **Anti-pattern linked to prevention** -- Each new anti-pattern document includes a "Prevention" section describing how CI checks, linting rules, or code-review checklists can catch the anti-pattern before it reaches production. Verification: the anti-pattern file contains a "Detection" or "Prevention" section with at least one concrete mechanism.

## Post-Release Review

- [ ] **Post-release review scheduled** -- A post-release review meeting (or async review thread) is scheduled within 10 business days of the production deployment. The review covers: what went well, what did not go well, what to change for next time, and any follow-up action items. Verification: a calendar event or async review thread exists with the review date and invitees.
- [ ] **Post-release review action items tracked** -- Any action items from the post-release review are captured in the team's issue tracker with an owner and due date. Verification: action items are linked from the review notes to tracking issues.

## Backport and Dependency Updates

- [ ] **Backport candidates identified** -- If the feature includes bug fixes, security patches, or improvements that apply to maintained release branches other than main, the backport candidates are identified and listed. Verification: the release notes or feature ticket contains a "Backport Candidates" section listing applicable items and their target branches, or explicitly stating "No backport candidates".
- [ ] **DEPENDENCIES file updated** -- If the feature introduces, removes, or updates a third-party dependency, the project's dependency manifest (requirements.txt, package.json, go.mod, or equivalent) and any DEPENDENCIES documentation file have been updated. Verification: the dependency manifest diff matches the feature's dependency changes; the DEPENDENCIES documentation (if maintained) lists the new or updated dependency with its license and purpose.

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| Feature Lead      |      |      |           |
| Engineering Lead  |      |      |           |

All items must pass or be marked N/A with justification before the feature ticket is closed.
