---
title: Network Isolation Requirements
version: "1.0"
last_updated: "2026-03-16"
status: active
enforcement: mandatory
applies_to: all-cloud-infrastructure
owner: "[CUSTOMIZE: platform-team or security-lead]"
---

# Network Isolation Requirements

## Purpose

Network isolation is the primary defense against unauthorized access to internal
services and data stores. These requirements define what must be publicly accessible,
what must be private, and how network boundaries are enforced across environments.

The principle is simple: **nothing is public unless explicitly justified and
documented**. Each environment tier has progressively stricter isolation.

---

## Requirements by Environment Tier

### Development (`dev`)

Development environments are less restrictive to support rapid iteration, but still
maintain basic hygiene.

| Resource Type                | Network Requirement                                  |
| ---------------------------- | ---------------------------------------------------- |
| Container Apps (API)         | Public ingress allowed with authentication           |
| Container Apps (Workers)     | Internal only (no ingress)                           |
| PostgreSQL                   | Public access allowed with firewall rules restricting to developer IPs and CI runner IPs |
| Key Vault                    | Public access allowed with firewall rules            |
| Container Registry           | Public pull allowed; push restricted to CI           |

**Rationale**: Developers need to test against real services from their workstations.
IP-restricted public access provides this without fully opening the network.

**Developer IP management**: Maintain a list of allowed developer IP ranges or use a
VPN. Update the firewall rules via Terraform when the team changes.
**[CUSTOMIZE: Define the process for updating developer IP allowlists]**

### Staging (`staging`)

Staging mirrors production network isolation. If it works in staging, it will work in
production. If it fails in staging due to network restrictions, you found the issue
before it hit production.

| Resource Type                | Network Requirement                                  |
| ---------------------------- | ---------------------------------------------------- |
| Container Apps (API)         | Internal ingress only; accessible via VNet or private endpoint |
| Container Apps (Workers)     | Internal only                                        |
| PostgreSQL                   | Private endpoint only; no public access              |
| Key Vault                    | Private endpoint only; no public access              |
| Container Registry           | Private endpoint for pull; VNet-integrated CI for push |

**Rationale**: Staging must validate that the application works correctly with private
networking. Issues like DNS resolution failures, private endpoint routing, and TLS
certificate validation for private endpoints are only caught in an environment with
production-equivalent networking.

### Production (`prod`)

Production has the strictest isolation. Every resource that can be private must be
private.

| Resource Type                | Network Requirement                                  |
| ---------------------------- | ---------------------------------------------------- |
| Container Apps (API)         | Internal ingress; exposed via reverse proxy / API gateway with WAF |
| Container Apps (Workers)     | Internal only; no ingress of any kind                |
| PostgreSQL                   | **Private endpoint only; no public access; no exceptions** |
| Key Vault                    | **Private endpoint only; no public access; no exceptions** |
| Container Registry           | Private endpoint for pull; VNet-integrated CI for push |
| Log Analytics / App Insights | Private link scope recommended                       |

---

## Allowed Public Endpoints

The following are the only resource types allowed to receive traffic from the public
internet in production:

### 1. API Endpoints (with Authentication)

- API services exposed through a reverse proxy (Azure Front Door, Application Gateway,
  or equivalent) with:
  - WAF (Web Application Firewall) enabled with OWASP ruleset
  - TLS termination at the edge
  - Rate limiting configured
  - Authentication required on all endpoints except health checks
- The Container App itself is internal-only; the reverse proxy forwards traffic to it
  through the VNet.

### 2. Health Check Endpoints

- Health check endpoints (`/health`, `/healthz`, `/ready`) may be publicly accessible
  **without authentication** to support external uptime monitoring services.
- Health checks must not expose internal state, version information, or dependency
  details. They return only HTTP 200 (healthy) or HTTP 503 (unhealthy).

```json
// Acceptable health check response
{ "status": "healthy" }

// NOT acceptable -- exposes internal details
{ "status": "healthy", "database": "connected", "version": "1.4.2", "uptime": "3d 4h" }
```

---

## Private Endpoints

### When Required

Private endpoints are required for all data-plane access to:

- **Databases** (PostgreSQL, CosmosDB, SQL Server) in staging and production
- **Key Vaults** in staging and production
- **Storage Accounts** in staging and production (if used)
- **Container Registries** in staging and production

### Implementation

