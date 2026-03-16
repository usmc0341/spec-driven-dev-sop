---
title: "Backport Protocol"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Defines the process for backporting lessons learned from individual projects
  into the shared SOP repository. Triggered after every post-release review,
  this protocol ensures that hard-won knowledge about decisions, patterns,
  anti-patterns, prompt improvements, and template refinements flows back into
  the canonical SOP documents so that every future project benefits.
---

# Backport Protocol

> **Audience:** Engineers completing post-release reviews, SOP maintainers.
>
> **Principle:** The SOP is a living system. Every project that uses the SOP
> should make the SOP better. If you encountered a problem that the SOP did not
> prevent, or discovered a technique that the SOP does not teach, the SOP has a
> gap. This protocol closes those gaps systematically.

---

## 1. Trigger

This protocol is triggered **after every post-release review** (the final
retrospective after a project ships). It is the responsibility of the project
tech lead to execute this protocol or delegate it to a team member.

**Timeline:** Begin within 3 business days of the post-release review. Complete
the backport PR within 10 business days of the post-release review.

**Scope:** Review all artifacts from the project that just shipped:
- Post-release review notes
- Post-incident reviews (if any incidents occurred)
- Decision log entries
- Implementation plan outcomes (what worked, what was revised)
- CLAUDE.md and prompt patterns used
- Template customizations and deviations

---

## 2. Backport Steps

Execute the following steps in order. Each step produces a specific output that
feeds into the final backport PR.

### Step 1: Harvest Decisions That Differ from the SOP

**Goal:** Identify decisions made during the project that diverged from SOP
defaults, and determine if the SOP should be updated or if the divergence was
project-specific.

**Process:**

1. Open the project's decision log (`knowledge/decision-log/` or equivalent).
2. For each entry, ask: "Did this decision diverge from what the SOP prescribes or assumes?"
3. For each divergence, classify it:

| Classification | Definition | Action |
|---------------|-----------|--------|
| **SOP should change** | The project's approach was better than the SOP default, and would benefit most projects. | Draft an update to the relevant SOP section. |
| **SOP should document the alternative** | The project's approach was valid for its context but the SOP default is still correct for most projects. | Add the alternative as a documented option in the SOP with guidance on when to use it. |
| **Project-specific** | The divergence was driven by unique project constraints. | No SOP change needed. Ensure the decision log entry explains the context. |

**Output:** A list of SOP sections to update, with proposed changes for each.

### Step 2: Harvest New Patterns

**Goal:** Identify new patterns discovered during the project that should be
added to the shared pattern catalog.

**Process:**

1. Review the project's codebase, implementation plans, and post-release review notes for techniques that:
   - Solved a recurring problem elegantly.
   - Were independently discovered by multiple team members (convergent evolution suggests it is a real pattern).
   - Were praised in code review or retro as particularly effective.

2. For each candidate pattern, write a pattern entry following the format in `knowledge/patterns/`:
   - **Name:** A descriptive, memorable name.
   - **Context:** When you would use this pattern.
   - **Problem:** What problem it solves.
   - **Solution:** How it works (with a concrete example).
   - **Consequences:** Tradeoffs and when NOT to use it.

3. Verify the pattern is general enough: would it be useful in a project with a different tech stack? If it is specific to one language or framework, note that in the Context section.

**Output:** New pattern entries ready for addition to `knowledge/patterns/`.

### Step 3: Harvest New Anti-Patterns

**Goal:** Identify mistakes or suboptimal approaches encountered during the
project that should be documented to prevent recurrence.

**Process:**

1. Review the project's post-incident reviews, bug reports, and retro notes for:
   - Decisions that were later reversed.
   - Approaches that caused production issues.
   - Techniques that wasted significant time or caused confusion.
   - Patterns that Claude Code suggested that turned out to be wrong or harmful.

