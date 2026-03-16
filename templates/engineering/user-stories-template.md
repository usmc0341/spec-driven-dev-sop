# User Stories Template

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | User Stories Template                                        |
| **Owner**     | Product Lead                                                 |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Active                                                       |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Provides the canonical format for writing user stories with independently testable acceptance criteria. Includes guidance on common anti-patterns, worked examples of strong vs. weak stories, and a quality checklist so that every story entering a sprint meets the Definition of Ready. |

---

## User Story Format

```
As a [persona],
I can [action/capability]
so that [outcome/value].
```

### Field Definitions

| Field       | What to Write                                                                                                                                                                                                   | Common Mistake                                                                                     |
|-------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|
| **Persona** | A named persona or role from your product's user base. Use a specific role, not "user." Examples: "warehouse operator," "billing administrator," "API consumer," "on-call SRE."                                  | Writing "As a user" (too generic) or "As a developer" when the feature is for end users.           |
| **Action**  | A concrete capability the persona gains. Use active voice. State what the persona *does*, not what the system does internally. The action should be testable: you can demonstrate it in a demo.                  | Describing implementation ("As a user, I can have the system use Redis caching") instead of behavior. |
| **Outcome** | The business or personal value the persona receives. Explains *why* the action matters. Should connect to a product goal, KPI, or pain point. If you cannot articulate the outcome, question whether the story is needed. | Restating the action ("so that I can do the thing I just said") or omitting the outcome entirely.  |

---

## Acceptance Criteria Format

Acceptance criteria are numbered, independently testable conditions that must ALL be true for the story to be considered Done.

### Recommended Format: Given/When/Then

```
AC-1: Given [precondition],
      when [action],
      then [observable outcome].
```

### Rules for Acceptance Criteria

1. **Numbered.** Every AC has a unique number (AC-1, AC-2, ...) for traceability. Tests, PR descriptions, and QA reports reference ACs by number.
2. **Independently testable.** Each AC can be verified in isolation without depending on the outcome of another AC. If two ACs are inseparable, combine them into one.
3. **Observable outcome.** The "then" clause describes something a human or automated test can observe: a UI element, an API response, a database state, a log entry, an email. "The system is faster" is not observable. "Response time is under 200ms at P99" is.
4. **No implementation details.** ACs describe *what* the system does, not *how* it does it. "Then the result is cached" prescribes implementation. "Then subsequent identical requests return within 50ms" describes behavior.
5. **Include negative cases.** At least one AC should describe what happens when things go wrong: invalid input, unauthorized access, network failure, empty state.
6. **Finite and complete.** A story with more than 8-10 ACs is likely too large. Split it. A story with only 1 AC is likely too vague. Add edge cases.

---

## Common Anti-Patterns

### Anti-Pattern 1: The Epic Disguised as a Story

**Problem:** The story is so large it cannot be completed in a single sprint. It has 15+ acceptance criteria and touches multiple services.

**Symptom:** "As an admin, I can manage all aspects of user accounts so that user administration is complete."

**Fix:** Split into vertical slices. Each story delivers a thin, end-to-end piece of value: "...I can create a user account," "...I can deactivate a user account," "...I can reset a user's password."

### Anti-Pattern 2: The Technical Task Wearing a Story Costume

**Problem:** The story describes an internal system change with no user-visible outcome. It uses story format but the persona and outcome are forced.

**Symptom:** "As a developer, I can refactor the payment module so that the code is cleaner."

**Fix:** Either write it as a technical task (no story format needed) or find the real user value: "As a billing administrator, I can view payment history within 2 seconds so that I can resolve customer disputes faster" (which may require the refactor).

### Anti-Pattern 3: The Acceptance Criteria Vacuum

**Problem:** The story has zero acceptance criteria or has ACs like "Works as expected."

**Symptom:** "As a customer, I can search for products so that I can find what I want. AC: Search works."

**Fix:** Define specific, testable behaviors. What search fields are supported? What happens with no results? How are results sorted? What is the maximum response time?

### Anti-Pattern 4: Implementation-Prescriptive ACs

