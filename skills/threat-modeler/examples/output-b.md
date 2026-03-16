# Threat Model: PayFlow Platform

**Date:** 2026-03-16
**Assessor:** Threat Modeler (Automated)
**System:** PayFlow Platform
**Classification:** Confidential
**Version:** 1.0

---

> **Output Artifact Mapping**
>
> In a live engagement, this analysis produces the following files:
>
> | Artifact | Filename | Description |
> | -------- | -------- | ----------- |
> | Threat Model Report | `payflow-platform-threat-model-report.docx` | Executive-ready document (Sections 1, 5-10 below) |
> | Threat Register Workbook | `payflow-platform-threat-register.xlsx` | 4 sheets: Threat Register, Risk Matrix, Mitigation Tracker, STRIDE-PCLV Summary |
> | Attack Path Diagram | `payflow-platform-apd.mermaid` | Section 7 diagrams |
> | Attack-Defense Diagram | `payflow-platform-add.mermaid` | Section 6 diagram |
> | Authorization Boundary Diagram | `payflow-platform-abd.mermaid` | Section 4 diagram |
> | Unified Threat Model | `payflow-platform-unified-threat-model.mermaid` | Section 8 diagram |
>
> The markdown below represents the **content and structure** that populates these artifacts.

---

## 1. Executive Summary

### Risk Posture Assessment

The PayFlow Platform presents a **high risk** posture due to the combination of multi-tenancy, confidential PII, payment-adjacent data, and several critical control gaps. The platform has a solid security foundation -- TLS everywhere, JWT-based tenant isolation, row-level security in PostgreSQL, mTLS for the Auth Service, and secrets management via AWS Secrets Manager. However, critical gaps in message queue security, webhook verification, audit logging, and data exfiltration controls elevate the overall risk profile significantly.

The multi-tenant architecture amplifies the impact of any tenant isolation failure: a single breach could expose data across all tenants.

### Threat Summary

| Severity       | Count  |
| -------------- | ------ |
| Critical (5)   | 5      |
| High (4)       | 9      |
| Medium (3)     | 8      |
| Low (2)        | 3      |
| Info (1)       | 0      |
| **Total**      | **25** |

### Top 5 Critical Risks

1. **Stripe Webhook Spoofing (S-PAY-001):** The Payment Service does not verify Stripe webhook signatures. An attacker can send fabricated payment confirmation webhooks, causing false payment records and financial loss.
2. **Tenant Isolation Failure via JWT Claim Manipulation (S-AUTH-001):** If an attacker forges or manipulates the `tenant_id` claim in a JWT, they gain cross-tenant data access. RLS is the last line of defense, but services that bypass RLS are vulnerable.
3. **Message Queue Poisoning (T-MQ-001):** RabbitMQ messages are not signed. A compromised service can inject malicious messages into any queue it can access, triggering unauthorized PDF generation, fake notifications, or payment reconciliation manipulation.
4. **Data Exfiltration via Notification Service (I-NOTIFY-001):** The Notification Service has broad outbound network access and handles PII. A compromised Notification Service can exfiltrate tenant data through email or SMS channels.
5. **Supply Chain Attack via Dependencies (E-SUPPLY-001):** Multiple language ecosystems (Node.js/npm, Python/pip, Go modules) and Docker base images create a broad supply chain attack surface.

### Prioritized Remediation

| Priority | Action                                        | Control Type  | Effort | Impact   |
| -------- | --------------------------------------------- | ------------- | ------ | -------- |
| P0       | Verify Stripe webhook signatures              | Preventive    | Low    | Critical |
| P0       | Implement message-level signing on RabbitMQ   | Preventive    | Medium | Critical |
| P0       | Add centralized audit logging service         | Detective     | Medium | Critical |
| P1       | Restrict Notification Service outbound access | Preventive    | Medium | High     |
| P1       | Add egress filtering for all services         | Preventive    | Medium | High     |
| P1       | Implement tenant-aware audit trails           | Detective     | Medium | High     |
| P2       | Add dependency pinning and SBOM generation    | Preventive    | Medium | Medium   |
| P2       | Implement automated tenant data purge         | Corrective    | High   | Medium   |
| P2       | Add data-at-rest encryption for PII fields    | Preventive    | High   | Medium   |

---

## 2. Methodology

### Framework: STRIDE-PCLV

This assessment uses the STRIDE framework extended with four additional categories (Physical Compromise, Supply Chain, Lifecycle Persistence, Reverse Engineering/IP Violation) to cover the full threat spectrum for systems that run on chips.

### Scoring Methodology

- **Severity:** CVSS-aligned 1-5 scale (5=Critical, 4=High, 3=Medium, 2=Low, 1=Informational)
- **Likelihood:** 1-5 scale (1=Theoretical, 5=Actively exploited in the wild)
- **Risk Score:** Severity x Likelihood (range 1-25)

### 5-Phase Process

1. Discovery & Scoping (system interview, category activation)
2. Threat Identification (STRIDE-PCLV walkthrough, severity scoring)
3. Mitigation Mapping (control types, implementation effort, gap analysis)
4. Artifact Generation (diagrams, workbook, report)
5. Verification (cross-referencing, consistency, completeness)

---

## 3. STRIDE-PCLV Category Activation

**System type identified:** SaaS / API (multi-tenant cloud platform with microservices architecture)

| Category | Code | Activated | Rationale |
| -------- | ---- | --------- | --------- |
| Spoofing | S | Yes | JWT-based auth, webhook endpoints, multi-tenant identity -- critical spoofing surface |
| Tampering | T | Yes | Message queues without signing, invoice data integrity, payment records |
| Repudiation | R | Yes | No centralized audit logging; payment actions require non-repudiation |
| Information Disclosure | I | Yes | PII (names, emails, addresses, phone numbers), payment data, multi-tenant isolation |
| Denial of Service | D | Yes | Public API, message queues, database resource contention |
| Elevation of Privilege | E | Yes | RBAC, tenant isolation, worker privilege model, container security |
| Physical Compromise | P | **Dismissed** | Fully cloud-hosted on AWS EKS. No on-premise components. Physical security managed by AWS under shared responsibility model. |
| Supply Chain | C | **Active** | Three language ecosystems (Node.js/npm, Python/pip, Go modules) multiply supply chain risk. Docker base images add another vector. npm ecosystem has historically high supply chain attack incidence. |
| Lifecycle Persistence | L | **Low/Active** | Kubernetes pods are ephemeral, but RabbitMQ message persistence and PostgreSQL data could harbor persistent threats if data integrity is compromised. Recommend integrity checks on persisted queue messages. |
| Reverse Eng / IP Violation | V | **Dismissed** | Server-side services only. No distributed client binaries. API is documented but does not expose internal implementation details. |