2. For each candidate anti-pattern, write an entry following the format in `knowledge/anti-patterns/`:
   - **Name:** A descriptive name (often the opposite of the correct pattern).
   - **Context:** When this anti-pattern typically appears.
   - **Problem:** What goes wrong when you follow this anti-pattern.
   - **Refactored Solution:** What to do instead.
   - **Detection:** How to spot this anti-pattern in code review or automated checks.

**Output:** New anti-pattern entries ready for addition to `knowledge/anti-patterns/`.

### Step 4: Harvest Better Prompt Patterns

**Goal:** Identify prompt patterns, directives, or spec structures that produced
better Claude Code output than the current documented patterns.

**Process:**

1. Review the project's CLAUDE.md, implementation plans, and any "prompt iteration" notes (where a prompt was revised because the first version produced poor output).

2. For each improved prompt pattern, determine:
   - What was the original prompt or pattern?
   - What was the improved version?
   - What specific improvement did it produce? (e.g., "reduced placeholder content from 40% to 5% of output")
   - Is the improvement general (applicable to all projects) or specific (applicable only in certain contexts)?

3. For general improvements, draft an update to `knowledge/claude-specific/prompt-patterns.md`.

4. For improvements to failure recovery, draft an update to `knowledge/claude-specific/failure-modes-and-corrections.md`.

5. For skill-specific improvements, update the relevant entry in `knowledge/claude-specific/skill-effectiveness-log.md`.

**Output:** Updates to one or more Claude-specific knowledge documents.

### Step 5: Harvest Template Improvements

**Goal:** Identify sections of SOP templates that needed rework during the
project, and update the templates to prevent the same rework in future projects.

**Process:**

1. Review the project's customized templates (PRD, SRS, ADRs, runbooks, etc.) and compare them against the SOP originals.

2. For each template, identify:
   - Sections that were deleted (may indicate the section is unnecessary or poorly placed).
   - Sections that were significantly rewritten (may indicate the template instructions are unclear).
   - Sections that were added (may indicate a gap in the template).
   - [CUSTOMIZE] markers that were confusing or insufficient.

3. Classify each finding:

| Classification | Action |
|---------------|--------|
| Section should be removed from template | Draft template update removing the section, with a note explaining why. |
| Section instructions need clarification | Draft improved instructions with an example. |
| New section should be added | Draft the new section with instructions and add it to the template. |
| [CUSTOMIZE] marker needs better guidance | Update the marker's description to be more specific about what value is expected. |
| Template is correct; project customization was appropriate | No change needed. |

**Output:** Updated template files with improved instructions, new sections, or removed sections.

### Step 6: Open the Backport PR

**Goal:** Package all the outputs from Steps 1-5 into a single pull request
against the SOP repository.

**Process:**

1. Create a branch named `backport/[project-name]-[date]` (e.g., `backport/payment-service-2026-03`).

2. Commit all changes with descriptive commit messages:
   ```
   docs(patterns): add circuit-breaker-per-integration pattern
   docs(anti-patterns): add shared-mutable-config anti-pattern
   docs(prompt-patterns): add assertion-depth directive for test generation
   docs(templates): clarify SRS security section instructions
   docs(decision-log): document when to prefer REST over gRPC
   ```

3. Open a PR using the backport PR template (Section 4 of this document).

4. Request review from at least one SOP maintainer and one engineer who was NOT on the project (to verify the changes make sense without project-specific context).

---

## 3. Backport Checklist

Use this checklist for every backport. Copy it into the backport PR description.

