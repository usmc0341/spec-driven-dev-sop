# System Description: TaskTracker API

## Overview

- **System Name:** TaskTracker API
- **Description:** A task management REST API for internal team use. Allows team members to create, assign, update, and track tasks with due dates and status. Designed for a single team of ~30 engineers.
- **Deployment:** Single-tenant, deployed on AWS within a single VPC.
- **Tenant Model:** Single tenant (one organization).
- **Background Workers:** None. All operations are synchronous request/response.

## Components

| Component              | Technology       | Purpose                                       |
| ---------------------- | ---------------- | --------------------------------------------- |
| API Gateway            | nginx            | TLS termination, reverse proxy, static config |
| Application Server     | Node.js Express  | Business logic, routing, input validation      |
| PostgreSQL Database    | PostgreSQL 15    | Primary persistent data store                  |
| Redis Cache            | Redis 7          | Response caching, session token storage        |

## Trust Boundaries

### External -> API Gateway

- **Protocol:** HTTPS (TLS 1.2+)
- **Authentication:** None at this boundary (handled at application layer)
- **Network:** Public internet to VPC edge
- **Notes:** TLS termination occurs at nginx. All external traffic enters through this single point.

### API Gateway -> Application Server

- **Protocol:** HTTP (plaintext)
- **Authentication:** None
- **Network:** Internal VPC, same subnet
- **Notes:** nginx forwards requests to Express on port 3000. No mutual auth. Relies on VPC isolation.

### Application Server -> PostgreSQL Database

- **Protocol:** PostgreSQL wire protocol over TLS
- **Authentication:** Username/password credentials stored in environment variables
- **Network:** Internal VPC, database subnet
- **Notes:** Connection pooling via `pg-pool`. Credentials rotated manually.

### Application Server -> Redis Cache

- **Protocol:** Redis protocol (RESP), plaintext
- **Authentication:** None
- **Network:** Internal VPC, same subnet as application server
- **Notes:** Redis is bound to the VPC internal IP. No password configured. No TLS.

## External Integrations

| Integration    | Purpose                          | Protocol       | Auth Mechanism  |
| -------------- | -------------------------------- | -------------- | --------------- |
| Google OAuth2  | Social login / user identity     | HTTPS          | OAuth2 (OIDC)  |

- OAuth2 flow: Authorization Code with PKCE.
- Tokens validated server-side against Google's JWKS endpoint.
- Scopes requested: `openid`, `email`, `profile`.

## Data Classification

- **Classification Level:** Internal
- **PII Present:** No
- **Data Types:**
  - Task titles and descriptions (free-text, internal project references)
  - Due dates and status fields (enumerated values)
  - User display names and email addresses (sourced from Google OAuth, used for assignment)
  - Session tokens (opaque, stored in Redis)
- **Regulatory Requirements:** None identified. No payment data, health data, or regulated PII.

## Existing Security Controls

| Control                  | Implementation                                | Coverage         |
| ------------------------ | --------------------------------------------- | ---------------- |
| TLS on external boundary | nginx with Let's Encrypt certificate          | All inbound      |
| OAuth2 user auth         | Google OIDC, validated via JWKS               | All API routes   |
| Input validation         | Express middleware with `joi` schema validation | All API endpoints |
| CORS policy              | Restrictive origin whitelist in nginx          | Browser clients  |
| Helmet.js headers        | Security headers via Express middleware        | All responses    |

## Architecture Notes

- No WAF or DDoS protection in front of nginx.
- No centralized logging or audit trail — logs go to stdout, collected by CloudWatch.
- No rate limiting configured at any layer.
- Database backups run nightly via AWS RDS automated snapshots.
- No secrets management service — credentials in environment variables on EC2.
