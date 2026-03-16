---
title: Wireframes Template
owner: "[CUSTOMIZE] Product / Design Lead"
author: "[CUSTOMIZE] UX Designer or Frontend Lead"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Provides a structured format for documenting wireframes for every screen in
  the application. Each screen is documented with its controls, states, failure
  states, and user actions. Wireframes are expressed as Mermaid diagrams and
  annotated tables so they can be version-controlled alongside the codebase.
---

# Wireframes

## 1. Screen Inventory

> **[CUSTOMIZE]** Add one row for every screen in the application. Every user-facing
> view must appear here, including error pages and empty states. Update this table
> as screens are added or removed.

| Screen ID | Screen Name              | Route / Path          | Purpose                                       | Status   |
| --------- | ------------------------ | --------------------- | --------------------------------------------- | -------- |
| `SCR-001` | `[CUSTOMIZE] Dashboard`  | `/dashboard`          | `[CUSTOMIZE] Primary overview for the user`   | Draft    |
| `SCR-002` | `[CUSTOMIZE] Resource List` | `/resources`       | `[CUSTOMIZE] Paginated list of resources`     | Draft    |
| `SCR-003` | `[CUSTOMIZE] Resource Detail` | `/resources/:id` | `[CUSTOMIZE] Single resource view/edit`       | Draft    |
| `SCR-004` | `[CUSTOMIZE] Settings`   | `/settings`           | `[CUSTOMIZE] User/org configuration`          | Draft    |
| `SCR-005` | `[CUSTOMIZE] Login`      | `/login`              | `[CUSTOMIZE] Authentication entry point`      | Draft    |
| `SCR-006` | `[CUSTOMIZE] Error (404)` | `/*`                 | `[CUSTOMIZE] Page not found`                  | Draft    |
| `SCR-007` | `[CUSTOMIZE] Error (500)` | N/A (overlay)        | `[CUSTOMIZE] Unexpected server error`         | Draft    |

### Inventory Rules

- Every screen has a unique Screen ID (`SCR-NNN`).
- Routes use the framework's route syntax (e.g., `:id` for path parameters).
- Status values: `Draft`, `In Review`, `Approved`, `Implemented`.
- Error pages and empty states count as screens and must be documented.

---

## 2. Per-Screen Documentation Format

Use this format for every screen listed in the inventory. Copy this section once per screen.

---

### SCR-001: [CUSTOMIZE] Dashboard

> **[CUSTOMIZE]** Replace all bracketed content below with your actual screen details.

#### 2.1 Purpose

`[CUSTOMIZE]` Brief description of what this screen does and why the user visits it.

#### 2.2 Controls

| Control ID | Control Type | Label / Description                    | Behavior on Interaction                     |
| ---------- | ------------ | -------------------------------------- | ------------------------------------------- |
| `C-001`    | Button       | `[CUSTOMIZE] Create New`               | `[CUSTOMIZE] Navigate to creation form`     |
| `C-002`    | Search Input | `[CUSTOMIZE] Search resources...`      | `[CUSTOMIZE] Filter list with debounce`     |
| `C-003`    | Dropdown     | `[CUSTOMIZE] Sort by`                  | `[CUSTOMIZE] Re-sort the list`              |
| `C-004`    | Pagination   | `[CUSTOMIZE] Page navigation`          | `[CUSTOMIZE] Load next/previous page`       |
| `C-005`    | Link         | `[CUSTOMIZE] Resource row click`       | `[CUSTOMIZE] Navigate to resource detail`   |

#### 2.3 Screen States

Every screen must define behavior for all of the following states:

| State        | Condition                                 | What the User Sees                               |
| ------------ | ----------------------------------------- | ------------------------------------------------ |
| **Loading**  | Data is being fetched                     | `[CUSTOMIZE] Skeleton loaders in content area`   |
| **Loaded**   | Data fetched successfully, items exist    | `[CUSTOMIZE] Populated list/dashboard widgets`   |
| **Empty**    | Data fetched successfully, no items exist | `[CUSTOMIZE] Empty state with CTA`               |
| **Error**    | API request failed                        | `[CUSTOMIZE] Inline error banner with retry`     |
| **Offline**  | No network connection                     | `[CUSTOMIZE] Offline indicator, cached data`     |

#### 2.4 Failure States

| Failure Scenario              | HTTP Status / Cause        | User-Facing Behavior                              | Recovery Action                    |
| ----------------------------- | -------------------------- | ------------------------------------------------- | ---------------------------------- |
| `[CUSTOMIZE] API timeout`     | Timeout                    | `[CUSTOMIZE] Error banner: "Taking longer..."`    | `[CUSTOMIZE] Auto-retry, then manual retry button` |
| `[CUSTOMIZE] Auth expired`    | 401                        | `[CUSTOMIZE] Redirect to login`                   | `[CUSTOMIZE] Re-authenticate`      |
| `[CUSTOMIZE] Forbidden`       | 403                        | `[CUSTOMIZE] "You don't have access" message`     | `[CUSTOMIZE] Contact admin link`   |
| `[CUSTOMIZE] Server error`    | 500                        | `[CUSTOMIZE] Generic error with correlation ID`   | `[CUSTOMIZE] Retry button`         |
| `[CUSTOMIZE] Validation`      | 400                        | `[CUSTOMIZE] Field-level error highlighting`       | `[CUSTOMIZE] Fix and resubmit`     |

#### 2.5 User Actions

