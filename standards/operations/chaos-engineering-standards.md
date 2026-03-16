---
title: Chaos Engineering Standards
owner: "[CUSTOMIZE] SRE Lead / Platform Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: 1.0.0
last_updated: 2026-03-16
purpose: >
  Define when, how, and under what safety constraints chaos experiments and game
  days are conducted. If you have not deliberately failed a component, you do not
  know how it fails. Chaos engineering converts unknown failure modes into known,
  tested, and documented failure modes. This standard establishes the types of
  experiments, prerequisites, required experiment catalog, execution procedures,
  reporting requirements, and safety guardrails.
---

# Chaos Engineering Standards

> **Philosophy:** If you have not deliberately failed it, you do not know how it
> fails. Systems fail in production. The only question is whether you discover the
> failure mode in a controlled experiment or during a 3 AM incident. Chaos
> engineering is the practice of deliberately injecting failures to build confidence
> in the system's resilience.

---

## 1. When Chaos Engineering Is Required

Chaos engineering is not optional for critical systems. It is a scheduled,
recurring engineering activity.

### 1.1 Mandatory Triggers

| Trigger | Requirement |
|---|---|
| **SLO service before go-live** | Every service with a defined SLO must complete a game day before its first production deployment. The game day must cover at least the required experiment catalog (Section 5). |
| **Major architectural changes** | Any change to the database engine, message broker, cloud region, networking topology, or service mesh requires a game day before the change reaches production. |
| **Every 6 months** | Every SLO service must conduct a game day at least every 6 months, even if no architectural changes have occurred. Failure modes change as dependencies evolve. |
| **Post-incident catalog addition** | When an incident reveals a failure mode not in the experiment catalog, that failure mode is added to the catalog and a chaos experiment is designed and executed within 30 days. |

### 1.2 When Chaos Engineering Is Recommended (Not Mandatory)

| Scenario | Recommendation |
|---|---|
| New dependency added | Run the dependency failure experiment (Section 5.1) against the new dependency in staging. |
| Capacity planning | Run resource exhaustion experiments (Section 5.4) to validate auto-scaling behavior and understand degradation characteristics. |
| Disaster recovery validation | Run the database failure experiment (Section 5.2) and network partition experiment (Section 5.6) to validate DR procedures. |
| New team members | Include new engineers in game days as observers to accelerate their understanding of system failure modes. |

---

## 2. Types of Chaos Experiments

Chaos experiments are categorized by risk level and environment. Start with the
lowest risk and progress only when the team has demonstrated maturity.

### 2.1 Tabletop Exercise (Lowest Risk)

| Attribute | Value |
|---|---|
| **Environment** | Conference room / video call. No live systems are affected. |
| **Duration** | 90 minutes |
| **When to use** | First game day for a new service, new team, or high-risk/high-consequence service. When the team has never done chaos engineering. When the failure scenario involves data loss or financial impact that cannot be safely tested live. |
| **Format** | The game day commander presents a failure scenario. The team walks through their response: detection (how would we know?), diagnosis (what would we investigate?), mitigation (what would we do?), communication (who would we notify?), and recovery (how would we restore service?). |
| **Output** | Gap analysis: what detection is missing? What runbooks are incomplete? What procedures are unclear? |

### 2.2 Staging Chaos (Medium Risk)

| Attribute | Value |
|---|---|
| **Environment** | Staging environment with production-like configuration. No real user traffic. |
| **When to use** | After a tabletop exercise has been completed and gaps have been addressed. To validate new experiments before running them in production. To test auto-scaling, circuit breakers, and fallback behavior. |
| **Prerequisites** | Staging environment mirrors production architecture (same services, same dependencies, same configuration). Monitoring is in place. On-call is not required but recommended. |
| **Output** | Validated experiment procedures. Confirmed detection, mitigation, and recovery. Identified gaps for production experiments. |

### 2.3 Production Chaos (Highest Risk)

