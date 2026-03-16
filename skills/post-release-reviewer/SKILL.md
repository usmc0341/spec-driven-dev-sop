---
name: post-release-reviewer
description: Use when conducting a post-release review, retrospective, or capturing lessons learned after implementation
---

# Post-Release Reviewer

## Trigger Conditions

Activate this skill when any of the following are true:

- The user says "post-release review", "retrospective", or "what did we learn?"
- An implementation plan has been completed and all phases are committed.
- A project milestone has been reached (MVP shipped, major feature released).
- The release readiness checklist has been completed and the release is deployed to production.
- The knowledge capture checklist (`checklists/knowledge-capture-checklist.md`) is being executed.
- The user wants to identify improvements to feed back into the SOP repository.

**This skill feeds the backport protocol** defined in `knowledge/claude-specific/backport-protocol.md`. The outputs of this skill become the inputs to that protocol.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Completed implementation artifacts | Yes | The code, documents, and configurations produced during the implementation. Includes: PRD, SRS, SDD, ADRs, implementation plan, API specs, Terraform files, and any other artifacts created. |
| Decisions and surprises log | Yes | A list of decisions made during implementation that were not anticipated in the original design, and anything that surprised the team (unexpected complexity, incorrect assumptions, tools that did not work as expected). If no formal log was kept, reconstruct it from git history and conversation. |
| Implementation plan | Yes | The original implementation plan with checkboxes, so the review can compare planned vs actual. |
| Time and effort data | No | How long phases actually took vs estimates. Useful for improving future estimation. |
| Incident reports | No | Any incidents that occurred during or after the release. |

---

## Output Format and Quality Expectations

### Output Artifacts

The post-release review produces five artifacts:

#### 1. Decision Log Entries

For every non-obvious decision made during implementation, produce a decision log entry following the format in `knowledge/decision-log/decision-log-template.md`:

```markdown
### Decision: [Title]

| Field | Value |
|-------|-------|
| **Date** | YYYY-MM-DD |
| **Author** | [who made the decision] |
| **Context** | [one paragraph: what was the situation that required a decision?] |
| **Decision** | [one sentence: what was decided?] |
| **Alternatives** | [bulleted list of alternatives considered and why rejected] |
| **Tradeoffs** | [what was accepted as a cost of this decision?] |
| **Outcome** | [how did it work out? would you make the same decision again?] |
```

**What qualifies as a "non-obvious decision":**
- Technology or library selection that was not dictated by the SOP.
- Deviation from a template or standard (even if justified).
- An approach that was chosen after discovering the original plan would not work.
- A tradeoff between competing quality attributes (performance vs maintainability, speed vs completeness).
- Any decision that required discussion or caused disagreement.

#### 2. Patterns List

For every reusable pattern discovered or applied during implementation that is not already documented in `knowledge/patterns/`, produce a pattern summary:

```markdown
### Pattern: [Pattern Name]

**Problem:** [What problem does this pattern solve?]
**When to use:** [In what situations is this pattern appropriate?]
**Implementation summary:** [How is it implemented, in 3-5 sentences?]
**Project example:** [How was it applied in this project?]
**SOP action:** Add to `knowledge/patterns/` | Already documented | Not generalizable
```

#### 3. Anti-Patterns List

For every anti-pattern encountered during implementation that is not already documented in `knowledge/anti-patterns/`, produce an anti-pattern summary:

```markdown
### Anti-Pattern: [Anti-Pattern Name]

**What happened:** [Describe the mistake or bad practice encountered.]
**Why it happened:** [Root cause: time pressure, unfamiliarity, unclear guidance, etc.]
**Impact:** [What was the consequence?]
**Fix applied:** [How was it corrected?]
**Prevention:** [How should future projects avoid this?]
**SOP action:** Add to `knowledge/anti-patterns/` | Already documented | Project-specific
```

#### 4. Lessons Learned

A narrative summary of the most important takeaways from the implementation, organized into categories:

```markdown
## Lessons Learned

### What Went Well
- [Specific practice or decision that worked better than expected, with explanation of why]

### What Was Harder Than Expected
- [Area that took more effort or caused more problems than anticipated, with root cause]

### What We Would Do Differently
- [Specific change in approach, tool, or process for next time, with rationale]

### SOP Improvement Recommendations
- [Specific templates, standards, or checklists that should be updated based on this experience]
```

#### 5. Backport Candidates

A checklist of items to feed into the backport protocol:

