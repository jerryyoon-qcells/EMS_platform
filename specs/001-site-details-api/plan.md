# Implementation Plan: Define the Twin Site Details API Endpoint

**Branch**: `001-site-details-api` | **Date**: January 20, 2026 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `/specs/001-site-details-api/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implement a REST API endpoint (`GET /sites/{siteId}/details`) that aggregates static data center configuration and real-time telemetry readings from multiple databases. The endpoint returns a hierarchical JSON response containing site details, power systems (UPS, generators, batteries), cooling systems, IT load metrics, and redundancy information. Response must complete within 5 seconds and handle partial data availability from multiple sources by including status fields indicating data freshness. No authentication required for this phase.

## Technical Context

**Language/Version**: NEEDS CLARIFICATION (likely Python 3.9+ or Node.js 18+)  
**Primary Dependencies**: NEEDS CLARIFICATION (database drivers for multi-source queries)  
**Storage**: Multiple databases (power system DB, cooling system DB, IT telemetry DB, device config DB) - N/A for implementation  
**Testing**: NEEDS CLARIFICATION (pytest/Jest expected based on language choice)  
**Target Platform**: Linux server / Cloud-native  
**Project Type**: Backend API service  
**Performance Goals**: < 5 seconds P95 response time for aggregation across multiple databases  
**Constraints**: 
- Response timeout: 5 seconds (hard deadline per FR-010)
- Data freshness: 7-day maximum age for telemetry readings (per Assumption #3)
- Partial data acceptable: One database unavailability should not fail entire response (FR-008)
- No authentication/authorization checks (deferred to Phase 2)

**Scale/Scope**: 
- Initial: Single data center per request
- Expected: 100+ components per site (UPS, generators, cooling units, racks)
- Typical response size: 15-50 KB JSON
- Query complexity: 5-8 database queries aggregated per request

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Status**: ⏳ PENDING - Awaiting project constitution guidelines

The `.specify/memory/constitution.md` appears to be a template without concrete principles filled in. Before evaluating gates, the project constitution must define:

- Core architectural principles (e.g., library-first, microservices, monolithic)
- Testing requirements (test-first, coverage minimums, integration test focus areas)
- Technology constraints (approved languages, databases, frameworks)
- Performance non-negotiables (latency, throughput, memory)
- Security/compliance requirements
- Deployment/versioning policies

**Recommended Constitution Principles for This Feature**:

1. **REST API Standard**: All endpoints MUST follow REST conventions (method, status codes, JSON)
2. **Test-First Development**: Unit tests for query composition, integration tests for multi-database aggregation, contract tests for response schema
3. **Data Aggregation Safety**: No single database failure should crash the endpoint; partial data must be acceptable with status indicators
4. **Performance Gate**: All code paths must complete within 5-second timeout; database query timeout: 3 seconds max; response formatting: < 1 second
5. **Observability**: All multi-database queries logged with query time, data source, record count; telemetry aggregation traced

**Once constitution is defined**: Re-evaluate this plan for violations. No violations are expected if constitution aligns with REST API + microservice + test-first patterns.

## Project Structure

### Documentation (this feature)

```text
specs/001-site-details-api/
├── spec.md              # Feature specification (complete)
├── plan.md              # This file (in progress)
├── sample-response.md   # Sample API response reference
├── research.md          # Phase 0 output (to be generated)
├── data-model.md        # Phase 1 output (to be generated)
├── quickstart.md        # Phase 1 output (to be generated)
├── contracts/           # Phase 1 output (to be generated)
│   └── site-details-api.openapi.json
└── checklists/
    └── requirements.md  # Quality checklist (complete)
```

### Source Code (repository root)

**Structure Decision**: Backend API service with modular query/aggregation layers

```text
src/
├── api/
│   ├── endpoints/
│   │   └── site_details.py          # Twin Site Details endpoint (GET /sites/{siteId}/details)
│   ├── models/                       # Pydantic/dataclass models
│   │   ├── site_details.py          # Response schema (meta, dataCenters, etc.)
│   │   ├── power_system.py          # UPS, generators, batteries models
│   │   └── cooling_system.py        # CRAC units, redundancy models
│   └── middleware/
│       └── response_formatter.py     # JSON serialization, timestamp formatting

