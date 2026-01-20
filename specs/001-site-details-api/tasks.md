# Implementation Tasks: Define the Twin Site Details API Endpoint

**Feature**: Twin Site Details API  
**Branch**: `001-site-details-api`  
**Created**: January 20, 2026  
**Spec**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md)

---

## Dependencies & Prerequisites

**Blocking Gate**: 4 Critical Clarifications Must Be Resolved First

- [ ] Q1: Language/Framework Selection (Python FastAPI vs. Node.js Express vs. other)
- [ ] Q2: Database Connection Details (actual data sources, types, schemas)
- [ ] Q3: Data Source Query Patterns (pre-built views, ORM models, existing patterns)
- [ ] Q4: Response Format Variations (site type variations, pagination, metadata)

**See**: [research.md](research.md) for detailed clarification questions

Once all 4 are resolved, proceed with tasks below.

---

## Phase 1: Setup & Foundational Infrastructure

> **Goal**: Establish project structure, database connections, and base response models  
> **Independent Test**: Running `pytest` shows all unit tests pass; basic API boots without errors  
> **Completion**: All foundational components in place; endpoint ready for user story implementation

### Setup Tasks

- [ ] T001 Create project directory structure per plan (src/api, src/aggregation, src/db, tests/) in [src/](../../../src)
- [ ] T002 Initialize version control and .gitignore configuration in [.gitignore](../.gitignore)
- [ ] T003 Create requirements.txt/package.json with dependencies (framework, database drivers, pytest/Jest, pydantic/zod) in [requirements.txt](../../../requirements.txt)
- [ ] T004 Set up development environment script (create venv, install deps, configure test runner) in [.setup.sh](../.setup.sh)
- [ ] T005 Create project README with setup instructions and architecture overview in [README.md](../../../README.md)

### Database Connection Infrastructure

- [ ] T006 [P] Create multi-database connection pooling module in [src/db/connections.py](../../../src/db/connections.py)
- [ ] T007 [P] Implement query timeout enforcement (3-second per-query limit) in [src/db/timeouts.py](../../../src/db/timeouts.py)
- [ ] T008 [P] Create mock database fixtures for testing (in-memory datasets matching sample response) in [tests/fixtures/mock_databases.py](../../../tests/fixtures/mock_databases.py)
- [ ] T009 Create database configuration loader (env vars, connection strings) in [src/db/config.py](../../../src/db/config.py)

### Response Schema Models

- [ ] T010 [P] Define SiteDetails response root schema (meta + data.dataCenters) in [src/models/site_details.py](../../../src/models/site_details.py)
- [ ] T011 [P] Define DataCenter entity model with nested power/cooling systems in [src/models/data_center.py](../../../src/models/data_center.py)
- [ ] T012 [P] Define PowerSystem entity (UPS, generators, batteries, power feeds) in [src/models/power_system.py](../../../src/models/power_system.py)
- [ ] T013 [P] Define CoolingSystem entity (cooling units, redundancy) in [src/models/cooling_system.py](../../../src/models/cooling_system.py)
- [ ] T014 [P] Define Telemetry models (timestamps, status, data availability) in [src/models/telemetry.py](../../../src/models/telemetry.py)
- [ ] T015 [P] Implement JSON serialization with ISO 8601 timestamp formatting in [src/models/serializers.py](../../../src/models/serializers.py)

### Base Framework & Endpoint Structure

- [ ] T016 Create main application entry point with framework initialization in [src/main.py](../../../src/main.py)
- [ ] T017 Create endpoint route handler stub (GET /sites/{siteId}/details) in [src/api/endpoints/site_details.py](../../../src/api/endpoints/site_details.py)
- [ ] T018 Create error handling middleware (400/404/503 responses) in [src/api/middleware/error_handler.py](../../../src/api/middleware/error_handler.py)
- [ ] T019 Create response formatter middleware (consistent timestamps, status codes) in [src/api/middleware/response_formatter.py](../../../src/api/middleware/response_formatter.py)

### Testing Foundation

- [ ] T020 Create pytest/Jest configuration with fixtures and test setup in [pytest.ini](../../../pytest.ini) or [jest.config.js](../../../jest.config.js)
- [ ] T021 Create base test fixtures (mock databases, sample data, test client) in [tests/conftest.py](../../../tests/conftest.py)

