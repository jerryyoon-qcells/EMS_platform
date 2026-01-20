# Feature Specification: Define the Twin Site Details API Endpoint

**Feature Branch**: `001-site-details-api`  
**Created**: January 20, 2026  
**Status**: In Clarification  
**Input**: User description: "Create an API endpoint that returns: Static site details and Last telemetry readings for each point associated with all devices in the site"

## Clarifications

### Session 2026-01-20

- Q: How should the endpoint handle missing or incomplete telemetry data? → A: Return HTTP 200 with all available data plus a status field for each telemetry point indicating data availability and freshness (Option C)
- Q: What is the acceptable response time for the API? → A: Under 5 seconds (Option B)
- Q: Should there be a maximum age threshold for telemetry data? → A: Only return readings from last 7 days (Option B)

## User Scenarios & Testing *(mandatory)*

<!--
  IMPORTANT: User stories should be PRIORITIZED as user journeys ordered by importance.
  Each user story/journey must be INDEPENDENTLY TESTABLE - meaning if you implement just ONE of them,
  you should still have a viable MVP (Minimum Viable Product) that delivers value.
  
  Assign priorities (P1, P2, P3, etc.) to each story, where P1 is the most critical.
  Think of each story as a standalone slice of functionality that can be:
  - Developed independently
  - Tested independently
  - Deployed independently
  - Demonstrated to users independently
-->

### User Story 1 - Retrieve Complete Twin Site Information (Priority: P1)

A digital twin platform user (e.g., facility manager, operations engineer) needs to retrieve comprehensive information about a specific site in a single API call. This includes static site configuration details and the most recent telemetry data for all monitored points across all devices at that site. This enables real-time dashboard displays, site overview pages, and status monitoring without multiple API round-trips.

**Why this priority**: This is the core functionality of the feature and provides foundational value. All other stories depend on this working correctly. Without this, the endpoint cannot function.

**Independent Test**: Can be fully tested by making a single API call to the endpoint with a valid site ID and verifying that the response contains both static site details and current telemetry readings, delivering immediate visibility into site status.

**Acceptance Scenarios**:

1. **Given** a site exists with multiple devices and telemetry points, **When** the client calls the Twin Site Details endpoint with the site ID, **Then** the response returns both static site configuration and the latest telemetry reading for each monitored point.
2. **Given** a site with active telemetry data, **When** the endpoint is called, **Then** the response includes device identifiers and point identifiers allowing the client to map readings to specific sensors.
3. **Given** a valid request, **When** the response is returned, **Then** the response structure is consistent and complete with no null or missing mandatory fields.

---

### User Story 2 - Handle Sites with Multiple Data Sources (Priority: P2)

The system aggregates data from multiple databases to compile site details and telemetry readings. A developer needs the endpoint to correctly query, aggregate, and format data from these distributed sources without requiring the client to understand the underlying data architecture.

**Why this priority**: This addresses the technical requirement for multi-database integration. It's essential for the feature to work in the production environment where data is spread across multiple systems.

**Independent Test**: Can be tested by calling the endpoint and verifying that telemetry data from all configured data sources is included in the response, confirming that no data sources are missed and all data is correctly aggregated.

**Acceptance Scenarios**:

1. **Given** telemetry data exists in multiple databases, **When** the endpoint aggregates the data, **Then** all data sources are queried and their results are included in the unified response.
2. **Given** conflicting or duplicate data from multiple sources, **When** aggregation occurs, **Then** the system applies consistent rules to resolve conflicts and avoid duplication (e.g., using the most recent timestamp).

---

### User Story 3 - Return Structured and Parseable Response (Priority: P2)

Clients need the response in a well-defined, structured format that is easy to parse and consume. The response should clearly separate static site information from dynamic telemetry data, with consistent naming conventions and data types.

**Why this priority**: While the data collection is critical, the response format is equally important for client integration. A well-structured response reduces integration effort and errors on the client side.

**Independent Test**: Can be tested by parsing the response against a schema definition and verifying that all fields conform to expected types, required fields are present, and the structure matches documentation.

**Acceptance Scenarios**:

1. **Given** a successful API call, **When** the response is returned, **Then** the response follows a consistent JSON schema with clearly separated sections for site details and telemetry data.
2. **Given** a valid response, **When** a client parses the response, **Then** all fields are correctly typed (strings, numbers, timestamps) and can be directly used without type conversion surprises.

