---
title: "Dependency Management Policy"
owner: "[CUSTOMIZE] Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Define the rules for selecting, versioning, updating, and securing third-party
  dependencies across all services and libraries. Unmanaged dependencies are
  the most common vector for supply-chain attacks and the most frequent cause of
  "works on my machine" build failures.
---

# Dependency Management Policy

> **Scope:** Every repository that produces a deployable artifact or a shared
> library. This includes production services, internal tools, CLI utilities,
> build plugins, and infrastructure-as-code modules.

---

## 1. Dependency Selection Principles

### 1.1 Maturity and Maintenance

Before adding any new dependency, evaluate it against these criteria:

| Criterion                    | Minimum threshold                                     |
|------------------------------|-------------------------------------------------------|
| Last commit                  | Within the past 6 months                              |
| Open critical/security issues | Fewer than 5 unaddressed for more than 90 days       |
| Maintainer activity          | At least 2 active maintainers or backed by an org     |
| Release cadence              | At least 1 release in the past 12 months              |
| Documentation                | README with usage examples and API reference           |
| Test suite                   | Automated tests present and passing in CI              |

Dependencies that fail these criteria may still be adopted if there is no viable
alternative, but they must be documented in the project's risk register with a
mitigation plan (fork strategy, replacement timeline, or wrapper isolation).

### 1.2 Minimize for Critical Paths

Code paths that handle authentication, payment processing, cryptographic
operations, or sensitive data must minimize their dependency footprint:

- Prefer standard library implementations over third-party wrappers when the
  standard library provides equivalent functionality.
- Avoid "convenience" packages that add a transitive dependency tree for
  marginal developer experience improvements.
- Each dependency on a critical path must be explicitly justified in a comment
  in the dependency manifest (e.g., `package.json`, `requirements.txt`,
  `go.mod`, `Cargo.toml`).

### 1.3 Avoid Abandoned or Low-Activity Packages

The following are disqualifying signals:

- Repository is archived or marked as deprecated by the maintainer.
- Last release is older than 24 months with no communication about future plans.
- Maintainer has publicly stated they will not continue development.
- Package has a known successor that is actively maintained.

If the team discovers that a currently-used dependency has become abandoned, file
a ticket to replace or fork it within the next quarterly cycle.

### 1.4 License Compatibility

Every dependency's license must be evaluated for compatibility before adoption.

| License category | Action required                                              |
|------------------|--------------------------------------------------------------|
| Permissive (MIT, Apache 2.0, BSD) | Approved for all use cases. No further action. |
| Weak copyleft (LGPL, MPL)         | Approved if dynamically linked. Legal review required if statically linked or modified. |
| Strong copyleft (GPL, AGPL)       | Requires legal review and explicit approval before use. Typically prohibited in proprietary services. |
| No license / custom license        | Prohibited. Do not use packages without a clear license. |
| Commercial / proprietary           | Requires procurement approval and license key management. |

> **[CUSTOMIZE]** Adjust the license policy table to reflect your organization's
> legal requirements and risk tolerance.

---

## 2. Version Management

### 2.1 Pin Direct Dependencies

All direct dependencies **must** be pinned to exact versions or tightly bounded
ranges. The strategy varies by ecosystem:

| Ecosystem     | Pinning strategy                                          |
|---------------|-----------------------------------------------------------|
| Node.js (npm/pnpm/yarn) | Exact versions in `package.json` (`"1.2.3"`, not `"^1.2.3"`). Use lockfile for full tree. |
| Python (pip)  | Exact versions in `requirements.txt` (`==1.2.3`). Use `pip-compile` or `uv` for resolution. |
| Go            | `go.sum` provides integrity verification. Pin with `go.mod` version directives. |
| Rust          | Exact versions in `Cargo.toml` (`=1.2.3`) for critical deps. `Cargo.lock` for full tree. |
| Java (Maven/Gradle) | Exact versions in POM/build file. Use dependency locking plugins. |

> **[CUSTOMIZE]** Select the row(s) that apply to your project and remove the rest.

### 2.2 Lockfiles

Every repository **must** commit a lockfile that records the exact resolved
version of every direct and transitive dependency. The lockfile ensures
reproducible builds across developer machines, CI, and production.