```markdown
## Backport Candidates

- [ ] Decision log entries to add: [count]
- [ ] Patterns to add to `knowledge/patterns/`: [list with names]
- [ ] Anti-patterns to add to `knowledge/anti-patterns/`: [list with names]
- [ ] Templates to update: [list with specific sections and proposed changes]
- [ ] Standards to update: [list with specific sections and proposed changes]
- [ ] Checklists to update: [list with specific items to add or modify]
- [ ] Prompt patterns to update in `knowledge/claude-specific/prompt-patterns.md`: [list]
- [ ] Skill effectiveness notes to update in `knowledge/claude-specific/skill-effectiveness-log.md`: [list]
```

---

## Step-by-Step Usage Instructions

### Conducting a Post-Release Review

1. **Gather the artifacts.** Collect all implementation artifacts. If working in a repository, use `git log` to review the commit history and understand the timeline of changes.

2. **Compare plan vs actual.** Read the original implementation plan. For each phase:
   - Was it completed as planned?
   - Were steps added, removed, or reordered?
   - Were there any significant blockers or rework?
   Document any deviations.

3. **Review git history for decisions.** Scan commit messages and PR descriptions for:
   - Commits that mention "decided to", "switched to", "changed approach".
   - Commits that revert previous work.
   - Commits that add workarounds.
   - PRs with significant review discussion.
   Each of these is a candidate decision log entry.

4. **Identify patterns.** Look for:
   - Code structures that were used repeatedly and could be abstracted.
   - Approaches that worked well and should be standardized.
   - Solutions to problems that will recur in future projects.
   Cross-reference with `knowledge/patterns/` to determine which are already documented.

5. **Identify anti-patterns.** Look for:
   - Code that had to be rewritten due to a bad initial approach.
   - Mistakes that caused incidents or near-misses.
   - Practices that the team would warn future teams about.
   Cross-reference with `knowledge/anti-patterns/` to determine which are already documented.

6. **Write the lessons learned.** Synthesize the findings into the four categories: what went well, what was harder than expected, what to do differently, and SOP improvement recommendations.

7. **Compile backport candidates.** List every item that should be fed into the backport protocol.

8. **Verify output.** Run through the quality checklist.

---

## Quality Checklist

Before delivering the post-release review, verify every item:

### Decision Log

- [ ] **Every non-obvious decision captured** -- Decisions from git history and conversations are documented, not just the ones the user remembered.
- [ ] **Decisions include alternatives** -- Each entry lists what was considered and rejected, not just what was chosen.
- [ ] **Outcomes assessed honestly** -- Entries include whether the decision worked well or caused problems. No revisionist history.

### Patterns and Anti-Patterns

- [ ] **Cross-referenced with existing knowledge** -- Each pattern and anti-pattern is checked against `knowledge/patterns/` and `knowledge/anti-patterns/` to avoid duplicates.
- [ ] **Generalizable items identified** -- Patterns that apply only to this specific project are noted as "not generalizable" and excluded from backport candidates.
- [ ] **Anti-patterns include prevention** -- Every anti-pattern explains how future projects can avoid it, not just what happened.

### Lessons Learned

- [ ] **Specific, not vague** -- "Communication was good" is not a lesson. "Daily standup with the platform team prevented 3 blocking issues from festering" is a lesson.
- [ ] **Actionable recommendations** -- Every "what we would do differently" item is actionable. "Be more careful" is not actionable. "Add integration tests for the payment webhook before deploying to staging" is actionable.
- [ ] **SOP improvement recommendations are specific** -- Each recommendation names the exact template, standard, or checklist to update and describes the specific change.

### Backport Candidates

- [ ] **Every candidate has a clear scope** -- Each item specifies what to add or change and where.
- [ ] **Technology-agnostic** -- Patterns and anti-patterns for backport do not reference this project's specific technology stack. They are generalized.
- [ ] **Templates preserve `[CUSTOMIZE]` convention** -- Any template updates maintain the `[CUSTOMIZE]` markers for project-specific sections.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Review is too positive -- only capturing what went well | Explicitly ask: "What was harder than expected? What would you do differently? What almost caused an incident?" These questions surface the valuable learning. |
| Anti-patterns described without prevention guidance | Every anti-pattern must include "how to avoid this in the future." Without prevention, the knowledge is incomplete. |
| Decisions reconstructed inaccurately from memory | Use git history, PR descriptions, and Slack/chat archives to verify the timeline and rationale. Memory is unreliable after the fact. |
| Lessons learned are vague platitudes | "Test more" is not a lesson. "Write integration tests for webhook signature validation before shipping, because we missed a broken signature check that caused a 2-hour outage" is a lesson. |
| Backport candidates are project-specific | A pattern like "use Fernet encryption for this project's Stripe keys" is project-specific. "Use application-level symmetric encryption for third-party credentials stored in relational databases" is generalizable. Only generalize. |