| Attribute | Value |
|---|---|
| **Environment** | Production. Real user traffic. |
| **When to use** | Mature teams only. After staging chaos has been completed for the same experiment. When production-specific behavior (real traffic patterns, real data, real dependencies) cannot be adequately simulated in staging. |
| **Prerequisites** | All pre-experiment requirements (Section 3) are met. Explicit written approval from `[CUSTOMIZE]` Engineering Manager or above. On-call is briefed. SLO service must have sufficient error budget remaining (>50%). |
| **Output** | Production-validated resilience. High confidence that the failure mode is handled correctly. |

---

## 3. Pre-Experiment Requirements

Every chaos experiment (except tabletop) must meet these requirements before
execution. These are non-negotiable.

### 3.1 Experiment Definition Document

Before any experiment runs, the following document must be written and reviewed:

```markdown
# Chaos Experiment: [Name]

## Hypothesis
[What do we believe will happen when we inject this failure?]
Example: "When the payment service's primary database becomes unavailable,
the service will failover to the read replica within 30 seconds, serving
read traffic normally and queuing write traffic for retry. No user-visible
errors will occur."

## Steady State Definition
[What does "normal" look like? Define the metrics and their expected ranges.]
- Availability: 99.9% (error rate < 0.1%)
- P99 latency: < 500ms
- Throughput: > 200 RPS
- Error rate: < 0.1%

## Failure Injection
[Exactly what failure will be injected and how.]
- Type: Database primary failure
- Method: Kill the primary database process / block network to primary
- Tool: [Chaos tool name, e.g., Litmus, Gremlin, custom script]
- Target: [Specific resource/instance]

## Blast Radius
[What is the maximum impact?]
- Affected services: [list]
- Affected users: [percentage or segment]
- Affected environments: [staging / production]
- Maximum data at risk: [none / describe]

## Abort Criteria
[Under what conditions do we immediately stop the experiment?]
- Error rate exceeds 5% for more than 60 seconds.
- P99 latency exceeds 2000ms for more than 60 seconds.
- Any data loss or corruption is detected.
- On-call or game day commander calls abort.

## Rollback Procedure
[How do we reverse the failure injection?]
1. [Step-by-step rollback]
2. [Verification that the system has recovered]
3. [Estimated rollback time]

## On-Call Briefing
- On-call engineer(s) briefed: [names]
- Briefing date/time: [date]
- On-call acknowledges experiment: [yes/no]
```

### 3.2 Approval Matrix

| Experiment Type | Required Approvals |
|---|---|
| **Tabletop** | Game day commander only. |
| **Staging** | Game day commander + engineering manager. |
| **Production (< 10% traffic)** | Game day commander + engineering manager + on-call engineer. |
| **Production (> 10% traffic)** | Game day commander + engineering manager + on-call engineer + `[CUSTOMIZE]` Director/VP. |

---

## 4. Execution Procedure

### 4.1 Roles

| Role | Responsibility | Required? |
|---|---|---|
| **Game Day Commander** | Runs the experiment. Makes go/no-go decisions. Calls abort if needed. Does NOT operate the system (they observe and direct). | Yes |
| **Operator** | Injects the failure and executes the rollback. Follows the commander's instructions. | Yes |
| **Observer(s)** | Monitors dashboards, logs, and alerts. Reports findings to the commander. | Yes (at least 1) |
| **Scribe** | Documents everything in real-time: timestamps, observations, decisions, actions, outcomes. | Yes |
| **On-Call Engineer** | Available to respond if the experiment causes an unintended incident. Must not be the game day commander or operator. | Required for production experiments. |

### 4.2 Execution Timeline

