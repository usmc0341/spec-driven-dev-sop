# Threat Model: TaskTracker API

**Date:** 2026-03-16
**Assessor:** Threat Modeler (Automated)
**System:** TaskTracker API
**Classification:** Internal
**Version:** 1.0

---

> **Output Artifact Mapping**
>
> In a live engagement, this analysis produces the following files:
>
> | Artifact | Filename | Description |
> | -------- | -------- | ----------- |
> | Threat Model Report | `tasktracker-api-threat-model-report.docx` | Executive-ready document (Sections 1, 5-9 below) |
> | Threat Register Workbook | `tasktracker-api-threat-register.xlsx` | 4 sheets: Threat Register, Risk Matrix, Mitigation Tracker, STRIDE-PCLV Summary |
> | Attack Path Diagram | `tasktracker-api-apd.mermaid` | Section 7 diagram |
> | Attack-Defense Diagram | `tasktracker-api-add.mermaid` | Section 6 diagram |
> | Authorization Boundary Diagram | `tasktracker-api-abd.mermaid` | Section 4 diagram |
> | Unified Threat Model | `tasktracker-api-unified-threat-model.mermaid` | Section 8 diagram |
>
> The markdown below represents the **content and structure** that populates these artifacts.

---

## 1. Executive Summary

### Risk Posture Assessment

The TaskTracker API presents a **moderate risk** posture overall. The system benefits from TLS on the external boundary, OAuth2 authentication via Google, and input validation on API endpoints. However, several significant gaps exist, most notably the **complete absence of authentication on the Redis cache**, lack of rate limiting, and insufficient audit logging.

### Threat Summary

| Severity       | Count |
| -------------- | ----- |
| Critical (5)   | 1     |
| High (4)       | 4     |
| Medium (3)     | 5     |
| Low (2)        | 2     |
| Info (1)       | 0     |
| **Total**      | **12**|

### Top 3 Critical Risks

1. **Redis Cache Poisoning (T-REDIS-001):** Redis has zero authentication. Any process within the VPC can read/write cached data, including session tokens. A single compromised workload in the VPC grants full cache control.
2. **Missing Rate Limiting (D-GW-001):** No rate limiting at any layer. The API is vulnerable to brute-force attacks against OAuth flows and resource exhaustion through rapid task creation.
3. **Insufficient Audit Logging (R-APP-001):** No structured audit trail for security-relevant events. Incident response and forensic analysis capabilities are severely limited.

### Prioritized Remediation

| Priority | Action                                  | Control Type  | Effort | Impact   |
| -------- | --------------------------------------- | ------------- | ------ | -------- |
| P0       | Enable Redis AUTH + TLS                 | Preventive    | Low    | Critical |
| P0       | Implement API rate limiting at nginx    | Preventive    | Low    | High     |
| P1       | Add structured audit logging            | Detective     | Medium | High     |
| P1       | Migrate secrets to AWS Secrets Manager  | Preventive    | Medium | Medium   |
| P2       | Add WAF in front of nginx               | Preventive    | Medium | Medium   |

---

## 2. Methodology

### Framework: STRIDE-PCLV

This assessment uses the STRIDE framework extended with four additional categories (Physical Compromise, Supply Chain, Lifecycle Persistence, Reverse Engineering/IP Violation) to cover the full threat spectrum.

### Scoring Methodology

- **Severity:** CVSS-aligned 1-5 scale (5=Critical, 4=High, 3=Medium, 2=Low, 1=Informational)
- **Likelihood:** 1-5 scale (1=Theoretical, 5=Actively exploited in the wild)
- **Risk Score:** Severity x Likelihood (range 1-25)

---

## 3. STRIDE-PCLV Category Activation

**System type identified:** Thin Client / SaaS (cloud-hosted REST API with browser/mobile consumers)

