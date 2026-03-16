# Branching Strategy

| Field        | Value                                              |
|--------------|----------------------------------------------------|
| Title        | Branching Strategy                                 |
| Owner        | Engineering Lead [CUSTOMIZE]                        |
| Author       | [CUSTOMIZE]                                         |
| Status       | Active                                              |
| Version      | 1.0.0                                               |
| Last Updated | 2026-03-16                                          |
| Purpose      | Define the trunk-based branching model, branch naming conventions, merge rules, tagging strategy, and branch hygiene practices so all repositories maintain a consistent, deployable main branch with clear traceability from code change to release. |

---

## 1. Branching Model: Trunk-Based Development

This organization follows **trunk-based development**. The `main` branch is the trunk — it is always deployable, always protected, and always the source of truth.

### 1.1 Core Principles

1. **`main` is always deployable.** Every commit on `main` has passed all automated checks and is a valid release candidate.
2. **No direct pushes to `main`.** All changes enter `main` through pull requests that pass required checks and receive human approval.
3. **Short-lived branches.** Feature and fix branches live for hours to days, never weeks. If a branch is open for more than 3 business days, it must be broken into smaller increments.
4. **Small, frequent merges.** Prefer multiple small pull requests over a single large one. This reduces merge conflicts, simplifies review, and limits blast radius.
5. **Feature flags over long-lived branches.** Incomplete features merge to `main` behind feature flags rather than living on separate branches. This keeps the trunk integrated and avoids divergence.

### 1.2 Branch Lifecycle

```
main (trunk, always deployable)
│
├── feature/PROJ-123-add-user-export     ← Developer creates branch from main
│   ├── commit: implement export logic
│   ├── commit: add tests
│   ├── commit: update telemetry mapping
│   │
│   └── Pull Request → main              ← Squash merge after checks + approval
│       ├── CI passes (lint, test, build, security scan)
│       ├── 1 approval from code owner
│       └── Squash merge → single commit on main
│
├── Branch deleted automatically after merge
│
└── Tag: v2.5.0                           ← Release tagged from main
```

---

## 2. Branch Naming Convention

All branch names follow the pattern:

```
{type}/{ticket-id}-{short-description}
```

### 2.1 Branch Types

| Type | Usage | Example |
|---|---|---|
| `feature/` | New functionality, enhancements, or user-facing changes. | `feature/PROJ-123-add-user-export` |
| `fix/` | Bug fixes that are not time-critical emergency patches. | `fix/PROJ-456-correct-timezone-offset` |
| `hotfix/` | Emergency production fixes that bypass normal sprint planning. Must still go through PR review but may have expedited approval. | `hotfix/PROD-789-fix-payment-timeout` |
| `release/` | Release stabilization branches, used only when a release candidate needs isolated stabilization. See Section 5. | `release/2.5` |
| `chore/` | Non-functional changes: dependency updates, CI config, documentation, refactoring. | `chore/PROJ-101-upgrade-node-20` |
| `docs/` | Documentation-only changes. | `docs/PROJ-202-update-api-reference` |
| `test/` | Test-only additions or modifications. | `test/PROJ-303-add-integration-tests` |

### 2.2 Naming Rules

- **Ticket ID is mandatory** for `feature/`, `fix/`, and `chore/` branches. Use the issue tracker ticket ID. [CUSTOMIZE: e.g., JIRA project key `PROJ-123`, GitHub issue `GH-123`, Linear identifier `ENG-123`]
- **Hotfix branches** use the production incident ID or issue number instead of a sprint ticket.
- **Description** is lowercase, hyphen-delimited, and concise (2-5 words). No special characters beyond hyphens.
- **Maximum branch name length:** 80 characters.
- **No personal namespaces.** Do not prefix branches with developer names (e.g., avoid `ryan/feature/...`). The ticket ID provides ownership traceability.

### 2.3 Invalid Branch Names

The following patterns are rejected by branch protection rules [CUSTOMIZE: configure in CI]:

- Branches without a valid type prefix.
- Branches with spaces, underscores, or special characters (except hyphens and forward slashes).
- `main`, `master`, `develop`, `dev`, `staging`, `prod`, `production` — these are reserved environment branch names and must not be used for feature work.

---

## 3. Merge Rules

### 3.1 Required Checks Before Merge

Every pull request targeting `main` must satisfy **all** of the following before merge is permitted:

| Check | Description | Enforcement |
|---|---|---|
| **CI Pipeline Passes** | All automated checks pass: linting, type checking, unit tests, integration tests, build, security scanning (SAST, dependency audit). | GitHub branch protection / CI gating [CUSTOMIZE] |
| **At Least One Approval** | A code review approval from at least one engineer who is not the PR author. For paths listed in CODEOWNERS, the designated owner must approve. | Branch protection rule: required reviews = 1 [CUSTOMIZE: increase for critical paths] |
| **No Unresolved Conversations** | All review comments must be resolved before merge. | Branch protection rule or team convention. |
| **Up to Date with `main`** | The branch must be rebased on or merged with the latest `main` before merge. Stale branches are not mergeable. | Branch protection: require branch to be up to date. |
| **Commit Message Standards** | Squash commit message follows the format in Section 3.3. | CI check or merge template enforcement. |
| **Spec/ADR Reference** (conditional) | If the change modifies architecture, introduces a new service, or changes a public API contract, the PR description must reference the relevant ADR or specification. | Reviewer responsibility + PR template checklist. |
| **Telemetry Mapping** (conditional) | If the change introduces or modifies a user-facing feature, the telemetry mapping must be updated per `telemetry-requirements.md`. | Reviewer responsibility + PR template checklist. |

