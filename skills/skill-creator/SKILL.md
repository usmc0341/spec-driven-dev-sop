---
name: skill-creator
description: Use when creating new skills, improving existing skills, or evaluating skill performance
---

# Skill Creator

## Trigger Conditions

Activate this skill when any of the following are true:

- The user says "create a skill", "write a SKILL.md", or "add a new skill".
- The user says "improve a skill", "update this skill", or "this skill isn't working well".
- The user says "evaluate skill performance" or "how well does this skill work?"
- A post-release review identifies the need for a new skill.
- An existing skill consistently produces output that does not meet quality expectations.
- A new category of work is identified that would benefit from standardized guidance.

---

## Input Requirements

### For Creating a New Skill

| Input | Required | Description |
|-------|----------|-------------|
| Skill purpose | Yes | A clear statement of what task or capability the skill provides. Must be specific enough that trigger conditions can be defined. |
| Skill category | Yes | Public (general-purpose, any project), Domain (specific to engineering workflows), or Meta (about the skill system itself). |
| Example inputs | Yes | At least two realistic examples of what a user would provide when invoking this skill. |
| Example outputs | Yes | At least two examples of what the skill should produce, with enough detail to define quality expectations. |
| Existing knowledge | No | Any standards, templates, checklists, or patterns from the SOP repository that the skill should reference. |

### For Improving an Existing Skill

| Input | Required | Description |
|-------|----------|-------------|
| Current SKILL.md | Yes | The existing skill file to improve. |
| Problem description | Yes | What is wrong: inconsistent output, missing checks, unclear instructions, wrong trigger conditions, or quality bar too low/high. |
| Example of bad output | No | A concrete example of output that did not meet expectations. |
| Example of desired output | No | What the output should have looked like. |

### For Evaluating Skill Performance

| Input | Required | Description |
|-------|----------|-------------|
| Skill to evaluate | Yes | The SKILL.md file to evaluate. |
| Recent outputs | Yes | At least three recent outputs from the skill to assess consistency. |
| Quality criteria | No | Specific quality dimensions to evaluate beyond the skill's own checklist. |

---

## Output Format and Quality Expectations

### SKILL.md Canonical Structure

Every SKILL.md file must contain these sections in this order. The skill creator enforces this structure.

```markdown
# Skill: [Skill Name]

| Field        | Value                                      |
|--------------|--------------------------------------------|
| **Skill**    | [lowercase-hyphenated-name]                |
| **Category** | [Public / Domain / Meta]                   |
| **Version**  | [semver]                                   |
| **Last Updated** | [YYYY-MM-DD]                          |
| **Purpose**  | [one sentence describing what this skill does] |

---

## Trigger Conditions
[When should this skill be activated?]

## Input Requirements
[What does the skill need to produce output?]

## Output Format and Quality Expectations
[What does the output look like and how good must it be?]

## Step-by-Step Usage Instructions
[How to use the skill, step by step]

## Quality Checklist
[Verification checklist before delivering output]

## Common Pitfalls
[Known failure modes and how to prevent them]
```

### Section-by-Section Quality Standards

#### Trigger Conditions

- Must be a bulleted list of concrete conditions.
- Each condition must be phrased as a testable boolean: "The user mentions X" or "A file of type Y has been modified."
- Must include both explicit triggers ("the user says 'do X'") and implicit triggers ("this type of file was changed").
- Must not be so broad that the skill fires for unrelated tasks.
- Must not be so narrow that the skill misses relevant tasks.
- If the skill has prerequisites (other documents that must exist first), state them here.

#### Input Requirements

- Must be a table with columns: Input, Required (Yes/No), Description.
- Required inputs are those without which the skill cannot produce useful output.
- Optional inputs improve output quality but have sensible defaults.
- Descriptions must explain what the input is and what format it should be in.

#### Output Format and Quality Expectations

- Must define the structure of the output (what sections, what format, what level of detail).
- Must define the quality bar explicitly: what distinguishes good output from bad output.
- Must include concrete examples of formatting (tables, headings, code blocks) that the output should use.
- Must define any domain-specific standards (naming conventions, numbering schemes, formatting rules).

#### Step-by-Step Usage Instructions

- Must be numbered steps that a practitioner follows in order.
- Each step must start with an imperative verb (Read, Identify, Write, Verify, Generate).
- Steps that require reading other documents must name the specific document and what to extract from it.
- Steps that produce intermediate results must describe what the intermediate result looks like.
- The final step must be "Verify output against the quality checklist."

