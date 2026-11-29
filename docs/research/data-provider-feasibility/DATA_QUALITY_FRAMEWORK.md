# Data quality and acceptance framework

Proposed acceptance metrics for versioned samples. Authoritative NFR targets remain in force. The pilot captured schemas and examples, not production rates.

| Concern | Measurement | Candidate acceptance rule |
| --- | --- | --- |
| Required fields and unknown values | Valid non-null required values / applicable rows; count unknown by field and scope | Require 100% identity, source and validity metadata for published critical facts; report unknown rates separately. |
| Accuracy and geographic validity | Known-reference match, invalid coordinates / coordinate rows, distance by intended entity precision | Zero malformed published coordinates; coast/grid points must retain resolution and uncertainty. |
| Timeliness | Observations within issuer validity / applicable observations, reviewed and issued times separate | Expired critical facts never displayed as current. Escalate missing issue/validity metadata. |
| Units and time | Schema, conversion and localized date checks, including 24+ hour schedule and DST transitions | Strict parsing for required fields, preserve original unit and source time. |
| Provenance and rights | Source, version, field rights and attribution coverage / published facts | Require complete metadata before publishing. Unknown rights quarantined. |
| Duplicate and conflict | Duplicate identity rate, scoped disagreements / comparable records | No duplicate customer alert per event and subscription; retain independent conflicting issuers. |
| Provider/schema errors | Failed/total calls, schema-validation failures and fallback rates by provider | Alert on unexpected shape and on sustained errors; set numeric SLO after measurement. |
| Corrections | Time to suppress retracted information, event revision/citation recall | Quarantine affected responses and regenerate lawful derivatives with current evidence. |

Use synthetic edge cases for missing/null vs valid zero, range errors, coastal snapping, mixed locales, stale/withdrawn authority, privacy leaks, provenance loss, schema drift and rights termination. Require sample sets split by market, source, geography and critical field before claiming coverage.