| Ecosystem     | Lockfile                                                  |
|---------------|-----------------------------------------------------------|
| Node.js       | `package-lock.json`, `pnpm-lock.yaml`, or `yarn.lock`    |
| Python        | `requirements.txt` (compiled) or `uv.lock`               |
| Go            | `go.sum`                                                  |
| Rust          | `Cargo.lock`                                              |
| Java          | Gradle lockfile or Maven `dependency:tree` snapshot       |

**Rules:**
- Lockfile must be committed to version control. `.gitignore` must not exclude it.
- Lockfile must be regenerated (not manually edited) using the package manager's
  lock command.
- CI must fail if the lockfile is out of sync with the dependency manifest.

### 2.3 Transitive Dependency Review

Every quarter, the team must review transitive dependencies for:

- **Abandoned packages:** Any transitive dependency that has not been updated in
  24+ months. Evaluate whether to replace the direct dependency that pulls it in.
- **Duplicate packages:** Multiple versions of the same package in the
  dependency tree. Deduplicate where possible.
- **Known vulnerabilities:** Run a full vulnerability scan and address all
  findings (see Section 4).
- **License drift:** Verify that no transitive dependency has changed its
  license to an incompatible one since the last review.

Document the review results in a dated entry in the project's decision log or
ADR.

---

## 3. Update Cadence

### 3.1 Patch Updates (Monthly)

- **Scope:** Bug fixes and minor corrections that do not change public APIs.
- **Cadence:** Apply once per month during a scheduled maintenance window.
- **Process:**
  1. Run the package manager's update command for patch versions only.
  2. Regenerate the lockfile.
  3. Run `make test-all` and verify all tests pass.
  4. Review the changelog of each updated package for unexpected changes.
  5. Commit with message: `build(deps): apply monthly patch updates YYYY-MM`.
  6. Deploy to staging and verify no regressions.

### 3.2 Minor Updates (Quarterly)

- **Scope:** New features and non-breaking API additions.
- **Cadence:** Apply once per quarter, aligned with the transitive dependency
  review (Section 2.3).
- **Process:**
  1. Run the package manager's update command for minor versions.
  2. Regenerate the lockfile.
  3. Run `make test-all` and review any test failures.
  4. Read the changelog and migration guide for each updated package.
  5. Update application code if any deprecated APIs are now removed.
  6. Run integration and acceptance tests.
  7. Commit with message: `build(deps): apply quarterly minor updates YYYY-QN`.
  8. Deploy to staging; soak for at least 24 hours before production promotion.

### 3.3 Major Updates (As Needed)

- **Scope:** Breaking changes that require code modifications.
- **Cadence:** Not scheduled; triggered by end-of-life announcements, security
  requirements, or feature needs.
- **Process:**
  1. Create a dedicated branch and ticket.
  2. Read the full migration guide.
  3. Update application code, tests, and configuration.
  4. Run all test layers.
  5. Conduct a focused code review.
  6. Deploy to staging; soak for at least 48 hours.
  7. Document the upgrade in an ADR if the dependency is architecturally
     significant.

### 3.4 Critical Security Patches (Within 48 Hours)

- **Scope:** Dependencies with published CVEs rated High or Critical that affect
  the project's usage of the dependency.
- **Cadence:** Within 48 hours of disclosure or advisory publication.
- **Process:**
  1. Verify the CVE applies to the project's usage (not all CVEs affect all
     consumers).
  2. If applicable: update immediately, run `make test-all`, deploy.
  3. If a patch is not yet available: apply compensating controls (WAF rule,
     feature flag disable, input validation tightening) and document in the
     exceptions register.
  4. Notify the team and stakeholders per the communication plan.

---

## 4. Security Controls

### 4.1 Automated Vulnerability Scanning

Every CI pipeline **must** include a dependency vulnerability scan that runs on
every pull request and every scheduled build (at least daily on the main branch).

**Required capabilities:**
- Scan both direct and transitive dependencies.
- Check against multiple advisory databases (NVD, GitHub Advisories, OSV).
- Report severity (Critical, High, Medium, Low) using CVSS scoring.
- Fail the build if any High or Critical CVE is detected (see 4.2).

**Recommended tools (choose one):**

