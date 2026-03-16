---
name: pptx
description: Use when creating or editing .pptx PowerPoint presentations or slide decks
---

# PPTX Presentation Generator

## Trigger Conditions

Activate this skill when any of the following are true:

- The user requests creation of a `.pptx` file.
- The user mentions "slides", "deck", "presentation", or "PowerPoint".
- The user asks to present information visually for a meeting, review, or stakeholder briefing.
- The user asks for a "pitch deck", "status update deck", "architecture presentation", or "training slides".
- A workflow requires packaging information for an audience that expects slides (executive reviews, sprint demos, onboarding sessions).

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Content or topic | Yes | The information to be presented. May be raw text, bullet points, a document to summarize, or a conversation to distill. |
| Audience | Yes | Who will view the presentation: executives, engineers, clients, general public. Determines depth and jargon level. |
| Slide count guidance | No | Approximate number of slides. Default: 10-15 for a standard presentation. |
| Brand guidelines | No | If `skills/meta/brand-guidelines/SKILL.md` exists, read and apply it. Otherwise use professional defaults. |
| Template file | No | An existing `.pptx` to use as a style template. If provided, match its slide master, fonts, and color scheme. |
| Presentation duration | No | Target length in minutes. Helps calibrate content density. Rule of thumb: 1-2 minutes per slide for spoken presentations. |

---

## Output Format and Quality Expectations

### Slide Structure

Every presentation must follow this structural pattern:

1. **Title Slide** -- Presentation title, subtitle, presenter name, date. Clean and uncluttered.
2. **Agenda/Overview Slide** -- 3-5 bullet points previewing the presentation sections. Audiences orient better when they know the structure.
3. **Content Slides** -- One key message per slide. Support the message with visuals, data, or concise bullets.
4. **Summary/Key Takeaways Slide** -- 3-5 bullet points recapping the most important messages.
5. **Next Steps / Call to Action Slide** -- What the audience should do after the presentation. Specific, assigned, and time-bound where applicable.
6. **Appendix Slides** (optional) -- Detailed data, backup calculations, or reference material. Placed after the "Thank You" slide.

### Slide Design Principles

| Principle | Rule |
|-----------|------|
| One message per slide | Each slide answers one question or makes one point. If you need "and" in the slide title, it is two slides. |
| 6x6 maximum | No more than 6 bullet points per slide, no more than 6 words per bullet. If more text is needed, move it to speaker notes. |
| Visual hierarchy | Slide title is the most prominent element. Supporting data/text is secondary. Source citations are smallest. |
| Consistent layout | Use the same slide layout for similar content types throughout the deck. Do not mix layouts arbitrarily. |
| White space | At least 20% of every slide should be empty space. Crowded slides lose the audience. |
| Font sizes | Title: 28-36pt. Body text: 18-24pt. Footnotes/sources: 10-12pt. Nothing below 10pt. |
| Color usage | Maximum 3-4 colors from the brand palette. Use color to direct attention, not decorate. One accent color for emphasis. |
| Data visualization | Prefer charts over tables. Prefer simple charts (bar, line) over complex ones (3D, stacked). Always label axes and include a title. |

### Speaker Notes

Every content slide must include speaker notes that contain:

- **Talking points:** 3-5 sentences the presenter should say when this slide is displayed. Written in natural speech, not bullet points.
- **Transition cue:** One sentence that bridges from this slide to the next ("Now that we've covered X, let's look at Y...").
- **Backup details:** Any data, context, or explanations that support the slide content but don't belong on the slide itself.
- **Anticipated questions:** 1-2 questions the audience might ask at this point, with prepared answers.

### Formatting Standards