---

### Edge Cases

- What happens when a site has no devices or no telemetry points configured?
- What happens when some devices in the site are offline or unavailable?
- How does the system handle when one data source is temporarily unavailable but others are reachable?
- What is returned when a site has no recent telemetry readings (data older than 7 days)?
- How does the system respond if the requested site ID does not exist?
- What is the expected behavior if one database query fails while others succeed?
- If a site exists but has no associated devices, the response includes the site details with an empty or omitted devices array and a status indicating "no devices found"

## Requirements *(mandatory)*

<!--
  ACTION REQUIRED: The content in this section represents placeholders.
  Fill them out with the right functional requirements.
-->

### Functional Requirements

- **FR-001**: System MUST expose an HTTP endpoint accessible via standard REST conventions that accepts a site identifier and returns site details
- **FR-002**: System MUST query and retrieve static site details from the primary data source (site configuration, metadata, location, name, etc.)
- **FR-003**: System MUST query and aggregate the last telemetry reading for each telemetry point associated with all devices in the specified site
- **FR-004**: System MUST correctly associate telemetry readings with their corresponding devices and points
- **FR-005**: System MUST compile and aggregate data from multiple databases into a single unified response
- **FR-006**: System MUST return aggregated data in a structured, well-defined JSON response format
- **FR-007**: System MUST include timestamps for telemetry readings to indicate when data was last recorded
- **FR-008**: System MUST handle missing or incomplete telemetry data by returning HTTP 200 with all available data plus a status field for each telemetry point indicating data availability and freshness
- **FR-009**: System MUST return appropriate error responses for invalid site IDs or sites that do not exist
- **FR-010**: System MUST complete the request and return a response within 5 seconds, aggregating data from multiple databases and formatting the unified response

### Response Structure

The endpoint returns a JSON response with the following top-level structure:

```json
{
  "meta": {
    "source": "string (data source identifier)",
    "generated_at": "ISO 8601 timestamp",
    "notes": "string (optional metadata or generation notes)"
  },
  "data": {
    "dataCenters": [
      {
        "id": "string (unique identifier)",
        "type": "ex:DataCenter",
        "name": "string",
        "description": "string",
        "itLoad": { /* IT Load entity with telemetry */ },
        "racks": [ /* Array of Rack entities with telemetry */ ],
        "powerSystem": { /* Power System entity with feeds, UPS, generators, batteries */ },
        "coolingSystem": { /* Cooling System entity with cooling units */ },
        "redundancy": { /* Redundancy groups and schemes */ }
      }
    ]
  }
}
```

**Key structural characteristics**:

- **Timestamps**: All telemetry data includes `timestamp` fields in ISO 8601 format (e.g., "2026-01-17T12:17:13-08:00")
- **Status fields**: Each major component includes a `status` field (e.g., "online", "standby", "running", "idle", "discharging") to indicate operational state
- **Hierarchical nesting**: Site contains systems (power, cooling), systems contain components (UPS, generators, cooling units), and each component carries its own telemetry
- **Telemetry completeness**: Components may have `null` or omitted telemetry fields when offline/standby to indicate data unavailability (in compliance with FR-008)
- **Redundancy metadata**: Each component may include `isPrimaryComponent` and `isRedundantComponent` booleans, plus `isRedundantFor` references for redundant devices



- **Data Center (Site)**: Represents a physical facility that houses IT equipment, power infrastructure, and cooling systems. Has static attributes (name, description, ID) and is associated with power systems, cooling systems, IT loads, racks, and redundancy groups.

- **Power System**: Aggregate power infrastructure including utility feeds, UPS modules, generators, and energy storage. Contains multiple power feeds, UPS units, and generators configured in redundancy patterns (N+1, 2N, etc.).

- **Cooling System**: Aggregate cooling infrastructure serving the data center, composed of multiple cooling units (CRAC/CRAH units, chillers). Organized with redundancy groups.

- **IT Load**: The collective IT equipment (servers, storage, network) consuming power. Has power consumption (kW), utilization percentage, and electrical parameters.

- **Power Feed**: An electrical input into the power system (utility or upstream source). Includes voltage, current, frequency, power factor, and real/reactive/apparent power metrics.

