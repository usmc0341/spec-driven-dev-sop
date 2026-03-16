---
name: pdf
description: Use when creating, reading, merging, splitting, or filling PDF documents
---

# PDF Document Handler

## Trigger Conditions

Activate this skill when any of the following are true:

- The user requests creation of a PDF file.
- The user asks to read, parse, or extract text from an existing PDF.
- The user mentions "PDF", "portable document format", or `.pdf`.
- The user asks to merge, split, or combine PDF files.
- The user asks to fill a PDF form or extract form field data.
- The user asks to convert a document (Markdown, HTML, DOCX) to PDF.
- The user needs a print-ready, non-editable version of a document.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Source content or file | Yes | The content to convert to PDF, or the existing PDF file to read/modify. |
| Operation type | Yes | One of: create, read, merge, split, fill-form, extract-text, convert. |
| Page layout | No | Orientation (portrait/landscape), paper size (Letter/A4), margins. Defaults: portrait, Letter, 1-inch margins. |
| Brand guidelines | No | If `skills/meta/brand-guidelines/SKILL.md` exists, apply to headers, footers, and cover pages. |
| Output quality | No | Screen (72-150 DPI) or print (300 DPI). Default: print. |

---

## Output Format and Quality Expectations

### PDF Creation Standards

| Element | Standard |
|---------|----------|
| Font embedding | All fonts must be embedded in the PDF. Never rely on system fonts being available on the reader's machine. |
| Text searchability | Generated PDFs must have selectable, searchable text. No image-only pages for text content. |
| Bookmarks | Documents with multiple sections must include PDF bookmarks (outline) matching the heading hierarchy. |
| Metadata | Set PDF metadata: Title, Author, Subject, Keywords, Creator. |
| Page numbers | Footer with "Page X of Y" format, starting from 1 on the first content page. |
| Hyperlinks | Internal cross-references and external URLs must be clickable hyperlinks, not plain text. |
| File size | Optimize images before embedding. Target: under 5 MB for documents under 50 pages without heavy imagery. |
| Accessibility | Add alt text for images. Use tagged PDF structure for headings and lists when the tool supports it. |

### PDF Reading/Extraction Standards

- **Text extraction:** Preserve paragraph structure and reading order. Handle multi-column layouts by extracting left column before right column.
- **Table extraction:** Identify tables and extract as structured data (rows and columns). Present as Markdown tables or CSV.
- **Form field extraction:** List all form field names, types, and current values.
- **Metadata extraction:** Report title, author, creation date, page count, and PDF version.

### PDF Merge/Split Standards

- **Merge:** Concatenate PDFs in the specified order. Update the page count and bookmarks. Preserve all hyperlinks and form fields from source documents.
- **Split:** Extract specified page ranges into new PDF files. Preserve formatting, hyperlinks, and bookmarks within the extracted range.
- **Page numbering:** After merge or split, update page numbers if footer pagination is present (note: this requires rewriting footers, which may not always be feasible with basic tools).

### Form Filling Standards

- **Field mapping:** Match input data to form fields by field name. Report any unmatched input fields or empty required fields.
- **Data types:** Format values according to field type: dates as the form specifies, numbers with correct decimal places, checkboxes as boolean.
- **Flatten option:** Offer to flatten the form after filling (making fields non-editable) for final distribution. Preserve an unfilled copy as backup.

---

## Step-by-Step Usage Instructions

### Creating a PDF from Content

1. **Determine source format.** The content may come from:
   - Markdown (most common) -- convert via HTML intermediate or use a direct Markdown-to-PDF tool.
   - HTML -- render to PDF preserving CSS styling.
   - Plain text -- apply basic formatting (font, margins, headers).
   - Existing DOCX -- convert using LibreOffice headless or Pandoc.

2. **Apply page layout.** Set paper size, orientation, and margins before rendering content.

3. **Add structural elements:**
   - Cover page (if the document warrants one)
   - Table of contents with page numbers
   - Headers and footers
   - Page numbers

4. **Embed fonts.** Verify all fonts used are embedded. For maximum compatibility, use standard fonts (Helvetica/Arial, Times/Times New Roman, Courier) or embed custom fonts explicitly.

5. **Add bookmarks.** Create a PDF outline entry for each Heading 1 and Heading 2 in the document.

6. **Set metadata.** Populate Title, Author, Subject, Keywords, and Creator fields.

7. **Optimize file size.** Compress images to the target DPI. Remove duplicate objects. Linearize for fast web view if the PDF will be served online.

8. **Verify output.** Run through the quality checklist.

### Reading/Extracting from a PDF

1. **Open and parse the PDF.** Use `PyPDF2`, `pdfplumber`, or `pymupdf` (fitz) depending on the complexity of the content.

