#!/usr/bin/env python3
"""Generate the Cadence Threat Model Report (.docx).

Produces a professional document with executive summary, threat analysis by
STRIDE-PCLV category, mitigation analysis, and appendices.
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

OUTPUT = Path(__file__).parent / "cadence-threat-model-report.docx"


# ── Threat data (same source as workbook) ──

THREATS = [
    {"id": "S-API-001", "cat": "Spoofing", "comp": "Tickler API", "sev": 5, "lik": 2,
     "desc": "Action token forgery via HMAC secret compromise",
     "vector": "Obtain ACTION_TOKEN_SECRET, forge signed token, register in DB",
     "mit": "HMAC-SHA256 signing + 30-min TTL + single-use registry", "status": "In Place"},
    {"id": "S-API-002", "cat": "Spoofing", "comp": "Tickler API", "sev": 4, "lik": 2,
     "desc": "JWT token theft/replay for admin access",
     "vector": "Phishing, XSS extraction from sessionStorage, network intercept",
     "mit": "Entra ID JWKS + RS256 + claim validation", "status": "In Place"},
    {"id": "S-API-003", "cat": "Spoofing", "comp": "Tickler API", "sev": 5, "lik": 4,
     "desc": "Dev-mode auth bypass returns hardcoded admin context to any request",
     "vector": "CADENCE_AUTH_ENABLED defaults to false; no auth required",
     "mit": "MUST set CADENCE_AUTH_ENABLED=true; add startup guard", "status": "Missing"},
    {"id": "S-WRK-001", "cat": "Spoofing", "comp": "Worker", "sev": 4, "lik": 2,
     "desc": "OAuth2 service credential theft enables Graph API impersonation",
     "vector": "Extract client_secret from env or encrypted DB",
     "mit": "Fernet encryption, managed identity, secret rotation", "status": "Partial"},
    {"id": "S-ADDIN-001", "cat": "Spoofing", "comp": "Outlook Add-in", "sev": 3, "lik": 3,
     "desc": "Email forwarding exposes action tokens to unintended recipients",
     "vector": "Forwarded actionable email; token extracted by new recipient",
     "mit": "30-min TTL, single-use, token-task binding", "status": "In Place"},
    {"id": "S-GRAPH-001", "cat": "Spoofing", "comp": "Graph Integration", "sev": 4, "lik": 2,
     "desc": "OAuth token hijack for unauthorized SharePoint/calendar access",
     "vector": "Intercept or leak Graph API bearer tokens",
     "mit": "TLS, short-lived tokens, managed identity", "status": "Partial"},
    {"id": "T-API-001", "cat": "Tampering", "comp": "Tickler API", "sev": 4, "lik": 2,
     "desc": "Callback task_id manipulation to complete wrong task",
     "vector": "Send valid token with altered task_id",
     "mit": "Token-task binding (tsk claim), hash verification", "status": "In Place"},
    {"id": "T-SP-001", "cat": "Tampering", "comp": "SharePoint", "sev": 4, "lik": 3,
     "desc": "SharePoint role data poisoning via malicious list modifications",
     "vector": "Edit role assignments to redirect notifications",
     "mit": "Hash-based change detection, schema validation, alerts", "status": "Partial"},
    {"id": "T-SP-002", "cat": "Tampering", "comp": "SharePoint", "sev": 4, "lik": 2,
     "desc": "Template tampering to alter due dates and escalation policies",
     "vector": "Modify SharePoint template data",
     "mit": "Validation at ingestion, audit trail for changes", "status": "Partial"},
    {"id": "T-AUDIT-001", "cat": "Tampering", "comp": "PostgreSQL", "sev": 5, "lik": 1,
     "desc": "Direct audit log modification by database admin",
     "vector": "DB-level UPDATE/DELETE on audit_events table",
     "mit": "Append-only design, DB triggers, log shipping", "status": "Partial"},
    {"id": "R-API-001", "cat": "Repudiation", "comp": "Tickler API", "sev": 4, "lik": 4,
     "desc": "Callback completed_by hardcoded to generic user, not actual identity",
     "vector": "All email callbacks attributed to 'email-action-user'",
     "mit": "Bind tokens to user identity; record actual email", "status": "Missing"},
    {"id": "R-ADMIN-001", "cat": "Repudiation", "comp": "Admin Web/API", "sev": 3, "lik": 3,
     "desc": "Admin CRUD operations lack complete actor attribution in audit",
     "vector": "Admin action without user-specific audit record",
     "mit": "Enrich audit with authenticated user context", "status": "Partial"},
    {"id": "R-WRK-001", "cat": "Repudiation", "comp": "Worker", "sev": 3, "lik": 3,
     "desc": "SharePoint sync changes not traceable to modification actor",
     "vector": "Role change synced without recording who changed SharePoint",
     "mit": "Log ModifiedBy from SharePoint in audit events", "status": "Partial"},
    {"id": "I-API-001", "cat": "Information Disclosure", "comp": "Tickler API", "sev": 3, "lik": 3,
     "desc": "Dev router returns str(exc) exposing internal error details",
     "vector": "Trigger error on dev endpoints; response leaks internals",
     "mit": "Sanitize error responses in non-dev environments", "status": "Partial"},
    {"id": "I-EMAIL-001", "cat": "Information Disclosure", "comp": "Email Channel", "sev": 3, "lik": 3,
     "desc": "Lease obligation details visible in compromised mailbox",
     "vector": "Email compromise exposes task details and action tokens",
     "mit": "Data minimization; link-only with auth-gated details", "status": "Partial"},
    {"id": "I-DB-001", "cat": "Information Disclosure", "comp": "PostgreSQL", "sev": 4, "lik": 2,
     "desc": "DATABASE_URL with credentials in plaintext environment variables",
     "vector": "Env var dump via error, log leak, or container introspection",
     "mit": "Managed identity; never log DB URL; restrict env access", "status": "Partial"},
    {"id": "I-LOG-001", "cat": "Information Disclosure", "comp": "All Services", "sev": 3, "lik": 3,
     "desc": "PII (emails, names) logged in cleartext structured JSON",
     "vector": "Unauthorized access to log aggregation system",
     "mit": "PII filtering/masking in log pipeline", "status": "Missing"},
    {"id": "I-WEB-001", "cat": "Information Disclosure", "comp": "Admin Web", "sev": 4, "lik": 2,
     "desc": "XSS vulnerability could extract MSAL tokens from sessionStorage",
     "vector": "Inject script to read sessionStorage",
     "mit": "React XSS protection; CSP headers", "status": "Partial"},
    {"id": "I-CONFIG-001", "cat": "Information Disclosure", "comp": "Config", "sev": 3, "lik": 3,
     "desc": "SEED_MVP_FIXTURES=true by default seeds test data with tokens",
     "vector": "Production seeds predictable fixture data",
     "mit": "Set false in prod; validate at startup", "status": "Missing"},
    {"id": "D-API-001", "cat": "Denial of Service", "comp": "Tickler API", "sev": 4, "lik": 3,
     "desc": "NoOpRateLimiter allows unlimited callback requests",
     "vector": "Flood /v1/actionable/complete or /snooze",
     "mit": "Real rate limiter (Redis/in-memory)", "status": "Missing"},
    {"id": "D-WRK-001", "cat": "Denial of Service", "comp": "Worker", "sev": 4, "lik": 3,
     "desc": "Cascading escalation policies trigger mass email dispatch",
     "vector": "Escalation chain with tight thresholds",
     "mit": "Depth/rate bounds; circuit breaker; send limits", "status": "Missing"},
    {"id": "D-API-002", "cat": "Denial of Service", "comp": "Tickler API", "sev": 3, "lik": 2,
     "desc": "Unbounded admin list queries exhaust DB connections",
     "vector": "Repeated expensive queries with high page sizes",
     "mit": "Pagination limits; query timeout", "status": "Partial"},
    {"id": "D-DB-001", "cat": "Denial of Service", "comp": "PostgreSQL", "sev": 3, "lik": 2,
     "desc": "Connection pool exhaustion from concurrent requests",
     "vector": "High concurrent load saturates pool",
     "mit": "Pool tuning; pool_pre_ping; overflow limits", "status": "Partial"},
    {"id": "D-SYNC-001", "cat": "Denial of Service", "comp": "SharePoint", "sev": 3, "lik": 2,
     "desc": "Large SharePoint delta triggers excessive DB writes",
     "vector": "Bulk SharePoint list modification",
     "mit": "Batch limits; circuit breaker", "status": "Partial"},
    {"id": "E-API-001", "cat": "Elevation of Privilege", "comp": "Tickler API", "sev": 5, "lik": 4,
     "desc": "CADENCE_AUTH_ENABLED=false grants ADMIN to all requests",
     "vector": "Any request gets PermissionLevel.ADMIN without credentials",
     "mit": "MUST enable auth; environment validation at startup", "status": "Missing"},
    {"id": "E-API-002", "cat": "Elevation of Privilege", "comp": "Tickler API", "sev": 4, "lik": 2,
     "desc": "Insufficient property-scope enforcement on admin endpoints",
     "vector": "Editor accesses data for unassigned properties",
     "mit": "check_property_access on all property-scoped routes", "status": "In Place"},
    {"id": "E-DEV-001", "cat": "Elevation of Privilege", "comp": "Tickler API", "sev": 4, "lik": 2,
     "desc": "Dev sync endpoints mounted in all environments",
     "vector": "Dev router always included; routes discoverable",
     "mit": "Conditionally mount only when flag enabled", "status": "Partial"},
    {"id": "E-ADMIN-001", "cat": "Elevation of Privilege", "comp": "Auth", "sev": 3, "lik": 2,
     "desc": "Bootstrap user retains admin after real user onboarded",
     "vector": "Bootstrap placeholder persists with ADMIN level",
     "mit": "Auto-deactivate after first real admin login", "status": "Missing"},
    {"id": "E-BOOT-001", "cat": "Elevation of Privilege", "comp": "Auth", "sev": 3, "lik": 2,
     "desc": "Silent bootstrap failure — bare except pass swallows errors",
     "vector": "Bootstrap fails silently; inconsistent system state",
     "mit": "Log failures; raise on critical errors", "status": "Missing"},
    {"id": "C-DEP-001", "cat": "Supply Chain", "comp": "All Python", "sev": 5, "lik": 2,
     "desc": "Compromised PyPI dependency via typosquatting or takeover",
     "vector": "Malicious package injected via pip",
     "mit": "Pin versions; pip-audit; SBOM; review updates", "status": "Partial"},
    {"id": "C-DEP-002", "cat": "Supply Chain", "comp": "Admin Web/Add-in", "sev": 4, "lik": 2,
     "desc": "Compromised npm dependency in frontend builds",
     "vector": "Typosquatting or maintainer compromise",
     "mit": "Lock files; npm audit; review dependency tree", "status": "Partial"},
    {"id": "C-IMG-001", "cat": "Supply Chain", "comp": "All Services", "sev": 5, "lik": 1,
     "desc": "Compromised Docker base image with backdoor",
     "vector": "Malicious base image in Docker build",
     "mit": "Pin digests; scan in CI; minimal base images", "status": "Partial"},
    {"id": "C-CI-001", "cat": "Supply Chain", "comp": "Build/Deploy", "sev": 5, "lik": 2,
     "desc": "GitHub Actions workflow injection or secret exfiltration",
     "vector": "Compromise GH Actions to steal secrets",
     "mit": "Pin action versions; limit secrets; OIDC tokens", "status": "Partial"},
    {"id": "C-SP-001", "cat": "Supply Chain", "comp": "SharePoint", "sev": 4, "lik": 3,
     "desc": "SharePoint data ingested with insufficient validation",
     "vector": "Malformed data passes through to DB",
     "mit": "Schema validation; column checks; anomaly detection", "status": "Partial"},
]


def risk(t: dict) -> int:
    return t["sev"] * t["lik"]


def risk_label(score: int) -> str:
    if score >= 15:
        return "Critical"
    if score >= 10:
        return "High"
    if score >= 5:
        return "Medium"
    return "Low"


# ── Document helpers ──

def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_para(doc: Document, text: str, bold: bool = False, italic: bool = False) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic


def set_cell_shading(cell, color: str) -> None:
    """Set cell background color."""
    shading = cell._element.get_or_add_tcPr()
    shading_elem = shading.makeelement(qn("w:shd"), {
        qn("w:fill"): color,
        qn("w:val"): "clear",
    })
    shading.append(shading_elem)


def add_threat_table(doc: Document, threats: list[dict]) -> None:
    table = doc.add_table(rows=1, cols=6)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    headers = ["ID", "Description", "Severity", "Likelihood", "Risk", "Status"]
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        cell.paragraphs[0].runs[0].bold = True if cell.paragraphs[0].runs else False
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.runs[0] if p.runs else p.add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)
        set_cell_shading(cell, "2E4AA1")

    for t in sorted(threats, key=risk, reverse=True):
        row = table.add_row()
        values = [t["id"], t["desc"], str(t["sev"]), str(t["lik"]), str(risk(t)), t["status"]]
        for i, val in enumerate(values):
            cell = row.cells[i]
            cell.text = val
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8)

        # Color risk cell
        risk_cell = row.cells[4]
        r = risk(t)
        if r >= 15:
            set_cell_shading(risk_cell, "FF4444")
        elif r >= 10:
            set_cell_shading(risk_cell, "FF8C00")
        elif r >= 5:
            set_cell_shading(risk_cell, "FFD700")


def main() -> None:
    doc = Document()

    # Adjust default style
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)

    # ── Cover Page ──
    doc.add_paragraph()
    doc.add_paragraph()
    title = doc.add_heading("Cadence Threat Model Report", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Vestar Tickler Foundation — STRIDE-PCLV Assessment")
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(70, 70, 70)

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for line in [
        "Date: 2026-03-14",
        "Version: 2.0.0",
        "Author: Claude STRIDE-PCLV Threat Modeler",
        "Classification: Internal — Engineering",
        "Status: Pre-Production Assessment",
    ]:
        meta.add_run(f"\n{line}").font.size = Pt(10)

    doc.add_page_break()

    # ── Table of Contents ──
    add_heading(doc, "Table of Contents")
    toc_items = [
        "1. Executive Summary",
        "2. Methodology",
        "3. System Description",
        "4. Threat Analysis by STRIDE-PCLV Category",
        "   4.1 Spoofing",
        "   4.2 Tampering",
        "   4.3 Repudiation",
        "   4.4 Information Disclosure",
        "   4.5 Denial of Service",
        "   4.6 Elevation of Privilege",
        "   4.7 Supply Chain",
        "5. Mitigation Analysis",
        "6. Unified Threat Landscape",
        "7. Risk Summary",
        "8. Appendices",
    ]
    for item in toc_items:
        doc.add_paragraph(item)

    doc.add_page_break()

    # ── 1. Executive Summary ──
    add_heading(doc, "1. Executive Summary")

    total = len(THREATS)
    critical_count = sum(1 for t in THREATS if risk(t) >= 15)
    high_count = sum(1 for t in THREATS if 10 <= risk(t) <= 14)
    medium_count = sum(1 for t in THREATS if 5 <= risk(t) <= 9)
    missing_count = sum(1 for t in THREATS if t["status"] == "Missing")

    add_para(doc, "Purpose and Scope", bold=True)
    doc.add_paragraph(
        "This report presents a comprehensive threat model for the Vestar Tickler Foundation "
        "(Cadence) system using the STRIDE-PCLV framework. The assessment covers the complete "
        "attack surface including the FastAPI backend, background worker, Next.js admin console, "
        "Outlook add-in, PostgreSQL database, SharePoint/Graph integrations, and email channel."
    )

    add_para(doc, "Key Findings", bold=True)
    doc.add_paragraph(
        f"The assessment identified {total} threats across 7 active STRIDE-PCLV categories. "
        f"Of these, {critical_count} are rated Critical (risk score >= 15), {high_count} are "
        f"High (10-14), and {medium_count} are Medium (5-9). "
        f"{missing_count} threats currently have no mitigation in place."
    )

    add_para(doc, "Top 3 Critical Risks Requiring Immediate Attention:", bold=True)
    top3 = sorted(THREATS, key=risk, reverse=True)[:3]
    for i, t in enumerate(top3, 1):
        doc.add_paragraph(
            f"{i}. {t['id']} (Risk: {risk(t)}) — {t['desc']}. "
            f"Recommended: {t['mit']}",
            style="List Bullet",
        )

    add_para(doc, "Risk Posture Assessment", bold=True)
    doc.add_paragraph(
        "The system has strong foundational security controls (HMAC token signing, JWT validation, "
        "immutable audit trail, idempotency enforcement). However, three critical gaps exist: "
        "(1) authentication is disabled by default in all environments, (2) callback actions lack "
        "user-specific attribution creating compliance risk, and (3) rate limiting is completely "
        "disabled. These must be addressed before production deployment."
    )

    doc.add_page_break()

    # ── 2. Methodology ──
    add_heading(doc, "2. Methodology")

    doc.add_paragraph(
        "This assessment uses the STRIDE-PCLV framework, an extension of Microsoft's STRIDE "
        "methodology with four additional categories (Physical Compromise, Supply Chain, Lifecycle "
        "Persistence, Reverse Engineering/IP Violation) to cover the full spectrum of threats."
    )

    add_para(doc, "Active Categories (7 of 10):", bold=True)
    cats = [
        ("S — Spoofing", "Identity authentication attacks"),
        ("T — Tampering", "Data and configuration integrity"),
        ("R — Repudiation", "Action attribution and audit"),
        ("I — Information Disclosure", "Confidentiality of sensitive data"),
        ("D — Denial of Service", "System availability"),
        ("E — Elevation of Privilege", "Authorization boundary enforcement"),
        ("C — Supply Chain", "Third-party dependency and data source trust"),
    ]
    for cat, desc in cats:
        doc.add_paragraph(f"{cat}: {desc}", style="List Bullet")

    add_para(doc, "Deactivated Categories:", bold=True)
    doc.add_paragraph(
        "Physical Compromise (P), Lifecycle Persistence (L), and Reverse Engineering (V) were "
        "deactivated as the system is a cloud-hosted SaaS platform with no physical hardware "
        "exposure, stateless containers, and server-side business logic.",
    )

    add_para(doc, "Scoring Methodology:", bold=True)
    doc.add_paragraph(
        "Severity and Likelihood are scored on a 1-5 scale aligned with CVSS. "
        "Risk Score = Severity x Likelihood (range 1-25). Ratings adjusted for pre-production "
        "status (external-facing likelihood scores reduced)."
    )

    doc.add_page_break()

    # ── 3. System Description ──
    add_heading(doc, "3. System Description")

    doc.add_paragraph(
        "Cadence is an enterprise task tickler system for lease and O365 event management. "
        "It provides governance-first architecture with role-driven workflows, SharePoint "
        "integration, Microsoft Graph API connectivity, and an Outlook add-in."
    )

    add_para(doc, "Architecture Overview:", bold=True)
    components = [
        "Tickler API — FastAPI backend handling callbacks and admin CRUD (port 8000)",
        "Tickler Worker — Background engine for task generation, reminders, and sync",
        "Admin Web — Next.js 16 console for template/task/property/role management",
        "Outlook Add-in — Vite+React task pane embedded in Outlook",
        "PostgreSQL 16 — Authoritative runtime state and audit trail",
        "SharePoint Lists — Source of truth for roles and templates",
        "Microsoft Graph API — O365 calendar and SharePoint data access",
        "Email Channel — Outlook actionable messages with signed callback tokens",
    ]
    for comp in components:
        doc.add_paragraph(comp, style="List Bullet")

    add_para(doc, "Trust Boundaries:", bold=True)
    boundaries = [
        "TB-1: User/Outlook to API — HMAC-signed action tokens (30-min TTL, single-use)",
        "TB-2: Admin Browser to API — Entra ID JWT (Bearer token via MSAL)",
        "TB-3: API/Worker to PostgreSQL — Connection string (private network)",
        "TB-4: Worker to SharePoint/Graph — Client credentials OAuth2",
        "TB-5: Worker to Email — Service identity (SMTP/Graph Send)",
        "TB-6: API to Worker — Shared database (no direct communication)",
        "TB-7: Admin Web to Browser — MSAL sessionStorage tokens",
    ]
    for b in boundaries:
        doc.add_paragraph(b, style="List Bullet")

    doc.add_paragraph(
        "\nSee the Authorization Boundary Diagram (cadence-abd.mermaid) for visual representation."
    )

    doc.add_page_break()

    # ── 4. Threat Analysis by Category ──
    add_heading(doc, "4. Threat Analysis by STRIDE-PCLV Category")

    categories = [
        ("Spoofing", "Spoofing threats target authentication mechanisms. The system has "
         "multiple auth surfaces: HMAC action tokens for callbacks, JWT for admin access, "
         "and OAuth2 for service integrations. The most critical finding is that authentication "
         "is disabled by default (CADENCE_AUTH_ENABLED=false)."),
        ("Tampering", "Tampering threats target data integrity across the system. SharePoint "
         "serves as an external source of truth for roles and templates, making data poisoning "
         "at that boundary a significant concern."),
        ("Repudiation", "Repudiation threats exploit gaps in audit trail attribution. The most "
         "critical gap is that callback completions record 'email-action-user' as the actor "
         "rather than the actual user identity, creating compliance exposure."),
        ("Information Disclosure", "Information disclosure risks exist in error responses, "
         "email content, environment variables, and structured logs. PII logging without "
         "masking is a notable gap."),
        ("Denial of Service", "Availability threats are significant because the NoOpRateLimiter "
         "provides zero protection on callback endpoints, and escalation policies lack bounds "
         "to prevent notification storms."),
        ("Elevation of Privilege", "The critical privilege escalation path is the dev-mode "
         "auth bypass, which grants ADMIN access to any unauthenticated request. Additionally, "
         "dev sync endpoints are mounted in all environments."),
        ("Supply Chain", "Supply chain risks span Python/npm dependencies, Docker base images, "
         "CI/CD pipeline integrity, and SharePoint as an external data source with insufficient "
         "ingestion validation."),
    ]

    for i, (cat_name, narrative) in enumerate(categories, 1):
        add_heading(doc, f"4.{i} {cat_name}", level=2)
        doc.add_paragraph(narrative)

        cat_threats = [t for t in THREATS if t["cat"] == cat_name]
        add_threat_table(doc, cat_threats)

        # Attack path narrative for critical threats
        critical = [t for t in cat_threats if risk(t) >= 15]
        if critical:
            add_para(doc, "Critical Attack Paths:", bold=True)
            for t in critical:
                doc.add_paragraph(
                    f"{t['id']} (Risk {risk(t)}): {t['vector']}",
                    style="List Bullet",
                )

    doc.add_page_break()

    # ── 5. Mitigation Analysis ──
    add_heading(doc, "5. Mitigation Analysis")

    add_para(doc, "Current Security Controls (In Place):", bold=True)
    in_place = [
        "HMAC-SHA256 action token signing with 30-minute TTL and single-use enforcement",
        "Entra ID JWT validation with RS256, JWKS caching, and claim requirements",
        "Three-level RBAC (Viewer/Editor/Admin) with property-scoped access checks",
        "Idempotency envelope pattern with unique keys and replay detection",
        "Immutable append-only audit event log with correlation ID tracing",
        "Fernet encryption for integration credentials at rest",
        "Pydantic schema validation on all API input boundaries",
        "Row-level locking (with_for_update) for concurrent task mutations",
        "Dev endpoint feature flag (ENABLE_DEV_SYNC_ENDPOINTS defaults to false)",
    ]
    for item in in_place:
        doc.add_paragraph(item, style="List Bullet")

    add_para(doc, "Critical Gaps (Missing Controls):", bold=True)
    gaps = [
        "CADENCE_AUTH_ENABLED defaults to false — no authentication in any environment unless explicitly enabled",
        "Rate limiting completely disabled (NoOpRateLimiter) — zero protection on callback endpoints",
        "Callback actor attribution missing — all completions recorded as 'email-action-user'",
        "PII log filtering not implemented — email addresses and names logged in cleartext",
        "Escalation bounds not implemented — no protection against notification storms",
        "SEED_MVP_FIXTURES defaults to true — test data seeded in all environments",
        "Bootstrap user lifecycle management missing — stale admin placeholders may persist",
    ]
    for item in gaps:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph(
        "\nSee the Attack-Defense Diagram (cadence-add.mermaid) for visual mapping of "
        "threats to controls and the Mitigation Tracker sheet in the threat register workbook."
    )

    doc.add_page_break()

    # ── 6. Unified Threat Landscape ──
    add_heading(doc, "6. Unified Threat Landscape")

    doc.add_paragraph(
        "The Unified Threat Model diagram (cadence-unified-threat-model.mermaid) provides a "
        "single comprehensive view overlaying attack paths and defense posture onto the "
        "authorization boundary map."
    )

    add_para(doc, "Highest-Severity Attack Paths Across Boundaries:", bold=True)

    paths = [
        ("Dev-Mode Auth Bypass (Risk 20)", "An attacker sends any request to the Tickler API "
         "without authentication. Because CADENCE_AUTH_ENABLED defaults to false, the system "
         "returns a hardcoded admin context granting full CRUD access to all data including "
         "tasks, templates, properties, roles, and user permissions."),
        ("Callback Attribution Exploit (Risk 16)", "A user completes a lease obligation task "
         "via email callback. The system records 'email-action-user' as the actor. The user "
         "later denies completing the task. The audit trail provides no evidence of who "
         "actually performed the action, creating compliance exposure."),
        ("SharePoint Data Poisoning (Risk 12)", "An attacker with SharePoint list edit access "
         "modifies role assignments. During the next sync cycle, the poisoned data flows "
         "through the partial validation layer into PostgreSQL, redirecting notifications "
         "and potentially suppressing escalations."),
        ("Callback Endpoint Flooding (Risk 12)", "With the NoOpRateLimiter providing zero "
         "throttling, an attacker sends high-volume requests to the callback endpoints, "
         "exhausting the database connection pool and degrading service for legitimate users."),
    ]
    for title, desc in paths:
        doc.add_paragraph(f"{title}:", style="List Bullet")
        doc.add_paragraph(desc)

    add_para(doc, "Unmitigated Boundary Crossings:", bold=True)
    doc.add_paragraph(
        "Three boundary crossings lack adequate protection: (1) External to API zone has no "
        "mandatory authentication, (2) API to Application zone has no rate limiting, and "
        "(3) Application to Audit zone lacks user-specific attribution on callbacks."
    )

    doc.add_page_break()

    # ── 7. Risk Summary ──
    add_heading(doc, "7. Risk Summary")

    add_para(doc, "Threat Distribution:", bold=True)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    for i, h in enumerate(["Risk Level", "Count", "Percentage"]):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                run.bold = True

    levels = [
        ("Critical (>= 15)", critical_count),
        ("High (10-14)", high_count),
        ("Medium (5-9)", medium_count),
        ("Low (< 5)", total - critical_count - high_count - medium_count),
    ]
    for label, count in levels:
        row = table.add_row()
        row.cells[0].text = label
        row.cells[1].text = str(count)
        row.cells[2].text = f"{count / total * 100:.0f}%"

    add_para(doc, "\nPriority Action Items:", bold=True)
    actions = [
        "P1-IMMEDIATE: Set CADENCE_AUTH_ENABLED=true in all non-local deployments. Add startup "
        "validation that refuses to start without auth in non-development environments.",
        "P1-IMMEDIATE: Implement user-specific attribution on callback completions. Bind action "
        "tokens to user identity and record actual email/user_id in completed_by field.",
        "P2-NEXT SPRINT: Implement real rate limiting on callback endpoints. Replace "
        "NoOpRateLimiter with Redis or in-memory counter using CALLBACK_RATE_LIMIT_PER_MINUTE.",
        "P2-NEXT SPRINT: Add escalation depth and rate bounds to prevent notification storms.",
        "P2-NEXT SPRINT: Implement PII log filtering/masking pipeline.",
        "P3-PLANNED: Set SEED_MVP_FIXTURES=false by default; validate at startup in production.",
        "P3-PLANNED: Conditionally mount dev router only when feature flag enabled.",
        "P3-PLANNED: Add DB-level triggers preventing UPDATE/DELETE on audit_events table.",
    ]
    for action in actions:
        doc.add_paragraph(action, style="List Number")

    doc.add_page_break()

    # ── 8. Appendices ──
    add_heading(doc, "8. Appendices")

    add_heading(doc, "A. Full Threat Register", level=2)
    doc.add_paragraph(
        "See cadence-threat-register.xlsx for the complete threat register with all 34 threats, "
        "scores, mitigations, and tracking fields."
    )

    add_heading(doc, "B. Diagram Legend and Notation Guide", level=2)
    notations = [
        "Solid arrows (--->) represent normal data flows",
        "Thick arrows (===>) represent attack paths (Critical/High severity)",
        "Dashed arrows (-...->) represent defense coverage annotations",
        "Red nodes: Critical severity threats or unmitigated gaps",
        "Orange nodes: High severity threats",
        "Yellow nodes: Medium severity threats",
        "Blue nodes: Defenses in place",
        "Light blue nodes: Partial defenses",
        "Purple dashed nodes: Missing defenses",
    ]
    for n in notations:
        doc.add_paragraph(n, style="List Bullet")

    add_heading(doc, "C. STRIDE-PCLV Category Reference", level=2)
    ref_table = doc.add_table(rows=1, cols=3)
    ref_table.style = "Table Grid"
    for i, h in enumerate(["Category", "Security Property", "Core Question"]):
        ref_table.rows[0].cells[i].text = h
        for p in ref_table.rows[0].cells[i].paragraphs:
            for run in p.runs:
                run.bold = True

    refs = [
        ("Spoofing", "Authenticity", "Can I prove who you are?"),
        ("Tampering", "Integrity", "Can I detect if something was changed?"),
        ("Repudiation", "Non-repudiation", "Can I prove who did what?"),
        ("Information Disclosure", "Confidentiality", "Can unauthorized parties see this data?"),
        ("Denial of Service", "Availability", "Can I keep the system running?"),
        ("Elevation of Privilege", "Authorization", "Are you allowed to do that?"),
        ("Supply Chain", "Provenance", "Can I trust where this came from?"),
    ]
    for cat, prop, q in refs:
        row = ref_table.add_row()
        row.cells[0].text = cat
        row.cells[1].text = prop
        row.cells[2].text = q

    add_heading(doc, "D. Glossary", level=2)
    glossary = [
        ("HMAC", "Hash-based Message Authentication Code — cryptographic signing mechanism"),
        ("JWT", "JSON Web Token — industry standard for secure claims transfer"),
        ("MSAL", "Microsoft Authentication Library — OAuth2/OIDC client library"),
        ("JWKS", "JSON Web Key Set — public key endpoint for JWT validation"),
        ("RBAC", "Role-Based Access Control — permission model based on user roles"),
        ("STRIDE", "Spoofing, Tampering, Repudiation, Information Disclosure, DoS, Elevation"),
        ("PCLV", "Physical Compromise, Supply Chain, Lifecycle Persistence, Rev Engineering"),
        ("TTL", "Time To Live — expiration duration for tokens or cache entries"),
        ("Fernet", "Symmetric encryption scheme from the cryptography library"),
        ("SBOM", "Software Bill of Materials — inventory of software components"),
    ]
    for term, defn in glossary:
        doc.add_paragraph(f"{term}: {defn}", style="List Bullet")

    # ── Save ──
    doc.save(str(OUTPUT))
    print(f"Report saved to {OUTPUT}")


if __name__ == "__main__":
    main()
