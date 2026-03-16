---
title: "Skill Effectiveness Log"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Track the real-world effectiveness of Claude Code skills across different
  task types. Use this log to make informed decisions about when to use a skill,
  when to add supplemental prompts, and when a skill needs to be updated.
  Updated after every significant skill usage.
---

# Skill Effectiveness Log

> **Audience:** Engineers using Claude Code skills in the spec-driven development
> workflow.
>
> **How to use this log:**
> - Before using a skill, check its reliability rating and notes.
> - If reliability is Medium or Low, apply the "Recommended Prompt Additions" before invoking the skill.
> - After using a skill, update this log with your experience.

---

## Effectiveness Summary Table

| Skill Name | Task Type | Reliability | Notes | Last Validated | Recommended Prompt Additions |
|------------|-----------|-------------|-------|----------------|------------------------------|
| `docx` | Generate Word documents from specs or templates | **High** | Produces well-structured .docx files with correct heading hierarchy, tables, and formatting. Handles documents up to ~30 pages reliably. Occasionally loses custom styles on nested lists. | [CUSTOMIZE] YYYY-MM-DD | Add: "Use Heading 1 for top-level sections, Heading 2 for subsections. Number all headings. Use a standard table style for all tables." |
| `pptx` | Generate PowerPoint presentations from outlines or content briefs | **Medium** | Produces functional slide decks with correct content distribution. Slide layout choices are inconsistent — sometimes puts too much text on one slide. Image placement is not supported. Speaker notes quality varies. | [CUSTOMIZE] YYYY-MM-DD | Add: "Maximum 6 bullet points per slide, maximum 8 words per bullet. Include speaker notes for every slide with at least 2 sentences of talking points. Use the Title and Content layout for content slides, Title Only for section dividers." |
| `xlsx` | Generate Excel spreadsheets with data, formulas, and formatting | **Medium** | Produces correct data and basic formulas. Cell formatting (number formats, conditional formatting) requires explicit instructions. Pivot table generation is unreliable. Charts are not supported. | [CUSTOMIZE] YYYY-MM-DD | Add: "Format currency columns as $#,##0.00. Format percentage columns as 0.0%. Bold all header rows. Freeze the top row. Auto-fit column widths. Include a SUM formula in the totals row for every numeric column." |
| `pdf` | Generate or transform PDF documents | **Medium** | Works well for converting markdown or structured content to PDF. Table of contents generation is reliable. Complex layouts (multi-column, sidebars) are inconsistent. Embedded images require explicit dimensions. | [CUSTOMIZE] YYYY-MM-DD | Add: "Include a table of contents on page 2. Use 1-inch margins. Font: 11pt for body text, 14pt bold for headings. Include page numbers in the footer, right-aligned. Format: 'Page X of Y'." |
| `frontend-design` | Generate UI components, layouts, and design system elements | **Medium** | Produces functional components with correct structure. Accessibility (ARIA labels, keyboard navigation) is often incomplete unless explicitly requested. Responsive behavior needs explicit breakpoint instructions. State management integration varies by framework. | [CUSTOMIZE] YYYY-MM-DD | Add: "Every interactive element must have an aria-label. Include keyboard event handlers for all clickable elements. Define responsive behavior for 3 breakpoints: mobile (<768px), tablet (768-1024px), desktop (>1024px). Include loading and error states for every component that fetches data." |
| `threat-modeler` | Generate threat models using STRIDE or other frameworks | **High** | Produces thorough threat models with correct STRIDE categorization. Data flow diagrams are well-structured. Mitigation recommendations are actionable. Occasionally misses trust boundary transitions for complex architectures. | [CUSTOMIZE] YYYY-MM-DD | Add: "Explicitly list every trust boundary crossing in the system. For each threat, rate likelihood (H/M/L) and impact (H/M/L). For each mitigation, specify whether it is preventive, detective, or corrective. Include a risk matrix summary at the end." |
| `doc-coauthoring` | Collaborative document drafting with structured review cycles | **Medium** | Good at producing initial drafts that follow provided outlines. Revision handling (incorporating feedback into a new draft) is reliable for specific, actionable feedback. Struggles when feedback is vague ("make it better"). Tone consistency across long documents can drift. | [CUSTOMIZE] YYYY-MM-DD | Add: "Maintain a consistent [formal/technical/conversational] tone throughout. When incorporating feedback, show what changed between drafts using bold text for new content. If feedback is ambiguous, list your interpretation and ask for confirmation before revising." |

