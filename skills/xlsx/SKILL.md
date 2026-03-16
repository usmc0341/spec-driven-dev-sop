---
name: xlsx
description: Use when creating, reading, or editing .xlsx Excel spreadsheets or .csv files
---

# XLSX Spreadsheet Generator

## Trigger Conditions

Activate this skill when any of the following are true:

- The user requests creation of an `.xlsx` or `.csv` file.
- The user mentions "spreadsheet", "Excel", "workbook", or "worksheet".
- The user asks to manipulate tabular data (sorting, filtering, pivoting, aggregating).
- The user needs a data export, report, tracker, or matrix delivered as a spreadsheet.
- The user asks to parse, read, or extract data from an existing `.xlsx` or `.csv` file.
- A workflow produces structured data that naturally belongs in a spreadsheet (budget trackers, requirement matrices, test result summaries, inventory lists).

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Data source | Yes | The data to populate the spreadsheet. May be a table in Markdown, JSON, CSV, database query results, or conversational description of the data structure. |
| Purpose | Yes | What the spreadsheet will be used for: tracking, reporting, calculation, data entry, export. Determines formatting and validation rules. |
| Column definitions | No | Explicit column names, data types, and any validation constraints. If not provided, infer from the data. |
| Formula requirements | No | Any calculations, aggregations, or derived columns needed. |
| Sheet structure | No | Number and names of worksheets. Defaults to a single sheet with a descriptive name. |
| Brand guidelines | No | If `skills/meta/brand-guidelines/SKILL.md` exists, apply header colors and fonts. |

---

## Output Format and Quality Expectations

### Workbook Structure