- **UPS (Uninterruptible Power Supply)**: Battery-backed unit providing conditioned power. Tracks input/output electrical parameters, battery state of charge, runtime, and operational mode (online, standby, eco_standby).

- **Generator**: On-site backup power generation. Tracks capacity, fuel level, operational status, runtime hours, maintenance dates, and thermal conditions.

- **Battery & Virtual Battery**: Electrochemical energy storage. Virtual Battery is a logical aggregation of multiple physical batteries with energy capacity, charge/discharge capability, state of charge, and associated value streams (peak shaving, demand response, frequency regulation).

- **Cooling Unit (CRAC/CRAH)**: Individual cooling device. Tracks supply/return temperatures, humidity, airflow (CFM), fan speed, valve position, and cooling load percentage.

- **Rack**: Physical equipment rack containing IT infrastructure. Tracks inlet temperature, relative humidity, airflow, and hotspot alerts.

- **Telemetry Reading**: Time-series data point for a monitored parameter. Includes timestamp (ISO 8601), numeric value, unit of measurement, and data availability status.

- **Redundancy Group**: Logical grouping of components (UPS, generators, cooling units) configured with a redundancy scheme (N+1, 2N). Tracks required capacity and redundant components.

- **Value Stream**: Monetization or operational service delivered by energy storage assets (e.g., peak shaving, demand response). Includes program details, operational settings, active status, and economic metrics.

## Success Criteria *(mandatory)*

<!--
  ACTION REQUIRED: Define measurable success criteria.
  These must be technology-agnostic and measurable.
-->

### Measurable Outcomes

- **SC-001**: Endpoint successfully returns complete site details and current telemetry readings for 100% of valid requests in the documented JSON structure (with `meta`, `data.dataCenters` sections)
- **SC-002**: Response payload includes all power systems, cooling systems, IT loads, UPS units, generators, batteries, and cooling units associated with the site; all available telemetry readings include timestamp, status, and data fields
- **SC-003**: API response completes within 5 seconds for valid requests, including all database queries, data aggregation, and JSON serialization
- **SC-004**: Automated tests verify correctness of both static site details (names, IDs, capacities, redundancy metadata) and telemetry data aggregation (matching device hierarchies, timestamps, electrical parameters, thermal readings)
- **SC-005**: Endpoint correctly handles edge cases: returns HTTP 400 for invalid site IDs, includes status fields and omitted telemetry for unavailable components (offline/standby devices), and gracefully handles partial data availability from multiple data sources
- **SC-006**: Response format is documented with JSON schema and validated; all timestamps use ISO 8601 format, all numeric values have appropriate types (number/string), all required fields are present, and optional/missing-data fields use null or omitted field pattern consistently

### Assumptions

1. **Data exists and is well-structured**: The feature assumes that data center, power system, cooling system, device, and telemetry data exist in the underlying databases, properly organized with correct entity hierarchies (site → systems → components → telemetry).

2. **Database accessibility**: The feature assumes all required databases are accessible and responsive during normal operation. Temporary unavailability of a single data source does not block the entire response (partial data is acceptable per FR-008).

3. **Data freshness threshold**: "Last telemetry reading" includes only readings recorded within the last 7 days. Readings older than 7 days are excluded from the response to ensure data relevance for active monitoring use cases. Components without recent data are included in the response structure but marked with status fields indicating unavailability.

4. **Timestamp format**: All telemetry timestamps are stored in ISO 8601 format (e.g., "2026-01-17T12:17:13-08:00") or can be converted to this format. Timezone information is preserved.

5. **Entity hierarchy**: Data center contains power systems and cooling systems; systems contain components (UPS, generators, cooling units, batteries); components contain telemetry. Redundancy metadata (N+1, 2N schemes) is properly maintained.

6. **Status indicators**: Major components have a `status` field indicating operational state (e.g., "online", "standby", "running", "idle", "discharging"). Offline/standby components may have null or omitted telemetry fields.

7. **No real-time updates**: The endpoint returns the current state from databases at the time of request; it does not support push notifications, WebSocket subscriptions, or real-time updates.

8. **Authentication deferred**: Per requirements, no authentication or authorization checks are implemented in this feature (to be added later if needed).

## Data Dictionary

This section provides concrete field definitions based on the sample response structure.

