# System Description: PayFlow Platform

## Overview

- **System Name:** PayFlow Platform
- **Description:** Multi-tenant SaaS platform for invoice processing and payment tracking. Organizations create invoices, track payment status, receive payment notifications, and reconcile accounts. Each tenant operates in an isolated data context.
- **Deployment:** Kubernetes on AWS EKS, multi-region (us-east-1 primary, eu-west-1 secondary).
- **Tenant Model:** Multi-tenant with per-tenant PostgreSQL schemas. Tenant isolation enforced via JWT tenant claims and row-level security.
- **Background Workers:** Invoice PDF generation (async via queue), payment reconciliation (scheduled, every 15 minutes).

## Components

| Component              | Technology          | Purpose                                                        |
| ---------------------- | ------------------- | -------------------------------------------------------------- |
| API Gateway            | Kong                | TLS termination, routing, rate limiting, API key validation    |
| Auth Service           | Go microservice     | JWT issuance, tenant isolation, user management, RBAC          |
| Invoice Service        | Node.js (NestJS)    | Invoice CRUD, PDF generation dispatch, invoice search          |
| Payment Service        | Node.js (NestJS)    | Payment intent creation, Stripe integration, webhook receipt   |
| Notification Service   | Python (FastAPI)    | Email dispatch via SendGrid, SMS dispatch via Twilio           |
| Message Queue          | RabbitMQ            | Async task dispatch (PDF generation, notifications, reconciliation) |
| Background Workers     | Node.js             | Invoice PDF generation, payment reconciliation jobs            |
| PostgreSQL             | PostgreSQL 15 (RDS) | Primary data store, per-tenant schemas, row-level security     |
| Redis                  | Redis 7 (ElastiCache) | Session cache, rate limiting counters, distributed locks     |

## Trust Boundaries

### External -> API Gateway (Kong)

- **Protocol:** HTTPS (TLS 1.3)
- **Authentication:** API key required in header for all requests
- **Network:** Public internet to AWS NLB to Kong pods
- **Notes:** Kong handles rate limiting (100 req/min per API key), request size limits, and IP allowlisting for enterprise tenants.

### API Gateway -> Auth Service

- **Protocol:** gRPC over mTLS
- **Authentication:** Mutual TLS with certificate validation
- **Network:** Kubernetes internal network (ClusterIP)
- **Notes:** Auth service validates credentials and returns signed JWTs with tenant claim embedded.

### API Gateway -> Invoice Service / Payment Service

- **Protocol:** HTTP/2 over TLS
- **Authentication:** JWT validation (Kong plugin verifies signature, expiry, tenant claim)
- **Network:** Kubernetes internal network (ClusterIP)
- **Notes:** JWT contains `tenant_id`, `user_id`, `roles[]`. Services extract tenant context from JWT.

### Services -> Message Queue (RabbitMQ)

- **Protocol:** AMQP 0.9.1 over TLS
- **Authentication:** Username/password credentials per service
- **Network:** Kubernetes internal network
- **Notes:** Each service has dedicated RabbitMQ credentials with limited queue permissions. No message-level signing or encryption.

### Services -> PostgreSQL

- **Protocol:** PostgreSQL wire protocol over TLS
- **Authentication:** Username/password per service, managed via AWS Secrets Manager
- **Network:** Private subnet, accessible only from EKS worker nodes
- **Notes:** Row-level security (RLS) policies enforce tenant isolation. Each service has a dedicated database user with minimum required privileges.

### Services -> Redis

- **Protocol:** Redis protocol (RESP3) over TLS
- **Authentication:** Password authentication (AUTH command)
- **Network:** Private subnet, accessible from EKS worker nodes
- **Notes:** Redis used for session cache (Auth Service), rate limiting (Kong), and distributed locks (Payment Service).

### Payment Service -> Stripe API

- **Protocol:** HTTPS
- **Authentication:** Stripe secret API key, stored in AWS Secrets Manager
- **Network:** Outbound to Stripe servers via NAT Gateway
- **Notes:** Payment Service creates payment intents and processes Stripe webhooks. Webhook endpoint is publicly accessible.

### Notification Service -> SendGrid API

- **Protocol:** HTTPS
- **Authentication:** SendGrid API key, stored in AWS Secrets Manager
- **Network:** Outbound to SendGrid servers via NAT Gateway
- **Notes:** Used for transactional emails (invoice created, payment received, payment overdue).

## Data Classification

- **Classification Level:** Confidential
- **PII Present:** Yes
  - Names (first, last) of invoice contacts and recipients
  - Email addresses
  - Phone numbers (for SMS notifications)
  - Mailing addresses (on invoices)
- **Payment-Adjacent Data:**
  - Invoice amounts and line items
  - Payment status and history
  - Bank routing number hints (last 4 digits, used for reconciliation display)
  - Stripe payment intent IDs and charge references
- **Regulatory Considerations:** GDPR (EU tenants), SOC 2 Type II (in progress), PCI DSS not in scope (no card data stored — delegated to Stripe).

## Existing Security Controls

| Control                      | Implementation                                         | Coverage              |
| ---------------------------- | ------------------------------------------------------ | --------------------- |
| TLS everywhere               | TLS 1.3 on external, TLS 1.2+ on internal services    | All network paths     |
| JWT auth with tenant claim   | Kong validates JWT; services extract tenant context     | All API routes        |
| mTLS for Auth Service        | Certificate-based mutual auth for auth service calls   | Auth Service boundary |
| Row-level security (RLS)     | PostgreSQL RLS policies keyed on `tenant_id`           | All database queries  |
| API rate limiting             | Kong rate limiting plugin (100 req/min per API key)    | External API boundary |
| Input validation              | NestJS `class-validator` decorators, FastAPI Pydantic  | All service endpoints |
| Secrets management            | AWS Secrets Manager with automatic rotation             | Database & API keys   |
| Container scanning            | Trivy scans on CI/CD pipeline                          | Docker images         |
| Network policies              | Kubernetes NetworkPolicies restrict pod-to-pod traffic | Inter-service comms   |

## Architecture Notes

- No message-level signing on RabbitMQ — messages are trusted based on network boundary.
- Stripe webhook endpoint does not currently verify Stripe webhook signatures.
- No data-at-rest encryption beyond AWS default EBS/RDS encryption.
- Background workers run with the same database credentials as their parent service.
- Notification Service has broad outbound network access (email/SMS), making it a potential data exfiltration vector.
- No centralized audit logging service — each service logs independently to CloudWatch.
- Tenant deletion is a manual process with no automated data purge pipeline.