| Category | Code | Activated | Rationale |
| -------- | ---- | --------- | --------- |
| Spoofing | S | Yes | OAuth2 tokens and session management are primary identity vectors |
| Tampering | T | Yes | API accepts user input; cache and database store mutable state |
| Repudiation | R | Yes | No centralized audit logging identified in current architecture |
| Information Disclosure | I | Yes | Session tokens in Redis, DB credentials in env vars, internal data flows |
| Denial of Service | D | Yes | No rate limiting; public-facing API with no WAF |
| Elevation of Privilege | E | Yes | OAuth scope management and per-resource authorization required |
| Physical Compromise | P | **Dismissed** | Cloud-hosted on AWS. Physical security managed by AWS under shared responsibility model. No on-premise components. |
| Supply Chain | C | **Active** | Node.js/npm dependency ecosystem is a known supply chain risk vector. Express and its middleware have deep dependency trees. |
| Lifecycle Persistence | L | **Dismissed** | No firmware, no embedded systems. Application is stateless and redeployed from CI/CD. Pods are ephemeral. |
| Reverse Eng / IP Violation | V | **Dismissed** | Server-side API only. No distributed client binary. Source code is internal. |

---

## 4. Authorization Boundary Diagram (ABD)

```mermaid
flowchart TB
    subgraph External["External / Untrusted"]
        Users["End Users<br/>(Browser/Mobile)"]
        OAuth["Google OAuth2<br/>Provider"]
    end

    subgraph Edge["Edge / API Zone"]
        Gateway["API Gateway<br/>(nginx)<br/>TLS Termination"]
    end

    subgraph App["Application Zone"]
        Express["Application Server<br/>(Node.js Express)<br/>Business Logic"]
        Redis["Redis Cache<br/>Session + Response Cache"]
    end

    subgraph Data["Data Zone"]
        PG["PostgreSQL Database<br/>Primary Data Store"]
    end

    Users -->|"HTTPS / TLS 1.2+"| Gateway
    OAuth <-->|"HTTPS / OAuth2 OIDC"| Express
    Gateway -->|"HTTP / No Auth<br/>(VPC internal)"| Express
    Express -->|"Redis Protocol / No Auth<br/>(VPC internal, PLAINTEXT)"| Redis
    Express -->|"PostgreSQL / Password Auth + TLS"| PG

    style External fill:#fdd,stroke:#c00,stroke-width:2px
    style Edge fill:#ffd,stroke:#cc0,stroke-width:2px
    style App fill:#ddf,stroke:#00c,stroke-width:2px
    style Data fill:#dfd,stroke:#0c0,stroke-width:2px
```

### Boundary Crossing Notes

| Crossing                    | Auth Mechanism      | Encryption | Risk Note                              |
| --------------------------- | ------------------- | ---------- | -------------------------------------- |
| External -> API Gateway     | None (at boundary)  | TLS 1.2+   | Auth deferred to application layer     |
| API Gateway -> App Server   | None                | None        | Relies on VPC isolation                |
| App Server -> Redis         | None                | None        | No auth, no encryption                 |
| App Server -> PostgreSQL    | Password            | TLS         | Credentials in env vars                |
| App Server <-> Google OAuth | OAuth2 / OIDC       | TLS         | Standard OIDC flow                     |

---

## 5. Threat Register

### Threat Register Table (Sheet 1 of Workbook)