### Meta Section

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `meta.source` | string | Yes | Identifier of the data source (e.g., "sample-kg-generated-by-agent.ttl") |
| `meta.generated_at` | string (ISO 8601) | Yes | Timestamp when the response was generated |
| `meta.notes` | string | No | Optional metadata or notes about the response generation |

### Data Center (Site) Section

| Field | Type | Required | Description | Example |
|-------|------|----------|-------------|---------|
| `id` | string | Yes | Unique identifier for the data center | "ex:ExampleNPlus1DC" |
| `type` | string | Yes | RDF type/class identifier | "ex:DataCenter" |
| `name` | string | Yes | Human-readable name | "Example N+1 Data Center" |
| `description` | string | Yes | Detailed description of the site | "A sample Tier-style data center with N+1 UPS, generator, and cooling redundancy" |

### IT Load Telemetry

| Field | Type | Unit | Description | Example |
|-------|------|------|-------------|---------|
| `itLoad.telemetry.timestamp` | string (ISO 8601) | N/A | When the reading was recorded | "2026-01-17T12:17:13-08:00" |
| `itLoad.telemetry.power_kw` | number | kW | Total IT equipment power consumption | 800.0 |
| `itLoad.telemetry.it_utilization_percent` | number | % | IT equipment utilization percentage | 66.0 |
| `itLoad.telemetry.voltage_v` | number | V | Line-to-line voltage | 415.0 |
| `itLoad.telemetry.current_a` | number | A | Aggregate current | 1112.0 |
| `itLoad.telemetry.power_factor` | number | unitless | Power factor | 0.98 |

### UPS Telemetry

| Field | Type | Unit | Description | Example |
|-------|------|------|-------------|---------|
| `status` | string | N/A | Operational state | "online", "standby" |
| `mode` | string | N/A | UPS mode | "double_conversion", "eco_standby" |
| `output.real_power_kw` | number | kW | Power output | 390.0 |
| `output.load_percent` | number | % | Load percentage | 78.0 |
| `battery.state` | string | N/A | Battery state | "float", "charging", "discharging" |
| `battery.charge_percent` | number | % | State of charge | 97.0 |
| `battery.estimated_runtime_min` | number | minutes | Time until battery depleted at current load | 14 |
| `battery.temp_c` | number | °C | Battery temperature | 25.0 |

### Cooling Unit Telemetry

| Field | Type | Unit | Description | Example |
|-------|------|------|-------------|---------|
| `status` | string | N/A | Operational state | "running", "standby" |
| `supply_air_temp_c` | number | °C | Supply air temperature | 20.0 |
| `return_air_temp_c` | number | °C | Return air temperature | 28.0 |
| `supply_rh_percent` | number | % | Supply air relative humidity | 40.0 |
| `airflow_cfm` | number | CFM | Airflow rate | 12000 |
| `cooling_load_percent` | number | % | Current cooling load | 78.0 |

### Power Feed Telemetry

| Field | Type | Unit | Description | Example |
|-------|------|------|-------------|---------|
| `status` | string | N/A | Feed status | "normal", "abnormal" |
| `voltage_v_ll` | number | V | Line-to-line voltage | 480.0 |
| `frequency_hz` | number | Hz | Grid frequency | 60.0 |
| `real_power_kw` | number | kW | Real power | 500.0 |
| `reactive_power_kvar` | number | kVAR | Reactive power | 65.0 |
| `apparent_power_kva` | number | kVA | Apparent power | 510.0 |
| `power_factor` | number | unitless | Power factor | 0.98 |
| `current_a_per_phase` | object | A | Phase currents (A, B, C keys) | {"A": 590.0, "B": 605.0, "C": 600.0} |

### Battery & Value Stream Telemetry

| Field | Type | Unit | Description | Example |
|-------|------|------|-------------|---------|
| `virtualBattery.soc_percent` | number | % | State of charge (aggregated) | 75.0 |
| `virtualBattery.aggregate_power_kw` | number | kW | Aggregate power (discharge positive) | 27.0 |
| `virtualBattery.direction` | string | N/A | Power flow direction | "import", "export", "idle" |
| `valueStream.streamType` | string | N/A | Type of value stream | "peak_shaving", "demand_response", "frequency_regulation" |
| `valueStream.telemetry.active` | boolean | N/A | Whether the value stream is currently active | true |
| `valueStream.economics.estimated_annual_savings_usd` | number | USD | Projected annual savings | 37800.0 |

---


