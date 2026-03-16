---
name: adr-generator
description: Generates structured Architecture Decision Records from decision context with alternatives and trade-offs
tier: 2
version: 0.1.0
triggers:
  - Architectural decision needs to be documented
  - PR requires an ADR reference but one has not been written
  - User says "write an ADR for [decision]"
---

# ADR Generator

## Description

Generates structured Architecture Decision Records from decision context with alternatives and trade-offs.

## Input Requirements

- Problem description
- Constraints
- Options considered
- Chosen option (or "help me decide")
- Existing ADRs this relates to or supersedes

## Processing Instructions

- Fill all sections of ADR-000-template.md
- State the decision specifically (not "the best option" — the exact technology, approach, and scope)
- List 2-5 alternatives with tradeoffs
- List both positive and negative consequences
- Be honest about the negative consequences — every decision has real tradeoffs

## Output Format

Complete markdown file ready to save at `docs/adr/ADR-{NNN}-{title}.md`.

## Quality Checklist

- [ ] Decision statement is unambiguous
- [ ] At least 2 alternatives considered
- [ ] Negative consequences are present and honest
- [ ] Status set to Proposed
