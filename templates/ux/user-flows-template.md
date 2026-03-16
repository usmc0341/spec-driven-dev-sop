---
title: User Flows Template
owner: "[CUSTOMIZE] Product / Design Lead"
author: "[CUSTOMIZE] UX Designer or Frontend Lead"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Documents every user flow in the application as a numbered step-by-step
  narrative with a corresponding Mermaid flowchart. Flows are organized by
  category (happy path, error path, admin, first-time setup, edge cases).
  Every flow must be validated against the SRS to ensure complete coverage.
---

# User Flows

## 1. Flow Inventory

> **[CUSTOMIZE]** Add one row for every user flow in the application. Flows
> map to functional requirements in the SRS; the SRS Requirement column
> provides traceability.

| Flow ID  | Flow Name                        | Category       | Actor           | SRS Requirement  | Status   |
| -------- | -------------------------------- | -------------- | --------------- | ---------------- | -------- |
| `UF-001` | `[CUSTOMIZE] Create Resource`    | Happy Path     | `[CUSTOMIZE]`   | `[CUSTOMIZE] FR-101` | Draft |
| `UF-002` | `[CUSTOMIZE] View Resource List` | Happy Path     | `[CUSTOMIZE]`   | `[CUSTOMIZE] FR-102` | Draft |
| `UF-003` | `[CUSTOMIZE] Create Fails (Validation)` | Error Path | `[CUSTOMIZE]` | `[CUSTOMIZE] FR-101` | Draft |
| `UF-004` | `[CUSTOMIZE] Create Fails (Server)` | Error Path | `[CUSTOMIZE]`   | `[CUSTOMIZE] FR-101` | Draft |
| `UF-005` | `[CUSTOMIZE] Admin Config`       | Admin Config   | `[CUSTOMIZE]`   | `[CUSTOMIZE] FR-201` | Draft |
| `UF-006` | `[CUSTOMIZE] First-Time Setup`   | First-Time Setup | `[CUSTOMIZE]` | `[CUSTOMIZE] FR-301` | Draft |
| `UF-007` | `[CUSTOMIZE] Concurrent Edit`    | Edge Case      | `[CUSTOMIZE]`   | `[CUSTOMIZE] FR-103` | Draft |

### Inventory Rules

- Every flow has a unique Flow ID (`UF-NNN`).
- Every flow references at least one SRS functional requirement.
- Every functional requirement in the SRS should be covered by at least one flow.
- Status values: `Draft`, `In Review`, `Approved`, `Implemented`, `Tested`.

---

## 2. Flow Documentation Format

Use this format for every flow. The numbered narrative tells the story; the Mermaid diagram provides a visual reference. Both must agree.

---

## 3. Happy Path Flows

> **[CUSTOMIZE]** Replace the example flows below with your actual happy path flows.
> A happy path flow is the primary success scenario where everything works as expected.

### UF-001: [CUSTOMIZE] Create Resource

**Actor:** [CUSTOMIZE] Authenticated User
**Preconditions:** [CUSTOMIZE] User is logged in and has `resources:write` scope.
**Trigger:** [CUSTOMIZE] User clicks "Create New" button on the Resource List screen.
**SRS Requirement:** [CUSTOMIZE] FR-101

#### Narrative

1. User navigates to the Resource List screen (`/resources`).
2. User clicks the "Create New" button.
3. System displays the Resource Creation form with empty fields.
4. User fills in the required fields: [CUSTOMIZE] name, description.
5. User clicks "Save".
6. System validates the input client-side (required fields, format checks).
7. System sends `POST /v1/resources` with the form data and an idempotency key.
8. System displays a loading indicator on the Save button (disabled to prevent double-click).
9. API returns `201 Created` with the new resource.
10. System displays a success toast: "Resource created successfully."
11. System navigates to the Resource Detail screen (`/resources/{id}`).

**Postconditions:** [CUSTOMIZE] Resource exists in the system, appears in list views, and is visible to users with read access.

