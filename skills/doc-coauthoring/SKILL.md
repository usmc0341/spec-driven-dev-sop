---
name: doc-coauthoring
description: Use when collaboratively writing documentation, proposals, specifications, or decision documents
---

# Document Co-Authoring

## Trigger Conditions

Activate this skill when any of the following are true:

- The user requests help writing documentation, a proposal, a specification, or a decision document.
- The user mentions "write a doc", "draft a proposal", "help me write", or "co-author".
- The user needs to produce a PRD, SRS, SDD, ADR, runbook, or any document from the SOP templates.
- The user has information scattered across conversations, notes, or other documents and needs to consolidate it into a structured artifact.
- The user wants to review and improve an existing document.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Document type | Yes | The kind of document being produced (PRD, SRS, SDD, ADR, proposal, runbook, spec, decision doc, or custom). This determines which template to use and which quality checklist applies. |
| Source material | Yes | The raw information to work from: meeting notes, brainstorming output, existing documents, code references, or a verbal description from the user. |
| Target audience | Yes | Who will read the final document. Determines tone, depth, and assumed knowledge level. |
| Template reference | No | If a specific SOP template should be used, name it. If not specified, select the appropriate template from `templates/`. |
| Completeness goal | No | Whether this is a complete draft or a section-by-section collaboration. Default: complete draft. |

---

## Output Format and Quality Expectations

### Document Quality Standards

Every document produced through co-authoring must meet these standards:

| Standard | Description |
|----------|-------------|
| Metadata header | Every document starts with the SOP metadata block (title, owner, author, status, version, last_updated, purpose). |
| No placeholder text in final | The final draft has no `[CUSTOMIZE]`, `[TODO]`, or `[TBD]` markers unless the user explicitly accepts them as items needing future input from specific people. |
| Measurable language | Requirements, goals, and criteria use measurable terms. "Fast" becomes "< 200ms p95". "Secure" becomes "TLS 1.2+ for all connections". "Reliable" becomes "99.9% uptime measured monthly". |
| Traceable assertions | Every claim about requirements, architecture, or decisions references its source (PRD goal, SRS requirement, ADR, stakeholder conversation). |
| Complete sections | Every section in the chosen template is addressed. If a section does not apply, it says "Not applicable for this project because [reason]" rather than being silently omitted. |
| Consistent terminology | Key terms are used consistently throughout. If a concept is called "invoice" in one section, it is not called "bill" in another without an explicit note that these are synonyms. |

---

## Step-by-Step Usage Instructions

### The Co-Authoring Workflow

The co-authoring process has four phases. Do not skip phases.

#### Phase 1: Context Transfer

**Purpose:** Ensure you have a complete understanding of the subject before writing anything.

1. **Read the relevant template.** Based on the document type, read the corresponding template from `templates/`. Understand every section and what it expects.

2. **Read existing project context.** If the project has a CLAUDE.md, PRD, SRS, SDD, or other foundation documents, read them to understand the project's domain, goals, and constraints.

3. **Absorb the user's source material.** Read everything the user provides: notes, previous documents, code references, conversation history.

4. **Identify gaps.** Before writing, identify information that is needed but not provided. Present these as questions grouped by section:
   - "To complete Section 3 (Goals), I need: [specific questions]"
   - "Section 6 (Constraints) requires knowing: [specific questions]"

5. **Ask questions upfront.** Present all questions at once so the user can answer in a batch, rather than interrupting with one question at a time during drafting.

6. **Confirm scope.** Before proceeding to drafting, confirm:
   - Which document type and template are being used.
   - Which sections the user wants help with (all, or specific sections).
   - What quality bar applies (draft for feedback, or production-ready for review).

#### Phase 2: Draft

**Purpose:** Produce a complete first draft that the user can react to.

1. **Follow the template structure exactly.** Use the headings, sections, and table formats from the SOP template. Do not improvise a different structure.

2. **Write every section.** Even if the information for a section is sparse, write what you can and clearly mark what needs the user's input with inline questions: `[QUESTION: What is the expected monthly budget for infrastructure?]`

3. **Use the user's language.** Where the user has provided phrasing, terminology, or examples, preserve their language. The document should sound like the user, not like a generic AI.

4. **Apply measurable language.** Transform vague requirements into measurable ones. When you transform a vague statement, show both versions so the user can confirm:
   - User said: "The system should be fast."
   - Draft says: "API response time <= 200ms at p95 under normal load (100 concurrent users)."
   - `[VERIFY: Is 200ms/p95 the correct target, and is 100 concurrent users the right definition of normal load?]`

