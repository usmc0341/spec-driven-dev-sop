---
name: frontend-design
description: Use when building web components, UI pages, dashboards, or any frontend HTML/CSS/JS artifacts
---

# Frontend Design

## Trigger Conditions

Activate this skill when any of the following are true:

- The user requests a web page, UI component, or dashboard.
- The user mentions "frontend", "web UI", "component", "landing page", "admin panel", or "dashboard".
- The user asks for HTML/CSS/JavaScript output intended to be rendered in a browser.
- The user asks for a React, Vue, Svelte, or other component framework artifact.
- The user needs a visual prototype or working frontend implementation.
- A workflow requires a UI artifact (wireframe-to-code, design-to-implementation).

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Purpose and audience | Yes | What the UI does and who uses it. An admin dashboard for internal engineers has different requirements than a public marketing page. |
| Content/data | Yes | The actual content to display: text, data structure, navigation items, form fields. |
| Framework preference | No | React, Vue, Svelte, plain HTML/CSS, or other. Default: plain HTML/CSS for maximum portability. |
| Brand guidelines | No | If `skills/meta/brand-guidelines/SKILL.md` exists, read and apply it. Otherwise use the default palette defined below. |
| Responsive requirements | No | Target breakpoints and behavior. Default: mobile-first responsive with breakpoints at 640px, 768px, 1024px, 1280px. |
| Accessibility requirements | No | WCAG conformance level. Default: WCAG 2.1 AA. |
| Reference designs | No | Screenshots, URLs, or descriptions of existing UIs to match or draw inspiration from. |

---

## Output Format and Quality Expectations

### Design Principles (Non-Negotiable)

These principles override all other considerations. Every UI artifact must satisfy every principle.

1. **No generic AI aesthetics.** Do not produce bland, gradient-heavy, overly rounded, generic templates that look like every other AI-generated page. Every design choice must serve the content and the user's task. If a visual element does not help the user accomplish something, remove it.

2. **Content-first hierarchy.** The most important content is the most visually prominent. Visual weight is assigned deliberately through size, color, contrast, and position -- not through decorative elements.

3. **Accessible by default.** All text meets WCAG 2.1 AA contrast ratios (4.5:1 for normal text, 3:1 for large text). Interactive elements have visible focus states. All images have alt text. Form inputs have associated labels.

4. **Responsive from the start.** Layouts work on screens from 320px to 2560px wide. No horizontal scrolling on any standard viewport. Touch targets are at least 44x44px on mobile.

5. **Performance-conscious.** No unnecessary CSS frameworks or JavaScript libraries. Prefer CSS Grid and Flexbox over heavy layout libraries. Inline critical CSS. Lazy-load non-essential assets.

### Default Visual System

When no brand guidelines are provided, use this system:

| Token | Value | Usage |
|-------|-------|-------|
| `--color-text-primary` | `#1a1a2e` | Body text, headings |
| `--color-text-secondary` | `#4a4a6a` | Supporting text, labels |
| `--color-text-muted` | `#8888a0` | Placeholder text, disabled states |
| `--color-bg-primary` | `#ffffff` | Page background |
| `--color-bg-secondary` | `#f5f5f7` | Card backgrounds, alternating rows |
| `--color-bg-tertiary` | `#eeeef0` | Borders, dividers |
| `--color-accent` | `#2563eb` | Primary actions, links, focus rings |
| `--color-accent-hover` | `#1d4ed8` | Hover state for accent |
| `--color-success` | `#059669` | Success states, confirmations |
| `--color-warning` | `#d97706` | Warning states, caution indicators |
| `--color-error` | `#dc2626` | Error states, destructive actions |
| `--font-sans` | `system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif` | All text |
| `--font-mono` | `'SF Mono', 'Cascadia Code', 'Fira Code', monospace` | Code blocks, data values |
| `--radius-sm` | `4px` | Inputs, small elements |
| `--radius-md` | `8px` | Cards, panels |
| `--radius-lg` | `12px` | Modals, large containers |
| `--shadow-sm` | `0 1px 2px rgba(0,0,0,0.05)` | Subtle elevation |
| `--shadow-md` | `0 4px 6px rgba(0,0,0,0.07)` | Cards, dropdowns |

