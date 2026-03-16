---
title: Mermaid Diagram Standards
owner: "[CUSTOMIZE] Engineering Team Lead"
author: "[CUSTOMIZE] Technical Documentation Lead"
status: Template
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Defines the five mandatory rules for writing Mermaid diagrams that render
  correctly and consistently across all tools (GitHub, GitLab, VS Code,
  Confluence, Notion, documentation sites). Every Mermaid diagram in this
  repository and in all projects bootstrapped from this SOP must follow
  these rules. Each rule includes valid and invalid examples, the rationale,
  and the common mistakes that break rendering.
---

# Mermaid Diagram Standards

These five rules prevent the most common Mermaid rendering failures. They apply to every diagram type: flowchart, sequence, class, state, ER, Gantt, and pie.

---

## Rule 1: Double-Quote Labels with Special Characters

**Any label containing special characters, punctuation, parentheses, brackets, braces, pipes, or angle brackets must be wrapped in double quotes inside square brackets.**

Mermaid's parser uses characters like `()`, `{}`, `[]`, `|`, `<`, `>`, `;`, and `#` as syntax delimiters. When these appear inside a label without quoting, the parser misinterprets them as structural tokens, causing rendering failures or mangled output.

### Valid Examples

```mermaid
flowchart LR
    A["User clicks (submit)"] --> B["Validate input"]
    C["Status: active"] --> D["Send notification"]
    E["Error #404"] --> F["Show 'not found' page"]
    G["Price > $100?"] --> H["Apply discount"]
    I["Tags: [urgent]"] --> J["Route to on-call"]
```

### Invalid Examples (DO NOT USE)

```
flowchart LR
    A[User clicks (submit)] --> B[Validate input]
    %% BROKEN: Mermaid interprets (submit) as a rounded node shape

    C[Status: active] --> D[Send notification]
    %% BROKEN: The colon may break parsing in some renderers

    E[Error #404] --> F[Show 'not found' page]
    %% BROKEN: # is used for comments and hex colors in some contexts

    G[Price > $100?] --> H[Apply discount]
    %% BROKEN: > is a Mermaid shape delimiter (asymmetric shape)

    I[Tags: [urgent]] --> J[Route to on-call]
    %% BROKEN: Nested brackets confuse the parser
```

### When to Quote

| Contains                          | Quote Required | Example                             |
| --------------------------------- | -------------- | ----------------------------------- |
| Parentheses `()`                  | Yes            | `["Function call (async)"]`         |
| Colon `:`                         | Yes            | `["Status: pending"]`               |
| Hash `#`                          | Yes            | `["Error #500"]`                    |
| Angle brackets `<>`               | Yes            | `["Compare a > b"]`                 |
| Square brackets `[]`              | Yes            | `["Array [0..n]"]`                  |
| Curly braces `{}`                 | Yes            | `["Config {json}"]`                 |
| Pipe `|`                          | Yes            | `["A or B"]` (avoid pipe entirely)  |
| Semicolon `;`                     | Yes            | `["Step 1; Step 2"]`               |
| Single quotes `'`                 | Yes            | `["User's profile"]`               |
| Ampersand `&`                     | Yes            | `["Read & Write"]`                  |
| Only letters, numbers, spaces     | No             | `[Simple Label]`                    |

**Rule of thumb:** If the label is more than two plain words, quote it. The cost of unnecessary quoting is zero; the cost of missing a quote is a broken diagram.

---

## Rule 2: Use `<br>` for Line Breaks

**Use `<br>` for line breaks inside labels. Never use `\n`, literal newlines, or any other line break syntax.**

Mermaid renders labels as HTML fragments. The `<br>` tag is the only reliable way to insert a line break that works across all renderers. The escape sequence `\n` is not interpreted by Mermaid and renders as the literal characters `\n`.

### Valid Examples

```mermaid
flowchart TD
    A["Validate input<br>and sanitize"] --> B["Save to<br>database"]
    C["Step 1: Check auth<br>Step 2: Load data<br>Step 3: Render"] --> D["Done"]
```

### Invalid Examples (DO NOT USE)

