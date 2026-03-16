#!/usr/bin/env python3
"""Generate the Cadence Threat Register Workbook (.xlsx).

Produces a multi-sheet workbook with:
  Sheet 1: Threat Register — all identified threats with scores and mitigations
  Sheet 2: Risk Matrix — 5x5 heatmap of Severity vs Likelihood
  Sheet 3: Mitigation Tracker — prioritized remediation tracking
  Sheet 4: STRIDE-PCLV Summary — category-level rollup
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUTPUT = Path(__file__).parent / "cadence-threat-register.xlsx"


@dataclass
class Threat:
    threat_id: str
    component: str
    category: str
    description: str
    attack_vector: str
    severity: int
    likelihood: int
    mitigation: str
    control_type: str
    effort: str
    status: str
    owner: str
    notes: str


THREATS: list[Threat] = [
    # ── SPOOFING ──
    Threat("S-API-001", "Tickler API", "Spoofing",
           "Action token forgery — attacker crafts HMAC callback tokens to fraudulently complete tasks",
           "Obtain ACTION_TOKEN_SECRET via config leak, forge token, register in DB",
           5, 2,
           "HMAC-SHA256 signing + 30-min TTL + single-use token registry + audience binding",
           "Preventive", "Low", "In Place", "Security", "Token codec well-implemented; secret rotation recommended"),
    Threat("S-API-002", "Tickler API", "Spoofing",
           "JWT token theft/replay — stolen Entra ID JWT used to access admin endpoints",
           "Phishing, XSS token extraction from sessionStorage, or network interception",
           4, 2,
           "Entra ID JWKS validation, RS256, exp/iss/aud claims, short token lifetime",
           "Preventive", "Low", "In Place", "Security", "MSAL tokens in sessionStorage — httpOnly not possible for SPA"),
    Threat("S-API-003", "Tickler API", "Spoofing",
           "Dev-mode auth bypass — CADENCE_AUTH_ENABLED defaults to false, returns hardcoded admin context",
           "Any unauthenticated request to API when auth is disabled",
           5, 4,
           "MUST set CADENCE_AUTH_ENABLED=true in all non-local environments; add startup validation",
           "Preventive", "Low", "Missing", "Engineering", "CRITICAL: Default is auth-disabled. Must enforce in deployment"),
    Threat("S-WRK-001", "Worker", "Spoofing",
           "Service credential theft — compromised OAuth2 client credentials allow impersonation to Graph API",
           "Extract client_secret from env vars or encrypted DB storage",
           4, 2,
           "Fernet encryption at rest, managed identity in production, secret rotation",
           "Preventive", "Medium", "Partial", "Infrastructure", "Move to managed identity to eliminate stored secrets"),
    Threat("S-ADDIN-001", "Outlook Add-in", "Spoofing",
           "Email forwarding token theft — forwarded actionable email exposes action tokens",
           "Recipient forwards email; new recipient extracts and uses action token",
           3, 3,
           "30-min token TTL, single-use enforcement, token-task binding",
           "Compensating", "Low", "In Place", "Security", "Short TTL mitigates but doesn't eliminate forwarding risk"),
    Threat("S-GRAPH-001", "Graph Integration", "Spoofing",
           "OAuth token hijack — intercepted Graph API tokens enable unauthorized SharePoint/calendar access",
           "Intercept or leak OAuth2 bearer tokens from service-to-service calls",
           4, 2,
           "TLS for all Graph API calls, short-lived tokens, managed identity",
           "Preventive", "Medium", "Partial", "Infrastructure", "TLS in place; recommend managed identity over client secrets"),

    # ── TAMPERING ──
    Threat("T-API-001", "Tickler API", "Tampering",
           "Callback task_id manipulation — valid token sent with altered task_id to complete different task",
           "Modify task_id in callback request while keeping valid action_token",
           4, 2,
           "Token-to-task binding (tsk claim), Pydantic validation, token hash verification",
           "Preventive", "Low", "In Place", "Security", "Token claims bind to specific task_id; mismatch rejected"),
    Threat("T-SP-001", "SharePoint", "Tampering",
           "SharePoint role data poisoning — malicious modification of role list to inject incorrect assignments",
           "SharePoint list editor modifies role assignments to redirect notifications or suppress escalations",
           4, 3,
           "Schema validation on sync, hash-based change detection, suspicious change alerts",
           "Detective", "Medium", "Partial", "Engineering", "Hash detection exists; alerting and approval workflow needed"),
    Threat("T-SP-002", "SharePoint", "Tampering",
           "Template tampering — altering task templates to modify due dates or escalation policies",
           "Modify SharePoint template data to change obligation deadlines",
           4, 2,
           "Template validation at ingestion, audit trail for template changes",
           "Detective", "Medium", "Partial", "Engineering", "Validation exists but approval workflow recommended"),
    Threat("T-AUDIT-001", "PostgreSQL", "Tampering",
           "Audit log tampering — database admin directly modifies or deletes immutable audit events",
           "Direct DB access to modify audit_events table",
           5, 1,
           "Append-only model design, DB triggers preventing UPDATE/DELETE, log shipping to external store",
           "Preventive", "High", "Partial", "Infrastructure", "Append-only in code but no DB-level triggers yet"),

    # ── REPUDIATION ──
    Threat("R-API-001", "Tickler API", "Repudiation",
           "Callback actor attribution gap — completed_by hardcoded to email-action-user, not actual identity",
           "Complete task via email callback; system records generic user, not actual person",
           4, 4,
           "Bind action tokens to specific user identity; record actual email/user_id in completed_by",
           "Corrective", "Medium", "Missing", "Engineering",
           "CRITICAL: All callback completions attributed to generic user. Compliance risk."),
    Threat("R-ADMIN-001", "Admin Web/API", "Repudiation",
           "Admin action non-attribution — admin CRUD operations may lack complete audit trail with actor identity",
           "Admin performs destructive action; audit record missing specific actor attribution",
           3, 3,
           "Enrich audit events with authenticated user context on all admin operations",
           "Corrective", "Medium", "Partial", "Engineering", "Auth context available; ensure all admin routes log actor"),
    Threat("R-WRK-001", "Worker", "Repudiation",
           "Sync provenance gap — SharePoint sync changes not traceable to specific SharePoint modification actor",
           "Role change synced from SharePoint; no record of who changed the SharePoint data",
           3, 3,
           "Log SharePoint Modified/ModifiedBy fields in audit events during sync",
           "Detective", "Low", "Partial", "Engineering", "Modified field captured; ModifiedBy not always captured"),

    # ── INFORMATION DISCLOSURE ──
    Threat("I-API-001", "Tickler API", "Information Disclosure",
           "Error detail leakage — dev router catches Exception and returns str(exc) exposing internals",
           "Trigger server error on dev endpoints; response contains internal error details",
           3, 3,
           "Sanitize error responses; return generic messages in non-dev environments",
           "Preventive", "Low", "Partial", "Engineering", "Dev router line 132: detail=str(exc) — needs sanitization"),
    Threat("I-EMAIL-001", "Email Channel", "Information Disclosure",
           "Sensitive task details in email — lease obligation details visible in compromised mailbox",
           "Email compromise or mailbox delegation exposes task details and action tokens",
           3, 3,
           "Data minimization in email templates; link-only with details behind auth",
           "Preventive", "Medium", "Partial", "Engineering", "Existing threat T5 — implement data minimization policy"),
    Threat("I-DB-001", "PostgreSQL", "Information Disclosure",
           "Database credential exposure — DATABASE_URL with credentials in environment variables",
           "Env var dump via error page, log leak, or container introspection",
           4, 2,
           "Use managed identity; never log DATABASE_URL; restrict container env access",
           "Preventive", "Medium", "Partial", "Infrastructure", "Currently plaintext in env; move to managed identity/vault"),
    Threat("I-LOG-001", "All Services", "Information Disclosure",
           "PII in structured logs — email addresses, names, task details logged in cleartext JSON",
           "Log aggregation system accessed by unauthorized party exposes PII",
           3, 3,
           "Implement PII filtering/masking in log pipeline; classify log fields",
           "Preventive", "Medium", "Missing", "Engineering", "Structured logging exists but no PII classification or masking"),
    Threat("I-WEB-001", "Admin Web", "Information Disclosure",
           "XSS-based token theft — XSS vulnerability extracts MSAL tokens from sessionStorage",
           "Inject malicious script into admin console that reads sessionStorage",
           4, 2,
           "React default XSS protection; CSP headers; avoid unsafe innerHTML patterns",
           "Preventive", "Low", "Partial", "Engineering", "React mitigates but CSP headers not confirmed"),
    Threat("I-CONFIG-001", "Config", "Information Disclosure",
           "Fixture seeding enabled by default — SEED_MVP_FIXTURES=true seeds test data including tokens",
           "Production environment seeds test fixtures with predictable action tokens",
           3, 3,
           "Set SEED_MVP_FIXTURES=false in production; validate at startup",
           "Preventive", "Low", "Missing", "Engineering", "Default is true — must be explicitly disabled in prod"),

    # ── DENIAL OF SERVICE ──
    Threat("D-API-001", "Tickler API", "Denial of Service",
           "Callback endpoint flooding — NoOpRateLimiter allows unlimited requests",
           "High-volume requests to /v1/actionable/complete or /snooze endpoints",
           4, 3,
           "Implement real rate limiter (Redis/in-memory); configure CALLBACK_RATE_LIMIT_PER_MINUTE",
           "Preventive", "Medium", "Missing", "Engineering", "NoOpRateLimiter always returns True — zero protection"),
    Threat("D-WRK-001", "Worker", "Denial of Service",
           "Escalation storm — cascading escalation policies trigger mass email dispatch",
           "Escalation chain with tight thresholds generates exponential notifications",
           4, 3,
           "Escalation depth/rate bounds; circuit breaker on email dispatch; per-task send limits",
           "Preventive", "Medium", "Missing", "Engineering", "No escalation bounds implemented; runbook exists"),
    Threat("D-API-002", "Tickler API", "Denial of Service",
           "Admin API resource exhaustion — unbounded list queries consume DB connections",
           "Repeated expensive list queries with high page sizes",
           3, 2,
           "Enforce pagination limits; query timeout; connection pool limits",
           "Preventive", "Low", "Partial", "Engineering", "Pagination exists but max page size enforcement unclear"),
    Threat("D-DB-001", "PostgreSQL", "Denial of Service",
           "Connection pool exhaustion — concurrent requests exceed pool capacity",
           "High concurrent load saturates SQLAlchemy connection pool",
           3, 2,
           "Pool configuration tuning; pool_pre_ping; overflow limits; queue timeout",
           "Preventive", "Low", "Partial", "Infrastructure", "pool_pre_ping enabled; overflow config needs review"),
    Threat("D-SYNC-001", "SharePoint", "Denial of Service",
           "Sync flooding — large SharePoint delta triggers excessive DB writes during sync cycle",
           "Bulk modification of SharePoint list triggers massive sync operation",
           3, 2,
           "Sync batch limits (limit param ge=1, le=2000); circuit breaker; sync rate limits",
           "Preventive", "Low", "Partial", "Engineering", "Limit parameter exists; additional bounds recommended"),

    # ── ELEVATION OF PRIVILEGE ──
    Threat("E-API-001", "Tickler API", "Elevation of Privilege",
           "Dev-mode admin escalation — CADENCE_AUTH_ENABLED=false grants ADMIN to all requests",
           "Same as S-API-003; any request gets PermissionLevel.ADMIN without credentials",
           5, 4,
           "MUST set CADENCE_AUTH_ENABLED=true; add environment validation at startup",
           "Preventive", "Low", "Missing", "Engineering", "CRITICAL: Same root cause as S-API-003. Highest priority fix."),
    Threat("E-API-002", "Tickler API", "Elevation of Privilege",
           "Property scope bypass — insufficient check_property_access enforcement on all property-scoped endpoints",
           "Editor-level user accesses data for properties they have no role on",
           4, 2,
           "Enforce check_property_access on all property-scoped admin endpoints; integration tests",
           "Preventive", "Medium", "In Place", "Engineering", "check_property_access exists; verify coverage on all routes"),
    Threat("E-DEV-001", "Tickler API", "Elevation of Privilege",
           "Dev sync endpoints in production — /v1/dev/ routes mounted regardless of environment",
           "Dev router always included; guarded by feature flag + auth but routes visible",
           4, 2,
           "Conditionally mount dev router only when ENABLE_DEV_SYNC_ENDPOINTS=true; remove from prod builds",
           "Preventive", "Low", "Partial", "Engineering", "Flag guard exists but router always mounted (discoverable)"),
    Threat("E-ADMIN-001", "Auth", "Elevation of Privilege",
           "Bootstrap user privilege persistence — bootstrap user retains admin after real user onboarded",
           "Bootstrap placeholder user_id persists with ADMIN level after real users created",
           3, 2,
           "Auto-deactivate bootstrap user after first real admin login; audit bootstrap lifecycle",
           "Corrective", "Low", "Missing", "Engineering", "Bootstrap user updates on login but old placeholder may persist"),
    Threat("E-BOOT-001", "Auth", "Elevation of Privilege",
           "Silent bootstrap failure — _bootstrap_admin_user catches all exceptions with bare pass",
           "Bootstrap fails silently; system may start without intended admin or with inconsistent state",
           3, 2,
           "Log bootstrap failures; raise on critical errors; validate admin exists post-startup",
           "Detective", "Low", "Missing", "Engineering", "main.py:184 — bare except pass. Should log and alert."),

    # ── SUPPLY CHAIN ──
    Threat("C-DEP-001", "All Python", "Supply Chain",
           "Compromised Python dependency — malicious PyPI package via typosquatting or maintainer takeover",
           "Malicious code injected via dependency update in pip requirements",
           5, 2,
           "Pin dependency versions; pip-audit in CI; SBOM generation; review updates",
           "Detective", "Medium", "Partial", "Engineering", "pip-audit configured; pinning and SBOM generation incomplete"),
    Threat("C-DEP-002", "Admin Web/Add-in", "Supply Chain",
           "Compromised npm dependency — malicious npm package in frontend builds",
           "Typosquatting or maintainer compromise of npm dependency",
           4, 2,
           "Lock files; npm audit in CI; review dependency tree; limit scope",
           "Detective", "Medium", "Partial", "Engineering", "Lock files present; npm audit coverage unclear"),
    Threat("C-IMG-001", "All Services", "Supply Chain",
           "Compromised container base image — malicious base image in Docker build",
           "Docker base image contains backdoor or vulnerability",
           5, 1,
           "Pin image digests; scan images in CI; use minimal base images (distroless/alpine)",
           "Detective", "Medium", "Partial", "Infrastructure", "Docker images used but digest pinning not confirmed"),
    Threat("C-CI-001", "Build/Deploy", "Supply Chain",
           "CI/CD pipeline compromise — GitHub Actions workflow injection or secret exfiltration",
           "Compromise GH Actions workflow to steal secrets or inject malicious build artifacts",
           5, 2,
           "Pin action versions; limit secret scope; require reviews on workflow changes; OIDC tokens",
           "Preventive", "Medium", "Partial", "Engineering", "GitHub Actions in use; review action version pinning"),
    Threat("C-SP-001", "SharePoint", "Supply Chain",
           "External data source trust — SharePoint data treated with insufficient validation at ingestion",
           "Malicious or malformed data in SharePoint lists passes through to DB without full validation",
           4, 3,
           "Schema validation at sync boundary; required column checks; anomaly detection on bulk changes",
           "Detective", "Medium", "Partial", "Engineering", "Column validation exists; deeper schema validation recommended"),
]


# ── Formatting helpers ──

HEADER_FILL = PatternFill(start_color="2E4AA1", end_color="2E4AA1", fill_type="solid")
HEADER_FONT = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
CELL_FONT = Font(name="Calibri", size=10)
THIN_BORDER = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin"),
)
WRAP = Alignment(wrap_text=True, vertical="top")

RED_FILL = PatternFill(start_color="FF4444", end_color="FF4444", fill_type="solid")
ORANGE_FILL = PatternFill(start_color="FF8C00", end_color="FF8C00", fill_type="solid")
YELLOW_FILL = PatternFill(start_color="FFD700", end_color="FFD700", fill_type="solid")
GREEN_FILL = PatternFill(start_color="90EE90", end_color="90EE90", fill_type="solid")


def style_header_row(ws, ncols: int) -> None:
    for col in range(1, ncols + 1):
        cell = ws.cell(row=1, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = THIN_BORDER


def style_data_rows(ws, nrows: int, ncols: int) -> None:
    for row in range(2, nrows + 2):
        for col in range(1, ncols + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = CELL_FONT
            cell.border = THIN_BORDER
            cell.alignment = WRAP


def autosize(ws, ncols: int, max_width: int = 40) -> None:
    for col in range(1, ncols + 1):
        max_len = 0
        for row in ws.iter_rows(min_col=col, max_col=col, values_only=False):
            for cell in row:
                if cell.value:
                    max_len = max(max_len, min(len(str(cell.value)), max_width))
        ws.column_dimensions[get_column_letter(col)].width = max_len + 4


# ── Sheet 1: Threat Register ──

def build_threat_register(wb: Workbook) -> None:
    ws = wb.active
    ws.title = "Threat Register"

    headers = [
        "Threat ID", "Component", "STRIDE-PCLV Category", "Threat Description",
        "Attack Vector", "Severity (1-5)", "Likelihood (1-5)", "Risk Score",
        "Mitigation", "Control Type", "Effort", "Status", "Owner", "Notes",
    ]
    ws.append(headers)
    style_header_row(ws, len(headers))

    for t in THREATS:
        ws.append([
            t.threat_id, t.component, t.category, t.description,
            t.attack_vector, t.severity, t.likelihood, t.severity * t.likelihood,
            t.mitigation, t.control_type, t.effort, t.status, t.owner, t.notes,
        ])

    nrows = len(THREATS)
    style_data_rows(ws, nrows, len(headers))

    # Conditional formatting on Risk Score (column H)
    risk_col = "H"
    data_range = f"{risk_col}2:{risk_col}{nrows + 1}"
    ws.conditional_formatting.add(data_range, CellIsRule(
        operator="greaterThanOrEqual", formula=["15"], fill=RED_FILL))
    ws.conditional_formatting.add(data_range, CellIsRule(
        operator="between", formula=["10", "14"], fill=ORANGE_FILL))
    ws.conditional_formatting.add(data_range, CellIsRule(
        operator="between", formula=["5", "9"], fill=YELLOW_FILL))
    ws.conditional_formatting.add(data_range, CellIsRule(
        operator="lessThan", formula=["5"], fill=GREEN_FILL))

    # Dropdowns
    cat_dv = DataValidation(
        type="list",
        formula1='"Spoofing,Tampering,Repudiation,Information Disclosure,Denial of Service,Elevation of Privilege,Supply Chain"',
    )
    ws.add_data_validation(cat_dv)
    cat_dv.add(f"C2:C{nrows + 1}")

    ctrl_dv = DataValidation(type="list", formula1='"Preventive,Detective,Corrective,Deterrent,Compensating"')
    ws.add_data_validation(ctrl_dv)
    ctrl_dv.add(f"J2:J{nrows + 1}")

    effort_dv = DataValidation(type="list", formula1='"Low,Medium,High"')
    ws.add_data_validation(effort_dv)
    effort_dv.add(f"K2:K{nrows + 1}")

    status_dv = DataValidation(type="list", formula1='"In Place,Partial,Planned,Missing"')
    ws.add_data_validation(status_dv)
    status_dv.add(f"L2:L{nrows + 1}")

    # Risk Score formulas
    for row in range(2, nrows + 2):
        ws.cell(row=row, column=8).value = f"=F{row}*G{row}"

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:N{nrows + 1}"
    autosize(ws, len(headers))


# ── Sheet 2: Risk Matrix ──

def build_risk_matrix(wb: Workbook) -> None:
    ws = wb.create_sheet("Risk Matrix")

    ws.cell(row=1, column=1, value="RISK MATRIX — Severity vs Likelihood")
    ws.cell(row=1, column=1).font = Font(name="Calibri", bold=True, size=14)

    # Headers
    ws.cell(row=3, column=1, value="Severity \\ Likelihood")
    for i, label in enumerate(["1 - Theoretical", "2 - Unlikely", "3 - Possible", "4 - Likely", "5 - Exploited"], 2):
        ws.cell(row=3, column=i, value=label)
        ws.cell(row=3, column=i).font = HEADER_FONT
        ws.cell(row=3, column=i).fill = HEADER_FILL
        ws.cell(row=3, column=i).alignment = Alignment(horizontal="center")
        ws.cell(row=3, column=i).border = THIN_BORDER

    ws.cell(row=3, column=1).font = HEADER_FONT
    ws.cell(row=3, column=1).fill = HEADER_FILL
    ws.cell(row=3, column=1).border = THIN_BORDER

    sev_labels = ["5 - Critical", "4 - High", "3 - Medium", "2 - Low", "1 - Informational"]
    for row_idx, sev_label in enumerate(sev_labels, 4):
        sev_val = 5 - (row_idx - 4)
        ws.cell(row=row_idx, column=1, value=sev_label)
        ws.cell(row=row_idx, column=1).font = Font(name="Calibri", bold=True, size=10)
        ws.cell(row=row_idx, column=1).border = THIN_BORDER

        for col_idx in range(2, 7):
            lik_val = col_idx - 1
            count = sum(1 for t in THREATS if t.severity == sev_val and t.likelihood == lik_val)
            cell = ws.cell(row=row_idx, column=col_idx, value=count)
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = THIN_BORDER
            cell.font = Font(name="Calibri", bold=True, size=12)

            risk = sev_val * lik_val
            if risk >= 15:
                cell.fill = RED_FILL
            elif risk >= 10:
                cell.fill = ORANGE_FILL
            elif risk >= 5:
                cell.fill = YELLOW_FILL
            else:
                cell.fill = GREEN_FILL

    # Summary stats
    ws.cell(row=10, column=1, value="Summary Statistics")
    ws.cell(row=10, column=1).font = Font(name="Calibri", bold=True, size=12)

    stats = [
        ("Total Threats", len(THREATS)),
        ("Critical (Risk >= 15)", sum(1 for t in THREATS if t.severity * t.likelihood >= 15)),
        ("High (Risk 10-14)", sum(1 for t in THREATS if 10 <= t.severity * t.likelihood <= 14)),
        ("Medium (Risk 5-9)", sum(1 for t in THREATS if 5 <= t.severity * t.likelihood <= 9)),
        ("Low (Risk < 5)", sum(1 for t in THREATS if t.severity * t.likelihood < 5)),
    ]
    for i, (label, value) in enumerate(stats, 11):
        ws.cell(row=i, column=1, value=label)
        ws.cell(row=i, column=1).font = CELL_FONT
        ws.cell(row=i, column=2, value=value)
        ws.cell(row=i, column=2).font = Font(name="Calibri", bold=True, size=11)

    autosize(ws, 6)


# ── Sheet 3: Mitigation Tracker ──

def build_mitigation_tracker(wb: Workbook) -> None:
    ws = wb.create_sheet("Mitigation Tracker")

    headers = [
        "Threat ID", "Mitigation", "Owner", "Priority", "Target Date",
        "Status", "Completion %",
    ]
    ws.append(headers)
    style_header_row(ws, len(headers))

    for t in THREATS:
        risk = t.severity * t.likelihood
        if risk >= 15:
            priority = "P1-Immediate"
        elif risk >= 10:
            priority = "P2-Next Sprint"
        elif risk >= 5:
            priority = "P3-Planned"
        else:
            priority = "P4-Backlog"

        status_map = {
            "In Place": "Complete",
            "Partial": "In Progress",
            "Planned": "Not Started",
            "Missing": "Not Started",
        }
        tracker_status = status_map.get(t.status, "Not Started")
        completion = {"In Place": 100, "Partial": 50, "Planned": 10, "Missing": 0}.get(t.status, 0)

        ws.append([
            t.threat_id, t.mitigation, t.owner, priority,
            "", tracker_status, completion,
        ])

    nrows = len(THREATS)
    style_data_rows(ws, nrows, len(headers))

    status_dv = DataValidation(
        type="list",
        formula1='"Not Started,In Progress,Complete,Deferred,Accepted Risk"',
    )
    ws.add_data_validation(status_dv)
    status_dv.add(f"F2:F{nrows + 1}")

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:G{nrows + 1}"
    autosize(ws, len(headers))


# ── Sheet 4: STRIDE-PCLV Summary ──

def build_stride_summary(wb: Workbook) -> None:
    ws = wb.create_sheet("STRIDE-PCLV Summary")

    headers = [
        "Category", "Total Threats", "Critical (>=15)", "High (10-14)",
        "Medium (5-9)", "Low (<5)", "Top Threat", "Top Mitigation",
    ]
    ws.append(headers)
    style_header_row(ws, len(headers))

    categories = [
        "Spoofing", "Tampering", "Repudiation", "Information Disclosure",
        "Denial of Service", "Elevation of Privilege", "Supply Chain",
    ]

    for cat in categories:
        cat_threats = [t for t in THREATS if t.category == cat]
        total = len(cat_threats)
        critical = sum(1 for t in cat_threats if t.severity * t.likelihood >= 15)
        high = sum(1 for t in cat_threats if 10 <= t.severity * t.likelihood <= 14)
        medium = sum(1 for t in cat_threats if 5 <= t.severity * t.likelihood <= 9)
        low = sum(1 for t in cat_threats if t.severity * t.likelihood < 5)
        top = max(cat_threats, key=lambda t: t.severity * t.likelihood) if cat_threats else None
        top_threat = f"{top.threat_id}: {top.description[:60]}..." if top else "N/A"
        top_mit = top.mitigation[:60] + "..." if top else "N/A"

        ws.append([cat, total, critical, high, medium, low, top_threat, top_mit])

    style_data_rows(ws, len(categories), len(headers))
    autosize(ws, len(headers))


# ── Main ──

def main() -> None:
    wb = Workbook()
    build_threat_register(wb)
    build_risk_matrix(wb)
    build_mitigation_tracker(wb)
    build_stride_summary(wb)
    wb.save(str(OUTPUT))
    print(f"Threat register saved to {OUTPUT}")


if __name__ == "__main__":
    main()