├── aggregation/
│   ├── __init__.py
│   ├── site_aggregator.py           # Main orchestrator (combines all data sources)
│   ├── power_query.py               # Query power system DB
│   ├── cooling_query.py             # Query cooling system DB
│   ├── telemetry_query.py           # Query telemetry time-series DB
│   └── device_config_query.py       # Query device configuration DB

├── db/
│   ├── connections.py               # Multi-database connection pooling
│   ├── timeouts.py                  # Query timeout enforcement (3 sec per DB)
│   └── query_cache.py               # Optional: result caching for 7-day data freshness

├── schemas/
│   └── openapi.yaml                 # OpenAPI 3.0 schema definition

└── main.py                          # Application entry point

tests/
├── unit/
│   ├── test_power_query.py          # Unit tests for power system queries
│   ├── test_cooling_query.py        # Unit tests for cooling queries
│   ├── test_aggregator.py           # Unit tests for aggregation logic
│   └── test_response_models.py      # Unit tests for schema validation

├── integration/
│   ├── test_site_details_endpoint.py # End-to-end API tests
│   ├── test_multi_db_aggregation.py  # Multi-database aggregation tests
│   └── test_partial_data_handling.py # Resilience tests (one DB unavailable)

└── contract/
    └── test_response_schema.json    # Contract tests against OpenAPI schema
```

**Technology Stack** (assumed based on domain):
- **Framework**: FastAPI (Python) or Express (Node.js) - NEEDS CLARIFICATION
- **Database clients**: Database-specific drivers with async support
- **Response validation**: Pydantic or similar schema validation
- **Testing**: pytest or Jest with fixtures for mock databases
- **Serialization**: JSON with ISO 8601 timestamp handling

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

**Complexity Assessment**: MODERATE

- **Multi-source data aggregation**: 5-8 concurrent database queries required
- **Resilience requirement**: Partial data handling adds null-checking and status tracking logic
- **Timeout management**: 3-second per-query + 5-second total deadline requires careful orchestration
- **Response formatting**: Complex nested structure with 100+ potential fields per site requires careful serialization

**Justification**: Complexity is inherent to the domain (data center monitoring with N+1 redundancy). No violations of simplicity principles expected.

---

## Phase 0: Research & Clarification

> **Gate**: All NEEDS CLARIFICATION items must be resolved before proceeding to Phase 1

### Outstanding Questions

1. **Language/Framework Selection** → NEEDS CLARIFICATION
   - Is project using Python (FastAPI/Flask) or Node.js (Express/NestJS)?
   - Impacts: Async model, database drivers, testing framework

2. **Database Connection Details** → NEEDS CLARIFICATION
   - What are the 4-5 data source systems? (PostgreSQL? MongoDB? GraphQL endpoint?)
   - Are database credentials/connection strings available?
   - What is the actual schema structure (table names, column mappings)?

3. **Data Source Query Patterns** → NEEDS CLARIFICATION
   - Do data sources have pre-built views for aggregation, or raw queries required?
   - Are there existing ORMs/query builders or raw SQL expected?
   - Retry/circuit-breaker patterns for partial failures already defined?

4. **Response Format Variations** → NEEDS CLARIFICATION
   - Is the sample JSON response the exact expected format, or template?
   - Are there variations for different site types (data centers vs. other facilities)?
   - Should response include metadata about data freshness/availability?

### Research Plan

**Once clarifications provided, conduct these investigations**:

| Topic | Research Goal | Artifacts |
|-------|---------------|-----------|
| **Database Architecture** | Map actual data sources, schemas, latency profiles | data-model.md |
| **Query Performance** | Benchmark individual data source queries (target: <3s each) | performance-baselines.md |
| **Aggregation Patterns** | Survey existing aggregation patterns in codebase | architecture-decision-record.md |
| **Error Handling** | Document expected behavior for partial data, timeouts, missing sites | error-handling.md |
| **API Design** | Review REST conventions, pagination needs (if sites list required) | api-design.md |

---

## Phase 1: Design & Contracts

> **Prerequisites**: Phase 0 clarifications resolved

### Data Model (`data-model.md` - to be generated)

**Entities to document**:

1. **SiteDetails (Response Root)**
   - Fields: meta (source, generated_at, notes), data (dataCenters array)

2. **DataCenter**
   - Fields: id, type, name, description, itLoad, racks, powerSystem, coolingSystem, redundancy

3. **PowerSystem**
   - Components: powerFeeds[], ups[], generators[], virtualBatteries[]
   - Hierarchical relationships

4. **CoolingSystem**
   - Components: coolingUnits[]
   - Redundancy group associations

5. **TelemetryReading** (reusable)
   - Fields: timestamp (ISO 8601), value, status, lastUpdated

**Key decisions to document**:
- Null vs. omitted fields for unavailable telemetry
- Redundancy metadata (isPrimaryComponent, isRedundantFor)
- Aggregation rules (conflicting timestamps: use most recent)

### API Contracts (`contracts/` - to be generated)

**Deliverables**:

1. **OpenAPI 3.0 Schema** (`contracts/site-details-api.openapi.json`)
   - Endpoint: `GET /sites/{siteId}/details`
   - Path parameter: `siteId` (string, required)
   - Responses:
     - 200: Site details with all available components
     - 400: Invalid site ID format
     - 404: Site not found
     - 503: Partial data (one or more data sources unavailable)

2. **Response Schema**
   - Root: `{ meta: {...}, data: { dataCenters: [...] } }`
   - All telemetry timestamps in ISO 8601 with timezone
   - All numeric fields typed as `number` (not strings)
   - Status fields as enums: "online"|"standby"|"running"|"idle"|"discharging"|"charging"

3. **Examples**
   - Full response (all data sources available)
   - Partial response (cooling DB unavailable)
   - Edge case: No devices configured

### Quick Start (`quickstart.md` - to be generated)

**Content**:
1. Development environment setup (database mocks, test data)
2. Running the API locally
3. Making a sample request: `curl -X GET http://localhost:8000/sites/ex:ExampleNPlus1DC/details`
4. Interpreting the response
5. Debugging partial data scenarios
6. Running tests