```
flowchart TD
    A["Validate input\nand sanitize"] --> B["Save to\ndatabase"]
    %% BROKEN: \n renders literally as the text "\n"

    C["Validate input
    and sanitize"] --> D["Save"]
    %% BROKEN: Literal newline inside a label breaks the parser

    E["Validate input\\nand sanitize"] --> F["Save"]
    %% BROKEN: Escaped backslash still does not produce a line break
```

### Common Mistakes

| Mistake                                | What Happens                              | Fix                          |
| -------------------------------------- | ----------------------------------------- | ---------------------------- |
| Using `\n`                             | Renders as literal `\n` text              | Replace with `<br>`          |
| Using a literal newline in the string  | Parser error; diagram fails to render     | Replace with `<br>`          |
| Using `<br/>` (self-closing)           | Works in most renderers but not all       | Use `<br>` without the slash |
| Using `<BR>` (uppercase)               | Works in most renderers but not all       | Use lowercase `<br>`         |

---

## Rule 3: Declare Direction Explicitly

**Every diagram must declare its layout direction on the first line. Never rely on Mermaid's default direction.**

Different Mermaid versions and renderers have different default directions. Relying on the default produces inconsistent layouts across tools. Declaring the direction explicitly guarantees consistent rendering everywhere.

### Valid Examples

```mermaid
flowchart TD
    A["Start"] --> B["Process"] --> C["End"]
```

```mermaid
flowchart LR
    A["Input"] --> B["Transform"] --> C["Output"]
```

```mermaid
sequenceDiagram
    %% Sequence diagrams are always left-to-right; direction is implicit in the diagram type
    participant Client
    participant Server
    Client->>Server: Request
    Server-->>Client: Response
```

### Direction Options

| Direction | Meaning         | Best For                                          |
| --------- | --------------- | ------------------------------------------------- |
| `TD`      | Top to Down     | Page layouts, vertical workflows, hierarchies     |
| `TB`      | Top to Bottom   | Same as TD (alias)                                |
| `LR`      | Left to Right   | Pipelines, horizontal sequences, timelines        |
| `RL`      | Right to Left   | Rarely used; RTL language workflows                |
| `BT`      | Bottom to Top   | Rarely used; dependency inversion diagrams         |

### Invalid Examples (DO NOT USE)

```
flowchart
    A["Start"] --> B["End"]
    %% BROKEN: No direction declared; relies on renderer default

graph
    A["Start"] --> B["End"]
    %% BROKEN: "graph" is legacy syntax; use "flowchart" with explicit direction
```

### Common Mistakes

| Mistake                                | What Happens                                              | Fix                           |
| -------------------------------------- | --------------------------------------------------------- | ----------------------------- |
| Omitting direction                     | Different renderers pick different defaults                | Add `TD`, `LR`, etc.         |
| Using `graph` instead of `flowchart`   | `graph` is older syntax with fewer features               | Use `flowchart` + direction   |
| Changing direction mid-diagram         | Not supported; only the first direction declaration works | Pick one direction for the entire diagram |

---

## Rule 4: Use Stable, Short Node IDs

**Every node must have a short, descriptive, stable ID. IDs must not change when labels are edited. IDs must be unique within the diagram.**

Node IDs are the anchors for edges (arrows). If an ID changes, every edge referencing that node breaks. Short IDs are easier to read in the source. Descriptive IDs make the source self-documenting without reading the labels.

### Valid Examples

```mermaid
flowchart TD
    Start(["User submits form"]) --> Validate["Validate input"]
    Validate --> CheckAuth{"Authenticated?"}
    CheckAuth -- Yes --> Process["Process request"]
    CheckAuth -- No --> Login["Redirect to login"]
    Process --> Done(["Complete"])
```

**Why these are good:**

- `Start`, `Validate`, `CheckAuth`, `Process`, `Login`, `Done` are short and descriptive.
- Changing the label text (e.g., "Validate input" to "Validate and sanitize") does not change the ID.
- Every ID is unique.

### Invalid Examples (DO NOT USE)

```
flowchart TD
    User submits form --> Validate input
    %% BROKEN: Multi-word IDs without brackets are parsed incorrectly

    A --> B --> C --> D --> E
    %% BAD: Single-letter IDs are meaningless; impossible to maintain

    ValidateTheUserInputAndSanitizeAllFields --> ProcessRequest
    %% BAD: IDs are too long; difficult to read and reference

    Step1["Validate"] --> Step1["Process"]
    %% BROKEN: Duplicate ID "Step1"; second definition overwrites the first
```