---

## Phase 2: User Story 1 - Retrieve Complete Twin Site Information (P1)

> **Goal**: Implement core endpoint that returns both static site details and current telemetry  
> **Independent Test**: Single API call returns response with site config + all telemetry for all devices  
> **Completion**: MVP endpoint working; can retrieve any site's complete configuration and telemetry

### Data Source Queries

- [ ] T022 [P] [US1] Create site configuration query module in [src/aggregation/site_config_query.py](../../../src/aggregation/site_config_query.py)
  - Query static site details (id, name, description, type)
  - Handle site not found (return 404)
  - Timeout: 500ms max

- [ ] T023 [P] [US1] Create telemetry query module (latest readings per point, 7-day filter) in [src/aggregation/telemetry_query.py](../../../src/aggregation/telemetry_query.py)
  - Fetch latest telemetry per monitored point
  - Filter out readings older than 7 days
  - Include timestamp and status fields
  - Timeout: 2s max

- [ ] T024 [P] [US1] Create power system query module (UPS, generators, batteries) in [src/aggregation/power_query.py](../../../src/aggregation/power_query.py)
  - Query UPS devices with electrical parameters, battery state, runtime
  - Query generators with fuel level, status, maintenance info
  - Query virtual batteries with energy capacity, charge %
  - Include redundancy metadata (isPrimaryComponent, isRedundantFor)
  - Timeout: 1.5s max

- [ ] T025 [P] [US1] Create cooling system query module (CRAC/CRAH units) in [src/aggregation/cooling_query.py](../../../src/aggregation/cooling_query.py)
  - Query cooling units with supply/return temps, humidity, airflow, load %
  - Include status field (running, standby, maintenance)
  - Include redundancy metadata
  - Timeout: 1.5s max

### Aggregation Orchestration

- [ ] T026 [US1] Create site aggregator (orchestrates all 4 queries in parallel) in [src/aggregation/site_aggregator.py](../../../src/aggregation/site_aggregator.py)
  - Execute 4 database queries in parallel (not sequential)
  - Enforce 3-second total timeout per aggregation
  - Combine results into SiteDetails response schema
  - Handle partial data (one query fails, others succeed)

### Endpoint Implementation

- [ ] T027 [US1] Implement GET /sites/{siteId}/details endpoint handler in [src/api/endpoints/site_details.py](../../../src/api/endpoints/site_details.py)
  - Validate siteId parameter (required, string format)
  - Call site_aggregator to fetch data
  - Return 200 with SiteDetails response
  - Return 400 for invalid siteId format
  - Return 404 if site not found
  - Enforce 5-second request timeout (FR-010)

### Unit Tests (US1)

- [ ] T028 [P] [US1] Write unit tests for site configuration query in [tests/unit/test_site_config_query.py](../../../tests/unit/test_site_config_query.py)
  - Test: Query returns correct site metadata
  - Test: Query handles site not found
  - Test: Query completes within 500ms

- [ ] T029 [P] [US1] Write unit tests for telemetry query in [tests/unit/test_telemetry_query.py](../../../tests/unit/test_telemetry_query.py)
  - Test: Latest readings fetched per point
  - Test: 7-day cutoff filtering applied
  - Test: Timestamp and status fields present
  - Test: Completes within 2s timeout

- [ ] T030 [P] [US1] Write unit tests for power system query in [tests/unit/test_power_query.py](../../../tests/unit/test_power_query.py)
  - Test: UPS devices fetched with electrical parameters
  - Test: Generator data includes fuel, status, maintenance
  - Test: Battery/virtual battery state of charge included
  - Test: Redundancy metadata present
  - Test: Completes within 1.5s timeout

- [ ] T031 [P] [US1] Write unit tests for cooling system query in [tests/unit/test_cooling_query.py](../../../tests/unit/test_cooling_query.py)
  - Test: Cooling units fetched with temperature/humidity/airflow
  - Test: Status field present (running, standby, etc.)
  - Test: Redundancy metadata included
  - Test: Completes within 1.5s timeout

