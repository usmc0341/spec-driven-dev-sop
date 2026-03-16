# Code Review Rubric

---

| Field         | Value                                                        |
|---------------|--------------------------------------------------------------|
| **Title**     | Code Review Rubric                                           |
| **Owner**     | Engineering Lead                                             |
| **Author**    | [CUSTOMIZE] Your name                                        |
| **Status**    | Active                                                       |
| **Version**   | 1.0                                                          |
| **Last Updated** | 2026-03-16                                                |
| **Purpose**   | Provides a structured, repeatable scoring system for code reviews across five dimensions. Replaces subjective "looks good to me" approvals with concrete, calibrated assessments that teams can use to maintain consistent quality standards and identify areas needing improvement. |

---

## How to Use This Rubric

1. **Score every PR** across all five dimensions using the 0-5 scale defined below.
2. **Record scores** in the Reviewer Confirmation section of the pull request checklist or in your review tool's structured fields.
3. **Apply remediation thresholds** before approving. If any dimension falls below the threshold, the PR requires changes before merge.
4. **Use scores for calibration.** In monthly engineering retrospectives, review aggregate scores to identify systemic quality trends (e.g., "Security scores have dropped across the team over the past 3 sprints").
5. **Do not use scores for individual performance evaluation.** The rubric measures code quality, not developer quality. Using it punitively will cause gaming and resentment.

[CUSTOMIZE] Adapt the remediation thresholds and escalation paths to your organization's structure and risk tolerance.

---

## Remediation Thresholds

| Score | Outcome                                                                                          |
|-------|--------------------------------------------------------------------------------------------------|
| **5** | Exemplary. Merge without changes for this dimension.                                             |
| **4** | Good. Merge without changes for this dimension. Minor suggestions are optional.                  |
| **3** | Acceptable. Merge is permitted, but reviewer should note improvement opportunities.              |
| **2** | Below standard. **Requires fixes before merge.** Author must address feedback and re-request review. |
| **1** | Significantly deficient. **Requires fixes before merge.** Pair with author to remediate.         |
| **0** | Not addressed or fundamentally broken. **Requires fixes before merge.** May indicate a scope or requirements issue; consider whether the work item should be re-scoped. |

### Escalation Rules

- **Any dimension scored below 3:** PR is blocked. Author must fix and re-request review.
- **Security dimension scored below 4:** PR is blocked. A designated **Security Owner** must review and sign off before merge, in addition to the standard reviewer.
- **Two or more dimensions scored below 3:** Engineering Lead is notified. The work item may need to be returned to refinement.
- **Repeated low scores (same author, same dimension, 3+ consecutive PRs):** Engineering Lead initiates a supportive 1:1 to identify root causes (knowledge gap, unclear requirements, time pressure) and create an improvement plan.

[CUSTOMIZE] Define who your "Security Owner" is (e.g., AppSec engineer, security champion, security-trained senior engineer) and how they are notified.

---

## Dimension 1: Correctness

*Does the code do what it is supposed to do?*

| Score | Description                                                                                                                                                                                                                                     |
|-------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **5** | All acceptance criteria are implemented and verified by tests. Edge cases (null inputs, boundary values, concurrent access, error states) are handled and tested. Logic is provably correct for the stated requirements. No functional regressions. |
| **4** | All acceptance criteria are implemented and verified by tests. Most edge cases are handled. One or two minor edge cases may lack explicit tests but are handled by defensive coding. No functional regressions.                                    |
| **3** | All acceptance criteria appear to be implemented. Tests exist but may not cover all ACs explicitly. A few edge cases are unhandled but unlikely to trigger in normal operation. No obvious functional regressions.                                 |
| **2** | Most acceptance criteria are implemented, but at least one is missing or incorrectly implemented. Test coverage is incomplete. Some edge cases will produce incorrect results or unhandled exceptions in production.                               |
| **1** | Multiple acceptance criteria are missing or incorrectly implemented. Tests are insufficient to validate correctness. The code will produce wrong results for common inputs.                                                                       |
| **0** | The code does not compile, does not pass existing tests, or fundamentally misunderstands the requirement. The implementation direction needs to be reconsidered.                                                                                  |

**Reviewer guidance:** To score this dimension, map each acceptance criterion to a specific test. If you cannot find the mapping, ask the author. Check boundary conditions: what happens with empty collections, zero values, maximum values, null/undefined inputs, and malformed data?