---

## 4. Authorization Boundary Diagram (ABD)

```mermaid
flowchart TB
    subgraph External["External / Untrusted"]
        Users["End Users<br/>(Browser/Mobile)"]
        Stripe["Stripe API<br/>(Payment Processor)"]
        SendGrid["SendGrid API<br/>(Email Provider)"]
        StripeWH["Stripe Webhooks<br/>(Inbound)"]
    end

    subgraph Edge["Edge / API Zone"]
        Kong["API Gateway<br/>(Kong)<br/>TLS + API Key + Rate Limiting"]
    end

    subgraph AppSvc["Application Services Zone"]
        Auth["Auth Service<br/>(Go, gRPC)<br/>JWT Issuance + RBAC"]
        Invoice["Invoice Service<br/>(NestJS)<br/>Invoice CRUD + PDF Dispatch"]
        Payment["Payment Service<br/>(NestJS)<br/>Stripe Integration + Webhooks"]
        Notify["Notification Service<br/>(FastAPI)<br/>Email + SMS Dispatch"]
    end

    subgraph Async["Background / Async Zone"]
        RabbitMQ["Message Queue<br/>(RabbitMQ)<br/>AMQP + TLS"]
        Workers["Background Workers<br/>(Node.js)<br/>PDF Gen + Reconciliation"]
    end

    subgraph DataZone["Data Zone"]
        PG["PostgreSQL<br/>(RDS, Per-Tenant Schemas)<br/>Row-Level Security"]
        Redis["Redis<br/>(ElastiCache)<br/>Session Cache + Rate Limits"]
    end

    Users -->|"HTTPS / TLS 1.3<br/>+ API Key"| Kong
    StripeWH -->|"HTTPS / TLS<br/>(NO SIGNATURE VERIFICATION)"| Payment

    Kong -->|"gRPC / mTLS"| Auth
    Kong -->|"HTTP/2 / TLS<br/>+ JWT Validation"| Invoice
    Kong -->|"HTTP/2 / TLS<br/>+ JWT Validation"| Payment

    Invoice -->|"AMQP / TLS<br/>+ Credentials"| RabbitMQ
    Payment -->|"AMQP / TLS<br/>+ Credentials"| RabbitMQ
    Notify -->|"AMQP / TLS<br/>+ Credentials (Consumer)"| RabbitMQ
    Workers -->|"AMQP / TLS<br/>+ Credentials (Consumer)"| RabbitMQ

    Auth -->|"PostgreSQL / TLS<br/>+ Password + RLS"| PG
    Invoice -->|"PostgreSQL / TLS<br/>+ Password + RLS"| PG
    Payment -->|"PostgreSQL / TLS<br/>+ Password + RLS"| PG
    Workers -->|"PostgreSQL / TLS<br/>+ Password + RLS"| PG

    Auth -->|"Redis / TLS<br/>+ Password AUTH"| Redis
    Kong -->|"Redis / TLS<br/>+ Password AUTH"| Redis
    Payment -->|"Redis / TLS<br/>+ Password AUTH"| Redis

    Payment -->|"HTTPS / TLS<br/>+ API Key"| Stripe
    Notify -->|"HTTPS / TLS<br/>+ API Key"| SendGrid

    style External fill:#fdd,stroke:#c00,stroke-width:2px
    style Edge fill:#ffd,stroke:#cc0,stroke-width:2px
    style AppSvc fill:#ddf,stroke:#00c,stroke-width:2px
    style Async fill:#fdf,stroke:#c0c,stroke-width:2px
    style DataZone fill:#dfd,stroke:#0c0,stroke-width:2px
```

### Boundary Crossing Summary

| Crossing                          | Auth Mechanism       | Encryption | Risk Note                                |
| --------------------------------- | -------------------- | ---------- | ---------------------------------------- |
| External -> Kong                  | API Key              | TLS 1.3    | Rate limited                             |
| Stripe Webhooks -> Payment Service| **None**             | TLS        | **No webhook signature verification**    |
| Kong -> Auth Service              | mTLS                 | TLS        | Strong mutual authentication             |
| Kong -> Invoice/Payment Service   | JWT (Kong-verified)  | TLS        | Tenant claim in JWT                      |
| Services -> RabbitMQ              | Username/Password    | TLS        | **No message-level signing**             |
| Services -> PostgreSQL            | Password + RLS       | TLS        | RLS enforces tenant isolation            |
| Services -> Redis                 | Password AUTH        | TLS        | Properly authenticated                   |
| Payment Service -> Stripe         | API Key              | TLS        | Key in Secrets Manager                   |
| Notification Service -> SendGrid  | API Key              | TLS        | **Broad outbound access**                |

---

## 5. Threat Register (Sheet 1 of Workbook)