- [ ] T032 [US1] Write unit tests for aggregation orchestrator in [tests/unit/test_aggregator.py](../../../tests/unit/test_aggregator.py)
  - Test: All 4 queries executed in parallel
  - Test: Results combined into SiteDetails response
  - Test: Partial data handled (one query fails)
  - Test: Total aggregation time < 3s

### Integration Tests (US1)

- [ ] T033 [US1] Write end-to-end tests for site details endpoint in [tests/integration/test_site_details_endpoint.py](../../../tests/integration/test_site_details_endpoint.py)
  - Test: GET /sites/{siteId}/details returns 200 with complete response
  - Test: Response matches SiteDetails schema
  - Test: All site details present (site config + power + cooling + telemetry)
  - Test: Response completes within 5 seconds
  - Test: GET /sites/{invalidId}/details returns 400
  - Test: GET /sites/{nonexistentId}/details returns 404

### User Story 1 Validation

- [ ] T034 [US1] Manual validation of US1 acceptance criteria
  - AC1: Site config + telemetry returned for valid request
  - AC2: Device/point IDs allow client to map readings to sensors
  - AC3: Response structure consistent, no null mandatory fields

---

## Phase 3: User Story 2 - Handle Multiple Data Sources (P2)

> **Goal**: Ensure multi-database aggregation is robust and handles failures gracefully  
> **Independent Test**: Disable one database; endpoint returns 200 with available data + status indicators  
> **Completion**: Resilient aggregation; partial data acceptable per FR-008

### Partial Data Handling

- [ ] T035 [US2] Implement resilience strategy for missing data sources in [src/aggregation/site_aggregator.py](../../../src/aggregation/site_aggregator.py)
  - Return HTTP 200 even if one data source fails
  - Include status field for each component indicating data availability
  - Mark unavailable components with status = "unavailable" or similar
  - Test with one database offline

- [ ] T036 [US2] Create circuit breaker pattern for database queries in [src/db/circuit_breaker.py](../../../src/db/circuit_breaker.py)
  - Track query failures per data source
  - Prevent cascading failures to other queries
  - Fail fast if data source repeatedly unavailable
  - Auto-recover after cooldown period

- [ ] T037 [US2] Implement data source conflict resolution in [src/aggregation/conflict_resolver.py](../../../src/aggregation/conflict_resolver.py)
  - Handle duplicate data from multiple sources (use most recent timestamp)
  - Validate data integrity before aggregation
  - Log conflicts for troubleshooting

### Integration Tests (US2)

- [ ] T038 [US2] Write multi-database aggregation tests in [tests/integration/test_multi_db_aggregation.py](../../../tests/integration/test_multi_db_aggregation.py)
  - Test: All data sources queried and aggregated
  - Test: No data sources missed
  - Test: Conflict resolution applied (most recent wins)

- [ ] T039 [US2] Write partial data resilience tests in [tests/integration/test_partial_data_handling.py](../../../tests/integration/test_partial_data_handling.py)
  - Test: Endpoint returns 200 if power system DB unavailable
  - Test: Endpoint returns 200 if cooling system DB unavailable
  - Test: Endpoint returns 200 if telemetry DB unavailable
  - Test: Unavailable component marked with status field
  - Test: Available data included even when one source down

- [ ] T040 [US2] Write circuit breaker tests in [tests/unit/test_circuit_breaker.py](../../../tests/unit/test_circuit_breaker.py)
  - Test: Circuit breaks after N failures
  - Test: Requests fail fast when circuit open
  - Test: Circuit recovers after cooldown

### User Story 2 Validation

- [ ] T041 [US2] Manual validation of US2 acceptance criteria
  - AC1: All data sources queried; results aggregated correctly
  - AC2: Conflict resolution applied (timestamps checked)

---

## Phase 4: User Story 3 - Return Structured Response (P2)

> **Goal**: Ensure response format is well-defined, documented, and validated  
> **Independent Test**: Response schema validated against OpenAPI spec; all fields correctly typed  
> **Completion**: Contract-validated; clients can reliably parse response

### OpenAPI Schema & Documentation

- [ ] T042 [US3] Create OpenAPI 3.0 schema for endpoint in [src/schemas/site-details-api.openapi.json](../../../src/schemas/site-details-api.openapi.json)
  - Endpoint: GET /sites/{siteId}/details
  - Parameters: siteId (required, string)
  - Responses: 200, 400, 404, 503 with schemas
  - All fields documented with types and examples
  - Status field enums documented