| Threat ID   | STRIDE-PCLV | Component           | Description                                              | Attack Vector                                                                 | Severity | Likelihood | Risk Score | Mitigation                                                        | Control Type   | Effort | Status  | Owner     |
| ----------- | ----------- | ------------------- | -------------------------------------------------------- | ----------------------------------------------------------------------------- | -------- | ---------- | ---------- | ----------------------------------------------------------------- | -------------- | ------ | ------- | --------- |
| S-OAUTH-001 | Spoofing    | OAuth2 / Express    | OAuth token theft via XSS                                | Attacker injects script that exfiltrates OAuth tokens from browser storage    | 4        | 3          | 12         | Use httpOnly/secure cookies for tokens; CSP headers               | Preventive     | Medium | Partial | App Team  |
| T-REDIS-001 | Tampering   | Redis Cache         | Cache poisoning via unauthenticated Redis access         | Any VPC workload connects to Redis and modifies cached responses/sessions     | 5        | 4          | 20         | Enable Redis AUTH, bind to localhost or use TLS with client certs  | Preventive     | Low    | Missing | Infra     |
| T-API-001   | Tampering   | API Gateway/Express | Request parameter tampering                              | Attacker modifies task ownership fields or status values in API requests      | 3        | 3          | 9          | Server-side authorization checks; ignore client-supplied user IDs  | Preventive     | Medium | Partial | App Team  |
| S-REDIS-001 | Spoofing    | Redis / Express     | Session hijacking via Redis session theft                | Attacker reads session tokens from unauthenticated Redis, replays them        | 5        | 3          | 15         | Enable Redis AUTH; sign session tokens; short TTL                  | Preventive     | Low    | Missing | App Team  |
| R-APP-001   | Repudiation | Application Server  | Insufficient audit logging                               | Malicious actions cannot be attributed; insider threats go undetected         | 3        | 4          | 12         | Structured audit logs for auth events, data mutations, admin ops   | Detective      | Medium | Missing | App Team  |
| R-GW-001    | Repudiation | API Gateway         | No access logging correlation                            | nginx logs and application logs not correlated; gaps in request tracing       | 2        | 4          | 8          | Implement request ID propagation; centralized log aggregation      | Detective      | Medium | Missing | Infra     |
| I-REDIS-001 | Info Disclosure | Redis Cache     | Redis data exposure via network access                   | Attacker on VPC reads all cached data including session tokens                | 4        | 4          | 16         | Enable Redis AUTH + TLS; encrypt sensitive cached values            | Preventive     | Low    | Missing | Infra     |
| I-APP-001   | Info Disclosure | Application Server | Database credential exposure from environment variables | Compromised container or SSRF leaks env vars containing DB password           | 4        | 2          | 8          | Use AWS Secrets Manager; rotate credentials automatically          | Preventive     | Medium | Missing | Infra     |
| D-GW-001    | Denial of Service | API Gateway    | API rate limiting gaps                                   | Attacker floods API with requests, exhausting server resources               | 3        | 4          | 12         | Configure nginx rate limiting; add connection limits               | Preventive     | Low    | Missing | Infra     |
| D-REDIS-001 | Denial of Service | Redis Cache    | Cache flooding / memory exhaustion                       | Attacker triggers unique cache keys, fills Redis memory, causes evictions    | 3        | 3          | 9          | Set Redis maxmemory policy; monitor memory usage; limit key space  | Preventive     | Low    | Missing | Infra     |
| E-OAUTH-001 | Elevation of Privilege | OAuth2 / Express | OAuth scope escalation                               | Attacker manipulates OAuth redirect to request elevated scopes               | 4        | 2          | 8          | Validate scopes server-side; whitelist allowed scopes              | Preventive     | Medium | Partial | App Team  |
| E-APP-001   | Elevation of Privilege | Application Server | Broken authorization on task operations              | Attacker modifies task IDs to access/modify other users' tasks               | 4        | 3          | 12         | Implement per-resource authorization checks at service layer       | Preventive     | Medium | Partial | App Team  |

### Risk Matrix (Sheet 2 of Workbook)

|              | Likelihood 1 | Likelihood 2 | Likelihood 3 | Likelihood 4 | Likelihood 5 |
| ------------ | ------------ | ------------ | ------------ | ------------ | ------------ |
| **Severity 5** | -          | -            | S-REDIS-001 (15) | T-REDIS-001 (20) | -    |
| **Severity 4** | -          | I-APP-001 (8), E-OAUTH-001 (8) | S-OAUTH-001 (12), E-APP-001 (12) | I-REDIS-001 (16) | -    |
| **Severity 3** | -          | -            | T-API-001 (9), D-REDIS-001 (9) | R-APP-001 (12), D-GW-001 (12) | -    |
| **Severity 2** | -          | -            | -            | R-GW-001 (8) | -            |
| **Severity 1** | -          | -            | -            | -            | -            |

---

## 6. Attack-Defense Diagram (ADD)

