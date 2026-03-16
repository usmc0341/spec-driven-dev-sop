---
name: skill-quality-evaluator
description: Evaluates skill SKILL.md quality by scoring output consistency, format adherence, checklist completeness, and regression against references
tier: meta
version: 0.1.0
triggers:
  - After building a new skill (before marking it complete)
  - After modifying an existing skill
  - Quarterly skill library review
  - A skill produces unexpected output on a real project
---

# Skill Quality Evaluator

## Description

Evaluates skill SKILL.md quality by scoring output consistency, format adherence, checklist completeness, and regression against references.

## Input Requirements

- Target SKILL.md
- Sample inputs from the skill's evals/ directory or provided directly
- Optionally known-good reference outputs for regression comparison

## Processing Instructions

1. Run the skill against each sample input using the SKILL.md instructions.
2. Compare each output to the format defined in SKILL.md.
3. Evaluate each quality checklist item.
4. Score on four dimensions:
   - **Format consistency:** does output always match the stated format?
   - **Instruction completeness:** are the processing instructions specific enough to produce the same output twice?
   - **Quality gate coverage:** are the checklist items specific and testable?
   - **Regression:** does output match reference?

## Output Format

- Per-sample pass/fail table
- Score per dimension (1-5)
- Overall reliability rating (High >= 4.0 / Medium 3.0-3.9 / Low < 3.0)
- Ranked list of specific SKILL.md improvements to increase reliability

## Quality Checklist

- [ ] Every dimension has a score with justification
- [ ] Improvement recommendations are specific SKILL.md edits not generic advice
- [ ] Overall reliability rating is calculated from dimension scores not subjectively assigned