| Threat ID     | STRIDE-PCLV | Component              | Description                                                         | Attack Vector                                                                      | Severity | Likelihood | Risk Score | Mitigation                                                                   | Control Type   | Effort | Status      | Owner       |
| ------------- | ----------- | ---------------------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------- | -------- | ---------- | ---------- | ---------------------------------------------------------------------------- | -------------- | ------ | ----------- | ----------- |
| S-AUTH-001    | Spoofing    | Auth Service / JWT     | Tenant claim manipulation in JWT                                    | Attacker crafts JWT with modified `tenant_id` to access other tenants' data        | 5        | 3          | 15         | Validate JWT signature at every service; never trust client-supplied tenant ID | Preventive     | Low    | In Place    | Auth Team   |
| S-AUTH-002    | Spoofing    | Auth Service           | Credential stuffing against auth endpoints                          | Automated attacks using leaked credential databases                                | 4        | 4          | 16         | Account lockout, CAPTCHA, breached password detection                         | Preventive     | Medium | Partial     | Auth Team   |
| S-PAY-001     | Spoofing    | Payment Service        | Stripe webhook spoofing                                             | Attacker sends fabricated webhook events to the public webhook endpoint             | 5        | 4          | 20         | Verify Stripe webhook signatures using `stripe-signature` header              | Preventive     | Low    | Missing     | Payment Team|
| S-NOTIFY-001  | Spoofing    | Notification Service   | SendGrid API key theft enabling phishing                            | Attacker steals SendGrid API key and sends phishing emails as the platform         | 4        | 2          | 8          | Secrets rotation; SendGrid IP allowlisting; DKIM/SPF/DMARC enforcement      | Preventive     | Medium | Partial     | Platform    |
| T-MQ-001      | Tampering   | RabbitMQ               | Message queue poisoning                                             | Compromised service injects malicious messages into queues                          | 5        | 3          | 15         | Message-level signing (HMAC); validate message schema at consumers            | Preventive     | Medium | Missing     | Platform    |
| T-INV-001     | Tampering   | Invoice Service        | Invoice data manipulation                                           | Attacker modifies invoice amounts or recipient details via API                     | 4        | 3          | 12         | Audit trail on all invoice mutations; approval workflow for large amounts     | Detective      | Medium | Partial     | App Team    |
| T-WORK-001    | Tampering   | Background Workers     | Worker job parameter tampering                                      | Malicious queue message causes worker to process arbitrary tenant data             | 4        | 3          | 12         | Workers validate tenant context from message; re-verify against DB            | Preventive     | Medium | Partial     | Platform    |
| T-DB-001      | Tampering   | PostgreSQL / RLS       | Row-level security bypass via direct SQL                            | Service-level bug or admin query bypasses RLS policies                             | 5        | 2          | 10         | No service uses superuser; test RLS policies in CI; audit raw SQL queries    | Preventive     | Low    | In Place    | DBA Team    |
| T-DOCKER-001  | Tampering   | Docker Images          | Base image tampering in supply chain                                | Compromised or outdated base Docker images introduce vulnerabilities               | 4        | 3          | 12         | Pin base image digests; Trivy scanning; private registry with image signing  | Preventive     | Medium | Partial     | Infra       |
| R-ALL-001     | Repudiation | All Services           | Insufficient centralized audit logging                              | Malicious actions across services cannot be correlated or attributed               | 4        | 4          | 16         | Centralized audit logging service; structured events; immutable log storage  | Detective      | Medium | Missing     | Platform    |
| R-PAY-001     | Repudiation | Payment Service        | Payment action non-repudiation failure                              | Disputed payments cannot be proven to have been authorized by tenant user          | 4        | 3          | 12         | Cryptographically signed audit records for payment actions                   | Detective      | Medium | Missing     | Payment Team|
| R-AUTH-001    | Repudiation | Auth Service           | Login and privilege escalation events not audited                   | Compromised accounts or insider threats leave no verifiable trail                  | 3        | 3          | 9          | Audit all auth events; log source IP, user agent, tenant context             | Detective      | Medium | Partial     | Auth Team   |
| I-NOTIFY-001  | Info Disclosure | Notification Service | PII exfiltration via email/SMS channels                            | Compromised Notification Service sends tenant PII to attacker-controlled addresses | 5        | 3          | 15         | Egress filtering; allowlist recipient domains; anomaly detection on send volume | Preventive  | Medium | Missing     | Platform    |
| I-INV-001     | Info Disclosure | Invoice Service    | Invoice data exposure across tenants                                | Tenant isolation bug leaks invoices from one tenant to another                     | 5        | 2          | 10         | RLS enforcement; integration tests for tenant isolation; penetration testing | Preventive     | Low    | In Place    | App Team    |
| I-PAY-001     | Info Disclosure | Payment Service    | Payment status and amounts exposed                                  | API enumeration or IDOR allows viewing other tenants' payment records              | 5        | 2          | 10         | IDOR testing; tenant-scoped API responses; no sequential IDs                 | Preventive     | Low    | In Place    | Payment Team|
| I-REDIS-001   | Info Disclosure | Redis              | Session cache data leakage                                          | Redis compromise exposes session tokens and rate limiting state                    | 4        | 2          | 8          | Encrypt sensitive cache values; short TTL on sessions; Redis AUTH + TLS      | Preventive     | Medium | Partial     | Platform    |
| I-WORK-001    | Info Disclosure | Background Workers | Worker logs expose sensitive data                                   | Worker error logs contain invoice amounts, PII, or payment references              | 3        | 3          | 9          | Structured logging with PII redaction; log classification                    | Preventive     | Medium | Missing     | Platform    |
| D-GW-001      | Denial of Service | API Gateway (Kong) | Rate limiting bypass via distributed attack                        | Attacker uses multiple API keys or IP rotation to bypass per-key rate limits       | 3        | 3          | 9          | Global rate limiting; WAF with behavioral analysis; IP reputation scoring    | Preventive     | Medium | Partial     | Infra       |
| D-MQ-001      | Denial of Service | RabbitMQ           | Queue flooding causing backpressure                                 | Compromised service floods queues, blocking PDF generation and notifications       | 4        | 3          | 12         | Queue depth limits; dead letter queues; per-publisher rate limits            | Preventive     | Medium | Partial     | Platform    |
| D-DB-001      | Denial of Service | PostgreSQL         | Database resource exhaustion via expensive queries                   | Attacker triggers complex search queries that consume DB resources                 | 3        | 3          | 9          | Query timeouts; connection pooling limits; read replicas for search          | Preventive     | Medium | Partial     | DBA Team    |
| D-WORK-001    | Denial of Service | Background Workers | Worker starvation via large PDF generation                          | Attacker creates invoices with maximum line items, exhausting worker pool          | 3        | 3          | 9          | Worker concurrency limits; job timeouts; priority queues                     | Preventive     | Medium | Partial     | Platform    |
| E-SUPPLY-001  | Elevation of Privilege | Supply Chain    | Malicious npm/pip/Go dependency injection                           | Typosquatting or compromised maintainer pushes malicious package update            | 5        | 3          | 15         | Dependency pinning; lockfile integrity; Snyk/Dependabot; SBOM generation    | Preventive     | Medium | Partial     | All Teams   |
| E-AUTH-001    | Elevation of Privilege | Auth Service    | RBAC bypass via role claim escalation                               | Attacker manipulates role claims in JWT to gain admin privileges                   | 5        | 2          | 10         | Server-side role validation; JWT signing with RS256; short token TTL        | Preventive     | Low    | In Place    | Auth Team   |
| E-WORK-001    | Elevation of Privilege | Background Workers | Worker privilege escalation via shared DB credentials             | Compromised worker uses parent service DB credentials for unauthorized operations  | 4        | 3          | 12         | Dedicated worker DB users with minimum privileges; separate credentials     | Preventive     | Low    | Missing     | Platform    |
| E-K8S-001     | Elevation of Privilege | Kubernetes       | Container escape or pod-to-pod lateral movement                     | Attacker exploits container vulnerability to access other pods or node             | 5        | 2          | 10         | Pod security standards; network policies; runtime security (Falco)          | Preventive     | High   | Partial     | Infra       |

### Risk Matrix (Sheet 2 of Workbook)

