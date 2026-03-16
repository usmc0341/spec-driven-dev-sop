# ADR-[NUMBER]: [TITLE]

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | ADR-000-template                                             |
| **Owner**     | Engineering Lead                                             |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Template                                                     |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Canonical template for all Architecture Decision Records. Captures the context, decision, consequences, and rejected alternatives for every architecture-impacting choice so future engineers understand *why* the system looks the way it does. |

---

## How to Use This Template

1. Copy this file to `ADR-NNN-short-slug.md` where NNN is the next sequential number.
2. Fill in every section. If a section genuinely does not apply, write "Not applicable" and explain why in one sentence.
3. Set Status to **Proposed**. It moves to **Accepted** only after the required reviewers approve.
4. Add an entry to `ADR-index-template.md` (or the live index) before merging.
5. Reference the ADR number in every pull request that implements the decision.

---

## Status

<!--
  Valid values: Proposed | Accepted | Superseded | Deprecated

  Proposed    — Draft under discussion; not yet binding.
  Accepted    — Approved by required reviewers; binding on the codebase.
  Superseded  — Replaced by a newer ADR. Add "Superseded by ADR-NNN" below.
  Deprecated  — No longer relevant (e.g., feature removed). Add deprecation date.

  When superseding, update BOTH this ADR and the new one with cross-references.
-->

**Status:** [CUSTOMIZE] Proposed

**Superseded by:** N/A
**Deprecation date:** N/A

---

## Context

<!--
  GUIDANCE — Write this section so a new team member can understand the problem
  without reading any other document. Answer these questions:

  1. What is the problem or opportunity we face?
     - State the problem in one or two sentences. Be specific: name the system,
       service, or workflow affected.

  2. What constraints limit our options?
     - Technical constraints (language, platform, existing contracts, SLAs).
     - Business constraints (budget, timeline, regulatory requirements).
     - Organizational constraints (team size, skill set, on-call burden).

  3. What forces are in tension?
     - Example: "We need low latency, but the only compliant data store adds
       ~40 ms per read."
     - Forces explain WHY the decision is hard. Without them the ADR is just
       a changelog entry.

  Good context sections are 100-300 words. If yours is shorter, you probably
  skipped a constraint. If it's longer, split background into a linked RFC.
-->

### Problem Statement

[CUSTOMIZE] Describe the specific problem, gap, or opportunity that demands an architectural decision. Name the affected systems, services, or workflows explicitly.

### Constraints

[CUSTOMIZE] List every constraint that narrows the solution space.

- **Technical:** [e.g., Must integrate with existing PostgreSQL 15 cluster; must not break gRPC contract v2.3]
- **Business:** [e.g., Must ship before Q3 regulatory deadline; annual infrastructure budget is $X]
- **Organizational:** [e.g., Team has no Go experience; on-call rotation cannot absorb another service]
- **Compliance/Security:** [e.g., Data must remain in EU region; SOC 2 Type II audit in 90 days]

### Forces in Tension

[CUSTOMIZE] Describe the competing concerns that make this decision non-trivial.

| Force A              | Tension | Force B                    |
|----------------------|---------|----------------------------|
| [e.g., Low latency]  | vs.     | [e.g., Strong consistency] |
| [e.g., Fast delivery] | vs.     | [e.g., Long-term maintainability] |

---

## Decision

<!--
  GUIDANCE — State the decision in ONE clear paragraph. Use active voice:
  "We will use X" not "It was decided that X might be used."

  Include:
  - The specific technology, pattern, or approach chosen.
  - The scope (which services, which environments, which teams).
  - Any time-bound or conditional aspects ("for the next 12 months",
    "until traffic exceeds 10K RPS").

  This paragraph is the one thing a busy engineer reads. Make it unambiguous.
-->

[CUSTOMIZE] We will adopt [approach/technology/pattern] for [scope]. This means [concrete implication for day-to-day engineering]. This decision applies to [bounded context or team] and will be revisited when [trigger condition, e.g., traffic exceeds N, team doubles, contract version changes].