---

## Detailed Skill Notes

### docx

**Strengths:**
- Heading hierarchy (H1-H4) is consistently correct.
- Tables are well-formatted with proper header rows.
- Metadata properties (title, author, subject) are set when instructed.
- Numbered and bulleted lists are rendered correctly.
- Cross-references within the document work when formatted as relative links.

**Known Issues:**
- Custom styles from a provided template (.dotx) are sometimes ignored; Claude Code falls back to default Word styles.
- Nested lists (3+ levels deep) occasionally lose their indentation or numbering format.
- Table of contents generation works but requires the user to "Update Field" in Word to populate page numbers.
- Headers and footers with dynamic content (page numbers, dates) require explicit formatting instructions.

**Workarounds:**
- For custom styles, provide the exact style name from the template: "Apply style 'CompanyHeading1' to all top-level headings."
- For complex nested lists, provide the exact indentation and numbering format you want.
- For table of contents, add the instruction: "Include a placeholder TOC on page 2 and note that the user must right-click and 'Update Field' after opening."

---

### pptx

**Strengths:**
- Content distribution across slides is generally logical (one key idea per slide).
- Title slides and section divider slides are formatted correctly.
- Bullet point content is concise when given word limits.
- Speaker notes are included when requested.

**Known Issues:**
- Slide layout selection is inconsistent. Sometimes uses "Blank" when "Title and Content" would be better.
- Text overflow (too much content for the slide) is not detected; text just shrinks to unreadable sizes.
- Image insertion is not supported — generates placeholder text where images should go.
- Animations and transitions are not supported.
- Color scheme defaults to a generic theme; custom brand colors require explicit hex code instructions.

**Workarounds:**
- Always specify the maximum bullet points and words per bullet.
- For brand colors, provide hex codes: "Use #1A73E8 for titles, #202124 for body text, #F8F9FA for slide backgrounds."
- For image placeholders, instruct: "Where an image is needed, insert a text box with a yellow background containing '[IMAGE: description of what goes here]'."

---

### xlsx

**Strengths:**
- Data population in rows and columns is accurate.
- Basic formulas (SUM, AVERAGE, COUNT, IF) are correct.
- Named ranges are created when requested.
- Multiple worksheets with cross-sheet references work reliably.

**Known Issues:**
- Conditional formatting requires very explicit instructions (which cells, what condition, what format).
- Pivot tables are unreliable — field placement and aggregation often do not match the request.
- Charts are not supported.
- Cell protection and sheet protection are not consistently applied.
- Date formatting varies by locale and requires explicit format strings.

**Workarounds:**
- For conditional formatting, specify exactly: "Apply green fill (#C6EFCE) to cells B2:B100 where value > 0. Apply red fill (#FFC7CE) where value < 0."
- Instead of pivot tables, create a summary worksheet with formulas that aggregate the data.
- For dates, specify the format: "Format all date columns as YYYY-MM-DD."

---

### frontend-design

**Strengths:**
- Component structure follows framework conventions (React functional components, Vue SFCs).
- Prop interfaces/types are well-defined.
- CSS/styling follows the specified approach (Tailwind, CSS modules, styled-components).
- Form handling with validation is well-implemented when validation rules are specified.