5. **Add traceability.** Where content comes from a specific source (PRD goal, user statement, existing document), note the source in parentheses or a "PRD Trace" field.

6. **Deliver the full draft.** Present the entire document, not fragments. The user needs to see how all sections fit together.

#### Phase 3: Review

**Purpose:** Incorporate the user's feedback and resolve all open questions.

1. **Present open items.** After the draft, list all unresolved questions and `[VERIFY]` markers in a summary at the end.

2. **Process feedback in batches.** When the user provides corrections or answers, apply all changes and present the updated sections (not the entire document again, unless requested).

3. **Validate cross-references.** After changes, verify that:
   - Requirement IDs referenced elsewhere still exist.
   - Section numbers in cross-references are correct.
   - Terminology changes are applied consistently throughout.

4. **Check for contradictions.** After incorporating feedback, scan the document for internal contradictions (e.g., a constraint in Section 5 that conflicts with a goal in Section 3).

5. **Iterate until clean.** The review phase ends when all `[QUESTION]` and `[VERIFY]` markers are resolved and the user confirms the document is ready for verification.

#### Phase 4: Verify

**Purpose:** Confirm the document meets all quality standards before final delivery.

1. **Run the appropriate quality checklist.** Based on the document type:
   - PRD: Verify approval criteria in Section 11 of the PRD template.
   - SRS: Run `checklists/SRS-document-checklist.md`.
   - Other: Run `checklists/documentation-quality-checklist.md`.

2. **Verify metadata.** Confirm the metadata header is complete and accurate (title, owner, author, status, version, date).

3. **Verify completeness.** Every section from the template is addressed. No section is blank or contains only placeholder text.

4. **Verify measurability.** Scan all requirements, goals, and criteria for vague language. Flag any remaining instances of "fast", "secure", "reliable", "scalable", "user-friendly" without accompanying metrics.

5. **Verify traceability.** Every requirement traces to a source. Every goal has at least one associated requirement or deliverable.

6. **Deliver the final document** with a summary of what changed since the draft and confirmation that all checklist items pass.

---

## Quality Checklist

Before delivering the final document, verify every item:

### Structure

- [ ] **Metadata header complete** -- Title, owner, author, status, version, last_updated, and purpose all populated.
- [ ] **All template sections present** -- Every section from the chosen template is in the document, even if marked "Not applicable."
- [ ] **Heading hierarchy correct** -- H1 for the document title, H2 for major sections, H3 for subsections. No skipped levels.
- [ ] **Consistent formatting** -- Tables, lists, and code blocks use consistent formatting throughout.

### Content

- [ ] **No placeholder text** -- No `[CUSTOMIZE]`, `[TODO]`, `[TBD]`, or template instructions remain in the final draft.
- [ ] **No unresolved questions** -- All `[QUESTION]` and `[VERIFY]` markers have been answered and removed.
- [ ] **Measurable language** -- All requirements, goals, and criteria include numeric targets or verifiable conditions.
- [ ] **Consistent terminology** -- Key terms are used the same way throughout the document.
- [ ] **No internal contradictions** -- Constraints do not conflict with goals. Requirements do not conflict with each other.

### Traceability

- [ ] **Sources cited** -- Every factual claim, requirement, or decision references its source.
- [ ] **Cross-references valid** -- All references to other sections, documents, or requirement IDs resolve correctly.
- [ ] **Bidirectional traceability** (for SRS) -- Every PRD goal maps to at least one SRS requirement, and every SRS requirement maps to at least one PRD goal.

### Audience

- [ ] **Appropriate depth** -- Technical depth matches the target audience. Executives get summaries; engineers get specifications.
- [ ] **User's voice preserved** -- The document sounds like it came from the user's team, not from a generic template.
- [ ] **Actionable for the reader** -- A reader can determine what to do next after reading any section.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Asking questions one at a time during drafting, creating a slow back-and-forth | Batch all questions during Phase 1 (Context Transfer). Ask everything upfront. |
| Producing generic template content instead of project-specific content | Use the user's own words and examples. If a section would be identical to the template example, it is probably not customized enough. |
| Document sounds like AI wrote it | Match the user's terminology, sentence structure, and level of formality. Read the user's source material for tone. |
| Losing track of changes across review iterations | After each review round, summarize what changed and what is still open. |
| Delivering a partial document and calling it done | Phase 2 requires a complete draft of all sections. Mark incomplete sections with specific questions rather than omitting them. |