---

## Consequences

<!--
  GUIDANCE — Be honest. Every decision has downsides. Listing them here is
  not a sign of weakness; it is a sign that you thought it through.

  Positive consequences explain why this decision is worth making.
  Negative consequences explain the costs the team is consciously accepting.
  Neutral consequences are side effects that are neither clearly good nor bad.

  Each consequence should be one sentence followed by a brief elaboration
  (1-2 sentences) if the impact is not obvious.
-->

### Positive

[CUSTOMIZE]

- **[Benefit 1]:** [One-sentence description of the benefit and how it addresses a force listed above.]
- **[Benefit 2]:** [One-sentence description.]
- **[Benefit 3]:** [One-sentence description.]

### Negative

[CUSTOMIZE]

- **[Cost 1]:** [One-sentence description of the accepted trade-off. Include mitigation if one exists, e.g., "Mitigated by quarterly review of cache hit rates."]
- **[Cost 2]:** [One-sentence description.]

### Neutral

[CUSTOMIZE]

- **[Side Effect 1]:** [One-sentence description of a change that is neither clearly positive nor negative, e.g., "Team will need to learn library X, which has a moderate learning curve but strong documentation."]

---

## Alternatives Considered

<!--
  GUIDANCE — List every alternative the team seriously evaluated. For each:

  1. Name the alternative clearly (technology, pattern, or approach).
  2. Summarize it in one sentence so the reader knows what it is.
  3. State the specific reason(s) it was rejected. Tie rejections back to the
     constraints or forces in the Context section.

  If you cannot articulate why an alternative was rejected, the decision is
  not ready. Go back to Context and refine the forces.

  Listing at least two alternatives is required. If there was truly only one
  option, explain why in the Context section.
-->

### Alternative 1: [CUSTOMIZE] [Name of Alternative]

**Summary:** [One-sentence description of the approach.]

**Why rejected:**
- [Specific reason tied to a constraint or force, e.g., "Exceeds latency budget by 3x under projected P99 load."]
- [Second reason if applicable.]

### Alternative 2: [CUSTOMIZE] [Name of Alternative]

**Summary:** [One-sentence description of the approach.]

**Why rejected:**
- [Specific reason tied to a constraint or force.]
- [Second reason if applicable.]

### Alternative 3: [CUSTOMIZE] [Name of Alternative] *(add or remove alternatives as needed)*

**Summary:** [One-sentence description of the approach.]

**Why rejected:**
- [Specific reason tied to a constraint or force.]

---

## Related Documents

<!--
  Link to RFCs, specs, tickets, prior ADRs, or external references that
  informed this decision. Prefer permanent links (e.g., commit SHAs, archived
  URLs) over links that may break.
-->

[CUSTOMIZE]

- **RFC/Spec:** [Link or "N/A"]
- **Predecessor ADR:** [ADR-NNN or "N/A"]
- **Epic/Ticket:** [Link to tracking system]
- **External Reference:** [Link to vendor docs, research paper, benchmark report, etc.]

---

## Review and Approval

| Role                  | Name        | Date       | Decision         |
|-----------------------|-------------|------------|------------------|
| Proposer              | [CUSTOMIZE] | YYYY-MM-DD | Proposed         |
| Technical Reviewer 1  | [CUSTOMIZE] | YYYY-MM-DD | Approved/Rejected |
| Technical Reviewer 2  | [CUSTOMIZE] | YYYY-MM-DD | Approved/Rejected |
| Security Reviewer     | [CUSTOMIZE] | YYYY-MM-DD | Approved/Rejected |
| Architecture Owner    | [CUSTOMIZE] | YYYY-MM-DD | Accepted/Rejected |

---

## Revision History

| Version | Date       | Author      | Changes                |
|---------|------------|-------------|------------------------|
| 0.1     | [CUSTOMIZE] | [CUSTOMIZE] | Initial draft          |