|                   | Likelihood 1 | Likelihood 2 | Likelihood 3 | Likelihood 4 | Likelihood 5 |
| ----------------- | ------------ | ------------ | ------------ | ------------ | ------------ |
| **Severity 5**    | -            | T-DB-001 (10), I-INV-001 (10), I-PAY-001 (10), E-AUTH-001 (10), E-K8S-001 (10) | S-AUTH-001 (15), T-MQ-001 (15), I-NOTIFY-001 (15), E-SUPPLY-001 (15) | S-PAY-001 (20) | - |
| **Severity 4**    | -            | S-NOTIFY-001 (8), I-REDIS-001 (8) | T-INV-001 (12), T-WORK-001 (12), T-DOCKER-001 (12), R-PAY-001 (12), D-MQ-001 (12), E-WORK-001 (12) | S-AUTH-002 (16), R-ALL-001 (16) | - |
| **Severity 3**    | -            | -            | R-AUTH-001 (9), I-WORK-001 (9), D-GW-001 (9), D-DB-001 (9), D-WORK-001 (9) | - | - |
| **Severity 2**    | -            | -            | -            | -            | -            |
| **Severity 1**    | -            | -            | -            | -            | -            |

---

## 6. Attack-Defense Diagram (ADD)

```mermaid
flowchart LR
    Attacker["Attacker"]

    subgraph InPlace["Controls In Place"]
        TLS["TLS 1.3 / 1.2+<br/>(All Paths)"]
        JWT["JWT Auth<br/>+ Tenant Claims"]
        mTLS_ctrl["mTLS<br/>(Auth Service)"]
        RLS["Row-Level Security<br/>(PostgreSQL)"]
        RateLimit["API Rate Limiting<br/>(Kong)"]
        InputVal["Input Validation<br/>(NestJS/FastAPI)"]
        Secrets["Secrets Manager<br/>(AWS)"]
        Trivy["Container Scanning<br/>(Trivy)"]
        NetPol["Network Policies<br/>(Kubernetes)"]
        RedisAuth["Redis AUTH + TLS"]
    end

    subgraph Missing["Controls Missing"]
        WebhookSig["Stripe Webhook<br/>Signature Verification"]
        MsgSign["Message Queue<br/>Signing (HMAC)"]
        AuditLog["Centralized Audit<br/>Logging Service"]
        EgressFilter["Egress Filtering<br/>(Notification Svc)"]
        WorkerCreds["Dedicated Worker<br/>DB Credentials"]
        DepPin["Full Dependency<br/>Pinning + SBOM"]
        PIIRedact["PII Redaction<br/>in Logs"]
        DataPurge["Automated Tenant<br/>Data Purge"]
    end

    subgraph Assets["Protected Assets"]
        TenantData["Tenant Data<br/>(Invoices, PII)"]
        PaymentData["Payment Records<br/>+ Status"]
        Sessions["User Sessions"]
        Availability["Service Availability"]
        Reputation["Platform Reputation"]
    end

    Attacker -->|"Blocked by"| TLS
    Attacker -->|"Blocked by"| JWT
    Attacker -->|"Blocked by"| mTLS_ctrl
    Attacker -->|"Blocked by"| RLS
    Attacker -->|"Blocked by"| RateLimit
    Attacker -->|"Blocked by"| InputVal

    TLS ---|"Protects"| TenantData
    JWT ---|"Protects"| TenantData
    JWT ---|"Protects"| PaymentData
    mTLS_ctrl ---|"Protects"| Sessions
    RLS ---|"Protects"| TenantData
    RLS ---|"Protects"| PaymentData
    RateLimit ---|"Protects"| Availability
    Secrets ---|"Protects"| TenantData
    RedisAuth ---|"Protects"| Sessions
    Trivy ---|"Protects"| TenantData
    NetPol ---|"Protects"| TenantData

    Attacker -.->|"NOT blocked by"| WebhookSig
    Attacker -.->|"NOT blocked by"| MsgSign
    Attacker -.->|"NOT blocked by"| AuditLog
    Attacker -.->|"NOT blocked by"| EgressFilter

    WebhookSig -.-|"Would protect"| PaymentData
    MsgSign -.-|"Would protect"| TenantData
    MsgSign -.-|"Would protect"| PaymentData
    AuditLog -.-|"Would protect"| TenantData
    AuditLog -.-|"Would protect"| Reputation
    EgressFilter -.-|"Would protect"| TenantData
    WorkerCreds -.-|"Would protect"| TenantData
    DepPin -.-|"Would protect"| TenantData
    PIIRedact -.-|"Would protect"| TenantData
    DataPurge -.-|"Would protect"| TenantData

    style InPlace fill:#dfd,stroke:#0a0,stroke-width:2px
    style Missing fill:#fdd,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5
    style Assets fill:#ddf,stroke:#00c,stroke-width:2px

    style TLS fill:#afa,stroke:#0a0
    style JWT fill:#afa,stroke:#0a0
    style mTLS_ctrl fill:#afa,stroke:#0a0
    style RLS fill:#afa,stroke:#0a0
    style RateLimit fill:#afa,stroke:#0a0
    style InputVal fill:#afa,stroke:#0a0
    style Secrets fill:#afa,stroke:#0a0
    style Trivy fill:#afa,stroke:#0a0
    style NetPol fill:#afa,stroke:#0a0
    style RedisAuth fill:#afa,stroke:#0a0

    style WebhookSig fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style MsgSign fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style AuditLog fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style EgressFilter fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style WorkerCreds fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style DepPin fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style PIIRedact fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style DataPurge fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
```

### Control Gap Summary

| Control                          | Status      | Threat(s) Addressed                   | Control Type | Effort | Current Status |
| -------------------------------- | ----------- | ------------------------------------- | ------------ | ------ | -------------- |
| TLS (all paths)                  | In Place    | I-NOTIFY-001, I-INV-001, I-PAY-001, I-REDIS-001 | Preventive | N/A  | In Place       |
| JWT + tenant claims              | In Place    | S-AUTH-001, I-INV-001, I-PAY-001      | Preventive   | N/A    | In Place       |
| mTLS (Auth Service)              | In Place    | S-AUTH-001, S-AUTH-002                | Preventive   | N/A    | In Place       |
| Row-level security               | In Place    | S-AUTH-001, T-DB-001, I-INV-001       | Preventive   | N/A    | In Place       |
| API rate limiting                | In Place    | D-GW-001                              | Preventive   | N/A    | In Place       |
| Secrets Manager                  | In Place    | S-NOTIFY-001                          | Preventive   | N/A    | In Place       |
| Container scanning (Trivy)       | In Place    | T-DOCKER-001                          | Detective    | N/A    | In Place       |
| Stripe webhook signatures        | **Missing** | S-PAY-001                             | Preventive   | Low    | Missing        |
| Message queue signing            | **Missing** | T-MQ-001, T-WORK-001                 | Preventive   | Medium | Missing        |
| Centralized audit logging        | **Missing** | R-ALL-001, R-PAY-001, R-AUTH-001     | Detective    | Medium | Missing        |
| Egress filtering (Notification)  | **Missing** | I-NOTIFY-001                          | Preventive   | Medium | Missing        |
| Dedicated worker DB credentials  | **Missing** | E-WORK-001                            | Preventive   | Low    | Missing        |
| Full dependency pinning + SBOM   | **Missing** | E-SUPPLY-001, T-DOCKER-001           | Preventive   | Medium | Missing        |
| PII redaction in logs            | **Missing** | I-WORK-001                            | Preventive   | Medium | Missing        |
| Automated tenant data purge      | **Missing** | GDPR compliance                       | Corrective   | High   | Missing        |