```mermaid
flowchart LR
    Attacker["Attacker"]

    subgraph Controls["Security Controls"]
        TLS["TLS 1.2+<br/>(In Place)"]
        OAuth["OAuth2 / OIDC<br/>(In Place)"]
        Validation["Input Validation<br/>(In Place)"]
        Helmet["Security Headers<br/>(In Place)"]
        CORS["CORS Policy<br/>(In Place)"]
        RateLimit["Rate Limiting<br/>(MISSING)"]
        RedisAuth["Redis AUTH + TLS<br/>(MISSING)"]
        AuditLog["Audit Logging<br/>(MISSING)"]
        SecretsVault["Secrets Manager<br/>(MISSING)"]
        WAF["WAF / DDoS<br/>(MISSING)"]
    end

    subgraph Targets["Protected Assets"]
        Sessions["User Sessions"]
        TaskData["Task Data"]
        DBCreds["Database Credentials"]
        Availability["Service Availability"]
    end

    Attacker -->|"Intercepted by"| TLS
    TLS ---|"Protects"| Sessions
    TLS ---|"Protects"| TaskData

    Attacker -->|"Intercepted by"| OAuth
    OAuth ---|"Protects"| Sessions
    OAuth ---|"Protects"| TaskData

    Attacker -->|"Intercepted by"| Validation
    Validation ---|"Protects"| TaskData

    Attacker -.->|"NOT intercepted by"| RateLimit
    RateLimit -.-|"Would protect"| Availability

    Attacker -.->|"NOT intercepted by"| RedisAuth
    RedisAuth -.-|"Would protect"| Sessions

    Attacker -.->|"NOT intercepted by"| AuditLog
    AuditLog -.-|"Would protect"| TaskData

    Attacker -.->|"NOT intercepted by"| SecretsVault
    SecretsVault -.-|"Would protect"| DBCreds

    Attacker -.->|"NOT intercepted by"| WAF
    WAF -.-|"Would protect"| Availability

    style TLS fill:#afa,stroke:#0a0,stroke-width:2px
    style OAuth fill:#afa,stroke:#0a0,stroke-width:2px
    style Validation fill:#afa,stroke:#0a0,stroke-width:2px
    style Helmet fill:#afa,stroke:#0a0,stroke-width:2px
    style CORS fill:#afa,stroke:#0a0,stroke-width:2px
    style RateLimit fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5
    style RedisAuth fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5
    style AuditLog fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5
    style SecretsVault fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5
    style WAF fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5
```

### Control Gap Summary

| Control          | Status      | Threat(s) Addressed               | Control Type | Effort | Current Status |
| ---------------- | ----------- | --------------------------------- | ------------ | ------ | -------------- |
| TLS              | In Place    | S-OAUTH-001, I-REDIS-001         | Preventive   | N/A    | In Place       |
| OAuth2           | In Place    | S-OAUTH-001, S-REDIS-001, E-OAUTH-001 | Preventive | N/A  | In Place       |
| Input Validation | In Place    | T-API-001                         | Preventive   | N/A    | In Place       |
| Redis AUTH + TLS | **Missing** | T-REDIS-001, S-REDIS-001, I-REDIS-001 | Preventive | Low   | Missing        |
| Rate Limiting    | **Missing** | D-GW-001, D-REDIS-001            | Preventive   | Low    | Missing        |
| Audit Logging    | **Missing** | R-APP-001, R-GW-001              | Detective    | Medium | Missing        |
| Secrets Manager  | **Missing** | I-APP-001                         | Preventive   | Medium | Missing        |
| WAF              | **Missing** | D-GW-001                          | Preventive   | Medium | Missing        |

---

## 7. Attack Path Diagram (APD)

### Attack Path 1: Redis Cache Poisoning via Unauthenticated Access (Risk Score: 20)

```mermaid
flowchart TD
    A1["Attacker gains access<br/>to VPC workload"]
    A2["Scan internal network<br/>for open Redis port (6379)"]
    A3["Connect to Redis<br/>(NO AUTH REQUIRED)"]
    A4["Read session tokens<br/>from Redis keys"]
    A5["Modify cached API<br/>responses"]
    A6["IMPACT: Session hijack<br/>+ Data integrity loss"]

    A1 --> A2
    A2 --> A3
    A3 --> A4
    A3 --> A5
    A4 --> A6
    A5 --> A6

    style A1 fill:#ffd,stroke:#cc0
    style A2 fill:#ffd,stroke:#cc0
    style A3 fill:#fcc,stroke:#c00,stroke-width:3px
    style A4 fill:#fcc,stroke:#c00,stroke-width:3px
    style A5 fill:#fcc,stroke:#c00,stroke-width:3px
    style A6 fill:#f66,stroke:#900,stroke-width:3px,color:#fff
```

**Threats involved:** T-REDIS-001 (Risk: 20), S-REDIS-001 (Risk: 15), I-REDIS-001 (Risk: 16)