2. **Extract text.** For each page, extract text preserving reading order. For multi-column layouts, use `pdfplumber`'s layout analysis to maintain correct column ordering.

3. **Extract tables.** Use `pdfplumber` or `camelot` for table detection and extraction. Present each table with its page number and a Markdown representation.

4. **Extract images.** If requested, extract embedded images with their page number and position.

5. **Report metadata.** Output the PDF's title, author, creation date, modification date, page count, and whether the PDF is encrypted or has restrictions.

### Merging PDFs

1. **Read all source PDFs.** Verify each file is a valid PDF and note page counts.
2. **Determine order.** Use the order specified by the user. If unspecified, use alphabetical filename order.
3. **Concatenate.** Append pages from each source in order.
4. **Rebuild bookmarks.** If source PDFs have bookmarks, merge them into a single outline with each source's bookmarks nested under a top-level entry named after the source file.
5. **Update metadata.** Set the merged PDF's title and creation date.

### Splitting a PDF

1. **Parse page specification.** Accept page ranges in these formats: `1-5`, `1,3,5`, `1-5,8-10`, or "every N pages".
2. **Extract pages.** Create a new PDF for each specified range.
3. **Preserve structure.** Maintain hyperlinks, annotations, and formatting within the extracted pages.
4. **Name output files.** Use a descriptive naming pattern: `{original_name}_pages_{start}-{end}.pdf`.

### Filling a PDF Form

1. **List form fields.** Extract and display all fillable fields with their names, types, and current values.
2. **Map input data.** Match the user's data to field names. Report any mismatches.
3. **Fill fields.** Populate each field with the correct value and data type.
4. **Optional: flatten.** If the user wants a non-editable final version, flatten the form fields into static content.
5. **Verify.** Open the filled PDF and confirm all fields display correctly.

---

## Technical Implementation Notes

- **Creation from Markdown:** Use `weasyprint` (HTML/CSS to PDF) or `pandoc` with LaTeX backend for high-quality typesetting. `weasyprint` is preferred for web-style layouts; `pandoc`+LaTeX is preferred for academic or formal documents.
- **Reading:** `pdfplumber` for text and table extraction with layout awareness. `PyPDF2` or `pypdf` for simple text extraction and metadata. `pymupdf` (fitz) for high-performance extraction and image handling.
- **Merging/Splitting:** `pypdf` (successor to PyPDF2) for reliable merge and split operations.
- **Form filling:** `pypdf` for basic form filling. `pdftk` (command-line) for complex forms with JavaScript or XFA forms.
- **Conversion from DOCX:** `libreoffice --headless --convert-to pdf` for faithful conversion preserving Word formatting.

---

## Quality Checklist

Before delivering any PDF output, verify every item:

- [ ] **Text is selectable and searchable** -- Not an image-only PDF. Text can be copied from the document.
- [ ] **Fonts are embedded** -- Document renders correctly on any system regardless of installed fonts.
- [ ] **Bookmarks present** (for multi-section documents) -- PDF outline matches the heading structure.
- [ ] **Page numbers correct** -- "Page X of Y" format, sequential, starting from the correct page.
- [ ] **Hyperlinks functional** -- Internal cross-references and external URLs are clickable.
- [ ] **Metadata populated** -- Title, Author, Subject, and Keywords are set in document properties.
- [ ] **Images not degraded** -- Images are clear at the target resolution (300 DPI for print, 150 DPI for screen).
- [ ] **File size reasonable** -- Under 5 MB for text-heavy documents under 50 pages. Under 20 MB for image-heavy documents.
- [ ] **No content truncation** -- All pages render completely. No text cut off at page boundaries.
- [ ] **Headers and footers consistent** -- Present on every page (or consistently excluded from title/cover pages).
- [ ] **Form fields functional** (for fillable PDFs) -- All fields accept input, validation works, tab order is logical.
- [ ] **Accessibility basics met** -- Images have alt text where the tool supports it. Reading order is logical.
- [ ] **No placeholder text remaining** -- All `[CUSTOMIZE]`, `[TODO]`, or sample text replaced.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Text renders as squares or garbled characters | Fonts are not embedded. Always embed fonts or use standard PDF fonts. |
| Tables break across pages awkwardly | Use "keep together" settings in the source. For HTML-to-PDF, use `page-break-inside: avoid` on table rows. |
| Merged PDF has duplicated page numbers | Source PDFs had their own page numbers in footers. After merge, either remove source footers or accept that numbering will be per-section. |
| Form fields disappear after flattening | This is expected -- flattening converts fields to static content. Always keep an unflattened copy. |
| Scanned PDF has no searchable text | The source is an image-based PDF. Run OCR (e.g., `ocrmypdf`) to add a text layer before extraction. |
| File size is very large | Images were embedded at original resolution. Downsample images to the target DPI before embedding. |