---

## Dimension 2: Security

*Is the code safe from known vulnerability classes? Does it protect user data appropriately?*

| Score | Description                                                                                                                                                                                                                                     |
|-------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **5** | No security vulnerabilities identified. Input validation is thorough (type, length, format, range). Output encoding prevents injection. Authentication and authorization are correctly enforced. Secrets are managed via the approved secrets manager. Dependencies have no known critical/high CVEs. Principle of least privilege is followed. |
| **4** | No security vulnerabilities identified in the primary code paths. Input validation covers common cases. Auth checks are present and correct. Secrets are properly managed. One or two minor hardening improvements could be made (e.g., adding rate limiting, tightening a CORS policy) but no exploitable issues exist. |
| **3** | No high-severity vulnerabilities, but security practices are inconsistent. Input validation exists but may miss edge cases (e.g., validates type but not length). Auth checks are present but could be bypassed in unusual flows. Dependencies are current but not actively audited in this PR. |
| **2** | At least one medium-severity security issue exists. Examples: missing authorization check on a secondary endpoint, unsanitized user input passed to a query, overly permissive CORS or IAM policy, logging of sensitive data, use of a deprecated cryptographic algorithm. |
| **1** | At least one high-severity security issue exists. Examples: SQL injection, cross-site scripting in user-facing output, hardcoded credentials, missing authentication on a sensitive endpoint, insecure deserialization of untrusted data.           |
| **0** | Critical security vulnerability. Examples: authentication bypass, privilege escalation, plaintext storage of passwords or payment data, public exposure of internal APIs, use of a dependency with a known actively exploited CVE.                 |

**Reviewer guidance:** Use the OWASP Top 10 as a mental checklist. Pay special attention to: (1) anywhere user input enters the system, (2) authorization decisions, (3) data that crosses trust boundaries, (4) cryptographic operations, and (5) dependency versions. If you are not confident in your security assessment, request a Security Owner review.

**Escalation:** Any score below 4 requires Security Owner sign-off before merge.

---

## Dimension 3: Maintainability

*Will the next engineer be able to understand, modify, and extend this code confidently?*

| Score | Description                                                                                                                                                                                                                                     |
|-------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **5** | Code is clear and self-documenting. Names are precise and consistent with codebase conventions. Functions are small and single-purpose. Abstractions are well-chosen (not premature, not missing). Non-obvious decisions have comments explaining "why." Test code is as readable as production code. No dead code, no commented-out code, no TODOs without linked tickets. |
| **4** | Code is readable with minimal effort. Names are clear. Structure follows codebase patterns. One or two minor readability improvements are possible (e.g., a function could be extracted, a variable name could be more descriptive) but do not impede understanding. Comments explain the non-obvious parts. |
| **3** | Code is understandable with moderate effort. Structure is reasonable but some functions are too long or handle multiple concerns. A few names are ambiguous. Comments are sparse. A new team member could work with this code but would need to ask questions. |
| **2** | Code requires significant effort to understand. Functions are long and handle multiple concerns. Naming is inconsistent or misleading. Abstractions are leaky or premature. Little to no documentation of intent. Modifying this code carries high risk of introducing bugs. |
| **1** | Code is difficult to follow even for experienced engineers. Logic is tangled. Copy-paste duplication is present. Naming actively misleads. No comments or documentation. Test code is harder to understand than the code it tests.                 |
| **0** | Code is incomprehensible or follows no discernible structure. It cannot be maintained without rewriting.                                                                                                                                         |

**Reviewer guidance:** Read the code as if you will be on-call for it at 2 AM during an incident. Can you understand what it does and why? Can you trace the flow? Can you confidently modify one part without breaking another? If not, the maintainability score should reflect that.

---

## Dimension 4: Operability

*Can the team deploy, monitor, debug, and rollback this code in production?*

