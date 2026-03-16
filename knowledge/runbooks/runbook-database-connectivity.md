---
title: "Runbook: Database Connectivity Failure"
owner: "[CUSTOMIZE] SRE / Platform Engineering Lead"
author: "[CUSTOMIZE] Your Name"
status: Active
version: "1.0.0"
last_updated: "2026-03-16"
purpose: >
  Operational runbook for diagnosing and resolving database connectivity
  failures, including connection pool exhaustion, slow queries, replication lag,
  disk/CPU saturation, and connection leaks. Covers immediate mitigation
  (service restart, blocking query termination) and longer-term resolution
  (pool tuning, query optimization, leak fixes).
---

# Runbook: Database Connectivity Failure

> **Audience:** On-call engineers, incident commanders, DBA on-call.
> **Assumption:** You have terminal access, read access to the monitoring system,
> and `SELECT` access to the database. For kill operations, you need DBA
> approval or explicit incident commander authorization.

---

## 1. Trigger

This runbook applies when any of the following conditions are observed:

| Alert / Symptom | Threshold | Evaluation Window |
|-----------------|-----------|-------------------|
| `db-error-rate-high` | Database error rate exceeds 5% of queries | 5-minute rolling window |
| `db-connection-pool-exhausted` | Available connections < 5% of pool max OR connection wait time > 5 seconds | 2-minute rolling window |
| `db-slow-query-spike` | Queries exceeding [CUSTOMIZE: 2 second] threshold increase by 3x over baseline | 10-minute rolling window |
| `db-replication-lag-high` | Replication lag exceeds [CUSTOMIZE: 30 seconds] | 5-minute rolling window |
| `db-disk-usage-critical` | Disk usage > 85% on any database volume | Instantaneous |
| `db-cpu-saturation` | Database server CPU > 90% sustained | 5-minute rolling window |
| Manual report | Application logs show "connection refused", "too many connections", or "lock wait timeout" | N/A |

**Where to see the alert:**
- Database dashboard: [CUSTOMIZE] URL
- Alert channel: [CUSTOMIZE] #database-alerts or PagerDuty service name

**Typical severity:** SEV-1 if primary database is unreachable. SEV-2 if degraded (slow queries, pool pressure, replica issues).

---

## 2. Severity Classification

| Severity | Condition |
|----------|-----------|
| **SEV-1** | Primary database is unreachable by any application instance; all writes are failing; data loss is possible |
| **SEV-2** | Connection pool exhausted for one or more services; slow queries degrading user experience; replication lag causing stale reads |
| **SEV-3** | Intermittent connection errors; slow queries on non-critical paths; disk usage trending toward threshold but not yet critical |

---

## 3. Triage Steps

### Step 1: Determine the scope of the failure

**Goal:** Identify whether the database itself is down or if the issue is between the application and the database.

```bash
# [CUSTOMIZE] Check if the database is responding to connections
# For PostgreSQL:
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "SELECT 1;" --connect-timeout=5

# For MySQL:
mysql -h [DB_HOST] -u [READONLY_USER] -p[READONLY_PASSWORD] -e "SELECT 1;" --connect-timeout=5
```

**Signal:**
- Connection succeeds → Database is up. Issue is pool exhaustion, slow queries, or application-side. Continue to Step 2.
- Connection refused → Database process may be down. Check database host (Step 1b).
- Connection times out → Network issue or database overloaded. Check both (Step 1b and Step 4).

### Step 1b: Check database host health (only if connection failed)

```bash
# [CUSTOMIZE] Check database instance status
# For AWS RDS:
aws rds describe-db-instances --db-instance-identifier [INSTANCE_ID] --query 'DBInstances[0].{Status:DBInstanceStatus,Endpoint:Endpoint.Address,CPU:PerformanceInsightsEnabled}'

# For self-hosted: SSH to the database host
ssh [DB_HOST] "systemctl status postgresql"  # or mysql
```

**Signal:**
- RDS status is not "available" → AWS-side issue. Check AWS status page, wait for recovery, or failover to standby.
- Database service is stopped → Restart the service (requires DBA approval for production). Go to Section 5a.
- Host is unreachable → Infrastructure issue. Escalate to infrastructure team immediately.

### Step 2: Check connection pool status

**Goal:** Determine if the connection pool is exhausted and identify which services are consuming connections.

