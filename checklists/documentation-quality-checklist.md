# Documentation Quality Checklist

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Documentation Quality Checklist                    |
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Gate checklist ensuring every project document meets structural, linguistic, and cross-referencing standards before it is published or approved. Prevents vague, stale, or orphan documentation from entering the knowledge base. |

---

## When to Use

Run this checklist whenever a document is created or substantially revised (content change, not typo fix). The document author runs the checklist as a self-review; the reviewer independently verifies each item. A single unchecked item blocks publication.

---

## Metadata Header

- [ ] **Metadata header present with all fields** -- The document begins with a metadata table or YAML front matter containing every required field: Title, Owner, Author, Status, Version, Last Updated, Purpose. Verification: all seven fields are present and populated with non-placeholder values.
- [ ] **Title is descriptive** -- The Title field uniquely identifies the document's subject. It does not use generic names ("Document", "Notes", "Untitled"). Verification: reading the title alone allows a reader to determine the document's scope without opening it.
- [ ] **Owner is a role, not a person** -- The Owner field contains a role title (e.g., "Engineering Lead", "Security Lead") rather than an individual's name, ensuring the ownership survives personnel changes. Verification: the Owner field value matches a role in the project RACI or org chart.
- [ ] **Status is from controlled vocabulary** -- The Status field contains one of: Draft, In Review, Active, Deprecated, Superseded. Verification: the value matches the controlled vocabulary exactly.
- [ ] **Version follows SemVer** -- The Version field uses semantic versioning (MAJOR.MINOR.PATCH). A content change increments at least MINOR; a structural change increments MAJOR. Verification: the version string matches the regex `^\d+\.\d+\.\d+$`.
- [ ] **Last Updated is current** -- The Last Updated field reflects the date of the current revision, not a prior revision. Verification: the date is within 7 days of the current date for documents in review.
- [ ] **Purpose is one sentence** -- The Purpose field is a single sentence (or at most two) that states why the document exists and who its primary audience is. Verification: the Purpose field does not exceed two sentences and identifies both the "why" and the "who".

## Scope, Assumptions, and Constraints

- [ ] **Scope explicitly defined** -- The document contains a Scope section (or equivalent) that states what the document covers and, where helpful, what it explicitly excludes. Verification: the Scope section is present and contains at least one inclusion statement.
- [ ] **Assumptions explicitly stated** -- All assumptions the document depends on are listed in a dedicated section or clearly marked inline. No assumption is implicit. Verification: searching the document for hedge words ("assuming", "presumably", "provided that") returns zero results that are not cross-referenced to a listed assumption.
- [ ] **Constraints explicitly stated** -- All constraints (technical, regulatory, organizational) are listed with their source. Verification: each constraint has a non-empty source citation.

## Measurable Language

- [ ] **No vague terms without metrics** -- The document does not use the following terms without an accompanying measurable criterion: "fast", "slow", "scalable", "secure", "reliable", "efficient", "user-friendly", "intuitive", "reasonable", "appropriate", "significant", "minimal", "adequate", "robust", "flexible", "performant", "high availability", "low latency". Verification: a case-insensitive search for each term in the controlled vague-terms list returns zero unqualified hits (each hit is followed by a metric within the same sentence or paragraph).
- [ ] **Quantitative thresholds present** -- Every performance, availability, latency, throughput, or capacity statement includes a numeric threshold (e.g., "P95 latency <= 200 ms", "99.9 % monthly uptime"). Verification: each such statement contains at least one number.

## Cross-References and Links

- [ ] **Artifacts link to related docs** -- Every reference to another document, diagram, or external resource is a working hyperlink or a relative file path that resolves in the repository. Verification: each link in the document resolves to an accessible resource (automated link checker or manual spot-check of all links).
- [ ] **No orphan references** -- The document does not reference documents that do not exist. Verification: each referenced document title or path corresponds to a file in the repository or an accessible URL.
- [ ] **Bidirectional linking where applicable** -- If document A references document B, document B contains a back-reference to document A (or a shared index maps both). Verification: spot-check three cross-references for bidirectional linking.

## Mermaid Diagrams

- [ ] **Mermaid follows standards** -- All Mermaid diagrams in the document comply with the project's Mermaid standards (consistent node naming, direction, color palette, and labeling conventions as defined in the diagramming standards document). Verification: each diagram renders without errors in a Mermaid live editor and visual inspection confirms adherence to the standards.
- [ ] **Diagrams have captions** -- Each Mermaid diagram is preceded or followed by a caption or title that describes what the diagram shows. Verification: every Mermaid code block has an adjacent heading or bold-text caption.
- [ ] **Diagrams are current** -- Each diagram reflects the current state of the system or process, not a prior version. Verification: the diagram's elements match the prose description in the same document.

## Version Control

- [ ] **Version number updated** -- The Version field has been incremented from the previous published version. Verification: the current Version is strictly greater than the Version in the prior commit of the same file.
- [ ] **Changelog entry exists** -- If the document maintains a changelog section, a new entry has been added for this revision describing what changed. Verification: the changelog section contains an entry matching the current version number.

## Completeness

- [ ] **No template placeholders remain** -- The document contains no placeholder text from templates, such as: "[TODO]", "[TBD]", "[PLACEHOLDER]", "[INSERT]", "Lorem ipsum", "XXX", "FIXME", "your-name-here", or angle-bracket placeholders like "<description>". Verification: a case-insensitive search for each placeholder pattern returns zero results.
- [ ] **All sections populated** -- Every section heading in the document has substantive content beneath it. No section is empty or contains only a placeholder. Verification: visual inspection confirms every section has at least one paragraph or list item of real content.

---

## Controlled Vague-Terms List

For reference in the "No vague terms without metrics" check:

| Term              | Requires Metric Example                    |
|-------------------|--------------------------------------------|
| fast              | "< 200 ms P95 response time"              |
| slow              | "> 5 s indicates degradation"             |
| scalable          | "supports 10,000 concurrent connections"   |
| secure            | "passes OWASP Top 10 scan with zero highs"|
| reliable          | "99.9 % monthly uptime"                   |
| efficient         | "< 512 MB RSS under load"                 |
| user-friendly     | "task completion rate >= 95 %"             |
| intuitive         | "zero-training task completion >= 80 %"    |
| reasonable        | "<= 3 business days"                      |
| appropriate       | "meets [specific standard reference]"      |
| significant       | "> 10 % change from baseline"             |
| minimal           | "<= 1 % overhead"                         |
| adequate          | "meets threshold of [value]"              |
| robust            | "recovers within 30 s of failure"         |
| flexible          | "supports N configurable [items]"         |
| performant        | "throughput >= 1,000 req/s at P99 < 500 ms"|
| high availability | "99.95 % uptime SLA"                      |
| low latency       | "P99 <= 100 ms"                           |

---

## Sign-Off

| Role              | Name | Date | Pass/Fail |
|-------------------|------|------|-----------|
| Author            |      |      |           |
| Reviewer          |      |      |           |

All items must pass before the document is published.
