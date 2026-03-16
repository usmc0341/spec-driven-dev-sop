---
title: Accessibility Requirements
owner: "[CUSTOMIZE] Engineering Lead / Design Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define the minimum accessibility standards for all user-facing interfaces. These
  requirements ensure that the product is usable by people with disabilities,
  complies with WCAG 2.1 AA, and passes both automated and manual accessibility
  testing before release. Accessibility is not a feature -- it is a baseline
  quality attribute.
---

# Accessibility Requirements

> **Baseline:** WCAG 2.1 Level AA conformance is the minimum standard. WCAG 2.2 AA
> improvements should be adopted as tooling matures, but 2.1 AA is the enforceable
> floor.
>
> **Scope:** All web and mobile user interfaces. This includes customer-facing
> applications, internal admin tools, and any interface used by humans. CLI tools
> and machine-to-machine APIs are excluded from this standard.

---

## 1. Automated Testing

Automated accessibility testing catches approximately 30-40% of WCAG violations.
It is necessary but not sufficient. Every automated check must pass, AND manual
testing must be performed.

### 1.1 Required Tools

| Tool | Purpose | Integration Point | Pass Criteria |
|---|---|---|---|
| **axe-core** | WCAG rule engine. Scans the rendered DOM for violations. | CI pipeline (runs on every PR). Integrated into the component test suite via `@axe-core/playwright`, `jest-axe`, `cypress-axe`, or equivalent. | Zero violations at the "critical" and "serious" levels (these map to WCAG A and AA). "Moderate" and "minor" are reviewed but not blocking. |
| **Lighthouse Accessibility Audit** | Broad accessibility score based on axe-core plus additional heuristics. | CI pipeline (runs on every PR against key pages). | Minimum score of **90** out of 100. Scores below 90 block the PR. |
| **Pa11y** | Headless accessibility testing. Good for page-level scans and regression detection. | CI pipeline (runs nightly against the full page inventory in staging). | Zero errors. Warnings are logged and triaged within 5 business days. |

### 1.2 CI Integration