| Phase | Duration | Activities |
|---|---|---|
| **Pre-flight** | 15 minutes | 1. Confirm all participants are present. 2. Review the experiment document. 3. Verify steady state metrics are within normal ranges. 4. Confirm monitoring dashboards are visible to all participants. 5. Confirm rollback procedure is ready. 6. Commander gives "go" or "no-go." |
| **Injection** | Varies (defined in experiment) | 1. Operator injects the failure. 2. Commander announces the injection time. 3. Observers monitor metrics. 4. Scribe documents observations with timestamps. |
| **Observation** | Equal to injection duration (minimum 15 minutes) | 1. Monitor system behavior. 2. Verify or refute the hypothesis. 3. Note any unexpected behaviors. 4. Commander decides to extend, maintain, or abort. |
| **Rollback** | Varies (defined in experiment) | 1. Operator reverses the failure injection. 2. Observers confirm metrics return to steady state. 3. Commander confirms rollback is complete. |
| **Post-flight** | 15 minutes | 1. Quick debrief: did the hypothesis hold? 2. Identify immediate findings. 3. Scribe captures initial conclusions. 4. Schedule the written report (due in 48 hours). |

### 4.3 Timing Constraints

| Constraint | Rationale |
|---|---|
| **Business hours only** | `[CUSTOMIZE]` (e.g., Tuesday through Thursday, 10:00-14:00 in the primary timezone.) Ensures maximum staffing for observation and response. |
| **Maximum experiment duration: 4 hours** | Longer experiments create fatigue and increase the risk of missing critical observations. If an experiment needs more time, split it into multiple sessions. |
| **Equal observation period** | The observation period after injection must be at least as long as the injection period. If you inject a failure for 30 minutes, observe for at least 30 minutes after rollback to catch delayed effects. |
| **Never during peak hours** | `[CUSTOMIZE]` (Define peak hours for your service. Example: weekdays 09:00-11:00 and 13:00-15:00 for a B2B SaaS.) Production experiments must not run during peak traffic periods. |
| **Never within 72 hours of a major deployment** | A recent deployment introduces variables that confound the experiment results. Wait for the deployment to stabilize. |

---

## 5. Required Experiment Catalog

Every SLO service must have experiments defined and executed for each of the
following failure modes. This is the minimum catalog.

### 5.1 Dependency Failure

| Attribute | Value |
|---|---|
| **Scenario** | A downstream dependency (API, database, cache, message broker) becomes completely unavailable. |
| **Injection Method** | Block network access to the dependency (iptables, network policy, DNS blackhole). |
| **Expected Behavior** | Circuit breaker opens within the configured threshold. Fallback behavior activates (cached data, default response, queued retry, graceful degradation). Error rate stays within SLO. |
| **Verify** | Circuit breaker state transitions, fallback response correctness, retry queue behavior, user-facing error messages (should not expose internal details), monitoring alerts fire. |

### 5.2 Database Failure

| Attribute | Value |
|---|---|
| **Scenario** | The primary database becomes unavailable (process crash, network partition, storage failure). |
| **Injection Method** | Kill the database process, block network to primary, or (in staging) delete the primary instance. |
| **Expected Behavior** | Automatic failover to replica within the configured timeout. Read traffic continues. Write traffic is queued or retried. Application reconnects without manual intervention. No data loss. |
| **Verify** | Failover time, data consistency post-failover, application reconnection, write durability (no lost writes), monitoring alerts fire, runbook is accurate. |

### 5.3 Slow Dependency

| Attribute | Value |
|---|---|
| **Scenario** | A downstream dependency responds but with significantly increased latency (e.g., 10x normal). |
| **Injection Method** | Inject latency using a proxy (Envoy fault injection, Toxiproxy, Gremlin latency attack). |
| **Expected Behavior** | Timeouts fire at the configured threshold. The service does not propagate the latency to its own consumers (no cascading slowdowns). Circuit breaker opens if the dependency stays slow beyond the threshold. |
| **Verify** | Timeout behavior, cascading latency (should NOT happen), circuit breaker activation, thread/connection pool exhaustion (should NOT happen), user-facing latency impact. |