**Problem:** Acceptance criteria dictate the technical solution instead of the desired behavior.

**Symptom:** "AC-1: The system uses Elasticsearch for search. AC-2: Results are stored in Redis."

**Fix:** Rewrite to describe behavior: "AC-1: Search returns results within 500ms for queries up to 100 characters. AC-2: Search supports filtering by category, price range, and availability."

### Anti-Pattern 5: The Gold-Plated Story

**Problem:** The story includes "nice to have" features mixed with must-haves, making it impossible to know when it is truly done.

**Symptom:** ACs include phrases like "ideally," "if time permits," "bonus if."

**Fix:** Move nice-to-haves into separate stories with their own priority. Every AC in a story is required for Done.

### Anti-Pattern 6: The Orphan Story

**Problem:** The story has no connection to a larger epic, goal, or KPI. It exists because someone thought of it, not because it was prioritized against alternatives.

**Symptom:** No epic link, no goal reference, and when asked "why are we building this?" the answer is "because it was in the backlog."

**Fix:** Every story must trace to a product goal or OKR. If it cannot, it is either misprioritized or should be removed.

---

## Worked Examples

### Example 1: Strong Story and ACs

```
As a warehouse operator,
I can scan a package barcode to record its arrival
so that inventory counts update in real-time and I do not need to enter data manually.
```

**Acceptance Criteria:**

```
AC-1: Given the operator is on the "Receive Shipment" screen,
      when they scan a valid barcode using the handheld scanner,
      then the package is recorded as "Received" with a timestamp accurate to the second.

AC-2: Given the operator scans a valid barcode,
      when the scan is recorded,
      then the inventory count for the corresponding SKU increases by the package quantity
      and the updated count is visible on the inventory dashboard within 5 seconds.

AC-3: Given the operator scans a barcode that does not match any expected shipment,
      when the scan is processed,
      then an "Unrecognized Barcode" error is displayed with the scanned value,
      and the operator can choose to retry, manually enter a shipment ID, or skip.

AC-4: Given the operator scans a barcode that has already been recorded as received,
      when the scan is processed,
      then a "Duplicate Scan" warning is displayed with the original receipt timestamp,
      and the inventory count is NOT incremented again.

AC-5: Given the scanner loses network connectivity,
      when the operator scans a barcode,
      then the scan is queued locally on the device
      and synced automatically when connectivity is restored,
      with a visible indicator showing N pending syncs.
```

**Why this is strong:**
- Persona is specific (warehouse operator, not "user").
- Action is concrete and demonstrable (scan a barcode).
- Outcome has clear value (real-time inventory, no manual entry).
- ACs are numbered and independently testable.
- Includes happy path (AC-1, AC-2), error path (AC-3), edge case (AC-4), and degraded mode (AC-5).
- No implementation details prescribed.

---

### Example 2: Weak Story (Before) and Improved Story (After)

#### WEAK (Before)

```
As a user,
I can search for things
so that I find them.
```

**Acceptance Criteria:**
```
AC-1: Search works.
AC-2: Results are displayed.
```

**What is wrong:**
- "User" is too generic. Who is searching? A customer? An admin? An API consumer?
- "Search for things" is vague. What entity? What fields?
- "Find them" restates the action; it does not explain value.
- ACs are not testable. "Search works" by what definition?

#### STRONG (After)

```
As a retail customer on the mobile app,
I can search the product catalog by name or category
so that I can find and purchase products without browsing the full catalog.
```

**Acceptance Criteria:**

```
AC-1: Given the customer types at least 2 characters in the search bar,
      when they submit the search (tap the search icon or press Enter),
      then matching products are displayed in a list sorted by relevance,
      and the search completes within 800ms as measured by the client.

AC-2: Given the customer submits a search,
      when results are returned,
      then each result displays the product name, thumbnail image, price, and availability status.

AC-3: Given the customer searches for a term with no matching products,
      when results are returned,
      then a "No results found" message is displayed
      with a suggestion to "Try a different search term or browse categories."

AC-4: Given the customer submits a search with special characters or SQL keywords,
      when the search is processed,
      then the input is handled safely (no errors, no injection) and results reflect
      a literal text search of the input.

AC-5: Given the customer submits a search that matches more than 50 products,
      when results are displayed,
      then the first 20 results load immediately and additional results load on scroll
      (infinite scroll or "Load More" button).
```

