---
name: uml-generator
description: Use when generating UML diagrams (class, sequence, state, activity, data flow, architecture) as Mermaid syntax
---

# UML Generator

## Trigger Conditions

Activate this skill when any of the following are true:

- The user says "generate UML", "create diagrams", or "build the diagram library".
- The SDD is complete and the project is advancing to Step 7 in `new-project-protocol.md`.
- The user needs to visualize architecture, data flows, entity relationships, or behavioral sequences.
- A specific diagram type is requested (class diagram, sequence diagram, state diagram, etc.).
- An existing diagram needs to be updated after an architecture or design change.

**Prerequisite:** A completed SDD must exist. The SDD provides the component model, data flows, and architectural constraints that the diagrams visualize. If no SDD exists, redirect the user to complete it first.

**Required reading before generating:** Read `templates/ux/mermaid-standards.md` (if it exists in the project) for Mermaid syntax rules. The Mermaid standards section below captures the essential rules.

---

## Input Requirements

| Input | Required | Description |
|-------|----------|-------------|
| Completed SDD | Yes | The system design document with component model, data flows, architectural constraints, and failure modes. |
| PRD personas | No | If available, used for the use case diagram actors. |
| SRS functional requirements | No | If available, used to verify diagram coverage matches requirements. |
| Existing diagrams | No | If updating, provide current diagram files to maintain consistency in node IDs and naming. |
| Diagram scope | No | If only specific diagram types are needed (not the full library), specify which ones. Default: all seven types. |

---

## Output Format and Quality Expectations

### Diagram Library

A complete diagram library consists of seven diagram types. Each is produced as a `.mmd` file (Mermaid syntax) with an accompanying prose description explaining what the diagram shows and how to read it.

#### 1. Use Case Diagram

**Format:** Mermaid `flowchart LR`
**Shows:** Actors (personas, external systems) and their interactions with the system's major capabilities.
**Content:**
- One node per actor (persona or external system), positioned on the left.
- One node per major use case (aligned with PRD features), positioned on the right.
- Arrows from actors to the use cases they interact with.
- Grouping of related use cases in subgraphs.

#### 2. Class Diagram

**Format:** Mermaid `classDiagram`
**Shows:** The core domain entities, their attributes, methods, and relationships.
**Content:**
- One class per domain entity from the SDD component model.
- Attributes with types for each class.
- Methods for classes that have significant behavior.
- Relationships with cardinality: association, composition, aggregation, inheritance.
- Notes on key classes explaining invariants or ownership.

#### 3. Sequence Diagram

**Format:** Mermaid `sequenceDiagram`
**Shows:** The interaction between components for the primary write-path operation (the most important data-modifying flow).
**Content:**
- Participants: Client, API Gateway, Service Layer, Repository, Database, and any external services involved.
- Request-response pairs with message labels.
- Validation, authentication, and authorization checks shown as steps.
- Error paths shown with `alt` blocks.
- Audit event emission shown where applicable.

Create one sequence diagram for each major flow: at minimum, the primary create flow, the primary read flow, and the primary error/rejection flow.

#### 4. State Diagram

**Format:** Mermaid `stateDiagram-v2`
**Shows:** The lifecycle of the primary domain entity.
**Content:**
- All valid states the entity can be in.
- All valid transitions between states, labeled with the triggering event.
- Guard conditions on transitions where applicable.
- Terminal states (no outgoing transitions).
- Entry point (`[*] --> FirstState`).

#### 5. Activity Diagram

**Format:** Mermaid `flowchart TD`
**Shows:** A business process or workflow from trigger to completion.
**Content:**
- Start node (rounded rectangle or circle).
- Activity nodes for each step in the process.
- Decision nodes (diamond shapes) for branching logic.
- Parallel paths where activities can happen concurrently.
- Error path showing what happens on failure.
- End node showing the completed state.

#### 6. Data Flow Diagram

**Format:** Mermaid `flowchart LR`
**Shows:** How data moves through the system from sources to destinations.
**Content:**
- External data sources (users, third-party APIs, file uploads) on the left.
- Processing components (services, workers, transformations) in the center.
- Data stores (databases, caches, queues, object storage) on the right.
- Labeled arrows showing what data flows between components and the protocol/format.

#### 7. Architecture Overview Diagram

**Format:** Mermaid `flowchart TB`
**Shows:** The layered system architecture with trust boundaries and component placement.
**Content:**
- Subgraphs for each architectural layer or trust zone: External/Untrusted, Edge/API, Application, Data, Observability, External Vendors.
- Components within each layer with their technology labels.
- Connections between components showing protocols.
- Trust boundary annotations between layers.

---

## Mermaid Standards (Mandatory)

All generated Mermaid diagrams must follow these rules. Violations cause rendering failures or misleading diagrams.

### Rule 1: Quote Labels with Special Characters

Any label containing parentheses, brackets, colons, slashes, or other special characters must be wrapped in double quotes inside square brackets.

```mermaid
%% CORRECT
A["API Gateway (nginx)"] --> B["Auth Service"]

%% WRONG - parentheses will break rendering
A[API Gateway (nginx)] --> B[Auth Service]
```

### Rule 2: Use `<br>` for Line Breaks

Never use `\n` in labels. Mermaid uses `<br>` for line breaks within labels.

```mermaid
%% CORRECT
A["Invoice Service<br>Handles CRUD"]

%% WRONG
A["Invoice Service\nHandles CRUD"]
```

### Rule 3: Declare Direction Explicitly

Every diagram must declare its direction on the first line. Never rely on the default.

```mermaid
%% CORRECT
flowchart LR

%% WRONG - direction omitted
flowchart
```