- [ ] T043 [US3] Create JSON schema for SiteDetails response in [src/schemas/site-details-response.json](../../../src/schemas/site-details-response.json)
  - Define all required/optional fields
  - Specify field types (string, number, boolean, array, object)
  - Include timestamp format (ISO 8601)
  - Include status field enumerations

- [ ] T044 [US3] Create API documentation page in [docs/api.md](../../../docs/api.md)
  - Endpoint overview
  - Request/response examples
  - Status code documentation
  - Field definitions and units
  - Error handling guide

### Response Validation

- [ ] T045 [US3] Implement response schema validation in endpoint in [src/api/endpoints/site_details.py](../../../src/api/endpoints/site_details.py)
  - Validate SiteDetails response against schema before returning
  - Return 500 if response validation fails (server error)
  - Log validation errors for debugging

- [ ] T046 [US3] Create response serialization tests in [tests/unit/test_response_serialization.py](../../../tests/unit/test_response_serialization.py)
  - Test: All timestamps in ISO 8601 format
  - Test: All numeric fields are numbers (not strings)
  - Test: Required fields present
  - Test: Optional fields use null or omitted consistently
  - Test: Status field values match enumerations

### Contract Tests

- [ ] T047 [US3] Write contract tests against OpenAPI schema in [tests/contract/test_site_details_contract.py](../../../tests/contract/test_site_details_contract.py)
  - Test: Response matches OpenAPI schema
  - Test: Status codes match specification
  - Test: Response headers correct (Content-Type: application/json)
  - Test: Error responses have expected structure

- [ ] T048 [US3] Set up automated schema validation in CI/CD in [.github/workflows/schema-validation.yml](../../../.github/workflows/schema-validation.yml)
  - Validate response against schema on every test run
  - Fail build if schema validation fails
  - Generate schema compliance report

### User Story 3 Validation

- [ ] T049 [US3] Manual validation of US3 acceptance criteria
  - AC1: Response follows consistent JSON schema
  - AC2: All fields correctly typed (no string/number confusion)

---

## Phase 5: Edge Cases & Error Handling

> **Goal**: Handle all identified edge cases gracefully  
> **Independent Test**: All edge case scenarios tested and handled per spec  
> **Completion**: Robust error handling; all edge cases covered

### Edge Case Implementations

- [ ] T050 Create handler for sites with no devices in [src/aggregation/site_aggregator.py](../../../src/aggregation/site_aggregator.py)
  - Return response with empty devices array
  - Include status: "no devices found"

- [ ] T051 Create handler for offline/unavailable devices in [src/aggregation/site_aggregator.py](../../../src/aggregation/site_aggregator.py)
  - Include offline devices in response with status = "offline" or "unavailable"
  - Omit telemetry fields for offline devices
  - Mark as unavailable but include in hierarchy

- [ ] T052 Create handler for stale telemetry (>7 days old) in [src/aggregation/telemetry_query.py](../../../src/aggregation/telemetry_query.py)
  - Filter out readings older than 7 days
  - Mark component as "data unavailable" if no recent readings
  - Return response with available data only

- [ ] T053 Create handler for invalid site ID format in [src/api/endpoints/site_details.py](../../../src/api/endpoints/site_details.py)
  - Validate siteId is not empty, matches expected format
  - Return 400 Bad Request with error message

- [ ] T054 Create handler for site not found in [src/aggregation/site_config_query.py](../../../src/aggregation/site_config_query.py)
  - Return not-found indicator
  - Endpoint returns 404 Not Found

### Edge Case Tests

- [ ] T055 [P] [P] Write edge case tests in [tests/integration/test_edge_cases.py](../../../tests/integration/test_edge_cases.py)
  - Test: Site with no devices returns empty devices array + status
  - Test: Offline device included with status = "offline"
  - Test: No recent telemetry (>7 days) returns empty telemetry array
  - Test: Invalid siteId format returns 400
  - Test: Nonexistent siteId returns 404
  - Test: One DB failure returns 200 with partial data

---

## Phase 6: Performance Optimization & Testing