### ID Naming Rules

| Rule                                    | Example                    | Rationale                              |
| --------------------------------------- | -------------------------- | -------------------------------------- |
| Use camelCase or PascalCase             | `checkAuth`, `CheckAuth`   | Readable without spaces                |
| Keep under 15 characters                | `ValidateIn`, `SendEmail`  | Keeps diagram source clean             |
| Use domain-meaningful names             | `SaveOrder`, `NotifyUser`  | Self-documenting                       |
| Never use single letters                | ~~`A`, `B`, `C`~~         | Impossible to understand or maintain   |
| Never use numbers alone                 | ~~`1`, `2`, `3`~~         | Not descriptive                        |
| Append type suffixes for clarity        | `AuthCheck`, `SaveBtn`     | Distinguishes similar concepts         |

### Stability Rule

When you edit a label, do **not** change the node ID:

```
%% BEFORE:
Validate["Validate input"]

%% AFTER (correct — ID stays the same):
Validate["Validate and sanitize input"]

%% AFTER (wrong — ID changed, all edges break):
ValidateAndSanitize["Validate and sanitize input"]
```

---

## Rule 5: Maximum Five Words per Label

**Every node label and edge label must contain five words or fewer per line. Use `<br>` to break longer text into multiple lines.**

Long labels cause nodes to stretch, breaking the diagram layout. They also overflow on smaller screens and in narrow documentation panels. Five words per line keeps nodes compact and diagrams readable.

### Valid Examples

```mermaid
flowchart TD
    A["Validate user input"] --> B["Save to database"]
    B --> C{"Operation succeeded?"}
    C -- Yes --> D["Return success response"]
    C -- No --> E["Log error<br>and notify team"]
```

### Invalid Examples (DO NOT USE)

```
flowchart TD
    A["Validate the user input data from the form submission"] --> B["Save the validated record to the primary database"]
    %% BAD: Labels are 9+ words; nodes will be enormous

    C -- "The operation succeeded and all downstream systems confirmed" --> D["Done"]
    %% BAD: Edge label is 9 words; will overlap with other edges
```

### How to Shorten Labels

| Too Long                                          | Shortened (5 words)              | Technique            |
| ------------------------------------------------- | -------------------------------- | -------------------- |
| "Validate the user input data"                    | "Validate user input"            | Remove filler words  |
| "Save the record to the database"                 | "Save to database"               | Remove articles       |
| "Check if the user is authenticated"              | "User authenticated?"            | Rephrase as question  |
| "Send email notification to the admin"            | "Notify admin<br>via email"      | Split with `<br>`    |
| "Log the error and send alert to ops"             | "Log error<br>and alert ops"     | Split with `<br>`    |

### Edge Labels

Edge labels (text on arrows) follow the same 5-word rule:

```mermaid
flowchart LR
    A["Check balance"] -- "Sufficient funds" --> B["Process payment"]
    A -- "Insufficient funds" --> C["Decline transaction"]
```

---

## Quick Reference Card

| Rule | Summary                                | Memory Aid                            |
| ---- | -------------------------------------- | ------------------------------------- |
| 1    | Double-quote labels with special chars | "When in doubt, quote it out"         |
| 2    | `<br>` for line breaks                 | "HTML breaks, not backslash-n"        |
| 3    | Declare direction explicitly           | "Every diagram starts with a compass" |
| 4    | Stable short node IDs                  | "IDs are anchors, not labels"         |
| 5    | Max 5 words per label line             | "If it wraps, it breaks"             |

---

## Common Mistakes That Break Rendering

This section collects the most frequent Mermaid authoring errors across all diagram types.

### Mistake 1: Unquoted Parentheses in Labels

```
%% BROKEN:
A[User clicks (submit)] --> B[Done]

%% FIXED:
A["User clicks (submit)"] --> B["Done"]
```

**Why it breaks:** Mermaid uses `()` to define rounded (stadium) node shapes. The parser interprets `(submit)` as a shape definition, not label text.

### Mistake 2: Using \n for Line Breaks