**Unmitigated steps:** Steps A3, A4, A5 -- Redis has no authentication. Once VPC access is obtained, all Redis operations are unguarded.

**Mitigation:** Enable Redis AUTH with strong password. Enable Redis TLS. Restrict Redis security group to application server only. Encrypt session tokens at rest in cache.

---

### Attack Path 2: OAuth Token Theft Leading to Session Hijacking (Risk Score: 15)

```mermaid
flowchart TD
    B1["Attacker identifies XSS<br/>vulnerability in task fields"]
    B2["Inject script that reads<br/>OAuth token from storage"]
    B3["Exfiltrate token to<br/>attacker-controlled server"]
    B4["Replay token against<br/>TaskTracker API"]
    B5["Access victim's session<br/>and task data"]
    B6["IMPACT: Account takeover<br/>+ Unauthorized data access"]

    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6

    B2 -.-|"Partial mitigation:<br/>Helmet.js CSP headers"| CSP["CSP Headers<br/>(In Place)"]
    B4 -.-|"No mitigation:<br/>Missing rate limiting"| RL["Rate Limiting<br/>(MISSING)"]

    style B1 fill:#ffd,stroke:#cc0
    style B2 fill:#fcc,stroke:#c00,stroke-width:3px
    style B3 fill:#fcc,stroke:#c00,stroke-width:3px
    style B4 fill:#fcc,stroke:#c00,stroke-width:3px
    style B5 fill:#fcc,stroke:#c00,stroke-width:3px
    style B6 fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    style CSP fill:#afa,stroke:#0a0
    style RL fill:#fcc,stroke:#c00,stroke-dasharray: 5 5
```

**Threats involved:** S-OAUTH-001 (Risk: 12), S-REDIS-001 (Risk: 15), E-APP-001 (Risk: 12)

**Unmitigated steps:** Steps B3, B4, B5 -- Token exfiltration has no detection mechanism. Token replay is not rate-limited. No audit log to detect anomalous session usage.

**Mitigation:** Store tokens in httpOnly secure cookies (not localStorage). Implement token binding to client fingerprint. Add rate limiting on authentication endpoints. Enable audit logging for session creation events.

---

### Cross-Reference: APD Coverage of High-Risk Threats