#### Quality Checklist

- Must be a checkbox list (`- [ ]`).
- Each item must be a verifiable boolean (pass/fail), not a judgment call.
- Items must cover: completeness (all sections present), correctness (content is accurate), consistency (terminology and formatting uniform), and compliance (meets organizational standards).
- The checklist must be exhaustive enough that if every item passes, the output is ready for delivery.

#### Common Pitfalls

- Must be a table with columns: Pitfall, Prevention.
- Each pitfall describes a specific failure mode observed (or anticipated) when using this skill.
- Each prevention describes the specific action that avoids the pitfall.
- Must include at least 3 pitfalls.

---

## Step-by-Step Usage Instructions

### Creating a New Skill

1. **Validate the need.** Before creating a skill, confirm:
   - Is there a recurring task that would benefit from standardized guidance?
   - Is the task complex enough to warrant a skill file (more than 5 steps, or has quality dimensions that are easy to miss)?
   - Is there no existing skill that already covers this task?

2. **Determine the category.**
   - **Public:** The skill is useful for any project, not tied to engineering workflows. Examples: document generation, data manipulation, UI design.
   - **Domain:** The skill is specific to engineering workflows defined in this SOP. Examples: threat modeling, SRS generation, Terraform review.
   - **Meta:** The skill is about the skill system itself. Examples: skill creation, brand guidelines, evaluation.

3. **Define trigger conditions.** List every situation where this skill should activate. Test each condition:
   - Is it specific enough? (Would a different skill also match?)
   - Is it broad enough? (Would a legitimate use case fail to trigger it?)
   - Are prerequisites listed?

4. **Define inputs.** For each input:
   - Is it truly required, or can the skill produce useful output without it?
   - What format should the input be in?
   - What happens if the input is incomplete or low quality?

5. **Define the output format.** Write out the exact structure of the expected output:
   - What sections does it contain?
   - What format does each section use (prose, table, list, code block)?
   - What quality standards must each section meet?

6. **Write the step-by-step instructions.** Walk through the skill execution from start to finish:
   - What documents must be read first?
   - What information must be extracted?
   - In what order are output sections produced?
   - Where are quality checks embedded in the process?

7. **Write the quality checklist.** For every quality dimension of the output, write a checkbox item:
   - Structure: Are all required sections present?
   - Content: Is the content accurate and complete?
   - Format: Does the output match the specified format?
   - Standards: Does the output comply with organizational standards?
   - Usability: Can the intended audience use the output without asking for clarification?

8. **Write the common pitfalls.** Based on experience (or anticipation):
   - What are the most likely ways this skill produces bad output?
   - What are the most common misuses of this skill?
   - What inputs lead to poor results?

9. **Create the file.** Write the SKILL.md file in the appropriate directory:
   - Public skills: `skills/public/{skill-name}/SKILL.md`
   - Domain skills: `skills/domain/{skill-name}/SKILL.md`
   - Meta skills: `skills/meta/{skill-name}/SKILL.md`

10. **Verify the skill file itself** against the quality checklist below.

### Improving an Existing Skill

1. **Read the current SKILL.md.** Understand the existing structure, triggers, inputs, and quality checklist.

2. **Identify the problem category:**
   - **Trigger problem:** The skill fires when it should not, or does not fire when it should. Fix the trigger conditions.
   - **Input problem:** The skill does not ask for enough information, or asks for information it does not use. Fix the input requirements.
   - **Output problem:** The output format is wrong, inconsistent, or insufficient. Fix the output format section.
   - **Process problem:** The steps produce wrong results even with correct inputs. Fix the instructions.
   - **Quality problem:** The checklist does not catch known defects. Fix the checklist.

3. **Make targeted changes.** Do not rewrite the entire skill unless the problem is fundamental. Targeted fixes are easier to verify and less likely to introduce regressions.

4. **Bump the version.** Follow semver:
   - Patch (0.0.x): Typo fixes, clarification of existing content.
   - Minor (0.x.0): New checklist items, new pitfalls, expanded instructions.
   - Major (x.0.0): Changed output format, changed trigger conditions, changed input requirements.

5. **Update the `last_updated` date.**

6. **Verify the updated skill** against the quality checklist.

### Evaluating Skill Performance

1. **Collect outputs.** Gather at least three recent outputs produced using this skill.

2. **Run each output against the skill's quality checklist.** For each output, mark which checklist items pass and which fail.

