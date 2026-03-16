# Anti-Pattern: Generic Actor Attribution

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Avoid Generic Actor Attribution                    |
| **Owner**      | Security Lead                                      |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documents the anti-pattern of recording "system", a service name, or a generic placeholder as the actor in audit log entries, explains why it renders audit trails unusable, and provides the correct approach of threading the authenticated user identity through the call chain. |

---

## What It Looks Like

Audit log entries record a generic actor instead of the actual user who performed the action:

```python
# ANTI-PATTERN: generic actor attribution
def update_subscription(subscription_id: int, new_plan: str):
    # ... business logic ...
    audit_log.record(
        action="UPDATE",
        resource_type="subscription",
        resource_id=subscription_id,
        actor_id="system",           # Who is "system"? Nobody knows.
        outcome="SUCCESS",
    )
```

Or using the service name:

```python
audit_log.record(
    action="DELETE",
    resource_type="user_data",
    resource_id=user_id,
    actor_id="billing-service",      # A service is not a person.
    outcome="SUCCESS",
)
```

Or a hardcoded placeholder:

```python
audit_log.record(
    action="EXPORT",
    resource_type="report",
    resource_id=report_id,
    actor_id="admin",                # Which admin? When?
    outcome="SUCCESS",
)
```

### Resulting Audit Data

```json
{"audit_id": "evt-001", "actor_id": "system",          "action": "UPDATE", "resource": "subscription/42"}
{"audit_id": "evt-002", "actor_id": "billing-service",  "action": "DELETE", "resource": "user_data/789"}
{"audit_id": "evt-003", "actor_id": "system",          "action": "EXPORT", "resource": "report/15"}
{"audit_id": "evt-004", "actor_id": "admin",           "action": "UPDATE", "resource": "config/auth"}
```

An investigator reviewing this data cannot determine which human being performed any of these actions.

---

## Why It Happens

1. **No user context available** -- The function performing the audited action does not receive the authenticated user identity as a parameter. The developer uses a placeholder because the user ID is not accessible at the point where the audit entry is created.
2. **Service-to-service calls lose context** -- An API request arrives with user authentication, but when the service makes an internal call to another service (or to a background job), the user identity is not propagated. The receiving service knows only the calling service's identity.
3. **Background jobs lack user context** -- A scheduled job or queue consumer processes work that was originally initiated by a user, but the job was enqueued without the user's identity. At execution time, the only available identity is the service account.
4. **Convenience and speed** -- Passing the user identity through every function in the call chain requires parameter plumbing. Developers take the shortcut of hardcoding a generic actor.
5. **"It's automated, so it's system"** -- Developers equate "triggered by automation" with "no human actor." But many automated actions are initiated by humans (a user clicks "export," which triggers an async job).

---

## Why It Matters

### Compliance Failure

SOC 2, HIPAA, PCI DSS, and GDPR all require audit trails that attribute actions to specific individuals. Generic actor attribution fails audit controls:

- **SOC 2 CC7.2** -- Monitoring of system components includes identification of the individual performing the action.
- **HIPAA 164.312(b)** -- Audit controls must record the user identity for each access to electronic protected health information.
- **GDPR Article 5(2)** -- The controller must be able to demonstrate compliance, which requires knowing who accessed or modified personal data.

### Incident Investigation Failure

When a security incident occurs (unauthorized data access, privilege escalation, data deletion), the incident response team needs to answer "who did this?" If the audit trail says "system," the investigation is blocked. The team cannot:

- Determine whether the action was authorized.
- Identify the compromised account.
- Scope the blast radius to the specific user's access.
- Provide forensic evidence for legal proceedings.

### Operational Accountability Failure

When a customer disputes a change ("I didn't cancel my subscription"), the support team cannot attribute the action to a specific user. Disputes become unresolvable.

---

## Detection

### Audit Log Query

Query the audit log for generic actor values:

```sql
SELECT actor_id, COUNT(*) as count
FROM audit_log
WHERE actor_id IN ('system', 'admin', 'service', 'unknown', 'anonymous', '')
   OR actor_id LIKE '%-service'
   OR actor_id LIKE '%-worker'
GROUP BY actor_id
ORDER BY count DESC;
```

If any of these queries return results for actions that should be user-initiated (not truly automated), the anti-pattern is present.

### Code Review

Search for hardcoded actor values in audit log calls:

```
grep -rn "actor_id.*=.*\"system\"" --include="*.py"
grep -rn "actor_id.*=.*\"admin\"" --include="*.py"
grep -rn "actor_id.*=.*\"service\"" --include="*.py"
grep -rn "actor_id.*=.*settings\.\(SERVICE_NAME\|APP_NAME\)" --include="*.py"
```

### CI Gate

Add a linting rule or custom check that flags any audit log call where `actor_id` is a string literal (not a variable derived from the request context):

