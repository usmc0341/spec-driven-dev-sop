---
name: docx
description: Use when creating, reading, or editing .docx Word documents
---

# DOCX Document Generator

## Trigger Conditions

Activate this skill when any of the following are true:

- The user requests creation of a `.docx` file.
- The user asks to read, parse, or extract content from an existing `.docx` file.
- The user asks to edit, update, or modify an existing `.docx` document.
- The user mentions "Word document", "Word file", or ".docx" in their request.
- The user asks for a document that would naturally be delivered as a Word file (formal report, proposal, letter, policy document, contract, manual).
- A downstream workflow requires a `.docx` output (e.g., a generated SRS or PRD needs to be delivered as a Word document for stakeholder review).

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Content source | Yes | The text, data, or Markdown source to convert into the document. This may come from a template, a conversation, or an existing file. |
| Document purpose | Yes | What the document is for (report, proposal, specification, letter, manual). This determines heading structure and formatting conventions. |
| Brand guidelines | No | If the organization has a `skills/meta/brand-guidelines/SKILL.md`, read it first and apply colors, fonts, and logo placement. If no brand guidelines exist, use professional defaults. |
| Template reference | No | If an existing `.docx` template or style reference is provided, match its formatting. |
| Page layout | No | Orientation (portrait/landscape), margins, paper size. Defaults: portrait, 1-inch margins, US Letter. |
| Target audience | No | Determines formality level and technical depth. Defaults to professional/executive. |

---

## Output Format and Quality Expectations

### Document Structure

Every generated `.docx` must include the following structural elements unless explicitly excluded by the user:

1. **Title page** -- Document title, subtitle (if applicable), author, date, version, and organization name. Centered vertically on the page.
2. **Table of Contents** -- Auto-generated from heading styles. Placed on its own page after the title page. TOC must use Word's built-in TOC field so it can be updated by the recipient.
3. **Headers and footers** -- Header: document title (left-aligned) and organization name (right-aligned). Footer: page number (centered) in "Page X of Y" format.
4. **Body content** -- Organized under a clear heading hierarchy (Heading 1 for major sections, Heading 2 for subsections, Heading 3 for sub-subsections). Never skip heading levels.
5. **Page numbers** -- Starting from 1 on the first page after the title page. Title page has no page number.

### Formatting Standards

| Element | Standard |
|---------|----------|
| Body font | 11pt Calibri (or organization brand font if specified) |
| Heading 1 | 16pt, bold, 18pt space before, 6pt space after |
| Heading 2 | 14pt, bold, 12pt space before, 4pt space after |
| Heading 3 | 12pt, bold, 10pt space before, 2pt space after |
| Line spacing | 1.15 for body text, 1.0 for tables and lists |
| Paragraph spacing | 6pt after each paragraph |
| Margins | 1 inch (2.54 cm) all sides unless specified otherwise |
| Tables | Use Word table styles with alternating row shading. Header row bold with darker background. All cells have 0.05-inch padding. |
| Lists | Use Word's built-in list styles. Numbered lists for sequential steps, bullet lists for unordered items. Consistent indentation at 0.25-inch increments. |
| Images/figures | Centered, with a caption below using the Caption style. Numbered sequentially (Figure 1, Figure 2). |
| Code blocks | Use Consolas or Courier New at 10pt with light gray background shading. |

### Quality Bar

- The document must open correctly in Microsoft Word, Google Docs, and LibreOffice Writer without formatting corruption.
- All headings must use Word's built-in heading styles (not manual bold formatting) so the TOC auto-populates.
- No orphaned headings (a heading at the bottom of a page with content starting on the next page). Use "Keep with next" paragraph formatting on all headings.
- No widowed lines (single line of a paragraph isolated at the top or bottom of a page).
- Every table must have a header row marked as "Repeat as header row" for multi-page tables.
- Consistent use of styles throughout -- no mixed manual formatting and style-based formatting.

---

## Step-by-Step Usage Instructions

### Creating a New Document

1. **Determine document type.** Ask the user (or infer from context) what kind of document is needed: report, proposal, specification, letter, manual, or other.

2. **Check for brand guidelines.** If `skills/meta/brand-guidelines/SKILL.md` exists in the project or SOP repo, read it and extract colors, fonts, and logo requirements. Apply these to the document template.

