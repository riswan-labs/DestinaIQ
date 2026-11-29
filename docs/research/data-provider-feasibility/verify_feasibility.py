"""Verify the bounded CP-0.4 research package without remote access."""
import hashlib
import json
from datetime import datetime
from pathlib import Path
import re
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "research-scripts"))
from cost_model import read_table, render

EVIDENCE_CLASSES = {
    "Official technical or publisher reference", "Official licensing documentation",
    "Public API response verified", "Public dataset inspected", "Public dataset record inspected",
    "Public access restricted", "Vendor-advertised capability",
}
RIGHTS_CLASSES = {"Permitted", "Conditional", "Restricted", "Agreement required", "Unknown"}
MARKETS = {"Japan", "Singapore", "Maldives", "French Polynesia"}
PROTECTED = {
    "docs/product/DESIGN.md", "docs/product/REQUIREMENTS.md", "docs/product/LAUNCH_SCOPE.md",
    "docs/product/RELEASE_RECONCILIATION.md", "docs/product/RELEASE_STRATEGY.md",
    "docs/engineering/TRACEABILITY.md", "docs/engineering/CHECKPOINT_INVENTORY.tsv",
}
PACKAGE = "docs/research/data-provider-feasibility/"


def read(path):
    return path.read_text(encoding="utf-8")


def records(root, path, key):
    rows = read_table(root / path)
    assert rows and all(None not in row and all(row.values()) for row in rows), f"Incomplete {path}"
    indexed = {row[key]: row for row in rows}
    assert len(rows) == len(indexed), f"Duplicate {key}"
    return indexed


def refs(values):
    return set(values.split())


def https(value):
    url = urlparse(value)
    return url.scheme == "https" and bool(url.hostname) and not url.username


