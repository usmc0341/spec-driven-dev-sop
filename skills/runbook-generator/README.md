# Runbook Generator

## When to Use

Use this skill before releasing features with observable failure modes or when release readiness requires runbooks. Any feature that has alerts, metrics, or known failure modes should have a corresponding runbook before it reaches production.

## What to Provide as Input

- **Feature name and description**: What the feature does and its key components.
- **Alert names and metric thresholds**: The specific alerts that fire and at what thresholds.
- **Known failure modes**: How the feature can fail and what symptoms are observable.
- **Tech stack**: What CLI tools and commands are available for triage (e.g., kubectl, aws cli, database clients).
- **Escalation contacts and on-call process**: Who to contact and how when triage steps are exhausted.

## How to Interpret Output

Follow the runbook sequentially during incidents. Triage steps are ordered from least to most invasive — start at the top and work down. Each step includes an executable command and expected output so you can determine whether the step reveals the issue or you should move to the next one.

## What to Do With Failures

If the generated commands are incorrect for your stack, update them and re-validate by running each command in a non-production environment. If failure modes are incomplete, add the missing modes and re-run the generator to produce additional triage sections.

## Common Edge Cases

- **Features with no alerts yet** need alert definitions before a runbook can be generated. Define the alerts and thresholds first, then generate the runbook.
- **Features with many failure modes** may produce long runbooks. Consider splitting into per-failure-mode runbooks if the triage paths diverge significantly.
- **Shared infrastructure features** may need runbooks that reference other teams' runbooks for downstream dependencies.