---

## 7. Attack Path Diagram (APD)

### Attack Path 1: Stripe Webhook Spoofing Leading to False Payment Records (Risk Score: 20)

```mermaid
flowchart TD
    AP1_1["Attacker identifies public<br/>Stripe webhook endpoint"]
    AP1_2["Craft fabricated Stripe<br/>webhook event payload"]
    AP1_3["Send POST to webhook<br/>endpoint with fake event"]
    AP1_4["Payment Service accepts<br/>event WITHOUT signature check"]
    AP1_5["False payment confirmation<br/>written to database"]
    AP1_6["Invoice marked as paid<br/>without actual payment"]
    AP1_7["IMPACT: Financial loss<br/>+ Data integrity compromise"]

    AP1_1 --> AP1_2
    AP1_2 --> AP1_3
    AP1_3 --> AP1_4
    AP1_4 --> AP1_5
    AP1_5 --> AP1_6
    AP1_6 --> AP1_7

    AP1_3 -.-|"TLS protects transit<br/>but NOT authenticity"| TLS1["TLS<br/>(Insufficient)"]

    style AP1_1 fill:#ffd,stroke:#cc0
    style AP1_2 fill:#ffd,stroke:#cc0
    style AP1_3 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP1_4 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP1_5 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP1_6 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP1_7 fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    style TLS1 fill:#ffa,stroke:#cc0,stroke-dasharray: 3 3
```

**Threats involved:** S-PAY-001 (Risk: 20), R-PAY-001 (Risk: 12)

**Unmitigated steps:** AP1_3 through AP1_6. The webhook endpoint is publicly accessible and does not verify Stripe-Signature headers. No audit trail captures the fabricated event.

**Mitigation:** Implement `stripe.webhooks.constructEvent()` signature verification. Add idempotency checks on payment intent IDs. Log all webhook events for audit.

---

### Attack Path 2: Message Queue Poisoning Leading to Cross-Tenant Data Manipulation (Risk Score: 15)

```mermaid
flowchart TD
    AP2_1["Attacker compromises<br/>Invoice Service pod"]
    AP2_2["Extract RabbitMQ<br/>credentials from env/secrets"]
    AP2_3["Publish crafted message<br/>to PDF generation queue"]
    AP2_4["Message contains different<br/>tenant_id than expected"]
    AP2_5["Background Worker processes<br/>message WITHOUT verifying<br/>message authenticity"]
    AP2_6["Worker queries DB with<br/>attacker-supplied tenant_id"]
    AP2_7["IMPACT: Cross-tenant data<br/>access + PDF containing<br/>other tenant's invoice data"]

    AP2_1 --> AP2_2
    AP2_2 --> AP2_3
    AP2_3 --> AP2_4
    AP2_4 --> AP2_5
    AP2_5 --> AP2_6
    AP2_6 --> AP2_7

    AP2_5 -.-|"No message signing"| NoSign["HMAC Signing<br/>(MISSING)"]
    AP2_6 -.-|"RLS should block IF<br/>worker uses RLS-enabled user"| RLS1["Row-Level Security<br/>(Partial Defense)"]

    style AP2_1 fill:#ffd,stroke:#cc0
    style AP2_2 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP2_3 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP2_4 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP2_5 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP2_6 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP2_7 fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    style NoSign fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style RLS1 fill:#ffa,stroke:#cc0,stroke-dasharray: 3 3
```

**Threats involved:** T-MQ-001 (Risk: 15), T-WORK-001 (Risk: 12), E-WORK-001 (Risk: 12)

**Unmitigated steps:** AP2_3 through AP2_6. Messages are not signed, so consumers cannot verify message origin or integrity. Workers use parent service credentials.

**Mitigation:** Implement HMAC message signing with per-service keys. Workers must validate tenant_id against their own DB session context. Use dedicated, least-privilege DB users for workers.

---

### Attack Path 3: Supply Chain Attack via Malicious npm Package (Risk Score: 15)

```mermaid
flowchart TD
    AP3_1["Attacker publishes<br/>typosquatted npm package"]
    AP3_2["Developer installs<br/>malicious package in<br/>Invoice or Payment Service"]
    AP3_3["CI/CD pipeline builds<br/>Docker image with<br/>malicious dependency"]
    AP3_4["Trivy scan misses<br/>zero-day or obfuscated<br/>malicious code"]
    AP3_5["Malicious code executes<br/>at runtime in production pod"]
    AP3_6["Code reads environment<br/>variables and secrets"]
    AP3_7["Exfiltrates DB credentials,<br/>API keys, JWT signing key<br/>to attacker C2 server"]
    AP3_8["IMPACT: Full platform<br/>compromise + All tenant<br/>data exposed"]

    AP3_1 --> AP3_2
    AP3_2 --> AP3_3
    AP3_3 --> AP3_4
    AP3_4 --> AP3_5
    AP3_5 --> AP3_6
    AP3_6 --> AP3_7
    AP3_7 --> AP3_8

    AP3_3 -.-|"Partial detection"| Trivy1["Trivy Scanning<br/>(In Place)"]
    AP3_7 -.-|"No egress filtering"| Egress1["Egress Filtering<br/>(MISSING)"]

    style AP3_1 fill:#ffd,stroke:#cc0
    style AP3_2 fill:#ffd,stroke:#cc0
    style AP3_3 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP3_4 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP3_5 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP3_6 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP3_7 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP3_8 fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    style Trivy1 fill:#ffa,stroke:#cc0,stroke-dasharray: 3 3
    style Egress1 fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
```

**Threats involved:** E-SUPPLY-001 (Risk: 15), T-DOCKER-001 (Risk: 12)

**Unmitigated steps:** AP3_3 through AP3_7. While Trivy scans for known CVEs, it cannot detect novel or obfuscated malicious code. No egress filtering prevents data exfiltration.

**Mitigation:** Pin all dependencies to exact versions with integrity hashes. Generate and audit SBOMs. Use a private npm registry with allowlisted packages. Implement egress network policies restricting outbound connections to known-good destinations. Add runtime security monitoring (Falco).

---

### Attack Path 4: Data Exfiltration via Compromised Notification Service (Risk Score: 15)