| Score | Description                                                                                                                                                                                                                                     |
|-------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **5** | Logging is comprehensive and at correct levels. Metrics and traces are emitted for all key operations. Error messages include actionable context (request ID, operation, input summary). Health checks are implemented or updated. Rollback is documented and tested. Feature flags are used for incremental rollout where appropriate. Configuration is externalized. Graceful degradation is implemented for external dependencies. |
| **4** | Logging covers the main code paths at appropriate levels. Key metrics are emitted. Error messages include context. Rollback is documented. Health checks are present. One or two operational improvements are possible (e.g., adding a trace span, improving an error message) but the code is operable as-is. |
| **3** | Logging exists but is inconsistent (some paths have detailed logs, others are silent). Basic metrics are present. Error messages exist but may lack sufficient context for debugging. Rollback is mentioned but not detailed. A production issue in this code would be debuggable but would take longer than necessary. |
| **2** | Logging is minimal or at wrong levels (e.g., DEBUG for critical failures, ERROR for expected conditions). Metrics are missing for new code paths. Error messages are generic ("An error occurred"). Rollback is not documented. A production issue would require reading the source code to debug. |
| **1** | No meaningful logging or telemetry for new code. Errors are swallowed silently or logged without context. No rollback plan. Deploying this code would create a blind spot in production monitoring.                                               |
| **0** | The code actively harms operability: it disables existing monitoring, removes health checks, introduces silent failures, or makes the system harder to debug than before the change.                                                              |

**Reviewer guidance:** Ask yourself: "If this code throws an exception at 3 AM, can the on-call engineer diagnose the issue using only logs, metrics, and traces without reading the source code?" If the answer is no, the operability score should reflect that.

---

## Dimension 5: UX Clarity

*For user-facing changes: Is the user experience clear, consistent, and accessible? For API/backend changes: Is the developer experience clear and well-documented?*

| Score | Description                                                                                                                                                                                                                                     |
|-------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **5** | UI matches the approved design artifact exactly, including edge cases (empty states, loading states, error states). Copy is clear and free of jargon. Accessibility requirements are met (keyboard navigation, screen reader labels, color contrast). For APIs: documentation is complete, examples are provided, error responses are consistent and informative, naming follows existing conventions. |
| **4** | UI closely matches the design artifact with only cosmetic deviations that do not affect usability. Edge cases are handled. Accessibility is addressed for the primary flows. For APIs: documentation is present, error responses are consistent, naming is clear. Minor improvements possible. |
| **3** | UI is functional and usable but deviates from the design artifact in noticeable ways. Most edge cases are handled, but one or two produce a confusing experience. Basic accessibility is present. For APIs: documentation exists but is incomplete; a developer can figure it out with moderate effort. |
| **2** | UI is functional but the user experience is confusing or inconsistent. Error states produce unhelpful messages. Accessibility gaps are present (e.g., missing labels, keyboard traps). For APIs: documentation is minimal, error responses are inconsistent, naming is confusing. |
| **1** | UI is difficult to use or visually broken. Users will struggle to complete the intended task. For APIs: no documentation, inconsistent contract, breaking changes without migration guidance.                                                      |
| **0** | The feature is unusable. The UI is fundamentally broken or the API contract is incorrect. Requires re-design.                                                                                                                                    |

**Reviewer guidance:** For UI changes, actually use the feature in a browser or on a device. Do not review UI code only by reading it. For API changes, try constructing a request based only on the documentation. If you cannot, the UX Clarity score should reflect that.

---

## Score Summary Template

Copy this table into your review comment to record scores.

```markdown
### Review Scores

| Dimension          | Score (0-5) | Notes                          |
|--------------------|:-----------:|--------------------------------|
| Correctness        |             |                                |
| Security           |             |                                |
| Maintainability    |             |                                |
| Operability        |             |                                |
| UX Clarity         |             |                                |
| **Average**        |             |                                |

**Blocked:** [ ] Yes / [ ] No
**Security Owner review required:** [ ] Yes / [ ] No
**Reviewer decision:** [ ] Approved / [ ] Request changes
```

---

## Calibration Guide

To ensure consistent scoring across reviewers, conduct quarterly calibration sessions:

1. Select 3-5 recently merged PRs of varying quality.
2. Each reviewer independently scores the PRs using this rubric.
3. Compare scores and discuss discrepancies. Focus on the dimension descriptions and agree on interpretations.
4. Update the rubric if the team identifies ambiguities in the scoring descriptions.

[CUSTOMIZE] Schedule calibration sessions on your team calendar. Recommended cadence: quarterly for established teams, monthly for new teams or teams with recent additions.

---

## Revision History

| Version | Date       | Author      | Changes                          |
|---------|------------|-------------|----------------------------------|
| 1.0     | 2026-03-16 | [CUSTOMIZE] | Initial rubric created           |