**Known Issues:**
- Accessibility is often superficial (alt text on images) rather than comprehensive (ARIA labels, keyboard navigation, screen reader announcements).
- Responsive design is desktop-first unless explicitly instructed to be mobile-first.
- Animation and transition implementations vary in quality.
- State management integration (Redux, Zustand, Context) sometimes introduces unnecessary complexity.
- Error boundaries and error states are omitted unless requested.

**Workarounds:**
- Include an explicit accessibility checklist in the prompt.
- Specify the responsive approach: "Mobile-first. Define base styles for <768px, then add @media (min-width: 768px) and @media (min-width: 1024px) overrides."
- Always request loading, error, and empty states explicitly.

---

### threat-modeler

**Strengths:**
- STRIDE categorization is accurate and thorough.
- Data flow diagrams clearly show actors, processes, data stores, and data flows.
- Trust boundaries are identified correctly for standard architectures (web app + API + DB).
- Mitigation recommendations reference specific security controls (input validation, encryption, rate limiting).
- Severity ratings are consistent and reasonable.

**Known Issues:**
- For complex architectures (microservices with 10+ services), some inter-service trust boundary crossings may be missed.
- Third-party integration threats are sometimes underweighted.
- Compliance-specific threats (HIPAA, PCI-DSS, GDPR) are generic unless the specific standard is referenced in the prompt.
- Attack tree generation is less reliable than STRIDE-based analysis.

**Workarounds:**
- For complex architectures, break the threat model into domains: "Model threats for the authentication subsystem only."
- For compliance: "Include threats specific to [PCI-DSS / HIPAA / GDPR] requirements. Reference specific control requirements (e.g., PCI-DSS Requirement 3.4 for encryption of stored cardholder data)."

---

### doc-coauthoring

**Strengths:**
- Follows provided outlines precisely.
- Maintains consistent technical depth when given a quality bar.
- Incorporates specific, actionable feedback accurately in revision cycles.
- Produces good executive summaries when given the detailed content.

**Known Issues:**
- Tone can drift over long documents (formal at the start, casual by section 8).
- Vague feedback ("make the security section more robust") produces unpredictable changes.
- Version tracking between drafts is not automated — changes are not highlighted unless instructed.
- Audience calibration (writing for executives vs. engineers) sometimes wavers in the middle of a document.

**Workarounds:**
- Restate the tone and audience at the beginning of each revision prompt: "This document is for a technical audience (senior engineers). Maintain a formal, precise tone throughout."
- Give specific feedback: "In section 3.2, add a paragraph explaining how the retry mechanism handles partial failures" instead of "expand section 3.2."
- For change tracking, instruct: "Bold all text that is new or changed from the previous draft."

---

## Update Instructions

### After Using a Skill

1. Update the "Last Validated" date in the summary table.
2. If the skill behaved differently from what this log describes, update the Notes column and the detailed section.
3. If you discovered a new workaround, add it to the skill's "Workarounds" subsection.
4. If reliability changed based on your experience, update the rating with a brief justification.

### Reliability Rating Criteria

| Rating | Definition |
|--------|-----------|
| **High** | Produces correct, usable output 90%+ of the time with standard prompts. Rarely needs corrections beyond minor adjustments. |
| **Medium** | Produces correct output 60-90% of the time. Requires supplemental prompt instructions (listed in "Recommended Prompt Additions") for consistent results. Occasional manual corrections needed. |
| **Low** | Produces correct output < 60% of the time. Requires significant prompt engineering or manual post-processing. Consider whether the skill provides enough value over manual creation. |

### When to Update Reliability Ratings

- After 3+ uses with consistent results that differ from the current rating.
- After a skill is updated (re-evaluate with fresh testing).
- After a Claude Code model version change (skills may perform differently).

### When to Propose Skill Updates

File a skill update request when:
- The "Recommended Prompt Additions" section has grown to more than 5 items (the additions should be baked into the skill).
- A known issue has existed for 3+ months with no improvement.
- A new capability is available that the skill does not leverage.

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version with starter entries |