### 5.4 Resource Exhaustion

| Attribute | Value |
|---|---|
| **Scenario** | CPU, memory, disk, or network bandwidth is exhausted on the service's compute instances. |
| **Injection Method** | Stress tool (stress-ng, CPU/memory hog process), fill disk, saturate network. |
| **Expected Behavior** | Auto-scaling triggers (if configured). Health checks fail and unhealthy instances are removed from the load balancer. New instances are provisioned. Service degrades gracefully rather than crashing catastrophically. OOM killer behavior is understood. |
| **Verify** | Auto-scaling speed and correctness, health check behavior, load balancer draining, OOM killer behavior, disk full behavior (does the application handle ENOSPC?), monitoring alerts fire. |

### 5.5 Single Instance Failure

| Attribute | Value |
|---|---|
| **Scenario** | A single instance of the service terminates unexpectedly. |
| **Injection Method** | Kill the process, terminate the container/VM, or drain the Kubernetes node. |
| **Expected Behavior** | Load balancer routes traffic to remaining instances. No user-visible errors (assuming >1 instance). Replacement instance is provisioned automatically. Service recovers to full capacity. |
| **Verify** | Load balancer failover time, zero user-visible errors (or within SLO), replacement instance startup time, no split-brain or state inconsistency. |

### 5.6 Network Partition

| Attribute | Value |
|---|---|
| **Scenario** | Network connectivity between the service and one or more of its dependencies is severed (partial partition) or between availability zones/regions (zone partition). |
| **Injection Method** | iptables rules, network policy changes, or DNS manipulation to simulate partition. |
| **Expected Behavior** | The service detects the partition (health checks, connection errors). Circuit breakers open for affected dependencies. The service operates in a degraded mode serving requests it can fulfill without the partitioned dependency. No data inconsistency. |
| **Verify** | Partition detection time, degraded mode behavior, data consistency after partition heals, split-brain prevention (if applicable), monitoring alerts fire. |

---

## 6. Post-Game-Day Reporting

### 6.1 Written Report (Due Within 48 Hours)

Every game day produces a written report. The report is stored alongside the
service's operational documentation and linked from the SLO document.

```markdown
# Game Day Report: [Service Name] - [Date]

## Summary
| Field | Value |
|---|---|
| Service | [Service name] |
| Date | [Date] |
| Type | Tabletop / Staging / Production |
| Commander | [Name] |
| Duration | [Total duration] |
| Experiments Executed | [Count] |
| Hypothesis Confirmed | [Count] / [Total] |
| Gaps Identified | [Count] |

## Experiment Results

### Experiment 1: [Name]
- **Hypothesis:** [What we expected]
- **Result:** Confirmed / Partially Confirmed / Refuted
- **Observations:** [What actually happened, with timestamps]
- **Unexpected Behaviors:** [Anything not predicted by the hypothesis]
- **Metrics:**
  - Error rate during experiment: [value]
  - P99 latency during experiment: [value]
  - Recovery time: [value]

### Experiment 2: [Name]
[Repeat for each experiment]

## Gaps Identified
| Gap ID | Description | Severity | Owner | Due Date |
|---|---|---|---|---|
| GAP-001 | [Description of the gap] | Medium | [Name] | [Date] |

## Action Items
| Action | Owner | Due Date | Status |
|---|---|---|---|
| [Action description] | [Name] | [Date] | Open |

## Catalog Updates
- [ ] New experiments added to catalog: [list]
- [ ] Existing experiments updated: [list]
- [ ] Runbooks updated: [list]

## Next Game Day
- Scheduled: [Date]
- Focus areas: [What to test next]
```

### 6.2 Gap Severity

Gaps identified during game days are filed as bugs with the following severity mapping:

| Gap Type | Severity | SLA |
|---|---|---|
| **Hypothesis refuted (expected resilience did not occur)** | Medium (at minimum) | Fixed within 30 days. Blocking for production chaos if found in staging. |
| **Detection gap (failure occurred but alerts did not fire)** | Medium | Fixed within 30 days. |
| **Runbook gap (runbook is missing, inaccurate, or incomplete)** | Medium | Updated within 14 days. |
| **Data inconsistency (data corruption or loss observed)** | Critical | Fixed immediately. Service architecture review triggered. |
| **Cascading failure (failure propagated beyond blast radius)** | High | Fixed within 14 days. |

### 6.3 Catalog and Runbook Updates

After every game day:

1. **Catalog updated:** New failure modes discovered during the game day are added to the experiment catalog. Existing experiments are updated if the injection method or expected behavior changed.
2. **Runbooks updated:** Runbooks are updated to reflect lessons learned. New runbooks are created for failure modes that did not have one.
3. **Monitoring updated:** Missing alerts or dashboards identified during the game day are created.

---

## 7. Experiment Catalog Format

Every experiment in the catalog follows this format and is stored in version
control alongside the service's operational documentation.

```yaml
# [CUSTOMIZE] Store in: /services/{service-name}/chaos-catalog.yaml
experiments:
  - name: "dependency-failure-payment-gateway"
    description: "Simulate complete unavailability of the payment gateway API."
    category: "dependency-failure"              # From Section 5 categories
    service: "checkout-service"
    target: "payment-gateway"
    injection:
      method: "network-block"
      tool: "litmus"                            # [CUSTOMIZE] Your chaos tool
      duration: "15m"
      parameters:
        target_host: "payment-gateway.internal"
        target_port: 443
    steady_state:
      - metric: "checkout_error_rate"
        operator: "<"
        value: 0.1
      - metric: "checkout_p99_latency_ms"
        operator: "<"
        value: 500
    abort_criteria:
      - metric: "checkout_error_rate"
        operator: ">"
        value: 5.0
        duration: "60s"
      - metric: "data_loss_indicator"
        operator: ">"
        value: 0
    expected_behavior: |
      Circuit breaker opens within 10 seconds. Checkout displays
      "Payment temporarily unavailable, please try again in a few minutes."
      No orders are lost; they are queued for retry.
    rollback:
      - "Remove network block rule."
      - "Verify payment gateway connectivity."
      - "Verify queued orders are processing."
    last_executed: "2026-02-15"
    last_result: "confirmed"
    owner: "checkout-team"
    runbook: "runbooks/payment-gateway-unavailable.md"
```

---

## 8. Safety Guardrails

These guardrails are absolute limits. They cannot be overridden by the game day
commander and require the specified approval to change.

### 8.1 Traffic and Blast Radius Limits

| Guardrail | Limit | Override Authority |
|---|---|---|
| **Maximum production traffic affected without approval** | 10% | `[CUSTOMIZE]` Director or VP Engineering can approve >10%. |
| **Manual abort mechanism** | Must be available at all times during the experiment. The operator must be able to reverse the injection within 60 seconds. | Cannot be overridden. |
| **Maximum concurrent experiments** | 1 per service. Never run multiple experiments on the same service simultaneously. | Cannot be overridden. |

### 8.2 Timing Restrictions

| Guardrail | Limit | Rationale |
|---|---|---|
| **Never during peak hours** | `[CUSTOMIZE]` (Define peak hours. Example: weekdays 09:00-11:00 and 13:00-15:00 for B2B SaaS, or Black Friday week for e-commerce.) | Peak hours maximize the user impact of any unintended consequences. |
| **Never within 72 hours of a major deployment** | Any deployment that touches the service under test or its critical dependencies. | Recent deployments introduce confounding variables and increase the risk of combined failures. |
| **Never during incident response** | If an active incident is in progress for any Tier 1 service, all production chaos experiments are suspended. | Adding deliberate failures during an active incident is reckless. |
| **Never during maintenance windows** | If a planned maintenance window is in progress. | Maintenance introduces its own failure risks. |