#### Flowchart

```mermaid
flowchart TD
    Start(["User on Resource List"]) --> ClickCreate["Clicks Create New"]
    ClickCreate --> ShowForm["Form displayed"]
    ShowForm --> FillFields["Fills required fields"]
    FillFields --> ClickSave["Clicks Save"]
    ClickSave --> ClientValidate{"Client validation<br>passes?"}
    ClientValidate -- No --> ShowErrors["Show field errors"]
    ShowErrors --> FillFields
    ClientValidate -- Yes --> SendAPI["POST /v1/resources"]
    SendAPI --> Loading["Show loading state"]
    Loading --> APISuccess{"API returns 201?"}
    APISuccess -- Yes --> Toast["Show success toast"]
    Toast --> Navigate["Navigate to detail"]
    Navigate --> Done(["Done"])
    APISuccess -- No --> ErrorFlow["See UF-003 or UF-004"]
```

---

### UF-002: [CUSTOMIZE] View Resource List

**Actor:** [CUSTOMIZE] Authenticated User
**Preconditions:** [CUSTOMIZE] User is logged in and has `resources:read` scope.
**Trigger:** [CUSTOMIZE] User navigates to `/resources`.
**SRS Requirement:** [CUSTOMIZE] FR-102

#### Narrative

1. User navigates to the Resource List screen (`/resources`).
2. System sends `GET /v1/resources?page=1&page_size=20`.
3. System displays skeleton loaders while the request is in flight.
4. API returns `200 OK` with the list envelope (items, page, page_size, total).
5. System renders the resource list with name, status, and date columns.
6. System renders pagination controls showing "Page 1 of N".
7. User can click a resource row to navigate to its detail view.
8. User can use the search input to filter resources (debounced, 300ms).
9. User can click pagination controls to load the next or previous page.

**Postconditions:** [CUSTOMIZE] User sees the current page of resources with accurate pagination metadata.

#### Flowchart

```mermaid
flowchart TD
    Start(["User navigates to list"]) --> FetchData["GET /v1/resources"]
    FetchData --> Skeleton["Show skeleton loaders"]
    Skeleton --> DataReturned{"API returns 200?"}
    DataReturned -- Yes --> HasItems{"Items exist?"}
    HasItems -- Yes --> RenderList["Render resource list"]
    HasItems -- No --> EmptyState["Show empty state CTA"]
    DataReturned -- No --> ErrorBanner["Show error banner"]
    ErrorBanner --> RetryBtn["User clicks retry"]
    RetryBtn --> FetchData
    RenderList --> UserAction{"User action?"}
    UserAction -- "Click row" --> Detail["Navigate to detail"]
    UserAction -- "Search" --> Filter["Filter and re-fetch"]
    Filter --> FetchData
    UserAction -- "Paginate" --> NextPage["Fetch next page"]
    NextPage --> FetchData
    UserAction -- "None" --> Done(["Done"])
    Detail --> Done
```

---

## 4. Error Path Flows

> **[CUSTOMIZE]** Replace the example flows below with your actual error path flows.
> An error path flow documents what happens when something fails.

### UF-003: [CUSTOMIZE] Create Fails (Validation)

**Actor:** [CUSTOMIZE] Authenticated User
**Preconditions:** [CUSTOMIZE] User is on the Resource Creation form.
**Trigger:** [CUSTOMIZE] User submits form with invalid data.
**SRS Requirement:** [CUSTOMIZE] FR-101

#### Narrative

1. User fills in the creation form with invalid data (e.g., empty required field, name exceeds 255 characters).
2. User clicks "Save".
3. System performs client-side validation.
4. **If client-side validation catches the error:**
   a. System highlights the invalid field(s) with a red border.
   b. System displays field-level error messages below each invalid field.
   c. System focuses the first invalid field.
   d. User corrects the input and resubmits (return to step 2).