---

### Example 3: API / Backend Story

```
As an API consumer integrating with the Order Service,
I can retrieve order history for a customer via GET /api/v2/customers/{id}/orders
so that I can display past orders in downstream applications without direct database access.
```

**Acceptance Criteria:**

```
AC-1: Given a valid customer ID and a valid API key,
      when GET /api/v2/customers/{id}/orders is called,
      then the response is 200 OK with a JSON array of order objects sorted by date descending,
      each containing: orderId, orderDate, status, totalAmount, and currency.

AC-2: Given a valid request,
      when the customer has no orders,
      then the response is 200 OK with an empty array ([]), not 404.

AC-3: Given an invalid or missing API key,
      when the endpoint is called,
      then the response is 401 Unauthorized with an error object containing
      code "INVALID_API_KEY" and a human-readable message.

AC-4: Given a customer ID that does not exist,
      when the endpoint is called,
      then the response is 404 Not Found with an error object containing
      code "CUSTOMER_NOT_FOUND".

AC-5: Given a customer with more than 100 orders,
      when the endpoint is called without pagination parameters,
      then the response returns the first 50 orders with a "nextCursor" field
      for subsequent pages.

AC-6: Given a valid request,
      when the endpoint is called,
      then the response includes standard headers: X-Request-Id, X-RateLimit-Remaining,
      and the response is served within 300ms at P95 under normal load.
```

---

## Story Quality Checklist

Before a story enters a sprint, verify it against this checklist (aligns with Definition of Ready):

- [ ] **Persona is specific.** Not "user" or "developer" unless that is genuinely the role.
- [ ] **Action is a user behavior, not a system behavior.** The persona does something; the system responds.
- [ ] **Outcome explains value.** If you remove the outcome, the story loses meaning.
- [ ] **Acceptance criteria are numbered.** AC-1, AC-2, etc.
- [ ] **Each AC is independently testable.** An automated or manual test can verify it in isolation.
- [ ] **ACs describe observable outcomes.** Not internal states or implementation steps.
- [ ] **At least one negative/error AC exists.** What happens when things go wrong?
- [ ] **No implementation prescribed in ACs.** No technology names, no database tables, no library references.
- [ ] **Story is small enough for one sprint.** If it has more than 8-10 ACs, split it.
- [ ] **Story traces to a goal.** It links to an epic, OKR, or product initiative.

---

## Story Template (Copy-Paste Ready)

```markdown
## [CUSTOMIZE] [Story Title]

**Story ID:** [CUSTOMIZE] [PROJ-NNNN]
**Epic:** [CUSTOMIZE] [Epic name or link]
**Priority:** [CUSTOMIZE] [Critical / High / Medium / Low]
**Estimated effort:** [CUSTOMIZE] [Story points or T-shirt size]

### User Story

As a [CUSTOMIZE] [specific persona],
I can [CUSTOMIZE] [concrete action]
so that [CUSTOMIZE] [measurable outcome or value].

### Acceptance Criteria

AC-1: Given [CUSTOMIZE] [precondition],
      when [CUSTOMIZE] [action],
      then [CUSTOMIZE] [observable outcome].

AC-2: Given [CUSTOMIZE] [precondition],
      when [CUSTOMIZE] [action],
      then [CUSTOMIZE] [observable outcome].

AC-3: Given [CUSTOMIZE] [precondition — error/edge case],
      when [CUSTOMIZE] [action],
      then [CUSTOMIZE] [observable outcome for failure mode].

### Notes

[CUSTOMIZE] Any additional context, design links, technical constraints, or open questions.

### Dependencies

[CUSTOMIZE] [List any dependencies on other stories, teams, or services.]
```

---

## Revision History

| Version | Date       | Author      | Changes                          |
|---------|------------|-------------|----------------------------------|
| 1.0     | 2026-03-16 | [CUSTOMIZE] | Initial template created         |