| Threat ID     | Risk Score | APD Path   | Covered |
| ------------- | ---------- | ---------- | ------- |
| T-REDIS-001   | 20         | Path 1     | Yes     |
| I-REDIS-001   | 16         | Path 1     | Yes     |
| S-REDIS-001   | 15         | Path 1 & 2 | Yes     |
| S-OAUTH-001   | 12         | Path 2     | Yes     |
| R-APP-001     | 12         | Path 2     | Yes     |
| D-GW-001      | 12         | Path 2     | Yes     |
| E-APP-001     | 12         | Path 2     | Yes     |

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
        Users["End Users<br/>(Browser/Mobile)"]
        OAuth["Google OAuth2"]
        ExtAttacker["Attacker Entry"]:::attackpath
    end

    subgraph Edge["Edge / API Zone"]
        Gateway["API Gateway (nginx)<br/>TLS Termination"]
        DEF_TLS["TLS 1.2+"]:::defenseok
        DEF_CORS["CORS + Helmet"]:::defenseok
        DEF_WAF["WAF"]:::defensemissing
        DEF_RATE["Rate Limiting"]:::defensemissing
    end

    subgraph App["Application Zone"]
        Express["Application Server<br/>(Node.js Express)"]
        Redis["Redis Cache"]
        DEF_OAUTH["OAuth2 / OIDC"]:::defenseok
        DEF_VALID["Input Validation"]:::defenseok
        DEF_RAUTH["Redis AUTH"]:::defensemissing
        DEF_AUDIT["Audit Logging"]:::defensemissing
    end

    subgraph Data["Data Zone"]
        PG["PostgreSQL"]
        DEF_PGTLS["PG TLS + Auth"]:::defenseok
        DEF_SECRETS["Secrets Manager"]:::defensemissing
    end

    %% Normal data flows (thin, muted)
    Users -.->|"HTTPS"| Gateway
    Gateway -.->|"HTTP"| Express
    Express -.->|"Redis Protocol"| Redis
    Express -.->|"PostgreSQL"| PG
    OAuth -.->|"OIDC"| Express

    %% Attack Path 1: Redis cache poisoning (thick red)
    ExtAttacker ==>|"1. Gain VPC access"| Express
    Express ==>|"2. Scan for open Redis"| Redis
    Redis ==>|"3. Steal sessions /<br/>poison cache"| Express

    %% Attack Path 2: XSS token theft (thick orange)
    ExtAttacker -->|"4. XSS payload<br/>in task fields"| Gateway
    Gateway -->|"5. Reaches Express"| Express
    Express -->|"6. Token exfiltrated<br/>+ replayed"| Gateway

    %% Defense annotations at boundary crossings
    DEF_TLS -.-|"Covers"| Gateway
    DEF_CORS -.-|"Covers"| Gateway
    DEF_WAF -.-|"MISSING at"| Gateway
    DEF_RATE -.-|"MISSING at"| Gateway
    DEF_OAUTH -.-|"Covers"| Express
    DEF_VALID -.-|"Covers"| Express
    DEF_RAUTH -.-|"MISSING at"| Redis
    DEF_AUDIT -.-|"MISSING at"| Express
    DEF_PGTLS -.-|"Covers"| PG
    DEF_SECRETS -.-|"MISSING for"| PG

    %% Styles
    classDef normalflow fill:#eee,stroke:#999,stroke-width:1px
    classDef attackpath fill:#f66,stroke:#900,stroke-width:3px,color:#fff
    classDef defenseok fill:#afa,stroke:#0a0,stroke-width:2px
    classDef defensemissing fill:#fcc,stroke:#c00,stroke-width:2px,stroke-dasharray: 5 5

    style External fill:#fdd,stroke:#c00,stroke-width:2px
    style Edge fill:#ffd,stroke:#cc0,stroke-width:2px
    style App fill:#ddf,stroke:#00c,stroke-width:2px
    style Data fill:#dfd,stroke:#0c0,stroke-width:2px
    style Legend fill:#fff,stroke:#999,stroke-width:1px
