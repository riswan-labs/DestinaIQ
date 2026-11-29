# Cost controls

| Strategy | Benefit and complexity | Freshness and user impact | Rights and privacy / scope |
| --- | --- | --- | --- |
| Shared intelligence, climate precompute and cache-first reads | Amortize repeated reads; moderate invalidation | Version and expiry visible, quick reads | Rights-cleared shared facts only; FR-004, FR-021, FR-023 V1.0 |
| Incremental, conditional and hashed ingestion with event deduplication | Less egress and compute; moderate connector support | Webhook/conditional freshness can improve; preserve correction order | Hash no private raw content into shared indexes; FR-007, FR-024, FR-040 existing releases |
| Batch and geographic aggregation | Fewer calls; check weighted location billing | Use scope and confidence rather than broad extrapolation | Terms must permit batching. Do not coarsen safety polygons; NFR-04, NFR-13 |
| Adaptive refresh and circuit breakers | Reduce calls and retry storms | Critical freshness floors and stale suppression override budget optimization | Attributed last-known only where rights permit; NFR-03, NFR-04, NFR-10 |
| Deterministic transforms, model routing and permitted prompt/response cache | Lower tokens and variance; quality tests required | Faster routine output, preserve citations and confidence | Partition private requests and check inference terms; FR-016, NFR-05 |
| Token budgets, usage quotas, per-tenant metering and spend caps | Predictable budget; moderate policy and telemetry | Show users quotas; keep essential critical safety accessible | Aggregate or redact cost logs; NFR-01, NFR-13 V1.0 |
| Free-tier and destination expansion gates | Bound subsidy and shared indexed area | Show supported versus searchable distinction | Verify each market for rights, quality and deliverability; D03/D04/D05 remain open |