### 3.2 Merge Strategy: Squash by Default

| Strategy | When Used | Configuration |
|---|---|---|
| **Squash merge** (default) | All feature, fix, chore, docs, and test branches. | Repository default. All intermediate commits are squashed into a single commit on `main`. This keeps the `main` history clean and linear. |
| **Merge commit** (exception) | Release branches merging back to `main` when the release branch contains multiple independently meaningful commits that should be preserved. Requires team lead approval. | Available but not default. Team lead must approve the merge strategy in the PR. |
| **Rebase merge** (rare) | Small branches (1-2 commits) where the developer wants to preserve individual commits and the commits are already clean and well-described. | Available but not default. Developer must justify in PR description. |

**Fast-forward merge is not available.** All merges to `main` create a merge record for auditability.

### 3.3 Squash Commit Message Format

When squash-merging, the resulting commit message on `main` must follow this format:

```
{type}({scope}): {description} (#{pr-number})

{optional body — one paragraph explaining why, not what}

{optional footer — breaking changes, ticket references}
```

**Type values:** `feat`, `fix`, `hotfix`, `chore`, `docs`, `test`, `refactor`, `perf`, `ci`, `build`.

**Scope:** The component or area affected (e.g., `auth`, `billing`, `api`, `infra`).

**Examples:**

```
feat(auth): add MFA via TOTP for user accounts (#247)

Adds time-based one-time password (TOTP) as a second factor option.
Users can enable TOTP from account settings. Backup codes are generated
on enrollment.

Refs: PROJ-123
```

```
fix(billing): correct proration calculation for mid-cycle upgrades (#251)

The proration formula was using calendar days instead of billing period
days, causing overcharges for months with 28-30 days.

Fixes: PROJ-456
```

```
hotfix(payments): increase Stripe webhook timeout to 30s (#253)

Production incident PROD-789: Stripe webhook processing was timing out
during high-volume periods, causing missed payment confirmations.

Fixes: PROD-789
```

---

## 4. Tagging and Release

### 4.1 Versioning: Semantic Versioning (SemVer)

