# Ingestion and freshness

Use independent licensed source, normalized, canonical and derived layers. Track publisher release, source observed, validity, ingest and revised times. Cache keys include scope, rights class, source revision and time window. All cadences below are proposed; issuer validity controls safety. Actual provider quotas and storage rights constrain deployment.

| Category | Initial and incremental workload | Freshness and validation | Volume/cost basis |
| --- | --- | --- | --- |
| Geography | Versioned modest imports and delta/change sets | Monthly/edition, validate IDs, precision and aliases | Rows and supported footprints, not per user |
| Historical climate | Licensed bounded point/history batch, update on release | Maintain reference period and revision; QC gaps, units and land mask | Point × period × variables; weighting and backfill costs unknown |
| Forecast | Shared selected point/horizon, model-cycle refresh | Base four per day for estimates; use issued time and expiry for validity | 120 monthly point refreshes per supported place |
| Tourism and practical | Curate source manifests and file versions, detect updates | Monthly series and editor review; urgent issuer changes handled independently | Scope × months and manual review |
| Advisories and news | Prefer permitted feed/conditional pulls or webhooks, normalize event identities and correction/retraction | Separate issuer urgency from background discovery; base four advisory checks/day and hourly news window are workload proxies | 120/720 monthly checks per place before deduplication or provider weighting |
| POI/transport | Curated imports, rights-aware deltas and approved short lookup only | Weekly or change, verify service calendars, time zones and closures | Supported venue/agency counts; optional lookup cache misses |
| Shared briefs and critical alerts | Shared weekly summary per destination/time window, deterministic event relevance and private fan-out | Validate citations, suppress duplicates, opt-in, quiet hours and critical rules | 4.33 shared jobs per place; travel subscriptions drive delivery |
| Future flights | Contracted events preferred over bounded polling | Validate effective time and carrier identifiers; separate authorized later scope | Per-flight webhooks/polls separate from launch |

Raw data defaults to no persistence without permission. When authorized, choose bounded diagnostic retention within source rights; normalized facts retain their own allowed retention and valid time, so cold/history use cannot bypass terms. Maintain dataset and rights manifests, test shape/units/content hashing and queue outcomes. Separate event detection from alert delivery and monitoring. Record run-level failure, skipped scope, retry count and cost. See the [model](economics/COST_MODEL.md) for non-production resource assumptions.
