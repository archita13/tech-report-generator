# run_pipeline.py

import asyncio
from sequential_agents import run_pipeline

# Simulated raw engineering data — in production this comes from
# your metrics system, GitHub API, Jira, PagerDuty, etc.
RAW_DATA = """
=== METRICS SNAPSHOT (week of 2025-11-01) ===

payments-api:
  error_rate: 8.7% (up from 0.3% last week)
  p99_latency: 1840ms (SLO: 500ms)
  deploys: v2.3.1 deployed Mon 04:04 UTC — correlated with spike

auth-service:
  error_rate: 0.3% (stable)
  p99_latency: 45ms
  deploys: none this week

orders-api:
  error_rate: 12.1% (NEW — started Mon 04:22)
  p99_latency: 2200ms
  deploys: v1.8.4 deployed Mon 03:52

=== INCIDENTS ===

INC-20251101-001 | P1 | Duration: 47min
  Affected: payments-api, orders-api
  Root cause: N+1 query in v2.3.1 exhausted postgres connection pool
  Resolution: Rolled back both services to previous versions
  Customer impact: ~3,200 failed transactions

INC-20251028-003 | P2 | Duration: 12min
  Affected: auth-service
  Root cause: Redis cache eviction under high load
  Resolution: Increased Redis memory allocation

=== GITHUB (last 7 days) ===
  PRs merged: 23
  PRs with no tests: 4 (payments-api: 3, orders-api: 1)
  Code coverage: payments-api 61% (down from 74%), orders-api 58%
"""



def main():
    result = asyncio.run(run_pipeline(RAW_DATA))
    print("\n" + "="*60)
    print(result["report"])

if __name__ == "__main__":
    main()