```bash
# [CUSTOMIZE] Check current connections on the database
# PostgreSQL:
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "
SELECT
  usename AS user,
  application_name AS app,
  client_addr AS client_ip,
  state,
  count(*) AS connection_count
FROM pg_stat_activity
GROUP BY usename, application_name, client_addr, state
ORDER BY connection_count DESC
LIMIT 20;"

# [CUSTOMIZE] Check max connections setting
# PostgreSQL:
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "SHOW max_connections;"

# [CUSTOMIZE] Check application-side pool metrics
curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_pool_active_connections{db='[DB_NAME]'}" | jq '.data.result[] | {service: .metric.service, active: .value[1]}'

curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_pool_waiting_threads{db='[DB_NAME]'}" | jq '.data.result[] | {service: .metric.service, waiting: .value[1]}'
```

**Signal:**
- Total connections near `max_connections` → Pool exhaustion. Go to Step 3 to find the cause, then Section 5b.
- One service holds disproportionately many connections → Possible connection leak in that service. Go to Section 5c.
- Connections are normal → Issue is not pool exhaustion. Go to Step 3.

### Step 3: Identify long-running and blocking queries

**Goal:** Find queries that are holding resources, blocking other queries, or consuming excessive CPU/IO.

```bash
# [CUSTOMIZE] Find long-running queries (> 30 seconds)
# PostgreSQL:
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "
SELECT
  pid,
  now() - pg_stat_activity.query_start AS duration,
  usename,
  application_name,
  client_addr,
  state,
  left(query, 200) AS query_preview
FROM pg_stat_activity
WHERE (now() - pg_stat_activity.query_start) > interval '30 seconds'
  AND state != 'idle'
ORDER BY duration DESC
LIMIT 10;"

# [CUSTOMIZE] Find blocking queries (queries waiting on locks)
# PostgreSQL:
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "
SELECT
  blocked_locks.pid AS blocked_pid,
  blocked_activity.usename AS blocked_user,
  left(blocked_activity.query, 100) AS blocked_query,
  blocking_locks.pid AS blocking_pid,
  blocking_activity.usename AS blocking_user,
  left(blocking_activity.query, 100) AS blocking_query,
  now() - blocked_activity.query_start AS blocked_duration
FROM pg_catalog.pg_locks blocked_locks
JOIN pg_catalog.pg_stat_activity blocked_activity ON blocked_activity.pid = blocked_locks.pid
JOIN pg_catalog.pg_locks blocking_locks
  ON blocking_locks.locktype = blocked_locks.locktype
  AND blocking_locks.database IS NOT DISTINCT FROM blocked_locks.database
  AND blocking_locks.relation IS NOT DISTINCT FROM blocked_locks.relation
  AND blocking_locks.page IS NOT DISTINCT FROM blocked_locks.page
  AND blocking_locks.tuple IS NOT DISTINCT FROM blocked_locks.tuple
  AND blocking_locks.virtualxid IS NOT DISTINCT FROM blocked_locks.virtualxid
  AND blocking_locks.transactionid IS NOT DISTINCT FROM blocked_locks.transactionid
  AND blocking_locks.classid IS NOT DISTINCT FROM blocked_locks.classid
  AND blocking_locks.objid IS NOT DISTINCT FROM blocked_locks.objid
  AND blocking_locks.objsubid IS NOT DISTINCT FROM blocked_locks.objsubid
  AND blocking_locks.pid != blocked_locks.pid
JOIN pg_catalog.pg_stat_activity blocking_activity ON blocking_activity.pid = blocking_locks.pid
WHERE NOT blocked_locks.granted
ORDER BY blocked_duration DESC
LIMIT 10;"
```

**Signal:**
- Long-running queries found → These may be the root cause. Go to Section 5d (kill with approval) or Section 5e (optimize).
- Blocking lock chains found → A single blocked query is cascading. Go to Section 5d to resolve the blocker.
- No long-running queries → Issue may be high volume of normal queries or infrastructure. Go to Step 4.

### Step 4: Check database host resources

**Goal:** Determine if the database server is resource-constrained.

```bash
# [CUSTOMIZE] Check CPU utilization
curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_cpu_utilization_percent{instance='[DB_INSTANCE]'}" | jq '.data.result[0].value[1]'

# [CUSTOMIZE] Check disk I/O
curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_disk_read_iops{instance='[DB_INSTANCE]'}" | jq '.data.result[0].value[1]'
curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_disk_write_iops{instance='[DB_INSTANCE]'}" | jq '.data.result[0].value[1]'

# [CUSTOMIZE] Check disk space
# For AWS RDS:
aws cloudwatch get-metric-statistics --namespace AWS/RDS --metric-name FreeStorageSpace --dimensions Name=DBInstanceIdentifier,Value=[INSTANCE_ID] --start-time "$(date -u -v-1H '+%Y-%m-%dT%H:%M:%SZ')" --end-time "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" --period 300 --statistics Average --output table

# [CUSTOMIZE] Check memory / buffer cache hit ratio
# PostgreSQL:
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "
SELECT
  sum(heap_blks_read) AS heap_read,
  sum(heap_blks_hit) AS heap_hit,
  round(sum(heap_blks_hit) / (sum(heap_blks_hit) + sum(heap_blks_read))::numeric, 4) AS cache_hit_ratio
FROM pg_statio_user_tables;"
```