| Tool                | Ecosystems supported                              |
|---------------------|---------------------------------------------------|
| `npm audit` / `pnpm audit` | Node.js                                    |
| `pip-audit` / `safety`     | Python                                     |
| `govulncheck`              | Go                                         |
| `cargo audit`              | Rust                                       |
| Snyk                       | Multi-ecosystem                             |
| Dependabot                 | Multi-ecosystem (GitHub native)             |
| Trivy                      | Multi-ecosystem, container images           |
| OWASP Dependency-Check     | Java, .NET, Node.js, Python                |

> **[CUSTOMIZE]** Select the tool(s) for your project and configure them in CI.

### 4.2 CVE Severity Policy

| Severity  | CVSS score | CI behavior                  | Remediation deadline           |
|-----------|:----------:|------------------------------|--------------------------------|
| Critical  | 9.0–10.0   | Build fails                  | 48 hours from disclosure       |
| High      | 7.0–8.9    | Build fails                  | 48 hours from disclosure       |
| Medium    | 4.0–6.9    | Build warns (configurable)   | Next monthly patch cycle       |
| Low       | 0.1–3.9    | Build warns (configurable)   | Next quarterly update cycle    |

### 4.3 Exception Process

When a High or Critical CVE cannot be remediated within 48 hours (e.g., no
patch is available, the update introduces breaking changes that require
significant refactoring), the team must:

1. **Document the exception** in the
   [Exceptions Register](../security/exceptions-register-template.md) with:
   - CVE identifier and CVSS score.
   - Explanation of why the patch cannot be applied yet.
   - Compensating controls in place (WAF rules, input filtering, feature
     disable, network isolation).
   - Target remediation date (maximum 90 days).
   - Owner responsible for tracking.

2. **Get approval** from a security lead or engineering lead.

3. **Configure the scanner** to suppress the specific CVE for the approved
   duration. The suppression must reference the exception ID.

4. **Re-evaluate** when the exception expires. If unresolved, the exception
   must be re-approved or the release is blocked.

### 4.4 Supply Chain Integrity

- **Verify package integrity:** Use lockfile checksums and integrity hashes
  (e.g., `npm` integrity fields, `pip --require-hashes`, `go.sum`).
- **Use a private registry or mirror** for production builds to reduce
  dependency on public registry availability and to enable caching.
- **Review new dependencies before adoption:** Any dependency added to the
  manifest for the first time must be reviewed during code review. The reviewer
  must verify the package source, license, and maintainer before approving.
- **Audit publish permissions:** For packages your team publishes, ensure that
  publish access is limited to CI service accounts with MFA-protected
  credentials.

---

## 5. Dependency Documentation

Every project must maintain a dependency rationale section in its `CLAUDE.md`
or a dedicated `DEPENDENCIES.md` file that records:

| Field             | Description                                                |
|-------------------|------------------------------------------------------------|
| Package name      | The dependency identifier                                  |
| Version           | Current pinned version                                     |
| Purpose           | Why this dependency exists (one sentence)                  |
| Alternatives evaluated | What else was considered and why it was rejected      |
| Critical path?    | Yes/No — is it used in auth, payments, or security logic? |
| License           | SPDX identifier                                           |
| Last reviewed     | Date of the most recent evaluation                        |

> **[CUSTOMIZE]** Decide whether this documentation lives in `CLAUDE.md` or a
> separate `DEPENDENCIES.md` and record the decision in the project's ADR log.

---

## 6. Compliance Verification

| Check                                           | Enforcement point | Blocking? |
|-------------------------------------------------|-------------------|:---------:|
| All direct dependencies pinned to exact versions | CI (lockfile sync check) | Yes |
| Lockfile committed and in sync                   | CI                | Yes       |
| Vulnerability scan passes (no High/Critical)     | CI                | Yes       |
| New dependencies reviewed in PR                  | Code review       | Yes       |
| License compatibility verified for new deps      | Code review       | Yes       |
| Quarterly transitive review completed            | Team process      | Yes (release gate) |
| Critical security patches applied within 48h     | Team process      | Yes (release gate) |
| Exception register entries current and approved  | Release checklist | Yes       |

---

## 7. References

- [Coding Standards](./coding-standards.md)
- [Security Requirements](../security/security-requirements.md)
- [Exceptions Register Template](../security/exceptions-register-template.md)
- [Secure Coding Standards](../security/secure-coding-standards.md)