### Typography Scale

| Level | Size | Weight | Line Height | Usage |
|-------|------|--------|-------------|-------|
| Display | 2.25rem (36px) | 700 | 1.2 | Hero headings, page titles |
| H1 | 1.875rem (30px) | 700 | 1.3 | Section headings |
| H2 | 1.5rem (24px) | 600 | 1.35 | Subsection headings |
| H3 | 1.25rem (20px) | 600 | 1.4 | Card titles, group labels |
| Body | 1rem (16px) | 400 | 1.5 | Paragraph text |
| Small | 0.875rem (14px) | 400 | 1.5 | Captions, helper text |
| Tiny | 0.75rem (12px) | 500 | 1.4 | Badges, labels, metadata |

### Component Standards

#### Buttons

- Primary: filled with accent color, white text, visible on any background.
- Secondary: outlined with accent color border, accent text, transparent background.
- Destructive: filled with error color, white text. Used only for irreversible actions.
- Ghost: no border, no background, accent-colored text. For tertiary actions.
- All buttons: 8px 16px padding minimum, 44px minimum touch target on mobile, visible focus ring (3px solid accent with 2px offset), disabled state at 50% opacity with `cursor: not-allowed`.

#### Forms

- Every input has a visible `<label>` element (not just placeholder text).
- Error messages appear below the input in error color, prefixed with an icon.
- Required fields are marked with an asterisk and a legend explaining the asterisk.
- Input focus state: accent-colored border (2px) with a subtle box-shadow.
- Group related fields with `<fieldset>` and `<legend>`.

#### Tables

- Header row: sticky, with background color differentiation and bold text.
- Alternating row colors for readability.
- Sortable columns indicated with a sort icon.
- Responsive: on narrow viewports, convert to a stacked card layout or enable horizontal scroll with a visible scroll indicator.

#### Navigation

- Current page/section clearly indicated (not just color -- use a border or background indicator in addition to color).
- Skip-to-content link as the first focusable element on the page.
- Keyboard navigable: Tab moves through all interactive elements in logical order.

---

## Step-by-Step Usage Instructions

### Building a New UI Component or Page

1. **Define the user task.** What specific action or decision does the user need to make on this page? Write it as one sentence. Every element on the page must support this task.

2. **Identify the content hierarchy.** List every piece of content on the page in order of importance to the user's task. This becomes the visual hierarchy.

3. **Choose the layout pattern.** Based on the content type:
   - **Data dashboard:** CSS Grid with defined regions for KPI cards, charts, and data tables.
   - **Form page:** Single-column centered layout, max 600px wide, with clear section breaks.
   - **List/browse page:** Main content area with optional sidebar filters. Responsive to single column on mobile.
   - **Detail page:** Header with key metadata, body with structured sections, sidebar for related actions.
   - **Landing page:** Full-width sections stacked vertically, each with a clear purpose (hero, features, social proof, CTA).

4. **Implement the structure.** Write semantic HTML first, with no styling. Verify:
   - Heading hierarchy is correct (h1 > h2 > h3, no skipped levels).
   - Landmarks are present (`<header>`, `<nav>`, `<main>`, `<footer>`).
   - Forms use `<label>` elements linked to inputs.
   - Images have `alt` attributes.
   - Lists use `<ul>`/`<ol>`, not styled `<div>` elements.

5. **Apply the visual system.** Add CSS using the design tokens from the Default Visual System (or brand guidelines). Build mobile layout first, then add complexity at wider breakpoints.