> **Goal**: Ensure 5-second deadline is met consistently  
> **Independent Test**: Load test with 100 concurrent requests; all complete within 5s  
> **Completion**: Performance-validated; meets all non-functional requirements

### Performance Monitoring

- [ ] T056 Add query timing instrumentation in [src/db/connections.py](../../../src/db/connections.py)
  - Log query time for each data source
  - Log aggregation time
  - Log JSON serialization time
  - Log total request time

- [ ] T057 Create performance metrics middleware in [src/api/middleware/metrics.py](../../../src/api/middleware/metrics.py)
  - Track request duration
  - Track response size
  - Track data source latencies
  - Export metrics in Prometheus format (optional)

### Performance Tests

- [ ] T058 Write performance tests in [tests/performance/test_response_time.py](../../../tests/performance/test_response_time.py)
  - Test: Single request completes within 5 seconds
  - Test: 10 concurrent requests all complete within 5 seconds
  - Test: 100 concurrent requests p95 < 5 seconds
  - Test: Large sites (100+ components) complete within deadline

- [ ] T059 Write benchmark tests in [tests/performance/test_benchmarks.py](../../../tests/performance/test_benchmarks.py)
  - Benchmark individual query times (site config, power, cooling, telemetry)
  - Benchmark aggregation time
  - Benchmark JSON serialization time
  - Generate performance report

### Optimization Tasks

