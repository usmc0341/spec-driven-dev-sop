---
name: security-code-reviewer
description: Performs focused security review of code diffs using Bandit and Semgrep with severity ratings and remediation
tier: 2
version: 0.2.0
triggers:
  - PR modifies auth, token handling, data access, input validation, or external integration code
  - Security gate checklist gate is reached
  - User requests a security review
---

# Security Code Reviewer

## Description

Performs focused security review of code diffs using Bandit and Semgrep against secure-coding-standards with severity ratings and remediation.

## Input Requirements

- Code diff or file paths to review
- Tech stack
- Data classification of data handled by the code under review

## Processing Instructions

1. Run Bandit: `bandit -r {path} -f json -o /tmp/bandit.json`
2. Run Semgrep: `semgrep --config=auto --config=.semgrep/ {path} --json > /tmp/semgrep.json`
3. Parse both outputs and merge findings, deduplicating overlapping rules
4. For each HIGH severity finding from either tool:
   - Explain the vulnerability
   - Show the exact file and line
   - Explain why it's dangerous
   - Provide a corrected code snippet
5. For MEDIUM findings:
   - Summarize with file:line references and recommended fixes
6. For LOW/INFO findings:
   - Aggregate count only unless the user asks for detail
7. After tool output is processed, apply all items from the secure-coding-standards.md
   code review security checklist to catch anything the tools missed
8. Rate each additional manual finding Critical/High/Medium/Low based on exploitability and impact
9. If neither tool is installed, **stop and tell the user** —
   do NOT perform manual SAST

## Output Format

Findings table (severity, source tool, file:line, description, remediation), then summary section with total counts by severity and overall risk assessment.

## Quality Checklist

- [ ] Bandit and Semgrep were both invoked — not a manual-only review
- [ ] Every finding has a file:line reference
- [ ] Every finding has specific remediation, not generic advice
- [ ] No false positives without justification
- [ ] Tool findings and manual supplement findings are clearly distinguished