**Signal:**
- CPU > 90% sustained → CPU saturation. Identify the offending queries (Step 3) or scale the instance.
- Disk IOPS at provisioned limit → I/O bottleneck. Scale IOPS or optimize queries causing full table scans.
- Free disk space < 15% → Disk pressure. Go to Section 5f.
- Cache hit ratio < 0.95 → Insufficient memory. Consider increasing instance size or optimizing queries.

### Step 5: Correlate with recent changes

```bash
# [CUSTOMIZE] Check for recent schema migrations
git log --oneline --since="4 hours ago" -- db/migrations/ migrations/

# [CUSTOMIZE] Check for recent application deployments
kubectl rollout history deployment/[SERVICE_NAME] -n [NAMESPACE] | tail -5

# [CUSTOMIZE] Check if a batch job or data migration is running
kubectl get jobs -n [NAMESPACE] --sort-by='.metadata.creationTimestamp' | tail -5
```

**Signal:**
- Recent migration added a large index or altered a hot table → Migration-related. May need to wait for completion or kill it (with DBA approval).
- Recent deployment changed query patterns → Deployment regression. Consider rollback.
- Batch job running → Batch job is consuming resources. Consider pausing it.

---

## 4. Escalation Path

| Condition | Escalation Target | How to Contact |
|-----------|-------------------|----------------|
| Primary database unreachable for > 5 minutes | DBA on-call + Incident Commander | [CUSTOMIZE] PagerDuty critical escalation |
| Need to kill queries on production database | DBA on-call (approval required) | [CUSTOMIZE] PagerDuty DBA escalation |
| Connection pool exhausted across all services | Incident Commander + all affected service owners | [CUSTOMIZE] PagerDuty escalation policy |
| Disk space < 5% | DBA on-call + Infrastructure team (immediate) | [CUSTOMIZE] PagerDuty critical escalation |
| Suspected data corruption | DBA on-call + Engineering Director + Security | [CUSTOMIZE] PagerDuty critical escalation. Begin data integrity verification. |
| Replication lag > 5 minutes and increasing | DBA on-call | [CUSTOMIZE] PagerDuty DBA escalation |

---

## 5. Resolution Steps

### 5a. Restart the Database Service

**When:** Database process is down (Step 1b confirmed).

**Approval required:** DBA on-call or Incident Commander.

1. For managed databases (RDS):
   ```bash
   # [CUSTOMIZE] Reboot the RDS instance
   aws rds reboot-db-instance --db-instance-identifier [INSTANCE_ID]
   ```
   Wait 5-10 minutes for the instance to become available.

2. For self-hosted:
   ```bash
   # [CUSTOMIZE] Restart the database service
   ssh [DB_HOST] "sudo systemctl restart postgresql"
   ```

3. Verify connectivity (Section 6).

### 5b. Restart the Application Service (Pool Exhaustion)

**When:** Connection pool is exhausted but the database itself is healthy.

This is a temporary fix. It releases all connections and allows the pool to rebuild cleanly.

1. Perform a rolling restart of the affected service:
   ```bash
   # [CUSTOMIZE] Rolling restart
   kubectl rollout restart deployment/[SERVICE_NAME] -n [NAMESPACE]
   kubectl rollout status deployment/[SERVICE_NAME] -n [NAMESPACE] --timeout=300s
   ```

2. Monitor pool metrics for the next 15 minutes:
   ```bash
   # [CUSTOMIZE] Watch pool utilization
   watch -n 10 'curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_pool_active_connections{db=~\"[DB_NAME]\",service=\"[SERVICE_NAME]\"}" | jq ".data.result[0].value[1]"'
   ```

3. If the pool exhausts again within 30 minutes, the issue is a connection leak. Go to Section 5c.

### 5c. Diagnose and Fix Connection Leak

**When:** Pool exhaustion recurs after restart, or one service holds disproportionately many connections.

1. Identify the leaking service and correlate with deployment history:
   ```bash
   # [CUSTOMIZE] Check which service has the most connections
   PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "
   SELECT application_name, state, count(*)
   FROM pg_stat_activity
   WHERE application_name != ''
   GROUP BY application_name, state
   ORDER BY count DESC;"
   ```

