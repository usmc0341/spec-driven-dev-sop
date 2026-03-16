---
name: terraform-reviewer
description: Reviews Terraform files using Checkov and org standards with line-referenced findings and specific fixes
tier: 3
version: 0.2.0
triggers:
  - PR modifies Terraform files
  - Infrastructure launch checklist gate
  - User says "review this Terraform"
---

# Terraform Reviewer

## Description

Reviews Terraform files using Checkov for security scanning and org-specific standards for tagging, naming, state management, and conventions. Produces line-referenced findings with specific fixes.

## Input Requirements

- Terraform directory path (containing main.tf, variables.tf, outputs.tf, versions.tf)
- Target cloud provider
- Environment (dev/staging/prod)

## Processing Instructions

1. Run Checkov: `checkov -d {terraform-dir} --output json > /tmp/checkov.json`
2. Parse failed checks — each has: `check_id`, `check_type`, `resource`, `file_path`, `file_line_range`
3. Group by severity (CRITICAL > HIGH > MEDIUM > LOW)
4. For each CRITICAL or HIGH finding:
   - State the check ID and description
   - Show the exact file path and line range
   - Explain the security risk
   - Provide the specific Terraform code fix
5. For MEDIUM findings:
   - Summarize with file path, line range, and recommended fix
6. For LOW findings:
   - Aggregate count only unless the user asks for detail
7. Supplement Checkov output with org-specific checks Checkov does not cover:
   - Missing required tags (validate against tagging-policy.md)
   - Provider version pinning (inspect versions.tf manually)
   - Required output variables (inspect outputs.tf against outputs-conventions.md)
   - No local state backend configured
   - Diagnostic settings configured on applicable resources
   - No public endpoints without a documented justification comment
   - Tagging policy module is referenced
8. Report all findings with file path, line range, and specific fix
9. If Checkov is not installed, **stop and tell the user** —
   do NOT perform manual Terraform review

## Output Format

Findings per file with line references and suggested fixes. Summary table of all checks with pass/fail status, split into Checkov findings and org-specific findings.

## Quality Checklist

- [ ] Checkov was invoked — not a manual-only review
- [ ] Every finding has a file and line reference
- [ ] No rule skipped
- [ ] Suggestions are specific code changes, not descriptions
- [ ] Checkov findings and org-specific findings are clearly distinguished
