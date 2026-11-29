# Preliminary provider recommendations

| Domain | Primary candidate and evidence | Fallback and approval gap |
| --- | --- | --- |
| Geography | GeoNames, Wikidata, Natural Earth (E01, E03, E04). Open data with distinct attribution and accuracy limits. | Own or licensed OSM geocoder where approved (E02, E06). ODbL review and hosted terms. |
| Climate | ERA5/ERA5-Land and Open-Meteo archive structure (E10, E12, X02, X04, X06, X08). | NASA POWER and national stations. Verify product license, station bias, archives and commercial tier quote. |
| Forecast | Open-Meteo documented service and sample schema (X01, X03, X05, X07). | National forecasts and officially issued warnings, OpenWeather or WeatherAPI. Commercial endpoint pricing, model vintage and fallback coverage outstanding. |
| Tourism season | JNTO, STB, Maldives ministry, ISPF for their scope (E17–E20). | UN Tourism and rights-cleared local series (E16). Reuse and seasonal local coverage outstanding. |
| Advisories | FCDO and US State (X11–X14, E21, E77). | Canada, Australia and local authority. Confirm archival rights, structured scope, expiry and issuer audience. |
| News | Official notices, USGS and GDACS (E28–E29). | GDELT discovery or licensed News API (E26–E27). Publisher and AI rights outstanding, especially snippets and archives. |
| Attractions | Open entities and official links (E02, E03, E60). | Restricted query-time commercial enrichment where approved, without canonical persistence. Verify freshness and rights for details and accessibility. |
| Airports/ground | OurAirports static candidate and official Narita/Kyoto/Changi/Visit Maldives/Tahiti references (X09–X10, E55–E60, E75). | OpenFlights and licensed agency feeds/GTFS. Corroborate airport identity, service scope and parking rights. Live flight and occupancy deferred. |
| Practical | Publisher links and issuer facts (E22, E45–E47). | Official local bodies and contracted Timatic later (E44). Require field-specific freshness, territory and rights. |
| Inference | Compare approved model versions using the public rate sources and synthetic tests (E51–E55, Q01–Q03). | Anthropic, Gemini, open-weight or managed options under equivalent retention and test gates. No provider selected. |
| Environment | Local warning authority and rights-reviewed notices for existing context. | Copernicus, OpenAQ and models for research. Advanced environmental capabilities retain their release boundaries. |

All new production sourcing requests need D04/D05, source registry approval and explicit owner authorization. Discard public Nominatim as a hosted production search dependency. Keep restricted providers isolated until the exact rights and commercial conditions are documented.