2. Check for connections in `idle` state (these are likely leaked — acquired but not returned):
   ```bash
   # [CUSTOMIZE] Find idle connections with their age
   PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "
   SELECT
     pid,
     application_name,
     state,
     now() - state_change AS idle_duration,
     left(query, 100) AS last_query
   FROM pg_stat_activity
   WHERE state = 'idle'
     AND (now() - state_change) > interval '5 minutes'
   ORDER BY idle_duration DESC
   LIMIT 20;"
   ```

3. **Immediate mitigation:** Set an idle connection timeout on the database side:
   ```sql
   -- [CUSTOMIZE] PostgreSQL: terminate connections idle for > 10 minutes
   -- Requires superuser. Get DBA approval.
   ALTER SYSTEM SET idle_in_transaction_session_timeout = '600000';  -- 10 minutes in ms
   SELECT pg_reload_conf();
   ```

4. **Application fix (follow-up ticket):**
   - Review the service code for missing `connection.close()` or `connection.release()` calls.
   - Ensure all database operations use a `try/finally` or context manager pattern.
   - Add connection pool monitoring with alerts for idle connection count.

5. **Pool tuning (follow-up ticket):**
   - Set `maxLifetime` to force connection recycling (e.g., 30 minutes).
   - Set `idleTimeout` to release unused connections (e.g., 10 minutes).
   - Set `leakDetectionThreshold` if the pool library supports it (e.g., HikariCP).

### 5d. Kill Blocking Queries

**When:** Long-running or blocking queries are identified (Step 3).

**Approval required:** DBA on-call or Incident Commander. Document which PIDs you killed and why.

1. First, attempt a graceful cancellation:
   ```sql
   -- [CUSTOMIZE] PostgreSQL: cancel the query (allows the connection to remain)
   SELECT pg_cancel_backend([PID]);
   ```

2. If cancellation does not work within 30 seconds, force-terminate:
   ```sql
   -- [CUSTOMIZE] PostgreSQL: terminate the connection entirely
   -- WARNING: This will roll back the in-progress transaction.
   SELECT pg_terminate_backend([PID]);
   ```

3. For MySQL:
   ```sql
   -- [CUSTOMIZE] MySQL: kill the query
   KILL QUERY [PROCESS_ID];

   -- If that doesn't work, kill the connection
   KILL [PROCESS_ID];
   ```

4. Document what you killed:
   ```
   KILLED QUERY — [DB_NAME]
   PID: [PID]
   Duration: [how long it was running]
   Query: [first 200 chars]
   Reason: [blocking N other queries / consuming all CPU / holding exclusive lock]
   Approval: [who approved]
   ```

5. Monitor for the query to reappear. If it does, the application is re-issuing it. Roll back the deployment or disable the feature.

### 5e. Query Optimization (Follow-Up)

**When:** Slow queries identified but not blocking. This is a follow-up action, not an immediate mitigation.

1. Capture the query execution plan:
   ```sql
   -- [CUSTOMIZE] PostgreSQL:
   EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) [THE_SLOW_QUERY];
   ```

2. Common fixes:
   - **Missing index:** Add an index on the columns used in `WHERE`, `JOIN`, and `ORDER BY` clauses.
   - **Full table scan:** Add a `LIMIT` or additional `WHERE` conditions.
   - **N+1 queries:** Refactor to use `JOIN` or batch loading.
   - **Large result sets:** Add pagination or streaming.
   - **Stale statistics:** Run `ANALYZE [TABLE_NAME];` to update query planner statistics.

3. File a ticket with the query, the `EXPLAIN` output, and the proposed fix.

### 5f. Disk Space Emergency

**When:** Disk usage > 85% (Step 4).

1. Identify the largest consumers:
   ```sql
   -- [CUSTOMIZE] PostgreSQL: find the largest tables
   SELECT
     schemaname || '.' || tablename AS table,
     pg_size_pretty(pg_total_relation_size(schemaname || '.' || tablename)) AS total_size
   FROM pg_tables
   WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
   ORDER BY pg_total_relation_size(schemaname || '.' || tablename) DESC
   LIMIT 10;
   ```

2. Check for bloat (dead tuples not yet vacuumed):
   ```sql
   -- [CUSTOMIZE] PostgreSQL: check tables needing vacuum
   SELECT
     schemaname || '.' || relname AS table,
     n_dead_tup,
     n_live_tup,
     round(n_dead_tup::numeric / greatest(n_live_tup, 1), 4) AS dead_ratio,
     last_autovacuum
   FROM pg_stat_user_tables
   WHERE n_dead_tup > 10000
   ORDER BY n_dead_tup DESC
   LIMIT 10;
   ```