```hcl
# Private endpoint pattern (see postgres-flexible and key-vault modules)
resource "azurerm_private_endpoint" "example" {
  name                = "${var.project}-${var.environment}-pe-${var.resource_type}"
  resource_group_name = var.resource_group_name
  location            = var.location
  subnet_id           = var.private_endpoint_subnet_id

  private_service_connection {
    name                           = "${var.project}-${var.environment}-psc-${var.resource_type}"
    private_connection_resource_id = var.target_resource_id
    is_manual_connection           = false
    subresource_names              = [var.subresource_name]
  }

  private_dns_zone_group {
    name                 = "default"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}
```

### Private DNS Zones

Each resource type requires a private DNS zone for name resolution:

| Resource Type       | Private DNS Zone                                     |
| ------------------- | ---------------------------------------------------- |
| PostgreSQL          | `privatelink.postgres.database.azure.com`            |
| Key Vault           | `privatelink.vaultcore.azure.net`                    |
| Storage (blob)      | `privatelink.blob.core.windows.net`                  |
| Container Registry  | `privatelink.azurecr.io`                             |

Private DNS zones must be linked to the VNet where the consuming resources reside.

---

## VNet Integration

### Container App Environment

The Container App Environment must be deployed with VNet integration in staging and
production. This means:

1. A dedicated subnet delegated to `Microsoft.App/environments`.
2. The subnet must have sufficient address space (minimum /23 recommended).
3. NSG (Network Security Group) rules on the subnet restrict ingress/egress.

### CI/CD Runners

In staging and production, CI/CD runners that need to access private resources (e.g.,
to run database migrations, push to a private registry) must be VNet-integrated:

- **GitHub Actions**: Use self-hosted runners deployed in the VNet.
  **[CUSTOMIZE: Or use GitHub-hosted larger runners with Azure VNet integration]**
- **Azure DevOps**: Use self-hosted agents in the VNet.

---

## Network Security Group (NSG) Rules

### Default Deny

All subnets must have NSGs with a default-deny inbound rule. Allowed traffic is
explicitly defined.

### Baseline Rules

| Priority | Direction | Source              | Destination          | Port     | Action | Purpose                    |
| -------- | --------- | ------------------- | -------------------- | -------- | ------ | -------------------------- |
| 100      | Inbound   | VirtualNetwork      | Container App subnet | 443      | Allow  | Internal HTTPS traffic     |
| 110      | Inbound   | AzureLoadBalancer   | Container App subnet | 443      | Allow  | Load balancer health probes|
| 200      | Inbound   | VirtualNetwork      | Database subnet      | 5432     | Allow  | PostgreSQL from app subnet |
| 4096     | Inbound   | Any                 | Any                  | Any      | Deny   | Default deny all inbound   |
| 100      | Outbound  | Container App subnet| VirtualNetwork       | 443      | Allow  | Internal HTTPS calls       |
| 110      | Outbound  | Container App subnet| Internet             | 443      | Allow  | External API calls         |
| 120      | Outbound  | Container App subnet| AzureCloud           | 443      | Allow  | Azure service endpoints    |
| 4096     | Outbound  | Any                 | Any                  | Any      | Deny   | Default deny all outbound  |

**[CUSTOMIZE: Adjust port numbers and sources based on your specific services and dependencies]**

---

## Compliance Verification

### Before Production Deployment

- [ ] All databases use private endpoints (no public access)
- [ ] All Key Vaults use private endpoints (no public access)
- [ ] Container App Environment is VNet-integrated
- [ ] NSGs are applied to all subnets with default-deny
- [ ] API endpoints are behind a reverse proxy with WAF
- [ ] Health check endpoints do not expose internal state
- [ ] CI runners are VNet-integrated or use service endpoints
- [ ] Private DNS zones are configured and linked

### Periodic Review

- **Monthly**: Review NSG flow logs for unexpected traffic patterns.
- **Quarterly**: Audit public-facing endpoints and their justification.
- **On change**: Any network configuration change requires PR review from
  **[CUSTOMIZE: security-lead or infra-lead]**.

---

## References

- `infrastructure/terraform/modules/postgres-flexible/` -- Private endpoint implementation
- `infrastructure/terraform/modules/key-vault/` -- Network rules implementation
- `infrastructure/terraform/modules/container-app-env/` -- VNet integration
- `infrastructure/security/encryption-requirements.md` -- TLS requirements complement network isolation