| Direction | When to Use |
|-----------|-------------|
| `LR` (Left to Right) | Data flow diagrams, use case diagrams, horizontal processes |
| `TD` or `TB` (Top Down) | Architecture overviews, activity diagrams, vertical hierarchies |
| `RL` (Right to Left) | Rarely used. Only if the flow naturally reads right to left. |
| `BT` (Bottom to Top) | Rarely used. Layer diagrams where the foundation is at the bottom. |

### Rule 4: Use Stable, Short Node IDs

Node IDs should be short, descriptive, and stable across diagram versions. Do not use auto-generated IDs.

```mermaid
%% CORRECT - stable, readable IDs
AuthSvc["Auth Service"]
InvSvc["Invoice Service"]
DB["PostgreSQL"]

%% WRONG - meaningless auto-generated IDs
node1["Auth Service"]
node2["Invoice Service"]
node3["PostgreSQL"]
```

### Rule 5: Keep Labels Concise

Maximum 5 words per label. Longer descriptions belong in the prose documentation, not in the diagram.

```mermaid
%% CORRECT
AuthSvc["Auth Service"]

%% WRONG - too verbose
AuthSvc["Authentication and Authorization Service Module"]
```

---

## Step-by-Step Usage Instructions

### Generating the Full Diagram Library

1. **Read the SDD.** Extract:
   - Component list with purposes.
   - Data flows (input to output chain).
   - Architectural constraints.
   - Failure modes.
   - Deployment model.

2. **Read the PRD** (if available). Extract personas for use case diagram actors.

3. **Generate each diagram in order:**

   a. **Architecture Overview first.** This establishes the component names and relationships that all other diagrams reference. Use consistent node IDs here that you will reuse in other diagrams.

   b. **Data Flow Diagram.** Shows how data moves through the components established in the architecture overview.

   c. **Use Case Diagram.** Shows what actors can do with the system.

   d. **Class Diagram.** Shows the domain model that the system manipulates.

   e. **Sequence Diagrams.** Shows how components interact for specific operations. Create at minimum three: primary create, primary read, primary error.

   f. **State Diagram.** Shows the lifecycle of the primary entity.

   g. **Activity Diagram.** Shows the main business process end-to-end.

4. **Write prose descriptions.** For each diagram, write 2-3 sentences explaining what the diagram shows and any conventions used (color coding, grouping logic).

5. **Validate Mermaid syntax.** Render each diagram in a Mermaid-compatible tool to verify it displays correctly. Common syntax errors:
   - Missing closing quotes on labels.
   - Parentheses in unquoted labels.
   - Missing direction declaration.
   - Circular references in `flowchart` that create infinite loops.

6. **Cross-reference diagrams.** Verify:
   - Components in the architecture overview appear in the data flow diagram.
   - Participants in sequence diagrams match components in the architecture overview.
   - States in the state diagram match the entity statuses referenced in the class diagram.
   - Use case actors match PRD personas.

7. **Verify output.** Run through the quality checklist.

---

## Quality Checklist

Before delivering diagrams, verify every item:

### Mermaid Syntax

- [ ] **Every diagram declares direction** -- `flowchart LR`, `flowchart TD`, etc. on the first line.
- [ ] **All labels with special characters are quoted** -- Wrapped in `["..."]`.
- [ ] **Line breaks use `<br>`** -- No `\n` in any label.
- [ ] **Node IDs are stable and descriptive** -- Short, meaningful names, not `node1`, `node2`.
- [ ] **Labels are concise** -- Maximum 5 words per label.
- [ ] **All diagrams render without errors** -- Tested in a Mermaid renderer.

### Coverage

- [ ] **All SDD components appear in the architecture overview** -- No component from the SDD is missing from the diagram.
- [ ] **All data flows from the SDD appear in the data flow diagram** -- Input-to-output chains are complete.
- [ ] **All PRD personas appear as actors in the use case diagram** (if PRD is available).
- [ ] **Primary write path has a sequence diagram** -- At minimum, the main create/mutation flow.
- [ ] **Primary entity has a state diagram** -- The most important domain entity's lifecycle is visualized.
- [ ] **Error paths are shown** -- Sequence diagrams include `alt` blocks for error cases. Activity diagrams include error branches.

### Consistency

- [ ] **Node IDs are consistent across diagrams** -- The same component uses the same node ID in every diagram where it appears.
- [ ] **Terminology matches the SDD** -- Component names in diagrams match the names used in the SDD text.
- [ ] **Relationship cardinalities match the class diagram** -- If the class diagram says 1-to-many, the data flow reflects that.

### Documentation

- [ ] **Each diagram has a prose description** -- 2-3 sentences explaining what the diagram shows and how to read it.
- [ ] **Diagrams are stored as `.mmd` files** -- Each diagram in its own file in the `uml/` directory.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Diagram is too complex to read at a glance | Limit each diagram to 15-20 nodes maximum. Split complex diagrams into focused sub-diagrams. |
| Mermaid syntax breaks on special characters | Always test-render. When in doubt, wrap the label in `["..."]`. |
| Diagrams contradict the SDD | Generate from the SDD, not from memory. If a diagram does not match the SDD, the SDD should be updated (or the diagram corrected), not left inconsistent. |
| State diagram has orphan states | Every state (except the initial state) must have at least one incoming transition. Every state (except terminal states) must have at least one outgoing transition. |
| Sequence diagram becomes a wall of messages | Show one complete flow per diagram. Create separate diagrams for different scenarios rather than cramming all paths into one. |
| Node IDs change between diagram versions | Establish node IDs in the architecture overview and reuse them everywhere. Document the mapping in a comment at the top of each diagram file. |