5. **If client-side validation passes but server returns 400:**
   a. API returns `400 Bad Request` with error envelope containing `details` array.
   b. System maps each `details[].field` to the corresponding form field.
   c. System highlights the invalid field(s) and displays the `details[].reason` messages.
   d. System focuses the first invalid field.
   e. User corrects the input and resubmits (return to step 2).

**Postconditions:** [CUSTOMIZE] No resource is created. User sees actionable error messages and can correct their input.

#### Flowchart

```mermaid
flowchart TD
    Start(["User submits form"]) --> ClientCheck{"Client validation<br>passes?"}
    ClientCheck -- No --> HighlightClient["Highlight invalid fields"]
    HighlightClient --> FocusFirst["Focus first error"]
    FocusFirst --> UserFixes["User corrects input"]
    UserFixes --> Start
    ClientCheck -- Yes --> SendAPI["POST /v1/resources"]
    SendAPI --> ServerCheck{"API returns 400?"}
    ServerCheck -- Yes --> MapErrors["Map field errors"]
    MapErrors --> HighlightServer["Highlight fields"]
    HighlightServer --> FocusFirst
    ServerCheck -- No --> OtherOutcome["See UF-001 or UF-004"]
```

---

### UF-004: [CUSTOMIZE] Create Fails (Server Error)

**Actor:** [CUSTOMIZE] Authenticated User
**Preconditions:** [CUSTOMIZE] User is on the Resource Creation form with valid data.
**Trigger:** [CUSTOMIZE] API returns a 5xx error.
**SRS Requirement:** [CUSTOMIZE] FR-101

#### Narrative

1. User submits a valid creation form.
2. System sends `POST /v1/resources` with the form data.
3. API returns `500 Internal Server Error` with the standard error envelope.
4. System displays an error banner at the top of the form: "Something went wrong. Please try again."
5. System includes the `correlation_id` in the error banner for support reference.
6. System keeps the form data intact (does not clear the form).
7. System re-enables the Save button.
8. User can click "Try Again" to resubmit with the same idempotency key (safe because of idempotency).
9. If the retry succeeds, flow continues as UF-001 step 9.
10. If the retry fails again, user can contact support with the correlation ID.

**Postconditions:** [CUSTOMIZE] User's input is preserved. User has a correlation ID for support. No duplicate resources are created due to idempotency.

#### Flowchart

```mermaid
flowchart TD
    Start(["API returns 500"]) --> ShowBanner["Show error banner"]
    ShowBanner --> ShowCorrelation["Display correlation ID"]
    ShowCorrelation --> KeepForm["Keep form data intact"]
    KeepForm --> EnableSave["Re-enable Save button"]
    EnableSave --> UserChoice{"User action?"}
    UserChoice -- "Try Again" --> Retry["Resubmit with same key"]
    Retry --> RetryResult{"Retry succeeds?"}
    RetryResult -- Yes --> Success["See UF-001 step 9"]
    RetryResult -- No --> ShowBanner
    UserChoice -- "Contact Support" --> Support["Copy correlation ID"]
    Support --> Done(["Done"])
```

---

## 5. Admin Configuration Flows

> **[CUSTOMIZE]** Replace the example flow below with your actual admin flows.
> Admin flows cover system configuration, user management, and operational tasks.

### UF-005: [CUSTOMIZE] Admin Updates Configuration

**Actor:** [CUSTOMIZE] Admin User
**Preconditions:** [CUSTOMIZE] User has `admin:write` scope.
**Trigger:** [CUSTOMIZE] Admin navigates to Settings screen.
**SRS Requirement:** [CUSTOMIZE] FR-201

#### Narrative

1. Admin navigates to the Settings screen (`/settings`).
2. System fetches current configuration via `GET /v1/settings`.
3. System displays the settings form pre-populated with current values.
4. Admin modifies one or more settings.
5. Admin clicks "Save Changes".
6. System sends `PUT /v1/settings` with the updated values and an idempotency key.
7. API returns `200 OK` with the updated configuration.
8. System displays a success toast: "Settings updated."
9. System reloads any in-memory configuration that depends on the changed settings.