```mermaid
flowchart TD
    AP4_1["Attacker exploits vulnerability<br/>in Notification Service<br/>(Python FastAPI)"]
    AP4_2["Gain code execution<br/>within Notification Service pod"]
    AP4_3["Access RabbitMQ credentials<br/>and subscribe to queues"]
    AP4_4["Intercept notification messages<br/>containing PII (names, emails,<br/>phone numbers, invoice data)"]
    AP4_5["Use SendGrid API key<br/>to send data to attacker<br/>email address"]
    AP4_6["IMPACT: Mass PII exfiltration<br/>across all tenants via<br/>legitimate email channel"]

    AP4_1 --> AP4_2
    AP4_2 --> AP4_3
    AP4_2 --> AP4_5
    AP4_3 --> AP4_4
    AP4_4 --> AP4_5
    AP4_5 --> AP4_6

    AP4_5 -.-|"No egress filtering<br/>No recipient allowlist"| Egress2["Egress Controls<br/>(MISSING)"]
    AP4_4 -.-|"No message encryption"| MsgEnc["Message Encryption<br/>(MISSING)"]

    style AP4_1 fill:#ffd,stroke:#cc0
    style AP4_2 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP4_3 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP4_4 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP4_5 fill:#fcc,stroke:#c00,stroke-width:3px
    style AP4_6 fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    style Egress2 fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
    style MsgEnc fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
```

**Threats involved:** I-NOTIFY-001 (Risk: 15), T-MQ-001 (Risk: 15), S-NOTIFY-001 (Risk: 8)

**Unmitigated steps:** AP4_2 through AP4_6. The Notification Service has broad outbound access and a valid SendGrid API key. No controls prevent sending emails to unauthorized recipients.

**Mitigation:** Implement egress filtering: restrict Notification Service outbound to SendGrid IPs only. Maintain recipient domain allowlist. Monitor SendGrid sending volume and alert on anomalies. Encrypt PII in queue messages. Rotate SendGrid API key regularly.

---

### Cross-Reference: APD Coverage of High-Risk Threats

| Threat ID       | Risk Score | STRIDE-PCLV Category   | APD Path          | Covered |
| --------------- | ---------- | ---------------------- | ----------------- | ------- |
| S-PAY-001       | 20         | Spoofing               | Path 1            | Yes     |
| S-AUTH-002      | 16         | Spoofing               | (Standalone)      | Yes     |
| R-ALL-001       | 16         | Repudiation            | Paths 1, 2, 3, 4 | Yes     |
| S-AUTH-001      | 15         | Spoofing               | Path 2            | Yes     |
| T-MQ-001        | 15         | Tampering              | Path 2, Path 4    | Yes     |
| I-NOTIFY-001    | 15         | Information Disclosure | Path 4            | Yes     |
| E-SUPPLY-001    | 15         | Elevation of Privilege | Path 3            | Yes     |
| T-INV-001       | 12         | Tampering              | Path 1            | Yes     |
| T-WORK-001      | 12         | Tampering              | Path 2            | Yes     |
| T-DOCKER-001    | 12         | Tampering              | Path 3            | Yes     |
| R-PAY-001       | 12         | Repudiation            | Path 1            | Yes     |
| D-MQ-001        | 12         | Denial of Service      | Path 2            | Yes     |
| E-WORK-001      | 12         | Elevation of Privilege | Path 2            | Yes     |
| T-DB-001        | 10         | Tampering              | Path 2            | Yes     |
| I-INV-001       | 10         | Information Disclosure | Path 2            | Yes     |
| I-PAY-001       | 10         | Information Disclosure | Path 1            | Yes     |
| E-AUTH-001      | 10         | Elevation of Privilege | Path 3            | Yes     |
| E-K8S-001       | 10         | Elevation of Privilege | Path 3, Path 4    | Yes     |

---

## 8. Unified Threat Model Diagram (UTM)