```python
# Custom linter rule (pseudo-code)
def check_audit_actor_attribution(call_node):
    if call_node.function_name == "audit_log.record":
        actor_arg = call_node.get_keyword_arg("actor_id")
        if isinstance(actor_arg, StringLiteral):
            report_violation(
                "Audit actor_id must be derived from the authenticated user context, "
                "not a hardcoded string literal."
            )
```

---

## Fix: Thread Authenticated User Identity

### Step 1: Establish Request Context

At the authentication middleware layer, extract the authenticated user identity and store it in a request-scoped context:

```python
# middleware.py
from contextvars import ContextVar

current_user_id: ContextVar[str] = ContextVar("current_user_id", default="")

async def auth_middleware(request: Request, call_next):
    token = extract_token(request)
    user = validate_token(token)
    current_user_id.set(user.id)
    request.state.user = user
    response = await call_next(request)
    return response
```

### Step 2: Pass User Identity Through the Call Chain

Every function that performs an auditable action accepts the actor identity as an explicit parameter:

```python
# CORRECT: actor_id is passed explicitly
def update_subscription(subscription_id: int, new_plan: str, actor_id: str):
    # ... business logic ...
    audit_log.record(
        action="UPDATE",
        resource_type="subscription",
        resource_id=subscription_id,
        actor_id=actor_id,           # Real user identity
        outcome="SUCCESS",
    )
```

The API handler passes the authenticated user:

```python
@router.patch("/subscriptions/{subscription_id}")
async def update_subscription_endpoint(
    subscription_id: int,
    body: SubscriptionUpdate,
    user: AuthenticatedUser = Depends(get_current_user),
):
    result = subscription_service.update_subscription(
        subscription_id=subscription_id,
        new_plan=body.plan,
        actor_id=user.id,    # Authenticated user passed to service layer
    )
    return result
```

### Step 3: Propagate Through Async Boundaries

When an action is enqueued for background processing, include the originating user identity in the job payload:

```python
# Enqueue with user identity
await job_queue.enqueue(
    "export_report",
    payload={
        "report_id": report_id,
        "initiated_by": user.id,    # Preserve the user identity
    },
)

# Worker: use the preserved identity
async def handle_export_report(payload: dict):
    report_id = payload["report_id"]
    actor_id = payload["initiated_by"]  # User who initiated the action
    # ... perform export ...
    audit_log.record(
        action="EXPORT",
        resource_type="report",
        resource_id=report_id,
        actor_id=actor_id,              # Original user, not "worker" or "system"
        outcome="SUCCESS",
    )
```

### Step 4: Propagate Across Service Boundaries

When making service-to-service calls, propagate the user identity in a request header:

```python
# Calling service
response = await http_client.post(
    "https://billing-service/api/v1/invoices",
    json=invoice_data,
    headers={
        "Authorization": f"Bearer {service_token}",
        "X-On-Behalf-Of": user.id,     # Propagate user identity
    },
)

# Receiving service: extract the originating user
async def auth_middleware(request: Request, call_next):
    on_behalf_of = request.headers.get("X-On-Behalf-Of")
    if on_behalf_of and is_trusted_service(request):
        request.state.acting_user_id = on_behalf_of
    else:
        request.state.acting_user_id = request.state.authenticated_user.id
    ...
```

### Step 5: Handle Truly Automated Actions

For actions that are genuinely automated (not initiated by any human -- e.g., a TTL-based cleanup, a system health check), use a structured actor identifier that distinguishes the automation:

```python
audit_log.record(
    action="DELETE",
    resource_type="expired_session",
    resource_id=session_id,
    actor_id="automation:session-cleanup-job",  # Prefix identifies automation
    metadata={"trigger": "scheduled", "schedule": "0 */6 * * *"},
    outcome="SUCCESS",
)
```

The `automation:` prefix makes it clear this is intentionally automated, not a missing user identity.

---

## Test Requirements

1. **Verify actual user ID in audit** -- Authenticate as user `user-456`. Perform an auditable action (e.g., update a resource). Query the audit log. Verify the `actor_id` is `user-456`, not "system", not the service name.
2. **Async job preserves user identity** -- Authenticate as user `user-456`. Trigger an action that enqueues a background job. Wait for the job to complete. Query the audit log for the job's action. Verify the `actor_id` is `user-456`.
3. **Service-to-service propagation** -- Authenticate as user `user-456`. Trigger an action that calls another service. Verify the audit log in the downstream service shows `actor_id` as `user-456`.
4. **Reject generic actors in code** -- Run the CI linting rule. Verify that any audit log call with a hardcoded string literal for `actor_id` is flagged as a violation.
5. **Automation uses structured identifier** -- Trigger a truly automated action (scheduled cleanup). Verify the audit log shows `actor_id` starting with `automation:` and the `metadata` field indicates the automated trigger.
6. **No empty actors** -- Query the audit log for entries where `actor_id` is empty, null, or "unknown". Verify zero results.

---

## Related Documents

- [Audit Append-Only Pattern](../patterns/audit-append-only-pattern.md)
- [Security Gate Checklist](../../checklists/security-gate-checklist.md)