**Postconditions:** [CUSTOMIZE] Settings are persisted. All system components using these settings reflect the new values within the configured propagation delay.

#### Flowchart

```mermaid
flowchart TD
    Start(["Admin opens Settings"]) --> Fetch["GET /v1/settings"]
    Fetch --> ShowForm["Display settings form"]
    ShowForm --> Edit["Admin modifies values"]
    Edit --> Save["Clicks Save Changes"]
    Save --> Validate{"Validation passes?"}
    Validate -- No --> ShowErrors["Show field errors"]
    ShowErrors --> Edit
    Validate -- Yes --> SendAPI["PUT /v1/settings"]
    SendAPI --> Result{"API returns 200?"}
    Result -- Yes --> Toast["Show success toast"]
    Toast --> Reload["Reload config"]
    Reload --> Done(["Done"])
    Result -- No --> ErrorBanner["Show error banner"]
    ErrorBanner --> Edit
```

---

## 6. First-Time Setup Flows

> **[CUSTOMIZE]** Replace the example flow below with your actual onboarding flows.
> First-time setup flows cover what happens when a user or organization uses
> the system for the first time.

### UF-006: [CUSTOMIZE] First-Time User Setup

**Actor:** [CUSTOMIZE] New User
**Preconditions:** [CUSTOMIZE] User has just created an account or been invited.
**Trigger:** [CUSTOMIZE] User logs in for the first time.
**SRS Requirement:** [CUSTOMIZE] FR-301

#### Narrative

1. User completes authentication (login or accept-invitation flow).
2. System detects this is the user's first login (no profile data exists).
3. System redirects to the onboarding wizard (`/onboarding`).
4. **Step 1 of N:** User enters profile information (display name, timezone).
5. User clicks "Next".
6. **Step 2 of N:** [CUSTOMIZE] User configures preferences or connects integrations.
7. User clicks "Next".
8. **Step N of N:** [CUSTOMIZE] System displays a summary of the setup.
9. User clicks "Complete Setup".
10. System sends the configuration to the API.
11. System marks the user as onboarded (prevents re-showing the wizard).
12. System navigates to the Dashboard (`/dashboard`).

**Postconditions:** [CUSTOMIZE] User profile is populated. Preferences are saved. Onboarding wizard does not appear on subsequent logins.

#### Flowchart

```mermaid
flowchart TD
    Start(["First login detected"]) --> Redirect["Redirect to onboarding"]
    Redirect --> Step1["Step 1: Profile info"]
    Step1 --> Next1["Clicks Next"]
    Next1 --> Valid1{"Step 1 valid?"}
    Valid1 -- No --> Errors1["Show errors"]
    Errors1 --> Step1
    Valid1 -- Yes --> Step2["Step 2: Preferences"]
    Step2 --> Next2["Clicks Next"]
    Next2 --> Valid2{"Step 2 valid?"}
    Valid2 -- No --> Errors2["Show errors"]
    Errors2 --> Step2
    Valid2 -- Yes --> Summary["Summary screen"]
    Summary --> Complete["Clicks Complete Setup"]
    Complete --> SaveAPI["Save to API"]
    SaveAPI --> MarkDone["Mark as onboarded"]
    MarkDone --> Dashboard["Navigate to Dashboard"]
    Dashboard --> Done(["Done"])
```

---

## 7. Edge Case Flows

> **[CUSTOMIZE]** Replace the example flow below with your actual edge case flows.
> Edge cases cover concurrent access, race conditions, stale data, and boundary conditions.

### UF-007: [CUSTOMIZE] Concurrent Edit Conflict

**Actor:** [CUSTOMIZE] Two Authenticated Users editing the same resource
**Preconditions:** [CUSTOMIZE] Both users have the resource detail page open.
**Trigger:** [CUSTOMIZE] User B saves after User A has already saved.
**SRS Requirement:** [CUSTOMIZE] FR-103

#### Narrative

