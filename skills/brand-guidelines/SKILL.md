---
name: brand-guidelines
description: Use when applying organizational visual identity (colors, typography, logo, visual tone) to generated artifacts
---

# Brand Guidelines

## Trigger Conditions

Activate this skill when any of the following are true:

- Any artifact is being produced that reflects organizational visual identity (documents, presentations, dashboards, reports, email templates).
- Another skill (docx, pptx, xlsx, pdf, frontend-design) is being invoked and needs to know the organization's visual standards.
- The user says "apply brand", "use our brand colors", "follow brand guidelines", or "match our visual identity".
- A new project is being bootstrapped and visual standards need to be established.
- The user asks to create or update brand guidelines for the organization.

**How this skill interacts with other skills:** This skill does not produce artifacts itself. It provides the visual specifications that other skills consume. When the docx skill needs to know what header color to use, or the frontend-design skill needs the color palette, they read this skill first.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Brand source | Yes | One of: (a) an existing brand guidelines document from the organization, (b) the user's verbal description of brand colors, fonts, and style, (c) a reference website or existing document to extract the brand from, or (d) nothing -- in which case the skill provides a professional default system. |
| Usage context | Yes | Where the brand will be applied: documents, presentations, web UI, print materials. Different contexts may have different requirements (screen colors vs print colors, web fonts vs system fonts). |

---

## Output Format and Quality Expectations

### Brand Specification Document

When this skill is invoked to establish brand guidelines, it produces a specification with these sections:

#### 1. Color Palette

Define the complete color system with specific values:

```markdown
## Color Palette

### Primary Colors

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Primary | #XXXXXX | rgb(X, X, X) | Main brand color. Used for headers, primary buttons, accent elements. |
| Primary Dark | #XXXXXX | rgb(X, X, X) | Hover states, active states, dark backgrounds. |
| Primary Light | #XXXXXX | rgb(X, X, X) | Backgrounds, highlights, subtle accents. |

### Secondary Colors

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Secondary | #XXXXXX | rgb(X, X, X) | Supporting accent. Used for secondary buttons, links, icons. |

### Neutral Colors

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Text Primary | #XXXXXX | rgb(X, X, X) | Body text, headings. |
| Text Secondary | #XXXXXX | rgb(X, X, X) | Supporting text, labels. |
| Text Muted | #XXXXXX | rgb(X, X, X) | Placeholder text, disabled states. |
| Background | #XXXXXX | rgb(X, X, X) | Page background. |
| Surface | #XXXXXX | rgb(X, X, X) | Card backgrounds, panels. |
| Border | #XXXXXX | rgb(X, X, X) | Dividers, input borders. |

### Semantic Colors

| Name | Hex | RGB | Usage |
|------|-----|-----|-------|
| Success | #XXXXXX | rgb(X, X, X) | Success messages, confirmation states. |
| Warning | #XXXXXX | rgb(X, X, X) | Warning messages, caution indicators. |
| Error | #XXXXXX | rgb(X, X, X) | Error messages, destructive actions. |
| Info | #XXXXXX | rgb(X, X, X) | Informational messages, tooltips. |
```

**Accessibility requirement:** Every text-on-background color combination must meet WCAG 2.1 AA contrast ratios (4.5:1 for normal text, 3:1 for large text). Include contrast ratios in the specification for the most common combinations.

#### 2. Typography

```markdown
## Typography

### Font Families

| Usage | Font Stack | Fallback |
|-------|-----------|----------|
| Headings | [Primary font] | [System fallback] |
| Body | [Body font] | [System fallback] |
| Code | [Monospace font] | [System fallback] |

### Type Scale

| Level | Size | Weight | Line Height | Letter Spacing | Usage |
|-------|------|--------|-------------|----------------|-------|
| Display | Xrem | 700 | 1.2 | -0.02em | Hero headings, marketing. Not for documents. |
| H1 | Xrem | 700 | 1.3 | -0.01em | Page titles, document titles. |
| H2 | Xrem | 600 | 1.35 | 0 | Section headings. |
| H3 | Xrem | 600 | 1.4 | 0 | Subsection headings, card titles. |
| Body | 1rem | 400 | 1.5 | 0 | Paragraph text. |
| Small | 0.875rem | 400 | 1.5 | 0 | Captions, metadata, helper text. |
| Tiny | 0.75rem | 500 | 1.4 | 0.02em | Badges, labels, overlines. |
```

**Font licensing:** Note whether fonts require a license or are freely available. For documents shared externally, use fonts that are universally available or embed them.

#### 3. Logo Usage

```markdown
## Logo Usage

### Placement Rules

| Context | Position | Size | Clear Space |
|---------|----------|------|-------------|
| Document cover page | Top-left or centered | Max height 60px, max width 200px | Minimum 20px clear space on all sides |
| Document header | Top-left | Max height 30px | Minimum 10px clear space |
| Presentation title slide | Top-left or centered | Max height 80px | Minimum 30px clear space |
| Presentation footer | Bottom-left | Max height 20px | Minimum 10px clear space |
| Web page header | Top-left | Max height 40px | Minimum 16px clear space |

### Do Not

- Do not stretch, rotate, or skew the logo.
- Do not place the logo on busy backgrounds without a clear-space buffer or background overlay.
- Do not change the logo colors (use the approved color versions only).
- Do not use the logo at sizes below the minimum readable size (height < 16px for web, < 10mm for print).
```

#### 4. Visual Tone