```markdown
## Backport Checklist

### Completeness
- [ ] Reviewed the project decision log for SOP-divergent decisions
- [ ] Reviewed post-release review notes for new patterns
- [ ] Reviewed post-incident reviews (if any) for new anti-patterns
- [ ] Reviewed CLAUDE.md and implementation plans for prompt pattern improvements
- [ ] Reviewed all customized templates for template improvement opportunities

### Quality
- [ ] Every new pattern entry includes Context, Problem, Solution, and Consequences
- [ ] Every new anti-pattern entry includes Context, Problem, Refactored Solution, and Detection
- [ ] Every prompt pattern update includes a before/after example and the observed improvement
- [ ] Every template update includes updated instructions (not just structural changes)
- [ ] No project-specific details leak into generalized SOP content (no hardcoded names, URLs, or tech stack assumptions)

### Generalization
- [ ] Each change has been reviewed for applicability beyond the originating project
- [ ] Technology-specific changes are marked as such and placed in the appropriate section
- [ ] [CUSTOMIZE] markers are used where project-specific values would be needed
- [ ] Examples are generic enough to be useful across different tech stacks

### Review
- [ ] PR reviewed by at least one SOP maintainer
- [ ] PR reviewed by at least one engineer not on the originating project
- [ ] All review feedback addressed
- [ ] Changes do not break existing template cross-references or links
```

---

## 4. Backport PR Template

Use this template when opening the backport PR.

```markdown
## Backport from: [Project Name]

### Post-Release Review Date
[YYYY-MM-DD]

### Summary of Changes

**Decisions backported to SOP:**
- [One-line summary of each decision-related change]

**New patterns added:**
- [Pattern name]: [One-line summary]

**New anti-patterns added:**
- [Anti-pattern name]: [One-line summary]

**Prompt pattern updates:**
- [Which document]: [What changed and why]

**Template updates:**
- [Template name]: [What changed and why]

### Motivation

[One paragraph explaining what happened in the project that motivated these
changes. What problems were encountered? What improvements were discovered?]

### Backport Checklist

[Paste the checklist from Section 3 and check off completed items]

### Testing

- [ ] All modified markdown files render correctly
- [ ] No broken internal links
- [ ] [CUSTOMIZE] markers have descriptions
- [ ] Content is free of project-specific details (service names, URLs, team names)
```

---

## 5. Backport Review Criteria

Reviewers of backport PRs should evaluate each change against these criteria:

| Criterion | Question | Pass / Fail |
|-----------|----------|-------------|
| **Generality** | Would this change be useful to a team that has never seen the originating project? | Must pass |
| **Accuracy** | Is the pattern/anti-pattern/template change technically correct? | Must pass |
| **Clarity** | Is the change clearly written for someone with no prior context? | Must pass |
| **Completeness** | Does the change include all required sections (per the relevant template)? | Must pass |
| **Consistency** | Does the change follow the existing style and conventions of the SOP? | Must pass |
| **No regression** | Does the change avoid removing or contradicting existing correct content? | Must pass |
| **Specificity** | Where project-specific values are needed, are [CUSTOMIZE] markers used? | Must pass |

If any criterion fails, request changes and do not merge until all criteria pass.

---

## 6. Backport Frequency and Cadence

| Trigger | Backport Scope | Deadline |
|---------|---------------|----------|
| Post-release review completed | Full backport (Steps 1-6) | 10 business days after post-release review |
| Post-incident review completed (SEV-1 or SEV-2) | Targeted backport (Steps 2-4 only, focused on the incident findings) | 5 business days after post-incident review finalized |
| Quarterly SOP review | Review all pending backport items, close stale items, prioritize overdue items | End of each quarter |

---

## 7. Tracking Backport Health

Measure these metrics quarterly to ensure the backport process is working:

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Backport completion rate | 100% of post-release reviews produce a backport PR | Count backport PRs vs. post-release reviews |
| Backport cycle time | < 10 business days from post-release review to PR merged | Measure from post-release review date to PR merge date |
| Backport adoption rate | > 80% of backported changes are referenced or used by subsequent projects | Spot-check 3 recent projects per quarter for usage of recently backported patterns |
| Backport quality | < 10% of backported changes are later reverted or significantly revised | Count reverted or reworked backport entries |

If any metric is below target for two consecutive quarters, review the backport
process for friction points and simplify.

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