def verify(root=ROOT, repository=None):
    repository = repository or root.parents[2]
    checks = json.loads(read(root / "VERIFICATION_CHECKSUMS.json"))
    experiment_path = PACKAGE + "API_EXPERIMENTS.tsv"
    assert set(checks) == PROTECTED | {experiment_path}, "Incomplete verification checksum inventory"
    for path in PROTECTED:
        assert hashlib.sha256(read(repository / path).encode()).hexdigest() == checks[path], "Authoritative baseline differs"
    assert hashlib.sha256(read(root / "API_EXPERIMENTS.tsv").encode()).hexdigest() == checks[experiment_path], "Recorded experiment evidence differs"

    progress = read(repository / "docs/engineering/PROGRESS.md")
    assert "- Current checkpoint — CP-0.4\n- Current checkpoint status — In Progress" in progress, "Unauthorized checkpoint transition"
    assert all(f"- CP-0.{i} status — Accepted" in progress for i in (1, 2, 3))
    assert "- Application implementation — Not Started." in progress
    followup = read(root / "FOLLOW_UP.md")
    assert all(value in followup for value in ("D04", "D05", "CP-0.5", "CP-0.7", "CP-0.8", "D24"))

    providers = records(root, "PROVIDER_REGISTER.tsv", "provider_id")
    evidence = records(root, "EVIDENCE_REGISTER.tsv", "evidence_id")
    licenses = records(root, "LICENSING_REGISTER.tsv", "provider_id")
    datasets = records(root, "DATA_REQUIREMENTS.tsv", "dataset_id")
    experiments = records(root, "API_EXPERIMENTS.tsv", "experiment_id")
    markets = records(root, "GEOGRAPHIC_COVERAGE.tsv", "market")
    launch = records(root, "LAUNCH_CAPABILITY_COVERAGE.tsv", "launch_id")
    crosswalk = records(root, "REQUIREMENT_RELEASE_CROSSWALK.tsv", "fr_id")
    for keyset, pattern in [(providers, r"P\d{2}"), (evidence, r"E\d{2}"), (experiments, r"X\d{2}"), (datasets, r"DS\d{2}")]:
        assert all(re.fullmatch(pattern, key) for key in keyset), "Invalid register identifier"
    for row in evidence.values():
        assert row["provider_id"] in providers and https(row["url"]), "Invalid evidence origin"
        assert row["classification"] in EVIDENCE_CLASSES, "Unsupported evidence classification"
    rights_permissions = {"P03", "P04", "P34"}
    assert set(licenses) == set(providers), "Missing licensing evidence"
    for key, row in licenses.items():
        linked = evidence.get(row["evidence"], {})
        assert linked.get("provider_id") == key and linked.get("url") != "" and https(row["terms_or_reference_url"]), "Missing licensing evidence"
        assert row["commercial"] in RIGHTS_CLASSES, "Unsupported licensing classification"
        assert (row["commercial"] == "Permitted") == (key in rights_permissions), "Unsupported commercial permission"
        if row["commercial"] == "Permitted":
            assert linked["classification"] == "Official licensing documentation", "Missing licensing evidence"
        assert row["owner_approval"] == "Pending owner approval", "Unauthorized provider approval"
    assert licenses["P12"]["commercial"] == "Restricted", "Research weather terms must remain restricted"
    for key, row in providers.items():
        assert evidence.get(row["evidence"], {}).get("provider_id") == key, "Unlinked provider evidence"
        assert row["approval"] == "Production approval pending", "Unauthorized provider approval"
        if row["access"] in {"Public API response verified", "Public dataset inspected"}:
            assert any(ex["provider_id"] == key for ex in experiments.values()), "Fabricated API verification"

    api_evidence = set()
    for row in experiments.values():
        item = evidence.get(row["evidence_id"], {})
        assert https(row["request_url"]) and item.get("provider_id") == row["provider_id"]
        assert item.get("url") == row["request_url"] and row["http_status"] == "200", "Fabricated API verification"
        expected = "Public dataset inspected" if row["response_schema"].startswith("CSV ") else "Public API response verified"
        assert item.get("classification") == expected, "Fabricated API verification"
        api_evidence.add(row["evidence_id"])
        assert datetime.fromisoformat(row["requested_at_utc"].replace("Z", "+00:00")).utcoffset() is not None
        assert int(row["elapsed_ms"]) >= 0
    assert api_evidence == {k for k, v in evidence.items() if v["classification"] in {"Public API response verified", "Public dataset inspected"}}, "Fabricated API verification"
    assert set(markets) == MARKETS
    place_names = {"Japan": "Tokyo", "Singapore": "Singapore", "Maldives": "Male", "French Polynesia": "Bora Bora"}
    for market, row in markets.items():
        ex = refs(row["experiment_refs"])
        assert ex <= experiments.keys() and refs(row["document_refs"]) <= evidence.keys(), "Unsupported geographic coverage"
        local = {experiments[x]["dataset"] for x in ex if experiments[x]["destination"] == place_names[market]}
        assert {"Forecast", "Archive"} <= local, "Unsupported geographic coverage"
        assert any(experiments[x]["destination"] == market and experiments[x]["provider_id"] == "P22" for x in ex), "Unsupported geographic coverage"
        assert all(experiments[x]["destination"] in {place_names[market], market, "All four cohort codes"} for x in ex), "Unsupported geographic coverage"

    product = repository / "docs/product"
    sections = re.split(r"^## (FR-\d{3})\n", read(product / "REQUIREMENTS.md"), flags=re.M)[1:]
    expected_release = {key: re.search(r"Target release and gate — \[Gate (V\d[.]\d)\]", body)[1]
                        for key, body in zip(sections[::2], sections[1::2])}
    assert set(crosswalk) == set(expected_release) and len(crosswalk) == 80
    assert {k: row["authoritative_release"] for k, row in crosswalk.items()} == expected_release
    fr_refs = {key: set() for key in crosswalk}
    nfr_refs = set()
    for key, row in datasets.items():
        assert refs(row["providers"]) <= providers.keys() | {"Internal"}
        for fr in refs(row["fr_ids"]):
            assert fr in fr_refs, "Invalid FR mapping"
            fr_refs[fr].add(key)
        nfr_refs |= refs(row["nfr_ids"])
    assert all(ids and ids == refs(crosswalk[key]["dataset_ids"]) for key, ids in fr_refs.items()), "Incomplete FR mapping"
    assert nfr_refs == {f"NFR-{i:02}" for i in range(1, 15)}
    design = read(product / "DESIGN.md").split("## 12. Enhanced product domains")[1].split("## 13.")[0]
    domains = set(re.findall(r"^\| ((?:\w+ )+IQ) \|", design, re.M))
    assert len(domains) == 12 and {row["domain"] for row in datasets.values()} == domains
    assert set(launch) == set(re.findall(r"^## (L\d{2})$", read(product / "LAUNCH_SCOPE.md"), re.M)), "Missing launch capability mapping"
    for row in launch.values():
        assert refs(row["datasets"]) <= datasets.keys() and refs(row["datasets"]), "Missing launch capability mapping"
        assert refs(row["primary_candidate"]) | refs(row["fallback_candidate"]) <= providers.keys() | {"Internal"}
        assert row["confidence"] in {"Conditional", "Partial"}, "Unsupported launch approval"

    price = records(root, "economics/PRICING_SOURCES.tsv", "price_id")
    for row in price.values():
        assert row["provider_id"] in providers and https(row["source_url"]) and row["currency"] == "USD", "Invalid pricing source"
    assert all(price[key]["amount"] == "Unknown" for key in ("Q08", "Q09", "Q10", "Q11", "Q12")), "Unpriced input changed"
    assert all(price[key]["billing_unit"] == "million tokens" for key in ("Q01", "Q02", "Q03")), "Incorrect unit conversion"
    scenarios = read_table(root / "economics/COST_SCENARIOS.tsv")
    assert all(row["total_cost_usd"] == "Unknown" and row["future_flight_cost_excluded_usd"] == "Unknown"
               and row["unpriced_components"].strip() for row in scenarios), "Unknown cost treated as zero"
    assert render(root / "economics") == read(root / "economics/COST_SCENARIOS.tsv"), "Cost arithmetic or scenario reproduction differs"
    print(f"{len(providers)} candidates, {len(licenses)} rights records, {len(evidence)} evidence records, {len(experiments)} recorded requests")
    print(f"{len(datasets)} datasets, {len(crosswalk)} FRs, {len(nfr_refs)} NFRs, {len(domains)} domains, {len(launch)} launch capabilities, {len(markets)} markets")
    print(f"{len(scenarios)} reproducible scenarios; unknown costs and separate future workloads verified")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization.")
    verify()