### 8.3 Excluded Injection Types

The following failure types must **never** be injected via automated chaos tooling
without explicit `[CUSTOMIZE]` VP Engineering or CTO approval for each individual
execution:

| Excluded Injection | Rationale | When Manual Approval Might Be Granted |
|---|---|---|
| **Financial transaction corruption** | Risk of real monetary loss or regulatory violation. | Staging only, with synthetic data, supervised by finance team representative. |
| **Data deletion or corruption** | Risk of irreversible data loss. | Staging only, with verified backup and restore tested first. |
| **Authentication/authorization bypass** | Risk of security breach or unauthorized access. | Staging only, in an isolated environment with no real user data. |
| **Encryption key deletion or rotation** | Risk of permanent data inaccessibility. | Staging only, with key backup verified. |
| **DNS poisoning or certificate manipulation** | Risk of man-in-the-middle exposure. | Staging only, isolated network. |

### 8.4 Automated Chaos Safety

If using automated/continuous chaos (e.g., scheduled Litmus experiments, Gremlin
scenarios):

| Requirement | Detail |
|---|---|
| **Steady state validation before injection** | Automated chaos must verify the system is in a healthy state before injecting failure. If the system is already degraded, the experiment must not run. |
| **Automatic abort** | If abort criteria are met, the tool must automatically reverse the injection. Human intervention should not be required for abort. |
| **Notification on start and completion** | Every automated experiment sends a notification to the engineering channel when it starts and when it completes (with pass/fail status). |
| **Audit trail** | Every automated experiment execution is logged with: timestamp, experiment name, injection parameters, duration, outcome, and any abort events. |
| **Kill switch** | A single kill switch must exist to disable all automated chaos experiments immediately. This is used during incidents, deployments, or when unexpected behavior is detected. |

---

## 9. Maturity Model

Use this maturity model to assess your team's chaos engineering readiness and plan
progression.

| Level | Name | Characteristics | Requirements to Advance |
|---|---|---|---|
| **Level 0** | None | No chaos engineering practice. Failure modes are discovered only in production incidents. | Read this standard. Schedule a tabletop exercise. |
| **Level 1** | Tabletop | Regular tabletop exercises. Failure scenarios are discussed but not injected. Gaps are identified and tracked. | Complete a tabletop for each required catalog experiment. Address >80% of identified gaps. |
| **Level 2** | Staging Chaos | Regular chaos experiments in staging. All required catalog experiments have been executed in staging. Runbooks are validated. | Execute each catalog experiment in staging with confirmed hypothesis. Demonstrate consistent recovery within SLO. |
| **Level 3** | Production Chaos | Periodic production chaos experiments (quarterly). Team has confidence in blast radius controls and abort procedures. | Execute production experiments for >50% of catalog. Zero unintended user impact from experiments. |
| **Level 4** | Continuous Chaos | Automated, continuous chaos experiments in production. Failures are injected routinely and the system recovers automatically. Game days focus on novel and compound failure scenarios. | Automated experiments running weekly with zero unintended impact for 6 months. |

---

## 10. Chaos Engineering Checklist

Before conducting a game day, confirm every item:

- [ ] Experiment definition document is written and reviewed (Section 3.1).
- [ ] Approvals are obtained per the approval matrix (Section 3.2).
- [ ] All roles are assigned: commander, operator, observer(s), scribe (Section 4.1).
- [ ] On-call is briefed (production experiments).
- [ ] Steady state metrics are verified as normal.
- [ ] Monitoring dashboards are visible to all participants.
- [ ] Rollback procedure is documented and tested.
- [ ] Abort criteria are defined and the abort mechanism is tested.
- [ ] Timing constraints are satisfied (business hours, not peak, not within 72h of deploy).
- [ ] Error budget is >50% (production experiments).
- [ ] Scribe is ready with the reporting template.