```

### UTM Narrative

The Unified Threat Model overlays the two highest-severity attack paths onto the authorization boundary map:

**Attack Path 1 (Redis Cache Poisoning, Risk 20):** An attacker who gains VPC access traverses from the Application Zone directly to the Redis Cache. The boundary crossing between Express and Redis has **no defenses** -- no authentication, no encryption, no monitoring. This is the most critical gap in the system. The attacker can steal session tokens (S-REDIS-001) and poison cached responses (T-REDIS-001) without any control intercepting the action.

**Attack Path 2 (OAuth Token Theft, Risk 15):** An attacker sends XSS payloads through the External -> Edge boundary (partially defended by TLS and Helmet CSP headers) and through the Edge -> Application boundary (defended by input validation, but XSS may bypass `joi` if task description fields allow HTML). The missing rate limiting control at the Edge boundary means token replay attacks face no throttling.

**Unmitigated boundary crossings (priority gaps):**
- Application Zone -> Redis Cache: No auth, no TLS, no monitoring
- External -> Edge: No WAF, no rate limiting
- Application Zone -> Data Zone: Credentials in env vars (no secrets manager)

---

## 9. Mitigation Tracker (Sheet 3 of Workbook)

| Threat ID   | Mitigation                                              | Control Type   | Effort | Status  | Priority | Owner     |
| ----------- | ------------------------------------------------------- | -------------- | ------ | ------- | -------- | --------- |
| T-REDIS-001 | Enable Redis AUTH with strong password                  | Preventive     | Low    | Missing | P0       | Infra     |
| T-REDIS-001 | Enable Redis TLS for in-transit encryption              | Preventive     | Low    | Missing | P0       | Infra     |
| T-REDIS-001 | Restrict Redis security group to app server only        | Preventive     | Low    | Missing | P0       | Infra     |
| S-REDIS-001 | Sign session tokens with HMAC; enforce short TTL        | Preventive     | Medium | Missing | P0       | App Team  |
| I-REDIS-001 | Encrypt sensitive cached values at application layer    | Preventive     | Medium | Missing | P1       | App Team  |
| D-GW-001    | Configure nginx rate limiting module                    | Preventive     | Low    | Missing | P0       | Infra     |
| D-GW-001    | Add connection limits per source IP                     | Preventive     | Low    | Missing | P0       | Infra     |
| R-APP-001   | Implement structured audit logging for auth events      | Detective      | Medium | Missing | P1       | App Team  |
| R-APP-001   | Log data mutations with actor identity                  | Detective      | Medium | Missing | P1       | App Team  |
| R-GW-001    | Implement request ID propagation across nginx/Express   | Detective      | Medium | Missing | P1       | Infra     |
| R-GW-001    | Centralized log aggregation (ELK/Datadog)               | Detective      | Medium | Missing | P1       | Infra     |
| I-APP-001   | Migrate DB credentials to AWS Secrets Manager           | Preventive     | Medium | Missing | P1       | Infra     |
| I-APP-001   | Enable automatic credential rotation                    | Preventive     | Medium | Missing | P2       | Infra     |
| S-OAUTH-001 | Store OAuth tokens in httpOnly secure cookies            | Preventive     | Medium | Partial | P1       | App Team  |
| S-OAUTH-001 | Tighten Content-Security-Policy to block inline scripts  | Preventive     | Low    | Partial | P1       | App Team  |
| T-API-001   | Add server-side ownership checks on all task mutations  | Preventive     | Medium | Partial | P2       | App Team  |
| D-REDIS-001 | Set Redis maxmemory policy (allkeys-lru)                | Preventive     | Low    | Missing | P2       | Infra     |
| D-REDIS-001 | Monitor Redis memory usage with CloudWatch alerts       | Detective      | Low    | Missing | P2       | Infra     |
| E-OAUTH-001 | Validate OAuth scopes server-side against allowlist     | Preventive     | Medium | Partial | P2       | App Team  |
| E-APP-001   | Implement per-resource authorization at service layer   | Preventive     | Medium | Partial | P1       | App Team  |

---

## 10. STRIDE-PCLV Summary (Sheet 4 of Workbook)

| Category               | Total | Critical | High | Medium | Low | Info | Top Threat                        | Top Mitigation                     |
| ---------------------- | ----- | -------- | ---- | ------ | --- | ---- | --------------------------------- | ---------------------------------- |
| Spoofing (S)           | 2     | 0        | 1    | 1      | 0   | 0    | S-REDIS-001 (Session hijacking)   | Redis AUTH + session signing       |
| Tampering (T)          | 2     | 1        | 0    | 1      | 0   | 0    | T-REDIS-001 (Cache poisoning)     | Redis AUTH + TLS                   |
| Repudiation (R)        | 2     | 0        | 0    | 1      | 1   | 0    | R-APP-001 (No audit logging)      | Structured audit logs              |
| Info Disclosure (I)    | 2     | 0        | 1    | 0      | 1   | 0    | I-REDIS-001 (Redis data exposure) | Redis AUTH + value encryption      |
| Denial of Service (D)  | 2     | 0        | 0    | 2      | 0   | 0    | D-GW-001 (No rate limiting)       | nginx rate limiting                |
| Elevation of Priv (E)  | 2     | 0        | 1    | 0      | 1   | 0    | E-APP-001 (Broken authz)          | Per-resource authorization checks  |
| Supply Chain (C)       | 0*    | -        | -    | -      | -   | -    | Flagged in PCLV assessment        | npm audit + lockfile pinning       |

*Supply chain risk is noted in the PCLV assessment above as an active concern but does not have a dedicated register entry for this simple, single-service system. The primary recommendation is dependency scanning via `npm audit` and Snyk.

### PCLV Assessment Summary

| Category                | Status    | Rationale                                                                                              |
| ----------------------- | --------- | ------------------------------------------------------------------------------------------------------ |
| Physical Compromise (P) | Dismissed | Cloud-hosted on AWS. Physical security managed by AWS. No on-premise components.                       |
| Supply Chain (C)        | **Flagged** | Node.js/npm ecosystem risk. Recommend `npm audit`, Snyk, and lockfile pinning.                       |
| Lifecycle Persistence (L) | Dismissed | Stateless app redeployed from CI/CD. No embedded or firmware components.                              |
| Rev Eng / IP Violation (V) | Dismissed | Server-side API only. No distributed client binary.                                                  |