| Action                         | Trigger                    | System Response                                    | Navigation                         |
| ------------------------------ | -------------------------- | -------------------------------------------------- | ---------------------------------- |
| `[CUSTOMIZE] Click Create`     | Button press               | `[CUSTOMIZE] Navigate to creation form`            | `/resources/new`                   |
| `[CUSTOMIZE] Search`           | Type in search input       | `[CUSTOMIZE] Debounced filter (300ms)`             | Same page, filtered list           |
| `[CUSTOMIZE] Click Resource`   | Row click                  | `[CUSTOMIZE] Navigate to detail view`              | `/resources/:id`                   |
| `[CUSTOMIZE] Change Page`      | Pagination click           | `[CUSTOMIZE] Fetch next page, scroll to top`       | Same page, updated query params    |

#### 2.6 Wireframe Diagram

```mermaid
flowchart TB
    direction TB

    subgraph Header["Header Bar"]
        Logo["Logo"]
        Nav["Navigation Links"]
        UserMenu["User Menu"]
    end

    subgraph Toolbar["Action Toolbar"]
        Search["Search Input"]
        Sort["Sort Dropdown"]
        CreateBtn["Create Button"]
    end

    subgraph Content["Main Content"]
        List["Resource List<br>Rows with name, status, date"]
    end

    subgraph Footer["Footer"]
        Pagination["Page Controls"]
        Count["Showing X of Y"]
    end

    Header --> Toolbar
    Toolbar --> Content
    Content --> Footer
```

> **Note:** This Mermaid wireframe is a structural layout diagram, not a pixel-perfect
> mockup. It documents the spatial relationship between UI regions and controls.
> Follow the rules in [`mermaid-standards.md`](../ux/mermaid-standards.md) for all diagrams.

---

## 3. Mermaid Wireframe Conventions

When creating wireframe diagrams in Mermaid:

1. Use `flowchart TB` (top-to-bottom) for page layouts.
2. Use `subgraph` blocks to represent distinct UI regions (header, sidebar, content, footer).
3. Use node labels to describe the content of each region (not the visual style).
4. Use `<br>` for multi-line labels (never `\n`).
5. Keep labels to 5 words or fewer per line.
6. Use stable, short node IDs (e.g., `Nav`, `List`, `CreateBtn`).
7. Double-quote labels containing special characters: `["Label with (parens)"]`.

See [`mermaid-standards.md`](../ux/mermaid-standards.md) for the complete rule set with valid and invalid examples.

---

## 4. UX Principles

> **[CUSTOMIZE]** Define the UX principles that govern design decisions for this
> project. These principles are used to resolve ambiguity when the wireframes
> or requirements do not specify behavior. List 5-8 principles, each with a
> one-sentence rationale.

| Principle                              | Rationale                                                                   |
| -------------------------------------- | --------------------------------------------------------------------------- |
| `[CUSTOMIZE] Progressive disclosure`   | Show only what is needed at each step to reduce cognitive load.             |
| `[CUSTOMIZE] Fail gracefully`          | Every error state has a clear message and a recovery action.                |
| `[CUSTOMIZE] Consistent patterns`      | Reuse the same interaction patterns so users build muscle memory.           |
| `[CUSTOMIZE] Accessible by default`    | Meet WCAG 2.1 AA; accessibility is a requirement, not a feature.            |
| `[CUSTOMIZE] Fast feedback`            | Loading states appear within 100ms; actions confirm within 1s.              |
| `[CUSTOMIZE] Mobile-first responsive`  | Design for the smallest viewport first, then enhance for larger screens.    |
| `[CUSTOMIZE] Data density over chrome` | Prioritize showing useful data over decorative UI elements.                 |

---

## 5. Responsive Breakpoints

> **[CUSTOMIZE]** Define the breakpoints used across all screens.

| Breakpoint  | Width       | Layout Behavior                                         |
| ----------- | ----------- | ------------------------------------------------------- |
| Mobile      | < 640px     | `[CUSTOMIZE] Single column, stacked controls`           |
| Tablet      | 640-1024px  | `[CUSTOMIZE] Two columns, collapsible sidebar`          |
| Desktop     | > 1024px    | `[CUSTOMIZE] Full layout with persistent sidebar`       |

---

## 6. Accessibility Requirements

All wireframes must account for the following accessibility requirements. These are not optional enhancements; they are part of the screen specification.

| Requirement                                  | Implementation                                          |
| -------------------------------------------- | ------------------------------------------------------- |
| Keyboard navigation                          | All interactive elements reachable via Tab/Shift+Tab    |
| Focus indicators                             | Visible focus ring on all focusable elements            |
| Screen reader labels                         | Every control has an `aria-label` or visible label      |
| Color contrast                               | Minimum 4.5:1 for normal text, 3:1 for large text      |
| Error identification                         | Errors identified by icon + text, not color alone       |
| Form labels                                  | Every input has an associated `<label>` element         |
| Loading announcements                        | `aria-live` regions announce loading/completion states  |

---

## 7. Screen Documentation Checklist

Before marking a screen as "Approved", verify:

- [ ] Screen ID, name, route, and purpose are filled in.
- [ ] All controls are listed with their types and interaction behaviors.
- [ ] All five states (loading, loaded, empty, error, offline) are defined.
- [ ] All failure scenarios list the HTTP status, user-facing behavior, and recovery action.
- [ ] All user actions specify the trigger, system response, and navigation target.
- [ ] A Mermaid wireframe diagram is included showing the spatial layout.
- [ ] The wireframe follows all rules in `mermaid-standards.md`.
- [ ] Responsive behavior is documented for all breakpoints.
- [ ] Accessibility requirements are addressed.
- [ ] The screen has been validated against the SRS functional requirements it implements.