### Agent Context Update

**Command to run**:
```bash
.specify/scripts/powershell/update-agent-context.ps1 -AgentType copilot
```

**Context to add**:
- Backend API: Twin Site Details endpoint
- Language: [to be filled from clarification]
- Multi-database aggregation pattern
- 5-second timeout constraint
- N+1 redundancy configuration handling
- Partial data resilience pattern

---

## Phase 2: Implementation Tasks

> **Output**: `/speckit.tasks` command generates `tasks.md` with breakdown of:
> - Implementation tasks (create route, aggregator, query modules)
> - Integration test tasks
> - Contract test tasks
> - Performance optimization tasks
> - Documentation tasks

**Not generated by this command - use `/speckit.tasks` when ready**

---

## Decision Log

| Date | Decision | Rationale |
|------|----------|-----------|
| 2026-01-20 | Single endpoint (GET /sites/{siteId}/details) | Meets core requirement for "retrieve complete twin site information in single API call" |
| 2026-01-20 | Partial data acceptable (FR-008) | Improves resilience; one DB failure doesn't crash entire response |
| 2026-01-20 | 7-day telemetry cutoff (Assumption #3) | Balances data freshness with occasional sensor updates; still includes important long-running monitors |
| 2026-01-20 | Backend-only in Phase 1 | No frontend/auth required; focus on data aggregation complexity |

---

## Success Metrics (Phase 1 Completion)

- ✅ Specification complete with clarifications resolved
- ✅ Technical context filled (language, dependencies, constraints)
- ✅ Constitution check documented (or marked PENDING)
- ✅ Project structure defined
- ✅ Data model documented
- ✅ OpenAPI schema generated
- ✅ Quick start guide created
- ⏳ Ready for Phase 2: Implementation tasks breakdown

---
| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