- [ ] T060 [P] Optimize database queries if needed in [src/aggregation/*.py](../../../src/aggregation/)
  - Add query indexes on frequently filtered columns
  - Use database views for complex aggregations
  - Add caching layer for static data (site config)
  - Batch telemetry queries if possible

- [ ] T061 Optimize JSON serialization if needed in [src/models/serializers.py](../../../src/models/serializers.py)
  - Use streaming JSON if response large
  - Compress field names (optional)
  - Use binary protocols if JSON too slow (rare)

---

## Phase 7: Documentation & Deployment

> **Goal**: Complete documentation and prepare for deployment  
> **Independent Test**: New developer can set up, run, and deploy using documentation  
> **Completion**: Production-ready; fully documented

### Documentation

- [ ] T062 Create development setup guide in [docs/DEVELOPMENT.md](../../../docs/DEVELOPMENT.md)
  - Environment setup (Python/Node.js version)
  - Database connection configuration
  - Running tests locally
  - Running server locally
  - Debugging guide

- [ ] T063 Create architecture documentation in [docs/ARCHITECTURE.md](../../../docs/ARCHITECTURE.md)
  - System overview diagram
  - Data flow diagram
  - Component responsibilities
  - Database schema overview
  - Query flow and aggregation pattern

- [ ] T064 Create deployment guide in [docs/DEPLOYMENT.md](../../../docs/DEPLOYMENT.md)
  - Building Docker image
  - Configuring for production
  - Database migration process
  - Health check endpoints
  - Monitoring and alerting setup

- [ ] T065 Create troubleshooting guide in [docs/TROUBLESHOOTING.md](../../../docs/TROUBLESHOOTING.md)
  - Common errors and solutions
  - Performance debugging
  - Database connectivity issues
  - Timeout issues
  - Partial data handling

### Code Quality

- [ ] T066 [P] Set up linting configuration (ESLint/pylint) in [.eslintrc](../../../.eslintrc) or [.pylintrc](../../../.pylintrc)
- [ ] T067 [P] Set up code formatting (Prettier/Black) in [.prettierrc](../../../.prettierrc) or [pyproject.toml](../../../pyproject.toml)
- [ ] T068 [P] Set up type checking (TypeScript/mypy) in [tsconfig.json](../../../tsconfig.json) or [mypy.ini](../../../mypy.ini)
- [ ] T069 Run linting on all source code in [src/](../../../src/)
- [ ] T070 Run code formatting on all source code in [src/](../../../src/)

### CI/CD Pipeline

- [ ] T071 Create GitHub Actions workflow for testing in [.github/workflows/test.yml](../../../.github/workflows/test.yml)
  - Run unit tests on push
  - Run integration tests
  - Run contract tests
  - Run linting and formatting checks
  - Generate coverage report

- [ ] T072 Create GitHub Actions workflow for deployment in [.github/workflows/deploy.yml](../../../.github/workflows/deploy.yml)
  - Build Docker image on main branch
  - Push to container registry
  - Deploy to staging
  - Run smoke tests
  - Deploy to production (manual approval)

### Final Validation

- [ ] T073 Verify all 6 success criteria met in [verification-checklist.md](verification-checklist.md)
  - SC-001: 100% of valid requests return complete response ✅
  - SC-002: All components included in response ✅
  - SC-003: 5-second deadline met (p95) ✅
  - SC-004: Automated tests verify data correctness ✅
  - SC-005: Edge cases handled with status indicators ✅
  - SC-006: JSON schema validated and documented ✅

- [ ] T074 Verify all 3 user story acceptance criteria met
  - US1: Complete site information retrieval ✅
  - US2: Multiple data source aggregation ✅
  - US3: Structured response format ✅

- [ ] T075 Create release notes in [CHANGELOG.md](../../../CHANGELOG.md)
  - Feature overview
  - API endpoint documented
  - Known limitations
  - Future enhancements

---

## Summary & Statistics

**Total Tasks**: 75
- Phase 1 (Setup): 20 tasks
- Phase 2 (US1): 13 tasks
- Phase 3 (US2): 7 tasks
- Phase 4 (US3): 9 tasks
- Phase 5 (Edge Cases): 6 tasks
- Phase 6 (Performance): 4 tasks
- Phase 7 (Documentation): 14 tasks

**Parallelizable Tasks**: 25 (marked with [P])
- Setup & infrastructure can run in parallel
- Unit tests for different queries can run simultaneously
- Schema models can be defined concurrently

**Testing Tasks**: 15
- Unit tests: 9
- Integration tests: 4
- Contract tests: 1
- Performance tests: 2 (included above)

**Dependencies**:
1. **Blocking**: 4 clarifications must be resolved (research.md)
2. **Phase 1** must complete before Phase 2+
3. **US1** tasks mostly independent (can parallel within phase)
4. **US2** depends on US1 endpoint working
5. **US3** depends on US2 (needs working endpoint)
6. **Edge Cases & Performance** can start after US1 endpoint

**Estimated Effort**:
- Phase 1: 5-7 days (setup, infrastructure)
- Phase 2: 5-7 days (US1 queries, aggregation, tests)
- Phase 3: 3-4 days (US2 resilience)
- Phase 4: 2-3 days (US3 validation, docs)
- Phase 5: 2-3 days (edge cases)
- Phase 6: 2-3 days (performance tuning)
- Phase 7: 3-4 days (documentation, CI/CD)

**Total**: 22-31 calendar days (with parallel work)

---

## Dependency Graph

```
Phase 1: Setup & Infrastructure
├─ T001-T005: Directory structure, version control, deps
├─ T006-T009: Database connections [blocking for all queries]
├─ T010-T015: Response schema models [blocking for US1-3]
├─ T016-T019: Framework & endpoint stubs [blocking for implementation]
└─ T020-T021: Testing foundation [blocking for all tests]
    ↓
Phase 2: User Story 1 (P1)
├─ T022-T025: Query modules [can parallelize]
├─ T026: Aggregation orchestrator
├─ T027: Endpoint implementation
├─ T028-T032: Unit tests [can parallelize]
└─ T033-T034: Integration tests & validation
    ↓
Phase 3: User Story 2 (P2)
├─ T035-T037: Partial data handling
├─ T038-T040: Integration tests
└─ T041: Validation
    ↓
Phase 4: User Story 3 (P2)
├─ T042-T044: Schema & documentation
├─ T045-T048: Validation & contract tests
└─ T049: Validation
    ↓
Phase 5: Edge Cases
├─ T050-T054: Edge case handlers
├─ T055: Edge case tests
    ↓
Phase 6: Performance
├─ T056-T057: Instrumentation
├─ T058-T059: Performance tests
├─ T060-T061: Optimization
    ↓
Phase 7: Documentation & Deployment
├─ T062-T065: Documentation
├─ T066-T070: Code quality
├─ T071-T072: CI/CD pipelines
└─ T073-T075: Final validation
```

---

**Version**: 1.0  
**Status**: Ready for Implementation (Pending Clarifications)  
**Next Step**: Resolve 4 items in research.md, then begin Phase 1 tasks