| Element | Standard |
|---------|----------|
| Title font | 28-36pt, bold, brand primary color (or dark gray #333333 if no brand) |
| Body font | 18-24pt, regular weight, dark text on light background |
| Font family | Calibri, Segoe UI, or brand font. One font family for the entire deck. |
| Background | White or very light neutral. Dark backgrounds only for emphasis slides (title, section dividers). |
| Charts | Minimal gridlines, direct labels preferred over legends, consistent color coding across all charts. |
| Icons | Use simple, flat icons from a consistent set. No clip art. No 3D effects. |
| Animations | None by default. Animations should only be used when they serve a communication purpose (progressive reveal of a complex diagram). Never decorative transitions. |

---

## Step-by-Step Usage Instructions

### Creating a New Presentation

1. **Clarify the ask.** Determine: Who is the audience? What is the one thing they should remember after the presentation? How long is the speaking slot?

2. **Check for brand guidelines.** If `skills/meta/brand-guidelines/SKILL.md` exists, read it and extract the color palette, font selections, and logo usage rules.

3. **Outline the narrative.** Before creating any slides, write a 3-5 sentence narrative arc:
   - What is the situation/context?
   - What is the problem or opportunity?
   - What is the proposed approach?
   - What evidence supports it?
   - What should the audience do next?

4. **Draft the slide outline.** List each slide with its title and key message (one sentence). Validate the outline covers the narrative arc before proceeding.

5. **Build each slide.** For each slide in the outline:
   - Write the title as a complete assertion ("Revenue grew 23% in Q3") rather than a topic label ("Q3 Revenue").
   - Add the minimum visual content needed to support the assertion.
   - Write speaker notes following the speaker notes format above.

6. **Apply consistent formatting.** Use the slide master for layout consistency. Verify all slides use the same fonts, colors, and spacing.

7. **Generate the file.** Use `python-pptx` or equivalent to produce the `.pptx` file.

8. **Verify output.** Run through the quality checklist below.

### Editing an Existing Presentation

1. **Read the existing file first.** Parse the slide master, layouts, and content to understand the current style.
2. **Preserve the slide master.** Do not override the existing slide master or theme unless explicitly asked to restyle the entire deck.
3. **Match existing patterns.** If existing slides use a specific layout for data, use the same layout for new data slides.
4. **Update speaker notes.** If content changes, update the corresponding speaker notes to stay in sync.

---

## Technical Implementation Notes

- **Primary library:** `python-pptx` for Python-based generation.
- **Slide masters:** When a template `.pptx` is provided, load it and use its slide layouts. When no template is provided, create a clean slide master with the brand colors and fonts.
- **Charts:** Use `python-pptx`'s chart support for native PowerPoint charts (editable by the recipient). Do not embed chart images unless the chart type is not supported.
- **Images:** Embed all images directly. Use PNG for diagrams and screenshots, JPEG for photographs. Set explicit dimensions to prevent distortion.
- **Placeholders:** Use slide layout placeholders for title, subtitle, and body content so the recipient can easily edit.

---

## Quality Checklist

Before delivering any `.pptx` output, verify every item:

- [ ] **Title slide present** -- Contains presentation title, presenter name, and date.
- [ ] **Agenda slide present** -- Lists 3-5 sections that match the actual slide content.
- [ ] **One message per slide** -- No slide tries to convey more than one key point.
- [ ] **6x6 rule followed** -- No slide has more than 6 bullets or more than 6 words per bullet (excluding speaker notes).
- [ ] **Speaker notes on every content slide** -- Each has talking points, transition cue, and at least one anticipated question.
- [ ] **Consistent fonts** -- One font family used throughout. No mixed fonts within a slide.
- [ ] **Consistent colors** -- Maximum 3-4 colors from the palette. Accent color used consistently for emphasis.
- [ ] **Font sizes readable** -- Nothing below 18pt in body content, nothing below 10pt anywhere.
- [ ] **Charts labeled** -- Every chart has a title, labeled axes, and a source citation if the data is external.
- [ ] **No decorative animations** -- Animations used only for functional purposes (progressive reveal), or none at all.
- [ ] **Summary slide present** -- Recaps 3-5 key takeaways.
- [ ] **Next steps slide present** -- Specific actions with owners and dates where applicable.
- [ ] **File opens correctly** -- Verified the `.pptx` opens without errors in PowerPoint (or validated with `python-pptx`).
- [ ] **No placeholder text remaining** -- All `[CUSTOMIZE]`, `[TODO]`, or sample text replaced with actual content.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| "Wall of text" slides that nobody reads | Move detail to speaker notes. Slides are visual aids, not documents. |
| Inconsistent formatting between slides | Use the slide master and layouts. Never manually position elements. |
| Charts that are too complex to read at presentation distance | Simplify. If the audience cannot understand the chart in 5 seconds, it needs redesign. |
| Missing speaker notes | Always write notes during slide creation, not as an afterthought. Notes are harder to write once you forget why you designed the slide a certain way. |
| Deck is too long for the time slot | Rule of thumb: 1-2 minutes per slide. A 30-minute slot should have 15-20 content slides maximum, including Q&A buffer. |