```yaml
# [CUSTOMIZE] Example CI configuration for accessibility testing.
accessibility:
  stage: test
  script:
    - npm run test:a11y       # Runs axe-core against component tests
    - npx lighthouse --only-categories=accessibility --output=json --chrome-flags="--headless" $STAGING_URL
    - node scripts/check-lighthouse-score.js --min-accessibility=90
    - npx pa11y-ci --config .pa11yci.json
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

### 1.3 What Automated Testing Does NOT Catch

Automated tools cannot reliably detect:

- Whether the tab order is logical (they can detect if focusable elements exist, but not if the order makes sense).
- Whether alt text is meaningful (they detect if `alt` is present, not if it is useful).
- Whether screen reader announcements are comprehensible in context.
- Whether color contrast is sufficient for non-text elements in complex graphics.
- Whether focus management after dynamic content changes is correct.
- Whether animations or motion are excessive or disorienting.
- Whether content is understandable at 200% zoom without horizontal scrolling.

These gaps are addressed by manual testing (Section 2).

---

## 2. Manual Testing

Manual testing is required before every release that includes UI changes. It is not
optional. Automated tools cover the easy cases; manual testing covers the cases that
matter most to real users.

### 2.1 Keyboard-Only Navigation

Test the entire user flow using only the keyboard. No mouse, no trackpad.

| Check | Pass Criteria |
|---|---|
| **Tab through all interactive elements** | Every interactive element (links, buttons, form fields, dropdowns, modals, menus) is reachable via Tab / Shift+Tab. |
| **Logical tab order** | The tab order follows the visual layout (left-to-right, top-to-bottom for LTR languages). It does not jump unexpectedly. |
| **Enter/Space activates controls** | Buttons activate with Enter or Space. Links activate with Enter. Checkboxes toggle with Space. |
| **Escape closes overlays** | Modals, dropdowns, tooltips, and popovers close with Escape. |
| **Arrow keys navigate within components** | Radio groups, tab panels, menus, and listboxes support arrow key navigation. |
| **No keyboard traps** | The user can always Tab away from any component. The only acceptable focus trap is an open modal (see Section 5). |
| **Skip-to-content link** | A "Skip to main content" link is the first focusable element on the page. It bypasses the navigation. |

### 2.2 Screen Reader Testing

Test with at least one screen reader per platform. Prioritize the combinations
that match your user base.

| Platform | Screen Reader | Browser | Priority |
|---|---|---|---|
| Windows | **NVDA** (free) | Firefox or Chrome | Required |
| macOS | **VoiceOver** | Safari | Required |
| iOS | **VoiceOver** | Safari | Required if mobile web/app |
| Android | **TalkBack** | Chrome | Required if mobile web/app |

| Check | Pass Criteria |
|---|---|
| **All content is announced** | The screen reader announces all visible text, images (via alt text), form labels, and dynamic content. |
| **Heading hierarchy is logical** | Headings follow a logical hierarchy (h1 > h2 > h3). No skipped levels. The screen reader's heading navigation produces a coherent outline. |
| **Form labels are associated** | Every form input has a programmatically associated label. The screen reader announces the label when the input is focused. |
| **Error messages are announced** | When a form validation error occurs, the screen reader announces the error message. Use `aria-live="assertive"` or `role="alert"`. |
| **Dynamic content changes are announced** | When content changes without a page reload (AJAX, SPA navigation), the screen reader announces the change via ARIA live regions. |
| **Tables have headers** | Data tables have `<th>` elements with `scope` attributes. The screen reader can navigate the table and understand row/column relationships. |
| **Links and buttons are distinguishable** | Links announce as "link" and buttons announce as "button." Do not use `<div>` or `<span>` as interactive elements without proper ARIA roles. |

### 2.3 Zoom and Reflow Testing

| Check | Pass Criteria |
|---|---|
| **200% zoom** | At 200% browser zoom, all content is readable without horizontal scrolling on a 1280px-wide viewport. Content reflows rather than overflows. |
| **400% zoom** | At 400% zoom, critical content is still accessible. Some layout compromises are acceptable, but no content is lost or overlapped. |
| **Text resizing** | When the user increases the base font size (browser settings), text scales proportionally. No text is clipped or truncated. |

### 2.4 Focus Management

| Check | Pass Criteria |
|---|---|
| **Focus is visible** | When an element is focused, a visible focus indicator is displayed. The indicator has at least 3:1 contrast against the background (see Section 5.1). |
| **Focus moves logically after dynamic changes** | When a modal opens, focus moves to the modal. When a modal closes, focus returns to the element that triggered it. When content is removed from the page, focus moves to a logical location (not the top of the page). |
| **Focus is not lost** | After any user interaction (form submission, AJAX update, SPA navigation), focus is not lost to the `<body>` element. |

### 2.5 Form Labels and Error Messages

| Check | Pass Criteria |
|---|---|
| **Every input has a visible label** | No placeholder-only labels. Placeholders disappear on focus, which removes the label. |
| **Labels are programmatically associated** | `<label for="id">` or `aria-labelledby`. Not just visual proximity. |
| **Required fields are indicated** | Required fields are marked with both a visual indicator (e.g., asterisk) and a programmatic indicator (`aria-required="true"` or `required` attribute). |
| **Error messages are specific** | "This field is required" is acceptable. "Error" is not. Error messages describe what is wrong and how to fix it. |
| **Error messages are adjacent to the field** | The error message is visually adjacent to the field and programmatically associated (`aria-describedby`). |
| **Error summary** | When a form submission fails, a summary of all errors is displayed at the top of the form, with links to each errored field. |

---

## 3. Color Requirements

### 3.1 Contrast Ratios

| Element | Minimum Contrast Ratio | WCAG Criterion |
|---|---|---|
| **Normal text** (< 18pt or < 14pt bold) | 4.5:1 against background | 1.4.3 Contrast (Minimum) |
| **Large text** (>= 18pt or >= 14pt bold) | 3:1 against background | 1.4.3 Contrast (Minimum) |
| **UI components and graphical objects** | 3:1 against adjacent colors | 1.4.11 Non-text Contrast |
| **Focus indicators** | 3:1 against the background (see Section 5.1) | 1.4.11 Non-text Contrast |

### 3.2 Color as Information Carrier

- **Color must not be the sole means of conveying information.** If a chart uses color to distinguish data series, it must also use patterns, labels, or shape. If a form field turns red on error, it must also display an error icon and text message.
- **Links within text** must be distinguishable from surrounding text by more than color alone. Use underline, bold, or other non-color treatment.

### 3.3 Motion and Flashing

| Requirement | Standard |
|---|---|
| **No more than 3 flashes per second** | WCAG 2.3.1 Three Flashes or Below Threshold. Content that flashes more than 3 times per second can trigger seizures. |
| **Animation can be paused** | Any auto-playing animation, video, or scrolling content must have a visible pause/stop mechanism. |
| **Reduced motion** | Respect the `prefers-reduced-motion` media query. When active, disable non-essential animations (decorative transitions, parallax, auto-advancing carousels). |

### 3.4 Alt Text for Images

| Image Type | Alt Text Requirement |
|---|---|
| **Informative image** | Alt text describes the content and function of the image. Example: `alt="Bar chart showing revenue increasing 15% from Q1 to Q2"`. |
| **Decorative image** | Empty alt attribute: `alt=""`. The image is hidden from screen readers. |
| **Functional image** (link, button) | Alt text describes the action, not the image. Example: `alt="Submit form"`, not `alt="green arrow icon"`. |
| **Complex image** (chart, diagram) | Alt text provides a brief summary. A `longdesc` or adjacent text provides the full data. |
| **Image of text** | Avoid. Use actual text. If unavoidable, alt text contains the full text of the image. |

---

## 4. Content Requirements

### 4.1 Language

| Requirement | Implementation |
|---|---|
| **`lang` attribute on `<html>`** | Every page must declare its primary language: `<html lang="en">`. |
| **`lang` attribute on language changes** | Inline content in a different language must be wrapped with a `lang` attribute: `<span lang="fr">Bonjour</span>`. |

### 4.2 Page Titles and Headings

| Requirement | Implementation |
|---|---|
| **Descriptive `<title>`** | Every page has a unique, descriptive `<title>` that identifies the page content and the site. Format: `Page Name - Site Name`. |
| **Logical heading hierarchy** | One `<h1>` per page, describing the page's primary content. Subheadings follow in order: `<h2>`, `<h3>`, etc. No skipped levels. |
| **Headings are semantic, not visual** | Do not use heading tags for visual styling. Do not use styled `<div>` or `<p>` as headings. |

### 4.3 Link Text

| Requirement | Implementation |
|---|---|
| **Descriptive link text** | Link text must describe the destination or purpose. "Click here" and "Read more" are not acceptable without additional context. |
| **Unique link text per destination** | Two links with different destinations must not have identical text. |
| **Links that open new windows** | If a link opens in a new tab/window, indicate this in the link text or via `aria-label`. Example: `<a href="..." target="_blank" aria-label="Documentation (opens in new tab)">`. |

### 4.4 Error Messages

| Requirement | Implementation |
|---|---|
| **Specific error messages** | "Invalid input" is not acceptable. "Email address must include an @ symbol" is acceptable. |
| **Error identification** | The errored field is visually identified (highlight, icon) and programmatically identified (`aria-invalid="true"`). |
| **Suggestion for correction** | When the system can detect the type of error, suggest a correction. Example: "Did you mean user@example.com?" |

---

## 5. Interactive Element Requirements

### 5.1 Visible Focus Indicators

| Requirement | Standard |
|---|---|
| **Focus indicator must be visible** | Every focusable element must display a visible focus indicator. Never use `outline: none` without providing an equivalent custom indicator. |
| **Contrast** | The focus indicator must have at least 3:1 contrast ratio against the adjacent background. |
| **Style** | A 2px solid outline offset by 2px from the element is the recommended default. Custom indicators are acceptable if they meet the contrast and visibility requirements. |

```css
/* Acceptable focus style */
:focus-visible {
  outline: 2px solid #1a73e8;
  outline-offset: 2px;
}