```mermaid
flowchart TB
    subgraph Legend["Legend"]
        direction LR
        NF["Normal Flow"]:::normalflow
        AP["Attack Path"]:::attackpath
        DP["Defense (In Place)"]:::defenseok
        DM["Defense (Missing)"]:::defensemissing
    end

    subgraph External["External / Untrusted Zone"]
        Users["End Users"]
        StripeExt["Stripe API"]
        SendGridExt["SendGrid API"]
        StripeWH["Stripe Webhooks<br/>(Inbound)"]
        ExtAttacker["Attacker Entry"]:::attackpath
    end

    subgraph Edge["Edge / API Zone"]
        Kong["API Gateway (Kong)"]
        DEF_TLS["TLS 1.3"]:::defenseok
        DEF_APIKEY["API Key Auth"]:::defenseok
        DEF_RATE["Rate Limiting"]:::defenseok
    end

    subgraph AppSvc["Application Services Zone"]
        Auth["Auth Service (Go)"]
        Invoice["Invoice Service (NestJS)"]
        Payment["Payment Service (NestJS)"]
        Notify["Notification Service (FastAPI)"]
        DEF_JWT["JWT + Tenant Claims"]:::defenseok
        DEF_MTLS["mTLS (Auth)"]:::defenseok
        DEF_INPUTVAL["Input Validation"]:::defenseok
        DEF_WEBHOOKSIG["Webhook Signature<br/>Verification"]:::defensemissing
        DEF_AUDIT["Centralized Audit<br/>Logging"]:::defensemissing
        DEF_EGRESS["Egress Filtering<br/>(Notification Svc)"]:::defensemissing
    end

    subgraph Async["Background / Async Zone"]
        RabbitMQ["RabbitMQ"]
        Workers["Background Workers"]
        DEF_MSGSIGN["Message Signing<br/>(HMAC)"]:::defensemissing
        DEF_WORKCREDS["Dedicated Worker<br/>DB Credentials"]:::defensemissing
    end

    subgraph DataZone["Data Zone"]
        PG["PostgreSQL (RDS)"]
        Redis["Redis (ElastiCache)"]
        DEF_RLS["Row-Level Security"]:::defenseok
        DEF_SECRETS["Secrets Manager"]:::defenseok
        DEF_REDISAUTH["Redis AUTH + TLS"]:::defenseok
    end

    %% Normal data flows (thin, muted)
    Users -.->|"HTTPS"| Kong
    Kong -.->|"gRPC/mTLS"| Auth
    Kong -.->|"HTTP/2+JWT"| Invoice
    Kong -.->|"HTTP/2+JWT"| Payment
    Invoice -.->|"AMQP"| RabbitMQ
    Payment -.->|"AMQP"| RabbitMQ
    Notify -.->|"AMQP"| RabbitMQ
    Workers -.->|"AMQP"| RabbitMQ
    Auth -.->|"PG"| PG
    Invoice -.->|"PG"| PG
    Payment -.->|"PG"| PG
    Workers -.->|"PG"| PG
    Auth -.->|"Redis"| Redis
    Payment -.->|"Redis"| Redis
    Payment -.->|"HTTPS"| StripeExt
    Notify -.->|"HTTPS"| SendGridExt

    %% Attack Path 1: Webhook spoofing (thick red, crosses External->AppSvc directly)
    ExtAttacker ==>|"1. Fabricate Stripe<br/>webhook event"| StripeWH
    StripeWH ==>|"2. Bypass Edge zone<br/>(direct to Payment Svc)"| Payment
    Payment ==>|"3. False payment<br/>written to DB"| PG

    %% Attack Path 2: MQ poisoning (thick red, traverses AppSvc->Async->Data)
    ExtAttacker -->|"4. Compromise<br/>Invoice Service pod"| Invoice
    Invoice -->|"5. Inject poisoned<br/>message (no HMAC)"| RabbitMQ
    RabbitMQ -->|"6. Worker consumes<br/>without verification"| Workers
    Workers -->|"7. Cross-tenant<br/>DB query"| PG

    %% Attack Path 3: Supply chain (thick orange, enters via CI/CD)
    ExtAttacker -.->|"8. Typosquat pkg<br/>enters CI/CD"| Invoice
    Invoice -.->|"9. Exfiltrate secrets<br/>via outbound"| SendGridExt

    %% Attack Path 4: Notification exfil (thick orange, AppSvc->External)
    ExtAttacker -.->|"10. Compromise<br/>Notify Service"| Notify
    Notify -.->|"11. Exfil PII via<br/>SendGrid (no egress filter)"| SendGridExt

    %% Defense annotations at boundary crossings
    DEF_TLS -.-|"Covers"| Kong
    DEF_APIKEY -.-|"Covers"| Kong
    DEF_RATE -.-|"Covers"| Kong
    DEF_JWT -.-|"Covers"| Invoice
    DEF_JWT -.-|"Covers"| Payment
    DEF_MTLS -.-|"Covers"| Auth
    DEF_INPUTVAL -.-|"Covers"| Invoice
    DEF_WEBHOOKSIG -.-|"MISSING at"| Payment
    DEF_AUDIT -.-|"MISSING across"| Auth
    DEF_EGRESS -.-|"MISSING at"| Notify
    DEF_MSGSIGN -.-|"MISSING at"| RabbitMQ
    DEF_WORKCREDS -.-|"MISSING for"| Workers
    DEF_RLS -.-|"Covers"| PG
    DEF_SECRETS -.-|"Covers"| PG
    DEF_REDISAUTH -.-|"Covers"| Redis

    %% Styles
    classDef normalflow fill:#eee,stroke:#999,stroke-width:1px
    classDef attackpath fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    classDef defenseok fill:#afa,stroke:#0a0,stroke-width:2px
    classDef defensemissing fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5

    style External fill:#fdd,stroke:#c00,stroke-width:2px
    style Edge fill:#ffd,stroke:#cc0,stroke-width:2px
    style AppSvc fill:#ddf,stroke:#00c,stroke-width:2px
    style Async fill:#fdf,stroke:#c0c,stroke-width:2px
    style DataZone fill:#dfd,stroke:#0c0,stroke-width:2px
    style Legend fill:#fff,stroke:#999,stroke-width:1px
```

### UTM Narrative

The Unified Threat Model overlays the four highest-severity attack paths onto the five-zone authorization boundary map, revealing how attackers traverse zone boundaries and where defenses are present or missing.

**Attack Path 1 -- Webhook Spoofing (Risk 20, red):** The attacker bypasses the Edge/API Zone entirely. Stripe webhooks arrive directly from the External zone to the Payment Service in the Application Services Zone. The boundary crossing has TLS but **no signature verification** (DEF_WEBHOOKSIG is MISSING). From Payment Service, the false payment record traverses into the Data Zone. RLS is in place at the Data Zone boundary, but it protects tenant isolation, not webhook authenticity.

**Attack Path 2 -- MQ Poisoning (Risk 15, red):** After compromising a pod in the Application Services Zone, the attacker publishes poisoned messages that traverse into the Background/Async Zone. The AppSvc -> Async boundary has credentials but **no message signing** (DEF_MSGSIGN is MISSING). Workers then traverse from the Async Zone into the Data Zone using **shared parent service credentials** (DEF_WORKCREDS is MISSING), potentially bypassing tenant isolation.

**Attack Path 3 -- Supply Chain (Risk 15, orange):** A malicious dependency enters through CI/CD (outside the runtime boundary map). Once executing in the Application Services Zone, it exfiltrates secrets through outbound connections to external services. No egress filtering constrains this traversal from AppSvc -> External.

**Attack Path 4 -- Notification Exfiltration (Risk 15, orange):** A compromised Notification Service in the Application Services Zone uses its legitimate SendGrid integration to exfiltrate PII. The AppSvc -> External boundary for the Notification Service has **no egress filtering** (DEF_EGRESS is MISSING), and the SendGrid API key grants full sending capability.

**Multi-zone traversal summary:**
| Attack Path | Zones Traversed | Undefended Crossings |
| ----------- | --------------- | -------------------- |
| Path 1 (Webhook) | External -> AppSvc -> Data | External -> AppSvc (no sig verification) |
| Path 2 (MQ Poison) | AppSvc -> Async -> Data | AppSvc -> Async (no HMAC), Async -> Data (shared creds) |
| Path 3 (Supply Chain) | AppSvc -> External | AppSvc -> External (no egress filter) |
| Path 4 (Notification) | AppSvc -> External | AppSvc -> External (no egress filter) |

**Priority gaps (unmitigated boundary crossings):**
1. External -> Payment Service: No webhook signature verification
2. Application Services -> Async Zone: No message-level signing
3. Async Zone -> Data Zone: Shared DB credentials (workers use parent service creds)
4. Application Services -> External: No egress filtering on Notification Service

---

## 9. Mitigation Tracker (Sheet 3 of Workbook)