```
%% BROKEN:
A["Line one\nLine two"] --> B["Done"]

%% FIXED:
A["Line one<br>Line two"] --> B["Done"]
```

**Why it breaks:** Mermaid does not process `\n` as an escape sequence. It renders as the literal characters backslash-n.

### Mistake 3: Omitting Direction

```
%% BROKEN (inconsistent across renderers):
flowchart
    A --> B

%% FIXED:
flowchart TD
    A["Start"] --> B["End"]
```

**Why it breaks:** GitHub renders `flowchart` without direction as TD, but some VS Code extensions render it as LR. The diagram looks different depending on where it is viewed.

### Mistake 4: Duplicate Node IDs

```
%% BROKEN:
flowchart TD
    A["Validate"] --> B["Process"]
    A["Save"] --> C["Done"]
    %% Second A["Save"] overwrites A["Validate"]; edge from A to B now says "Save"

%% FIXED:
flowchart TD
    Validate["Validate"] --> Process["Process"]
    Save["Save"] --> Done["Done"]
```

**Why it breaks:** Mermaid uses the last label definition for a given ID. The first label is silently overwritten, producing a confusing diagram.

### Mistake 5: Extremely Long Labels

```
%% BROKEN (layout breaks):
flowchart LR
    A["This is a very long label that describes every detail of what this node does including all the edge cases and error handling"] --> B["Done"]

%% FIXED:
flowchart LR
    A["Validate and process<br>all edge cases"] --> B["Done"]
```

**Why it breaks:** The node stretches to fit the text, pushing other nodes off-screen or overlapping them. On mobile or narrow panels, the diagram becomes unreadable.

### Mistake 6: Using `graph` Instead of `flowchart`

```
%% OUTDATED:
graph TD
    A --> B

%% PREFERRED:
flowchart TD
    A["Start"] --> B["End"]
```

**Why it matters:** `graph` is legacy syntax. `flowchart` supports more node shapes, subgraph nesting, and better layout algorithms. New diagrams should always use `flowchart`.

### Mistake 7: Special Characters in Node IDs

```
%% BROKEN:
flowchart TD
    user-input["Input"] --> validate_data["Validate"]
    %% Hyphens in IDs cause parser errors in some versions

%% FIXED:
flowchart TD
    UserInput["Input"] --> ValidateData["Validate"]
```

**Why it breaks:** Mermaid node IDs should be alphanumeric. Hyphens, dots, and other special characters in IDs can cause parser errors depending on the Mermaid version and renderer.

### Mistake 8: Unescaped Quotes Inside Labels

```
%% BROKEN:
flowchart TD
    A["User says "hello""] --> B["Done"]

%% FIXED (rephrase to avoid nested quotes):
flowchart TD
    A["User sends greeting"] --> B["Done"]
```

**Why it breaks:** Nested double quotes close the label prematurely. The remaining text becomes invalid syntax. The best fix is to rephrase the label to avoid nested quotes entirely.

---

## Diagram Type Reference

| Diagram Type      | Direction Declaration    | Notes                                          |
| ----------------- | ------------------------ | ---------------------------------------------- |
| `flowchart`       | `flowchart TD` / `LR`   | Most common; use for workflows and layouts     |
| `sequenceDiagram` | Implicit LR              | Direction is always left-to-right              |
| `classDiagram`    | N/A                      | Layout is automatic                            |
| `stateDiagram-v2` | `direction LR` / `TB`   | Direction declared inside the diagram body     |
| `erDiagram`       | N/A                      | Layout is automatic                            |
| `gantt`           | Implicit LR (timeline)   | Direction is always left-to-right              |
| `pie`             | N/A                      | Circular layout                                |

---

## Validation Checklist

Before committing any Mermaid diagram, verify:

- [ ] All labels with special characters are double-quoted (Rule 1).
- [ ] All line breaks use `<br>`, not `\n` (Rule 2).
- [ ] Direction is explicitly declared (Rule 3).
- [ ] All node IDs are short, descriptive, unique, and alphanumeric (Rule 4).
- [ ] All labels are 5 words or fewer per line (Rule 5).
- [ ] The diagram renders correctly in at least two viewers (e.g., GitHub + VS Code).
- [ ] No duplicate node IDs exist in the diagram.
- [ ] No `graph` keyword is used (use `flowchart` instead).