3. **Identify patterns in failures.** Are the same checklist items failing across multiple outputs? That indicates a systematic problem in the instructions.

4. **Score the skill.** Rate each dimension on a 1-5 scale:

   | Dimension | 1 (Poor) | 3 (Adequate) | 5 (Excellent) |
   |-----------|----------|--------------|---------------|
   | Consistency | Outputs vary significantly in structure and quality. | Most outputs follow the format with minor deviations. | Every output follows the format identically. |
   | Completeness | Outputs regularly miss required sections. | Outputs include all sections but some are thin. | Every section is substantive and complete. |
   | Accuracy | Outputs contain factual errors or misapply standards. | Outputs are mostly correct with occasional issues. | Outputs are accurate and correctly apply all standards. |
   | Usability | Outputs require significant rework before use. | Outputs need minor adjustments. | Outputs are ready to use as delivered. |

5. **Recommend improvements.** Based on the evaluation, identify specific changes to the SKILL.md that would improve the weakest dimensions.

6. **Update the skill effectiveness log.** Record the evaluation results in `knowledge/claude-specific/skill-effectiveness-log.md`.

---

## Quality Checklist

Before delivering a new or updated SKILL.md, verify every item:

### Structure

- [ ] **All required sections present** -- Metadata table, Trigger Conditions, Input Requirements, Output Format and Quality Expectations, Step-by-Step Usage Instructions, Quality Checklist, Common Pitfalls.
- [ ] **Sections in canonical order** -- Following the order specified in this skill's SKILL.md Canonical Structure.
- [ ] **Metadata table complete** -- Skill name, category, version, last_updated, and purpose all populated.

### Trigger Conditions

- [ ] **At least 3 trigger conditions listed** -- Both explicit and implicit triggers.
- [ ] **Triggers are testable** -- Each condition is a concrete, verifiable boolean.
- [ ] **Triggers are not over-broad** -- The skill does not fire for unrelated tasks.
- [ ] **Prerequisites listed** -- Any documents that must be read first are named.

### Input Requirements

- [ ] **Table format used** -- Input, Required, Description columns.
- [ ] **Required vs optional clearly distinguished** -- Required inputs are those without which the skill cannot function.
- [ ] **Descriptions are specific** -- Each description explains what the input is and what format it should be in.

### Output Format

- [ ] **Output structure fully defined** -- Every section of the expected output is described.
- [ ] **Quality bar explicit** -- What distinguishes good output from bad output is stated, not left to interpretation.
- [ ] **Examples included** -- At least one example of the expected format for the primary output.

### Instructions

- [ ] **Steps are numbered** -- Sequential order, not bulleted.
- [ ] **Steps start with imperative verbs** -- Read, Identify, Write, Verify, Generate, etc.
- [ ] **Steps reference specific documents** -- When a document must be read, its path and what to extract are stated.
- [ ] **Final step is verification** -- The last step directs to the quality checklist.

### Quality Checklist

- [ ] **Checkbox format** -- Every item uses `- [ ]`.
- [ ] **Items are verifiable booleans** -- Pass/fail, not judgment calls.
- [ ] **Covers completeness, correctness, consistency, compliance** -- All four dimensions.
- [ ] **Exhaustive** -- If every item passes, the output is ready for delivery.

### Common Pitfalls

- [ ] **At least 3 pitfalls listed** -- Each with a specific prevention strategy.
- [ ] **Table format** -- Pitfall and Prevention columns.
- [ ] **Based on real or anticipated failures** -- Not generic advice.

---

## Common Pitfalls

| Pitfall | Prevention |
|---------|------------|
| Writing a skill that is too vague to be useful ("write good code") | The purpose statement must describe a specific, bounded task. If you cannot define the output format concretely, the skill scope is too broad. |
| Quality checklist items that require subjective judgment ("output is high quality") | Every checklist item must be answerable with yes or no by checking a concrete condition. "All headings use Heading 2 style" is objective. "Headings are good" is subjective. |
| Trigger conditions that overlap with another skill | Check all existing skills before defining triggers. If overlap exists, either merge the skills or add disambiguation guidance to both. |
| Writing instructions for the ideal case but ignoring degraded inputs | Instructions should handle the case where inputs are incomplete. What should the skill do when a required input is missing? (Answer: tell the user what is needed.) |
| Skill file is written once and never updated | Version the skill. After every evaluation showing consistent failures, update the skill to address them. Use the skill effectiveness log to track when updates are needed. |