| Element | Standard |
|---------|----------|
| Sheet names | Descriptive, max 31 characters, no special characters (`/`, `\`, `*`, `?`, `[`, `]`). Use PascalCase or Title Case. |
| Header row | Row 1 is always the header row. Bold, background color (brand primary or #4472C4), white text, frozen pane below. |
| Data types | Set explicitly per column: text, number, date (ISO 8601 display format), currency, percentage. Never store numbers as text. |
| Column widths | Auto-fit to content with a minimum of 10 characters and a maximum of 50 characters. |
| Number formatting | Integers: no decimal places with thousands separator (1,234). Currency: 2 decimal places with currency symbol ($1,234.56). Percentages: 1 decimal place (12.3%). Dates: YYYY-MM-DD. |
| Alignment | Text: left-aligned. Numbers: right-aligned. Dates: center-aligned. Headers: center-aligned. |

### Data Integrity Rules

- **No merged cells in data regions.** Merged cells break sorting, filtering, and pivot tables. Use merged cells only in title/summary regions that are clearly separated from data.
- **No blank rows or columns within data.** Blank rows break auto-detection of data ranges. If visual separation is needed, use borders or background color, not empty rows.
- **Consistent data types per column.** A column that contains dates must have dates in every row (or be explicitly empty). Mixed types (some dates, some text) break formulas and sorting.
- **Named ranges for formula references.** If formulas reference specific data areas, use named ranges rather than hard-coded cell references like `A1:Z500`.

### Formula Standards

- **Use structured references** when working with Excel Tables (e.g., `=SUM(Table1[Amount])` not `=SUM(C2:C100)`).
- **No hardcoded constants in formulas.** Place constants in labeled cells and reference those cells. This makes the spreadsheet auditable.
- **Error handling in formulas.** Wrap formulas that may produce errors with `IFERROR()` and provide a meaningful fallback (empty string or "N/A"), not just 0.
- **Summary rows below data.** Totals, averages, and other aggregations go below the data range, separated by one empty row, clearly labeled.

### Formatting for Reports

When the spreadsheet serves as a report (not a raw data export):

- **Title block:** Rows 1-3 for report title, date, and description. Merged across the full width of the data. Larger font (14-16pt) for the title.
- **Section headers:** Use bold text with a colored background to separate logical sections within a sheet.
- **Conditional formatting:** Apply to highlight outliers, overdue dates, or values outside expected ranges. Use color scales sparingly -- direct comparison is easier with icon sets or simple two-color rules (red for bad, green for good).
- **Print area defined:** If the spreadsheet may be printed, set the print area, page orientation, headers/footers, and "Fit to 1 page wide" scaling.

---

## Step-by-Step Usage Instructions

### Creating a New Spreadsheet

1. **Understand the data.** Determine the number of columns, data types, and relationships between columns. Ask the user to clarify ambiguous columns.

2. **Design the schema.** For each column, define:
   - Column header name
   - Data type (text, integer, decimal, date, currency, percentage, boolean)
   - Validation rules (dropdown list, min/max value, required/optional)
   - Default value (if any)
   - Formula (if derived)

3. **Create the workbook.** Initialize with:
   - Descriptive sheet name(s)
   - Header row with formatting (bold, colored background, frozen pane)
   - Column data types and number formats set at the column level
   - Auto-filter enabled on the header row

4. **Populate data.** Insert rows with correct data types. Verify:
   - Dates are actual date values, not text strings that look like dates
   - Numbers are numeric, not text-formatted numbers
   - Currency values include the correct number of decimal places

5. **Add formulas.** Insert any calculated columns or summary rows. Use structured references and error handling.

6. **Apply data validation.** For data-entry spreadsheets, add:
   - Dropdown lists for categorical columns
   - Numeric range validation for quantity/amount columns
   - Date range validation where applicable
   - Input messages explaining what each column expects

7. **Format for readability.** Apply alternating row colors, borders, and conditional formatting as appropriate.

8. **Verify output.** Run through the quality checklist.

### Reading/Parsing an Existing Spreadsheet

1. **Identify the data range.** Find the header row and the extent of the data. Handle cases where the header is not in row 1.
2. **Detect data types.** Inspect each column for its actual data type. Flag columns with mixed types.
3. **Extract formulas.** When reading formulas, present both the formula text and the calculated value.
4. **Present the data.** Render as a Markdown table for small datasets or describe the schema and row count for large datasets.

### CSV Handling

When the output format is CSV:

- Use UTF-8 encoding with BOM (byte order mark) for Excel compatibility.
- Use comma as the delimiter unless the user specifies otherwise.
- Quote all fields that contain commas, newlines, or double quotes.
- Use ISO 8601 format (YYYY-MM-DD) for all date fields.
- Do not include formatting, formulas, or validation (these are Excel features, not CSV features). Note this to the user if they request them.

---

## Technical Implementation Notes

- **Primary library:** `openpyxl` for Python-based `.xlsx` generation and reading. Use `csv` module for CSV operations.
- **Large datasets (>10,000 rows):** Use `openpyxl`'s write-only mode or `xlsxwriter` for better performance.
- **Excel Tables:** When possible, format data as an Excel Table (`ws.add_table()`) which gives structured references, auto-filter, and banded rows automatically.
- **Conditional formatting:** Use `openpyxl`'s conditional formatting API. Define rules at the workbook level for consistency.

---

## Quality Checklist

Before delivering any spreadsheet output, verify every item:

- [ ] **Header row present and formatted** -- Row 1 is bold, colored background, white text, frozen pane enabled below it.
- [ ] **Data types correct** -- Numbers are numeric (right-aligned), dates are date values (not text), text is text. No mixed types in any column.
- [ ] **Number formatting applied** -- Currency shows 2 decimal places with symbol. Percentages show with % sign. Dates show as YYYY-MM-DD.
- [ ] **No merged cells in data regions** -- Merged cells exist only in title/summary areas, never within the data table.
- [ ] **No blank rows or columns within data** -- Data range is contiguous.
- [ ] **Auto-filter enabled** -- Filter dropdowns visible on the header row.
- [ ] **Column widths reasonable** -- All headers and typical data values visible without manual resizing.
- [ ] **Formulas use structured references** -- No hard-coded cell ranges in formulas. Named ranges or table references used.
- [ ] **Formulas include error handling** -- `IFERROR()` wraps formulas that may error.
- [ ] **Data validation applied** (for data-entry sheets) -- Dropdown lists, numeric ranges, and date constraints where appropriate.
- [ ] **Sheet names descriptive** -- No "Sheet1", "Sheet2" default names. Names reflect content.
- [ ] **Print area set** (for report sheets) -- Page orientation, headers, and scaling configured.
- [ ] **File opens correctly** -- Verified the file opens without errors in Excel (or validated with `openpyxl`).
- [ ] **No placeholder data remaining** -- All sample data replaced with actual content.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Dates stored as text strings | Always use `datetime` objects when writing with `openpyxl`. Set the number format to `YYYY-MM-DD`. |
| Numbers stored as text (green triangle warning in Excel) | Write numeric values as `int` or `float`, not as strings. |
| CSV opens with garbled characters in Excel | Include UTF-8 BOM at the start of the file. |
| Formulas show as text instead of calculating | Ensure the cell's data type is not set to text before writing the formula. |
| Pivot table source range is wrong | Use Excel Tables so the source range auto-expands as data is added. |
| Merged cells break downstream processing | Never merge cells in data regions. Use conditional formatting or borders for visual grouping instead. |