```markdown
## Visual Tone

### Adjectives That Describe the Brand
- [e.g., Professional, Modern, Trustworthy, Approachable]

### What This Means in Practice

| Element | Do | Don't |
|---------|-----|-------|
| Imagery | [e.g., Clean photography, minimal illustrations] | [e.g., Clip art, stock photos with watermarks, overly busy compositions] |
| Icons | [e.g., Simple line icons, consistent stroke weight] | [e.g., 3D icons, mixed icon styles, decorative icon sets] |
| Whitespace | [e.g., Generous spacing, content breathes] | [e.g., Dense layouts, elements crowded together] |
| Charts/Data | [e.g., Minimal gridlines, direct labels, brand colors] | [e.g., 3D charts, excessive decoration, rainbow palettes] |
```

---

## Step-by-Step Usage Instructions

### Establishing Brand Guidelines for a New Project

1. **Ask for brand source.** Does the organization have existing brand guidelines, a style guide, or a reference website? If yes, read it. If no, proceed to create a default system.

2. **Extract or define colors.** If a source exists:
   - Extract the primary, secondary, and neutral colors.
   - Define semantic colors (success, warning, error, info) that complement the brand palette.
   - Verify every text-on-background combination meets WCAG AA contrast ratios.

   If no source exists, use the default palette from the frontend-design skill:
   - Primary: `#2563eb` (accessible blue)
   - Text: `#1a1a2e` on `#ffffff` background
   - Semantic colors: green for success, amber for warning, red for error.

3. **Define typography.** If a source exists:
   - Extract the font families and sizes.
   - Define the type scale from the source's usage patterns.
   - Identify web-safe fallbacks for each font.

   If no source exists, use the system font stack:
   - `system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif`

4. **Define logo usage.** If a logo file is available:
   - Determine approved placements and sizes for each context.
   - Define clear-space rules.
   - Note approved color variants (full color, monochrome, reversed).

   If no logo exists, skip this section and note it as "No logo defined. Use organization name in the heading font as the identifier."

5. **Define visual tone.** Based on the organization's domain and audience:
   - Select 3-4 adjectives that describe the desired visual impression.
   - Translate each adjective into specific do/don't guidance for imagery, icons, whitespace, and data visualization.

6. **Document the specification.** Write the brand specification following the format in the Output Format section above.

7. **Verify accessibility.** Run every text-on-background combination through a contrast checker. Document the contrast ratio for each.

8. **Distribute to other skills.** Once the brand specification is complete, it becomes the reference for all visual skills (docx, pptx, xlsx, pdf, frontend-design). Note the file path so other skills can find it.

### Applying Brand to an Existing Artifact

1. **Read the brand specification.** Load the brand guidelines file.

2. **Identify all branded elements in the artifact:**
   - Colors (backgrounds, text, borders, accents)
   - Fonts (headings, body, code)
   - Logo (placement, size, clear space)
   - Visual tone (imagery style, icon style, whitespace)

3. **Replace or verify each element.** For each branded element:
   - Is it using a brand color or an arbitrary color? Replace arbitrary colors with the nearest brand color.
   - Is it using the brand font or a different font? Replace with the brand font.
   - Is the logo placed correctly? Adjust placement and clear space.
   - Does the overall tone match the brand adjectives? Adjust spacing, imagery, and composition.

4. **Verify the result.** Check that the artifact looks like it came from the same organization as all other branded artifacts.

---

## Quality Checklist

Before delivering brand guidelines or a branded artifact, verify every item:

### Color System

- [ ] **All color values specified in Hex and RGB** -- Both formats provided for each color.
- [ ] **Contrast ratios verified** -- Every text-on-background combination meets WCAG AA (4.5:1 normal text, 3:1 large text).
- [ ] **Semantic colors defined** -- Success, warning, error, and info colors specified.
- [ ] **Usage documented** -- Every color has a stated purpose. No undefined colors appear in artifacts.

### Typography

- [ ] **Font families specified with fallbacks** -- Primary, body, and code fonts all have fallback stacks.
- [ ] **Type scale defined** -- Sizes, weights, and line heights for all heading levels and body text.
- [ ] **Licensing noted** -- Font availability and licensing requirements documented.

### Logo

- [ ] **Placement rules defined** -- Size, position, and clear space for each context.
- [ ] **Restrictions listed** -- "Do not" rules for logo manipulation.
- [ ] **Minimum size defined** -- Below-minimum usage prevented.

### Consistency

- [ ] **Brand system is internally consistent** -- Colors, fonts, and tone all work together harmoniously.
- [ ] **Brand system is applied consistently** -- When applied to an artifact, no element deviates from the specification.
- [ ] **Cross-skill compatibility** -- The specification is in a format that other skills (docx, pptx, frontend-design) can consume.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Defining a beautiful color palette that fails contrast checks | Test every text-on-background combination before finalizing. Accessibility is non-negotiable, not a nice-to-have. |
| Specifying fonts that are not available on the target platform | Always include a fallback font stack. For documents shared externally, use universally available fonts or embed them. |
| Brand guidelines exist but are ignored by other skills | Reference the brand guidelines file path in every skill that produces visual output. Other skills should check for this file before applying defaults. |
| Logo appears at inconsistent sizes across artifacts | Define exact max dimensions for each context (document, presentation, web). Do not leave sizing to judgment. |
| Color palette is too limited for complex UIs | Define at least 12 colors: primary + dark + light, secondary, 4 neutral shades, and 4 semantic colors. This covers most UI needs. |