3. **Immediate actions:**
   - Run `VACUUM` on bloated tables (does not require downtime):
     ```sql
     VACUUM VERBOSE [TABLE_NAME];
     ```
   - Truncate or archive old data from known-purgeable tables (requires DBA approval):
     ```sql
     -- [CUSTOMIZE] Example: archive logs older than 90 days
     DELETE FROM audit_logs WHERE created_at < NOW() - INTERVAL '90 days';
     VACUUM audit_logs;
     ```
   - Increase disk size (for RDS):
     ```bash
     # [CUSTOMIZE] This takes effect without downtime but may take time to apply
     aws rds modify-db-instance --db-instance-identifier [INSTANCE_ID] --allocated-storage [NEW_SIZE_GB] --apply-immediately
     ```

4. **Follow-up:** Implement automated data lifecycle policies and disk usage alerting at 70%.

---

## 6. Resolution Verification

Do not close the incident until all checks pass.

```bash
# [CUSTOMIZE] Verify database connectivity
PGPASSWORD=[READONLY_PASSWORD] psql -h [DB_HOST] -U [READONLY_USER] -d [DB_NAME] -c "SELECT 1;"

# [CUSTOMIZE] Verify error rate has returned to baseline
curl -s "https://[MONITORING_HOST]/api/v1/query?query=rate(db_query_errors_total{db='[DB_NAME]'}[5m])" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: baseline error rate]

# [CUSTOMIZE] Verify connection pool is healthy
curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_pool_utilization_percent{db='[DB_NAME]'}" | jq '.data.result[] | {service: .metric.service, utilization: .value[1]}'
# Expected: < 80% for all services

# [CUSTOMIZE] Verify query latency is normal
curl -s "https://[MONITORING_HOST]/api/v1/query?query=histogram_quantile(0.99, rate(db_query_duration_seconds_bucket{db='[DB_NAME]'}[5m]))" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: p99 query latency SLO]

# [CUSTOMIZE] Verify replication lag (if applicable)
curl -s "https://[MONITORING_HOST]/api/v1/query?query=db_replication_lag_seconds{instance='[REPLICA_INSTANCE]'}" | jq '.data.result[0].value[1]'
# Expected: < [CUSTOMIZE: replication lag threshold, e.g., 5 seconds]
```

**Manual verification:**

1. Confirm the user-facing application is working end-to-end.
2. Check application logs for the last 10 minutes — no database-related errors.
3. Monitor dashboards for 15 minutes after resolution.

**Sign-off checklist:**

- [ ] Database accepts connections
- [ ] Error rate below SLO threshold for 15 consecutive minutes
- [ ] Connection pool utilization below 80% for all services
- [ ] Query latency below SLO for 15 consecutive minutes
- [ ] No long-running queries (> 30 seconds) without known cause
- [ ] Replication lag within threshold (if applicable)
- [ ] Disk usage below 85% (if disk was the issue)
- [ ] Stakeholders notified of resolution
- [ ] Follow-up tickets filed for root cause fixes

---

## 7. Post-Incident

1. Create a post-incident review: [Post-Incident Template](../post-incident/post-incident-template.md)
2. Common follow-up actions to assign:
   - Connection leak fix in the offending service.
   - Pool configuration tuning across all services.
   - Query optimization for identified slow queries.
   - Missing index creation.
   - Data lifecycle policy for disk space management.
   - Autovacuum tuning if bloat was a factor.
3. Update this runbook with any new findings.

---

## Appendix: Connection Pool Tuning Reference

| Parameter | Recommended Starting Value | Purpose |
|-----------|---------------------------|---------|
| `maxPoolSize` | 10-20 per service instance | Maximum connections per instance |
| `minIdle` | 2-5 per service instance | Minimum warm connections |
| `maxLifetime` | 1800000 (30 min) | Force connection recycling |
| `idleTimeout` | 600000 (10 min) | Release unused connections |
| `connectionTimeout` | 10000 (10 sec) | Max wait time for a connection from the pool |
| `leakDetectionThreshold` | 60000 (60 sec) | Log warning if connection not returned within this time |

**Rule of thumb for total connections:**
```
max_connections (database) >= sum(maxPoolSize * instance_count for each service) + 20 (admin reserve)
```

---

## Revision History

| Date | Author | Change |
|------|--------|--------|
| [CUSTOMIZE] YYYY-MM-DD | [CUSTOMIZE] Name | Initial version |