1. User A opens Resource Detail (`/resources/123`) and begins editing.
2. User B opens the same Resource Detail (`/resources/123`) and begins editing.
3. User A saves changes. API returns `200 OK`. Resource version increments to `v2`.
4. User B saves changes (based on `v1`).
5. System sends `PUT /v1/resources/123` with `If-Match: v1` header.
6. API detects the version mismatch and returns `409 Conflict`.
7. System displays a conflict resolution dialog to User B.
8. Dialog shows: User B's changes, the current server state (User A's changes), and options.
9. User B chooses to:
   a. **Overwrite:** Force-save their version (sends with `If-Match: v2`), or
   b. **Merge:** Manually review and combine both sets of changes, or
   c. **Discard:** Reload the page with the latest version and start over.
10. System completes the chosen action.

**Postconditions:** [CUSTOMIZE] No data is silently lost. The user who encounters the conflict is given full context and explicit choices.

#### Flowchart

```mermaid
flowchart TD
    Start(["User B saves stale data"]) --> SendPut["PUT with If-Match: v1"]
    SendPut --> Conflict{"API returns 409?"}
    Conflict -- No --> Success["Save succeeded"]
    Success --> Done(["Done"])
    Conflict -- Yes --> ShowDialog["Show conflict dialog"]
    ShowDialog --> Choice{"User B chooses?"}
    Choice -- "Overwrite" --> ForceSave["PUT with current version"]
    ForceSave --> Done
    Choice -- "Merge" --> MergeView["Show diff view"]
    MergeView --> MergeSave["Save merged version"]
    MergeSave --> Done
    Choice -- "Discard" --> Reload["Reload latest version"]
    Reload --> Done
```

---

## 8. Validating Flows Against the SRS

After documenting all flows, perform the following validation:

### 8.1 Coverage Check

For every functional requirement in the SRS, verify that at least one user flow covers it:

> **[CUSTOMIZE]** Fill in this traceability matrix.

| SRS Requirement | Description                        | Covered By Flow(s)     | Gap? |
| --------------- | ---------------------------------- | ---------------------- | ---- |
| `FR-101`        | `[CUSTOMIZE] Create Resource`      | `UF-001, UF-003, UF-004` | No |
| `FR-102`        | `[CUSTOMIZE] View Resource List`   | `UF-002`               | No   |
| `FR-103`        | `[CUSTOMIZE] Edit Resource`        | `UF-007`               | No   |
| `FR-201`        | `[CUSTOMIZE] Admin Configuration`  | `UF-005`               | No   |
| `FR-301`        | `[CUSTOMIZE] First-Time Setup`     | `UF-006`               | No   |

### 8.2 Validation Checklist

- [ ] Every SRS functional requirement has at least one happy path flow.
- [ ] Every SRS functional requirement has at least one error path flow.
- [ ] Every flow references a specific SRS requirement ID.
- [ ] Every flow has both a numbered narrative and a Mermaid flowchart.
- [ ] The narrative and flowchart agree (no steps in one that are missing from the other).
- [ ] All actor preconditions match the SRS's actor definitions.
- [ ] All API endpoints referenced in flows match the API contract spec.
- [ ] Error responses reference the standard error envelope codes.
- [ ] Flows that involve data mutation reference idempotency handling.
- [ ] All Mermaid diagrams follow the rules in `mermaid-standards.md`.

---

## 9. Flow Documentation Checklist

Before marking a flow as "Approved", verify:

- [ ] Flow ID, name, category, actor, and SRS requirement are filled in.
- [ ] Preconditions and trigger are documented.
- [ ] Numbered narrative covers every step from trigger to postcondition.
- [ ] Postconditions are documented and testable.
- [ ] Mermaid flowchart matches the narrative step-by-step.
- [ ] Flowchart follows all rules in `mermaid-standards.md`.
- [ ] Error branches lead to specific error path flow IDs.
- [ ] The flow has been reviewed by the product owner or UX designer.