/* NEVER DO THIS without a replacement */
/* :focus { outline: none; } */
```

### 5.2 Keyboard Equivalence

| Requirement | Standard |
|---|---|
| **Every mouse action has a keyboard equivalent** | Any action that can be performed with a mouse (click, hover, drag) must also be performable with the keyboard. |
| **Custom components follow ARIA patterns** | Custom widgets (tabs, accordions, tree views, comboboxes) must implement the keyboard interaction patterns defined in the [WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/). |
| **Drag-and-drop has an alternative** | If a feature uses drag-and-drop, provide a keyboard-accessible alternative (e.g., move up/down buttons, reorder menu). |

### 5.3 Modal Focus Trap

When a modal dialog is open:

1. Focus moves to the first focusable element inside the modal (or the modal itself if it has `tabindex="-1"`).
2. Tab and Shift+Tab cycle through focusable elements within the modal only. Focus does not escape to the background.
3. Pressing Escape closes the modal.
4. When the modal closes, focus returns to the element that triggered the modal.
5. Background content is hidden from screen readers (`aria-hidden="true"` on the background, or `inert` attribute).

### 5.4 Auto-Play Pause Mechanism

| Requirement | Standard |
|---|---|
| **Auto-playing media** | Any audio or video that plays automatically must have a visible, keyboard-accessible pause or stop button. |
| **Auto-advancing content** | Carousels, news tickers, and auto-scrolling content must have a pause mechanism. They must also pause when the user hovers or focuses within them. |
| **Audio** | No audio plays automatically for more than 3 seconds without a mechanism to pause, stop, or control the volume independently of the system volume. |

### 5.5 Timeout Warnings

| Requirement | Standard |
|---|---|
| **Warning before timeout** | If a session or interaction has a time limit, warn the user at least **20 seconds** before the timeout. |
| **Extension mechanism** | The user must be able to extend the timeout. A simple "Extend session" button is sufficient. |
| **Exceptions** | Real-time events (auctions, games) and sessions with a 20+ hour timeout are exempt. |

---

## 6. Release Gate

Accessibility is a release gate. No UI change ships to production without passing
both automated and manual accessibility review.

### 6.1 Gate Criteria

| Gate | Criteria | Blocking? |
|---|---|---|
| **Automated CI checks** | axe-core zero critical/serious violations, Lighthouse >= 90, Pa11y zero errors. | Yes |
| **Keyboard navigation review** | Manual keyboard-only walkthrough of all new or changed flows. | Yes |
| **Screen reader spot check** | At least one screen reader walkthrough (NVDA or VoiceOver) of new or changed flows. | Yes |
| **Color contrast verification** | All new colors verified against contrast requirements using a tool (e.g., Colour Contrast Analyser, browser devtools). | Yes |
| **Focus management verification** | Focus behavior verified for all new modals, dynamic content, and navigation changes. | Yes |

### 6.2 Exceptions

If a release must ship with a known accessibility issue (e.g., third-party component
that cannot be fixed immediately):

1. The issue is documented as a bug with severity "accessibility."
2. The bug is triaged within 5 business days (Section 7).
3. The exception is approved by the engineering manager and the design lead.
4. The exception is time-boxed: the issue must be resolved within 30 days.

---

## 7. Ongoing Compliance

### 7.1 Code Review

Every PR that modifies UI code must include accessibility review as part of the code
review checklist:

- [ ] New interactive elements are keyboard accessible.
- [ ] New images have appropriate alt text.
- [ ] New forms have associated labels.
- [ ] New color usage meets contrast requirements.
- [ ] ARIA attributes are used correctly (not excessively).
- [ ] axe-core tests pass.

### 7.2 Component Library Testing

If the team maintains a component library (design system), every component must:

1. Pass axe-core with zero violations.
2. Include keyboard interaction documentation.
3. Include ARIA attribute documentation.
4. Be tested with at least one screen reader.
5. Include accessibility-specific Storybook stories (or equivalent) demonstrating keyboard interaction and screen reader behavior.

### 7.3 Quarterly Accessibility Audit

Every quarter, conduct a full accessibility audit of the application:

| Audit Activity | Scope | Owner |
|---|---|---|
| Automated scan of all pages | Full application | `[CUSTOMIZE]` QA / Accessibility lead |
| Keyboard-only walkthrough of critical paths | Top 5 user flows | `[CUSTOMIZE]` QA / Accessibility lead |
| Screen reader walkthrough of critical paths | Top 5 user flows | `[CUSTOMIZE]` QA / Accessibility lead |
| Review of new components added since last audit | All new/modified components | `[CUSTOMIZE]` Design system team |
| Review of open accessibility bugs | All open a11y bugs | `[CUSTOMIZE]` Engineering lead |

### 7.4 Accessibility Bug SLA

| Severity | Description | Triage SLA | Resolution SLA |
|---|---|---|---|
| **Critical** | Entire page or critical flow is inaccessible (no keyboard access, screen reader cannot parse content). | 1 business day | 5 business days |
| **High** | Key functionality is degraded (missing form labels, broken focus management, insufficient contrast on primary actions). | 3 business days | 10 business days |
| **Medium** | Non-critical functionality is degraded (decorative image missing alt, minor contrast issue on secondary element). | **5 business days** | 30 business days |
| **Low** | Enhancement or best practice (ARIA optimization, heading hierarchy improvement). | 10 business days | Next quarterly audit |

---

## 8. Resources

| Resource | URL |
|---|---|
| WCAG 2.1 Guidelines | https://www.w3.org/TR/WCAG21/ |
| WAI-ARIA Authoring Practices | https://www.w3.org/WAI/ARIA/apg/ |
| axe-core Rules | https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md |
| Lighthouse Accessibility | https://developer.chrome.com/docs/lighthouse/accessibility/ |
| Pa11y | https://pa11y.org/ |
| Colour Contrast Analyser | https://www.tpgi.com/color-contrast-checker/ |
| NVDA Screen Reader | https://www.nvaccess.org/ |