6. **Add interactivity.** JavaScript only where needed: form validation, dynamic content loading, toggle behaviors. Prefer progressive enhancement -- the page should be functional without JavaScript where possible.

7. **Test accessibility.**
   - Run through the page with keyboard only (Tab, Enter, Escape, Arrow keys).
   - Verify contrast ratios with a tool (Chrome DevTools accessibility audit, axe-core).
   - Test with a screen reader (VoiceOver on macOS, NVDA on Windows) for critical user flows.

8. **Test responsiveness.** Verify at 320px, 640px, 768px, 1024px, 1280px, and 1920px widths. No horizontal overflow, no overlapping elements, no unreadable text.

9. **Verify output.** Run through the quality checklist.

---

## Quality Checklist

Before delivering any frontend output, verify every item:

### Accessibility

- [ ] **Contrast ratios pass WCAG AA** -- All text meets 4.5:1 (normal) or 3:1 (large). Verified with a contrast checker.
- [ ] **All interactive elements keyboard accessible** -- Every button, link, and form input reachable and operable via keyboard.
- [ ] **Focus states visible** -- Every focusable element has a visible focus indicator that meets 3:1 contrast against adjacent colors.
- [ ] **Images have alt text** -- Every `<img>` has a meaningful `alt` attribute (or `alt=""` for decorative images).
- [ ] **Form inputs have labels** -- Every input is associated with a `<label>` via `for`/`id` or wrapping.
- [ ] **Heading hierarchy correct** -- Single `<h1>`, logical `<h2>`/`<h3>` nesting, no skipped levels.
- [ ] **Skip-to-content link present** -- First focusable element on the page is a "Skip to main content" link.

### Responsiveness

- [ ] **No horizontal scrolling** on any viewport from 320px to 2560px wide.
- [ ] **Touch targets at least 44x44px** on viewports under 768px.
- [ ] **Text readable without zooming** on mobile (minimum 16px body text equivalent).
- [ ] **Layout adapts at defined breakpoints** -- Content reflows logically, nothing overlaps or is hidden unintentionally.

### Visual Quality

- [ ] **No generic AI aesthetics** -- Design choices are intentional and serve the content, not decorative or generic.
- [ ] **Consistent spacing** -- Margin and padding follow a consistent scale (multiples of 4px or 8px).
- [ ] **Color palette limited** -- Using the defined design tokens, not ad-hoc colors.
- [ ] **Typography scale followed** -- Text sizes match the defined scale, not arbitrary values.
- [ ] **Interactive states defined** -- Hover, active, focus, and disabled states exist for all interactive elements.

### Code Quality

- [ ] **Semantic HTML** -- Correct elements used (`<button>` not `<div onclick>`, `<nav>` not `<div class="nav">`).
- [ ] **No inline styles** (except where dynamically required) -- All styles in CSS files or `<style>` blocks.
- [ ] **CSS variables used for design tokens** -- Colors, fonts, and spacing use custom properties for easy theming.
- [ ] **No unnecessary dependencies** -- No CSS framework imported for one utility class. No JS library imported for one function.
- [ ] **Performance** -- No render-blocking resources that delay first paint. Images optimized. Critical CSS inlined if applicable.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Low contrast text that fails WCAG | Use the default color system, which is designed to pass AA. Test every color combination with a contrast checker before using it. |
| Placeholder text used instead of labels | Placeholders disappear on input focus. Always use a visible `<label>` above or beside the input. |
| Hamburger menu on desktop-sized viewports | Only collapse navigation on viewports where there genuinely is not enough space. Test at each breakpoint. |
| Generic gradient backgrounds and oversized hero sections | Ask: does this visual element help the user accomplish their task? If not, remove it. |
| Relying solely on color to convey meaning | Always pair color with text, icons, or patterns. Red alone does not communicate "error" to colorblind users. |
| Fixed-width layouts that break on narrow screens | Start with mobile layout and add complexity at wider breakpoints, never the other way around. |
