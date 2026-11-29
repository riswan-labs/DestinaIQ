# Operating cost model

Run `python docs/research/data-provider-feasibility/research-scripts/cost_model.py` from the repository root. Output is compared byte-for-byte to [the scenario table](COST_SCENARIOS.tsv) by the verifier. Inputs are [workload and allowances](COST_ASSUMPTIONS.tsv), [usage profiles](USAGE_PROFILES.tsv) and [dated pricing](PRICING_SOURCES.tsv). The matrix has 100 combinations of five MAU levels, five coverage sizes and four profiles. Ten thousand destinations is a synthetic global proxy.

The cost vocabulary distinguishes sourced list prices, workload hypotheses, budget allowances and Unknown. Inference is billable input/output divided by 1,000,000 times official USD token rates. News uses a single commercial benchmark per tier with minimum capped/overage arithmetic assuming contract eligibility. Open-Meteo Professional permits a 5M monthly call budget and archive API, but the applicable fee is Unknown. Forecast, news and advisory calls scale with supported places. User views, optional lookups after cache, generated itineraries, shared briefs, private alert fan-out and measured costs have different drivers. Page transfer uses decimal GB. Shared-payload volume is a monthly traffic proxy and becomes a storage estimate only after multiplying by an approved retention period and accounting for compression and backups.

Compute, database, object storage, cache, queue, CDN, networking, observability, backups and secrets management appear as cloud-neutral infra allowances, not quotes. Support, email, notifications and payment fees are illustrative allowances. Candidate rates for geography/map services, paid POI, transit/routing, weather/archive, additional news rights, advisory review, and one-time setup stay explicitly unpriced. The displayed subtotal includes priced and estimated components and excludes the Unknown components. Total cost is always Unknown. Obtain volume-specific terms before selecting providers.

Reference case is base usage, 20 places. Costs in USD per month unless labeled. Per-trip subtotal allocates the whole modeled operation across active monitored trips, including costs unrelated to individual trips.

| MAU | AI | News benchmark | Infra allowance | Subtotal | Subtotal per MAU | Subtotal per monitored trip |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 1.40 | 449.00 | 131.60 | 591.60 | 5.9160 | 19.7201 |
| 1,000 | 3.11 | 449.00 | 147.80 | 695.94 | 0.6959 | 2.3198 |
| 10,000 | 20.22 | 449.00 | 309.80 | 1,739.30 | 0.1739 | 0.5798 |
| 100,000 | 191.34 | 449.00 | 1,929.80 | 12,172.94 | 0.1217 | 0.4058 |
| 1,000,000 | 1,902.46 | 449.00 | 18,129.80 | 116,509.26 | 0.1165 | 0.3884 |

Future destination Q&A and flight monitoring costs are separate. The illustrative 48 polls per monitored trip use two legs × 24 polls; fee depends on per-query, webhook/event, minimum and retention terms. Validate actual monitored windows and event duplication. No flight costs or future-Q&A costs appear in launch totals.