| Threat ID     | Mitigation                                                 | Control Type   | Effort | Status  | Priority | Owner        |
| ------------- | ---------------------------------------------------------- | -------------- | ------ | ------- | -------- | ------------ |
| S-PAY-001     | Implement `stripe.webhooks.constructEvent()` sig verification | Preventive  | Low    | Missing | P0       | Payment Team |
| S-PAY-001     | Add idempotency checks on payment intent IDs               | Preventive     | Low    | Missing | P0       | Payment Team |
| S-PAY-001     | Log all webhook events to immutable audit store            | Detective      | Medium | Missing | P0       | Payment Team |
| T-MQ-001      | Implement HMAC message signing with per-service keys       | Preventive     | Medium | Missing | P0       | Platform     |
| T-MQ-001      | Validate message schema at all consumers                   | Preventive     | Medium | Missing | P0       | Platform     |
| R-ALL-001     | Deploy centralized audit logging service                   | Detective      | Medium | Missing | P0       | Platform     |
| R-ALL-001     | Structured events with actor, tenant, action, timestamp    | Detective      | Medium | Missing | P0       | Platform     |
| R-ALL-001     | Immutable log storage (S3 with Object Lock)                | Preventive     | Medium | Missing | P0       | Platform     |
| I-NOTIFY-001  | Implement egress filtering on Notification Service         | Preventive     | Medium | Missing | P1       | Platform     |
| I-NOTIFY-001  | Maintain recipient domain allowlist                        | Preventive     | Low    | Missing | P1       | Platform     |
| I-NOTIFY-001  | Monitor SendGrid sending volume; alert on anomalies        | Detective      | Medium | Missing | P1       | Platform     |
| S-AUTH-002    | Implement account lockout after N failed attempts          | Preventive     | Medium | Partial | P1       | Auth Team    |
| S-AUTH-002    | Add CAPTCHA on auth endpoints                              | Preventive     | Medium | Partial | P1       | Auth Team    |
| S-AUTH-002    | Integrate breached password detection (HaveIBeenPwned API) | Detective      | Medium | Missing | P1       | Auth Team    |
| R-PAY-001    | Cryptographically signed audit records for payment actions | Detective      | Medium | Missing | P1       | Payment Team |
| E-WORK-001   | Create dedicated DB users for background workers           | Preventive     | Low    | Missing | P1       | Platform     |
| E-WORK-001   | Apply minimum-privilege permissions to worker DB users     | Preventive     | Low    | Missing | P1       | Platform     |
| T-INV-001    | Implement audit trail on all invoice mutations             | Detective      | Medium | Partial | P1       | App Team     |
| T-INV-001    | Add approval workflow for invoices exceeding threshold     | Preventive     | Medium | Missing | P2       | App Team     |
| T-WORK-001   | Workers validate tenant context from message against DB    | Preventive     | Medium | Partial | P1       | Platform     |
| E-SUPPLY-001 | Pin all deps to exact versions with integrity hashes       | Preventive     | Medium | Partial | P2       | All Teams    |
| E-SUPPLY-001 | Generate and audit SBOMs on every build                    | Detective      | Medium | Missing | P2       | All Teams    |
| E-SUPPLY-001 | Use private npm registry with allowlisted packages         | Preventive     | High   | Missing | P2       | All Teams    |
| T-DOCKER-001 | Pin base image digests in Dockerfiles                      | Preventive     | Low    | Partial | P2       | Infra        |
| T-DOCKER-001 | Private registry with image signing (Cosign/Notary)        | Preventive     | High   | Missing | P2       | Infra        |
| I-WORK-001   | Structured logging with PII redaction rules                | Preventive     | Medium | Missing | P2       | Platform     |
| I-WORK-001   | Log classification and access controls on log streams      | Preventive     | Medium | Missing | P2       | Platform     |
| D-MQ-001     | Queue depth limits and dead letter queues                  | Preventive     | Medium | Partial | P2       | Platform     |
| D-MQ-001     | Per-publisher rate limits on RabbitMQ                      | Preventive     | Medium | Missing | P2       | Platform     |
| S-NOTIFY-001 | Enforce DKIM/SPF/DMARC on all sending domains              | Preventive     | Low    | Partial | P2       | Platform     |
| S-NOTIFY-001 | SendGrid IP allowlisting                                   | Preventive     | Low    | Missing | P2       | Platform     |
| E-K8S-001    | Enforce Pod Security Standards (restricted profile)        | Preventive     | High   | Partial | P2       | Infra        |
| E-K8S-001    | Deploy runtime security monitoring (Falco)                 | Detective      | High   | Missing | P2       | Infra        |
| D-GW-001     | Global rate limiting across all API keys                   | Preventive     | Medium | Partial | P2       | Infra        |
| D-GW-001     | WAF with behavioral analysis and IP reputation             | Preventive     | Medium | Missing | P2       | Infra        |
| R-AUTH-001   | Audit all auth events (login, logout, role change)         | Detective      | Medium | Partial | P2       | Auth Team    |

---

## 10. STRIDE-PCLV Summary (Sheet 4 of Workbook)

| Category                   | Total | Critical | High | Medium | Low | Info | Top Threat                              | Top Mitigation                          |
| -------------------------- | ----- | -------- | ---- | ------ | --- | ---- | --------------------------------------- | --------------------------------------- |
| Spoofing (S)               | 4     | 2        | 1    | 1      | 0   | 0    | S-PAY-001 (Webhook spoofing)            | Stripe signature verification           |
| Tampering (T)              | 5     | 1        | 3    | 1      | 0   | 0    | T-MQ-001 (MQ poisoning)                | HMAC message signing                    |
| Repudiation (R)            | 3     | 0        | 2    | 1      | 0   | 0    | R-ALL-001 (No centralized audit)        | Centralized audit logging service       |
| Info Disclosure (I)        | 5     | 2        | 1    | 1      | 1   | 0    | I-NOTIFY-001 (PII exfiltration)         | Egress filtering + domain allowlist     |
| Denial of Service (D)      | 4     | 0        | 1    | 3      | 0   | 0    | D-MQ-001 (Queue flooding)               | Queue depth limits + DLQ                |
| Elevation of Privilege (E) | 4     | 2        | 1    | 0      | 1   | 0    | E-SUPPLY-001 (Supply chain attack)      | Dependency pinning + SBOM               |
| **STRIDE Total**           | **25**| **7**    | **9**| **7**  | **2**| **0**|                                         |                                         |

### PCLV Assessment Summary

| Category                     | Status       | Rationale                                                                                                                                                |
| ---------------------------- | ------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Physical Compromise (P)      | Dismissed    | Fully cloud-hosted on AWS EKS. No on-premise components. Physical security managed by AWS under shared responsibility model.                             |
| Supply Chain (C)             | **Critical** | Three language ecosystems (Node.js/npm, Python/pip, Go modules) multiply supply chain risk. Docker base images add another vector. Trivy scanning is in place but dependency pinning and SBOM generation are incomplete. npm ecosystem has historically high incidence of supply chain attacks. Threats captured under E-SUPPLY-001 and T-DOCKER-001. |
| Lifecycle Persistence (L)    | **Low**      | Kubernetes pods are ephemeral. However, RabbitMQ message persistence and PostgreSQL data could harbor persistent threats if data integrity is compromised. Recommend integrity checks on persisted queue messages. |
| Reverse Eng / IP Violation (V) | Dismissed  | Server-side services only. No distributed client binaries. API is documented but does not expose internal implementation details.                         |