3. **Build the document structure.** Create the heading outline first:
   - Title page with metadata
   - Table of Contents placeholder
   - Major section headings (Heading 1)
   - Subsection headings (Heading 2, Heading 3)

4. **Populate content.** Write the body content under each heading. Follow these rules:
   - Lead each section with a one-sentence summary of what it covers.
   - Use tables for structured data (comparisons, requirements, inventories).
   - Use numbered lists for sequential processes.
   - Use bullet lists for non-sequential items.
   - Keep paragraphs to 3-5 sentences maximum.

5. **Apply formatting.** Ensure all elements use the correct styles from the Formatting Standards table above.

6. **Generate the file.** Use the `python-docx` library (or equivalent) to produce the `.docx` file. Set document properties (title, author, subject, keywords) in the file metadata.

7. **Verify output.** Run through the quality checklist below before delivering.

### Reading an Existing Document

1. **Parse the document.** Extract all text content preserving the heading hierarchy.
2. **Identify structure.** Map headings to an outline. Identify tables, lists, images, and embedded objects.
3. **Present content.** Display the extracted content in Markdown format with heading levels preserved. For tables, render as Markdown tables.

### Editing an Existing Document

1. **Read the document first.** Parse and understand the existing structure and styles.
2. **Preserve existing styles.** When adding or modifying content, match the document's existing style definitions rather than applying new ones.
3. **Track changes.** If the user requests tracked changes, use the `python-docx` revision tracking features (or note that manual review in Word is needed for complex tracked changes).
4. **Verify structure.** After edits, confirm the TOC still reflects the heading structure and page numbers are correct.

---

## Technical Implementation Notes

- **Primary library:** `python-docx` for Python-based generation. If unavailable, use Pandoc to convert from Markdown to `.docx` with a reference template.
- **TOC generation:** `python-docx` does not natively generate a rendered TOC. Insert a TOC field code and instruct the user to update the TOC on first open (Ctrl+A, F9 in Word). Alternatively, use a post-processing step with `python-docx-template` or LibreOffice headless mode.
- **Images:** Embed images directly in the document (do not link externally). Use EMU (English Metric Units) for precise sizing.
- **Cross-references:** Use bookmark and field code patterns for cross-references to figures, tables, and sections.

---

## Quality Checklist

Before delivering any `.docx` output, verify every item:

- [ ] **Title page present** -- Contains document title, author, date, and version at minimum.
- [ ] **Table of Contents present** -- Uses Word's built-in TOC field. Reflects all Heading 1, 2, and 3 entries.
- [ ] **Heading hierarchy correct** -- No skipped levels (e.g., no Heading 1 followed directly by Heading 3).
- [ ] **All headings use Word styles** -- Built-in Heading 1/2/3 styles, not manual bold formatting.
- [ ] **Page numbers present** -- "Page X of Y" format in footer, starting after title page.
- [ ] **Headers and footers populated** -- Document title and organization name in header (or as appropriate for document type).
- [ ] **Consistent formatting** -- Single font family throughout body text. Consistent spacing. No mixed manual and style-based formatting.
- [ ] **Tables formatted correctly** -- Header row bold with background color. Alternating row shading. Cell padding consistent. Multi-page tables have repeating header rows.
- [ ] **No orphaned headings** -- Every heading has at least two lines of content below it on the same page.
- [ ] **No placeholder text remaining** -- All `[CUSTOMIZE]`, `[TODO]`, or `Lorem ipsum` text has been replaced with actual content.
- [ ] **Document metadata set** -- Title, author, subject, and keywords populated in file properties.
- [ ] **File opens correctly** -- Verified that the `.docx` file opens without errors in Word (or tested with `python-docx` validation).

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| TOC shows "Error! No table of contents entries found" | All headings must use built-in Heading styles, not manual formatting. |
| Formatting looks different in Google Docs vs Word | Stick to standard fonts (Calibri, Arial, Times New Roman) that are available on all platforms. |
| Tables break across pages poorly | Set "Allow row to break across pages" to False for rows that should stay together. Set header row to repeat. |
| Images appear at wrong size | Always set explicit width and height in EMU. Do not rely on auto-sizing. |
| Page numbers are wrong after title page | Use a section break between the title page and body content. Start page numbering at 1 in the second section. |
