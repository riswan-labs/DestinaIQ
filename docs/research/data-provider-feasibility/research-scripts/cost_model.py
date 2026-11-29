"""Reproduce the research-only monthly sensitivity matrix. No network calls."""
import csv
from decimal import Decimal
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ECON = ROOT / "economics"
MILLION = Decimal(1_000_000)
AUDIENCES = (100, 1000, 10000, 100000, 1000000)
DESTINATIONS = (4, 20, 100, 1000, 10000)
UNPRICED = ("weather_archive", "gazetteer_maintenance", "publisher_rights", "poi", "routing", "maps_geocoding", "advisory_editorial", "implementation_setup")


def read_table(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file, delimiter="\t"))


def calculate(mau, places, profile, assumptions, prices):
    scale, cache, conversion, monitored_rate = map(Decimal, (profile[key] for key in
        ("usage_multiplier", "cache_hit", "paid_conversion", "monitored_trips_per_mau")))
    a = assumptions
    itinerary = Decimal(".4") * scale * mau
    # Public destination Q&A is a separately staged workload.
    future_questions = Decimal("1") * scale * mau
    trips = monitored_rate * mau
    briefs = a["weeks"] * places
    alerts = trips * a["alerts"]
    notifications = a["weeks"] * trips + alerts
    # Shared facts are refreshed irrespective of MAU. Cache only affects optional lookups.
    forecast = places * a["days"] * a["forecast_refresh"]
    news = places * a["days"] * a["news_refresh"]
    advisory = places * a["days"] * a["advisory_refresh"]
    lookups = mau * scale * (a["searches"] + a["poi_lookups"]) * (1-cache)
    page_gb = mau * a["views"] * scale * a["page_kb"] / MILLION
    shared_gb = (forecast + news + advisory) * a["payload_kb"] / MILLION
    itinerary_unit = (a["text_input"] * prices["Q01"] + a["text_output"] * prices["Q02"]) / MILLION
    brief_unit = (a["brief_input"] * prices["Q01"] + a["brief_output"] * prices["Q02"]) / MILLION
    interactive_ai = (itinerary + alerts * (1-a["summary_reuse"])) * itinerary_unit
    shared_ai = briefs * brief_unit + places * a["embed_tokens"] * prices["Q03"] / MILLION
    eval_ai = a["eval_tokens"] * (prices["Q01"] + prices["Q02"]) / MILLION
    ai = interactive_ai + shared_ai + eval_ai
    data = min(prices["Q04"] + max(0, news-250000) * prices["Q05"],
               prices["Q06"] + max(0, news-2000000) * prices["Q07"])
    infra = a["fixed_infra"] + places * a["per_destination_infra"] + mau * a["per_mau_infra"] * scale
    ops = notifications * a["delivery"] + mau * a["support"] * scale
    paying = conversion * mau
    # Illustrative mix across Trip Pass, Plus and Pro. Enterprise and native platform fees unpriced.
    realized_price = Decimal(".50") * Decimal("14.99") + Decimal(".40") * Decimal("14.99") + Decimal(".10") * Decimal("24.99")
    revenue = paying * realized_price
    payment = revenue * a["payment_pct"] + paying * a["payment_fixed"]
    variable = ai + data + infra - a["fixed_infra"] + ops + payment
    subtotal = variable + a["fixed_infra"]
    net_per_payer = realized_price * (1-a["payment_pct"]) - a["payment_fixed"]
    break_even = (subtotal-payment) / (mau*net_per_payer)
    cost_before_payment_per_mau = (subtotal-payment) / mau
    free_subsidy = (mau-paying) * cost_before_payment_per_mau
    return {
        "profile": profile["profile"], "mau": mau, "supported_destinations": places,
        "searches": mau * a["searches"] * scale, "comparisons": mau * a["compares"] * scale,
        "saved_trips": mau * a["saved_trips"] * scale, "monitored_trips": trips, "itineraries": itinerary,
        "brief_jobs": briefs, "alert_candidates": alerts, "notifications": notifications,
        "forecast_calls": forecast, "news_calls": news, "advisory_calls": advisory, "optional_lookups": lookups,
        "page_transfer_gb": page_gb, "shared_payload_gb_month": shared_gb,
        "interactive_ai_usd": interactive_ai, "shared_ai_usd": shared_ai, "evaluation_ai_usd": eval_ai,
        "batch_shared_ai_sensitivity_usd": shared_ai / 2, "ai_total_usd": ai,
        "priced_news_usd": data, "infra_allowance_usd": infra, "ops_allowance_usd": ops, "payment_allowance_usd": payment,
        "variable_subtotal_usd": variable, "monthly_subtotal_usd": subtotal, "revenue_usd": revenue,
        "contribution_ceiling_usd": revenue-variable, "monthly_headroom_ceiling_usd": revenue-subtotal,
        "free_tier_allocated_subsidy_usd": free_subsidy, "break_even_conversion_floor": break_even,
        "subtotal_per_mau_usd": subtotal/mau, "subtotal_per_paying_usd": subtotal/paying,
        "subtotal_per_destination_usd": subtotal/places, "fully_allocated_subtotal_per_monitored_trip_usd": subtotal/trips,
        "marginal_itinerary_ai_usd": itinerary_unit, "marginal_shared_brief_ai_usd": brief_unit,
        "future_flight_calls_excluded": trips*a["future_flights"]*a["future_polls"],
        "future_qa_cost_excluded_usd": future_questions*itinerary_unit, "future_flight_cost_excluded_usd": "Unknown",
        "unpriced_components": " ".join(UNPRICED), "total_cost_usd": "Unknown",
    }


def render(economics=ECON):
    assumptions = {row["parameter"]: Decimal(row["value"]) for row in read_table(economics / "COST_ASSUMPTIONS.tsv")}
    prices = {row["price_id"]: Decimal(row["amount"]) for row in read_table(economics / "PRICING_SOURCES.tsv")
              if row["amount"] != "Unknown"}
    profiles = read_table(economics / "USAGE_PROFILES.tsv")
    rows = [calculate(mau, places, profile, assumptions, prices)
            for profile in profiles for mau in AUDIENCES for places in DESTINATIONS]
    result = StringIO()
    writer = csv.DictWriter(result, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: f"{value:.6f}" if isinstance(value, Decimal) else value for key, value in row.items()})
    return result.getvalue()


if __name__ == "__main__":
    print(render(), end="")