All releases follow [Semantic Versioning 2.0.0](https://semver.org/):

```
v{MAJOR}.{MINOR}.{PATCH}
```

| Segment | Increment When | Example |
|---|---|---|
| **MAJOR** | Breaking changes to public API contracts, removal of deprecated features, incompatible data migrations. | `v1.0.0` → `v2.0.0` |
| **MINOR** | New features or capabilities added in a backward-compatible manner. | `v2.0.0` → `v2.1.0` |
| **PATCH** | Backward-compatible bug fixes, security patches, performance improvements with no API changes. | `v2.1.0` → `v2.1.1` |

**Pre-release versions** (if used): `v2.1.0-rc.1`, `v2.1.0-beta.1`. [CUSTOMIZE: pre-release strategy if applicable]

### 4.2 Tagging Process

1. **Tag from `main` only.** Tags are created on commits that exist on `main`. Never tag a feature branch.
2. **Annotated tags required.** Use `git tag -a` (not lightweight tags) so the tag includes the tagger, date, and message.
3. **Tag message must include release notes.** The tag annotation contains a summary of changes since the previous release.
4. **Signed tags** [CUSTOMIZE: if GPG/SSH signing is required]: Tags must be signed with the releaser's verified key.

```bash
# Example tagging workflow
git checkout main
git pull origin main
git tag -a v2.5.0 -m "Release v2.5.0

## Changes
- feat(auth): add MFA via TOTP (#247)
- fix(billing): correct proration calculation (#251)
- chore(deps): upgrade runtime to Node 20 (#249)

## Breaking Changes
None

## Migration Required
None"

git push origin v2.5.0
```

### 4.3 Signed Artifacts

- Every release tag triggers a CI pipeline that produces build artifacts (container images, binaries, packages [CUSTOMIZE]).
- Artifacts are tagged with the release version and a content digest (SHA-256).
- Artifact provenance is recorded: which commit, which CI pipeline run, which builder.
- [CUSTOMIZE: artifact registry — e.g., GitHub Container Registry, AWS ECR, Artifact Registry, npm registry]

### 4.4 Release Notes

Every release **must** include release notes containing:

| Section | Content |
|---|---|
| **Version** | SemVer tag. |
| **Date** | Release date. |
| **Changes** | Categorized list: Features, Fixes, Performance, Security, Documentation, Chores. Each entry references the PR number and ticket ID. |
| **Breaking Changes** | Explicit list of any backward-incompatible changes with migration instructions. Empty section is acceptable ("None"). |
| **Migration Required** | Steps required by operators or dependent teams to adopt this release. "None" if no action needed. |
| **Known Issues** | Any known limitations or issues at time of release. |
| **Contributors** | List of contributors to this release. [CUSTOMIZE: automated from PR authors] |

Release notes are generated from squash commit messages using a changelog tool. [CUSTOMIZE: e.g., `conventional-changelog`, `release-please`, GitHub Release Notes auto-generation]

---

## 5. Release Branches (When Needed)

Release branches are used **only** when a release candidate needs isolated stabilization — typically for major releases or when a release has a coordinated launch date.

### 5.1 Release Branch Rules

| Rule | Specification |
|---|---|
| **Naming** | `release/{major.minor}` — e.g., `release/2.5` |
| **Created from** | `main`, at the commit that represents the feature freeze for this release. |
| **Allowed changes** | Bug fixes, documentation, and release preparation (version bumps, changelog). No new features. |
| **Merge direction** | Fixes made on the release branch must be cherry-picked or merged back to `main`. The release branch does not diverge permanently. |
| **Lifetime** | Maximum 2 weeks. If stabilization takes longer, re-evaluate the release scope. |
| **Tagging** | The release tag is created on the release branch, then the branch is merged back to `main` and deleted. |

### 5.2 When NOT to Use Release Branches

- Routine releases that go directly from `main` to production (the normal case in trunk-based development).
- Patch releases — these are tagged directly from `main` after the fix is merged.
- Feature-scoped work — use feature flags instead.

---

## 6. Hotfix Process

Hotfixes are emergency production fixes that require expedited delivery.

```
main (current production state)
│
├── hotfix/PROD-789-fix-payment-timeout
│   ├── commit: increase timeout, add circuit breaker
│   ├── commit: add regression test
│   │
│   └── Pull Request → main (expedited review)
│       ├── CI passes
│       ├── 1 approval (may be from on-call engineer)
│       └── Squash merge
│
└── Tag: v2.5.1 (patch release)
```

### 6.1 Hotfix Rules

1. Hotfix branches are created from `main` (or from the latest release tag if `main` has moved ahead).
2. Scope must be limited to the fix. No unrelated changes.
3. Review may be expedited (single reviewer, on-call engineer may approve) but is never skipped.
4. CI checks must still pass. If a test needs to be updated to accommodate the fix, include it in the hotfix.
5. After merge, a patch release tag is created immediately.
6. A post-incident review must be conducted within 48 hours to determine root cause and preventive measures.

---

## 7. Branch Hygiene

### 7.1 Branch Lifecycle Enforcement

| Rule | Specification | Enforcement |
|---|---|---|
| **Delete after merge** | Branches are deleted automatically upon PR merge. No manual cleanup needed. | Repository setting: auto-delete head branches on merge. |
| **No long-lived branches** | No branch other than `main` should exist for more than 5 business days. Branches open longer than 3 business days trigger a Slack notification to the author. [CUSTOMIZE: notification mechanism] | Automated stale branch detection. See Section 7.2. |
| **No orphan branches** | Branches without an associated open PR are flagged for cleanup after 2 business days. | Automated orphan branch scanner. |
| **No merge-back branches** | Do not create branches that exist solely to merge other branches together. Use `main` as the integration point. | Code review convention. |

### 7.2 Stale Branch Automation

A scheduled automation [CUSTOMIZE: GitHub Action, CI cron job, bot] runs daily and:

1. Identifies branches with no commits in the last 3 business days.
2. Sends a notification to the branch author with a reminder to merge or close.
3. After 7 calendar days of inactivity, the branch is flagged in a weekly engineering report.
4. After 14 calendar days of inactivity, the branch is eligible for automatic deletion (with 24-hour warning notification to the author). [CUSTOMIZE: enable or disable automatic deletion based on team preference]

### 7.3 Protected Branches

| Branch | Protection Rules |
|---|---|
| `main` | No direct push. Require PR with 1+ approval. Require CI passing. Require branch to be up-to-date. Require signed commits [CUSTOMIZE: if applicable]. Include administrators in restrictions. |
| `release/*` | Same as `main`. Additionally, only release managers [CUSTOMIZE: role/team] may create release branches. |

---

## 8. Workflow Summary

| Scenario | Branch | Merge Target | Merge Strategy | Tag? |
|---|---|---|---|---|
| New feature | `feature/{ticket}-{desc}` | `main` | Squash | No (tagged at release) |
| Bug fix | `fix/{ticket}-{desc}` | `main` | Squash | No (tagged at release) |
| Hotfix | `hotfix/{issue}` | `main` | Squash | Yes — patch release |
| Release stabilization | `release/{major.minor}` | `main` (merge back) | Merge commit | Yes — on release branch then merge back |
| Chore / dependency update | `chore/{ticket}-{desc}` | `main` | Squash | No |
| Documentation | `docs/{ticket}-{desc}` | `main` | Squash | No |

---

## 9. Related Documents

- `repo-standards.md` — Repository structure, CODEOWNERS, and change hygiene requirements.
- `telemetry-requirements.md` — Telemetry mapping requirements referenced in merge checks.
- Architecture Decision Records (ADRs). [CUSTOMIZE: link to ADR directory]
