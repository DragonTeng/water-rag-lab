# Ops Runbook

## Service Health Checks

Core APIs should expose `/health` and `/ready` endpoints. During incident handling, check database connectivity, dependency latency, and recent deployment events first.

## Retry Rules

Transient downstream failures can be retried up to 3 times with exponential backoff. Do not retry client-side validation failures.

## Escalation Workflow

If an incident lasts longer than 20 minutes or affects a VIP customer, notify the on-call lead immediately and create a timeline record in the incident tracker.
