# Phase 0 Research: Twin Site Details API

**Purpose**: Resolve all NEEDS CLARIFICATION items and establish technical foundation for design
**Date**: January 20, 2026  
**Status**: ⏳ IN PROGRESS - Awaiting responses to clarification questions

---

## Outstanding Clarifications

### Q1: Language/Framework Selection

**Context**: Feature requires building a REST API for multi-database data aggregation. Implementation language and framework directly impact:
- Async query handling (crucial for 5-second deadline with 5-8 parallel DB queries)
- Available database drivers and connection pooling
- Testing frameworks and async test patterns
- Deployment environment compatibility

**Status**: 🔴 NEEDS CLARIFICATION

**Required Information**:
- What is the approved backend language for this project? (Python, Node.js, Go, C#, Rust, etc.)
- If Python: FastAPI, Flask, Django?
- If Node.js: Express, NestJS, Fastify?
- Is async/await expected or callback-based?
- Python version (3.9+, 3.11+, 3.12+)?
- Node.js version (18 LTS, 20 LTS)?

**Decision Impact**: CRITICAL
- Determines all downstream technology choices
- Affects development velocity and learning curve
- Impacts performance optimization approach

---

### Q2: Database Connection Details

**Context**: Specification mentions "multiple databases" but doesn't specify:
- How many data sources? (Specification mentions 4-5: power system, cooling, telemetry, device config)
- Database types? (PostgreSQL, MongoDB, GraphQL API, REST endpoint, etc.)
- Connection protocols? (JDBC, SQL, GraphQL, REST, gRPC?)
- Schema structure? (Do raw tables exist or pre-built views?)
- Connection strings/credentials? (How provided - env vars, secrets manager, config files?)

**Status**: 🔴 NEEDS CLARIFICATION

**Required Information**:
1. **Data Source 1: Site Configuration**
   - System name?
   - Database type? (PostgreSQL, Oracle, etc.)
   - Tables/collections involved?
   - Query pattern: View vs. raw query?
   - Typical latency: 100ms? 500ms? 1s?

2. **Data Source 2: Power System (UPS, Generators, Power Feeds)**
   - System name and type?
   - Table names for UPS, generators, power feeds?
   - Is there real-time telemetry or stored snapshots?
   - Latest record access pattern?

3. **Data Source 3: Cooling System**
   - System name and type?
   - Cooling unit table structure?
   - How to filter by site association?

4. **Data Source 4: Telemetry Time-Series**
   - System name? (InfluxDB, Prometheus, Time-series DB?)
   - Query language? (SQL, InfluxQL, Prometheus PromQL?)
   - Retention policy for 7-day cutoff?
   - Sample query pattern for "last reading per point"?

5. **Data Source 5: Device Redundancy Configuration**
   - Where stored? (Same as site config or separate?)
   - N+1 scheme mappings available?

6. **Connection Management**
   - Connection pooling required?
   - Maximum concurrent connections per DB?
   - Retry strategy for transient failures?
   - Circuit breaker pattern already in use?

**Decision Impact**: CRITICAL
- Determines query composition approach
- Affects timeout budget allocation (5s total, ~3s per DB query)
- Impacts error handling strategy

---

### Q3: Data Source Query Patterns

**Context**: Implementation approach differs significantly based on existing query infrastructure:
- If pre-built views exist → Simple aggregation in application layer
- If raw queries required → Complex join/aggregation logic
- If ORMs in use → Leverage existing patterns
- If raw SQL → Build query composer

**Status**: 🔴 NEEDS CLARIFICATION

**Required Information**:

1. **Query Infrastructure**
   - Are there pre-built "get site details" or "get latest telemetry" views/functions?
   - Are there existing ORM models (SQLAlchemy, Sequelize, etc.) that could be reused?
   - Example queries that currently exist for similar use cases?

2. **Aggregation Patterns**
   - How does the current system combine data from multiple sources?
   - Existing aggregation services/modules in the codebase?
   - Pattern for handling one database delay (should not hold up others)?

3. **Partial Data Handling**
   - What happens if power system DB is unavailable?
     - Should we return HTTP 503 with partial data?
     - Return 200 with status indicators?
     - Return 400 error?
   - Current pattern for this in codebase?

4. **Error Resilience**
   - Retry strategy for transient DB errors? (exponential backoff? max retries?)
   - Circuit breaker patterns in place?
   - Timeout per query or total request?
   - Fallback data sources or caching available?

5. **Caching**
   - Should responses be cached? (site details rarely change; telemetry updates hourly/daily)
   - Cache invalidation pattern?
   - Redis/Memcached available?

**Decision Impact**: HIGH
- Determines implementation complexity
- Affects 5-second deadline feasibility
- Impacts code reusability

---

### Q4: Response Format Variations

**Context**: Sample JSON provided is comprehensive, but unclear if:
- This is THE exact format or a template
- All fields are mandatory or optional
- Different site types require variations
- Clients expect pagination/filtering

**Status**: 🔴 NEEDS CLARIFICATION

**Required Information**:

1. **Response Format**
   - Is sample response the authoritative format, or should we define variations?
   - Are all nested fields required? (e.g., must every UPS have `battery` telemetry?)
   - What about sites with zero devices? (omit all system sections or include empty arrays?)

2. **Response Variations**
   - Are there different site types (data centers, small office spaces, etc.)?
   - Do different types require different response schemas?
   - Or single schema with optional sections?

3. **Pagination/Filtering**
   - Should response include list of sites if no ID provided? (GET /sites)
   - Or only single-site details endpoint (GET /sites/{siteId}/details)?
   - Pagination limits if multi-site list needed?

4. **Metadata**
   - Should response include data freshness/staleness indicators beyond status field?
   - Include query time metrics (how long did aggregation take)?
   - Include data source status (which DBs were queried, which failed)?
   - Include result record counts per component?

**Decision Impact**: MEDIUM
- Affects response schema design
- Impacts OpenAPI contract definition
- Client integration complexity

---

## Research Findings

> **Section to fill as clarifications are provided**

### Technology Stack Decision

**Once Q1 answered**:

- **Selected Language**: [Python 3.11 | Node.js 18 | etc.]
- **Selected Framework**: [FastAPI | Express | etc.]
- **Rationale**: [Async support for parallel queries, existing team expertise, ecosystem maturity]
- **Async Model**: [async/await | callbacks | streams]
- **Database Drivers**: [list of drivers for each data source type]
- **Testing**: [pytest | Jest | etc.]

### Database Architecture

**Once Q2 answered**:

| Data Source | Type | Tables/Collections | Latency Target | Notes |
|-------------|------|-------------------|-----------------|-------|
| Site Config | NEEDS CLARIFICATION | TBD | < 500ms | Static data, rarely changes |
| Power System | NEEDS CLARIFICATION | TBD | < 1s | Real-time UPS/generator data |
| Cooling System | NEEDS CLARIFICATION | TBD | < 1s | Real-time temperature/humidity |
| Telemetry | NEEDS CLARIFICATION | TBD | < 2s | Time-series, 7-day window |
| Redundancy | NEEDS CLARIFICATION | TBD | < 500ms | Configuration data |

**Bottleneck Analysis**: 
- Once actual latencies known, can allocate remaining budget to aggregation/serialization
- Current assumption: [3s DB, 1.5s aggregation, 0.5s serialization] = 5s total

### Query Pattern Strategy

**Once Q3 answered**:

- **Use pre-built views**: [Yes/No] → Reduces complexity
- **ORM leverage**: [SQLAlchemy/Sequelize/other] → Code reuse
- **Parallel query execution**: Required (5-8 queries in parallel, not sequential)
- **Partial data strategy**: [FR-008 pattern] HTTP 200 with status indicators
- **Cache layer**: [Yes/No/Required] → For telemetry freshness

### Response Schema Finalization

**Once Q4 answered**:

- **Single schema for all sites**: [Confirmed]
- **Mandatory fields**: [Specify which fields always required]
- **Optional sections**: [Systems with zero components]
- **Endpoint scope**: [GET /sites/{siteId}/details only, or include list endpoint?]
- **Metadata fields**: [Include data freshness, query time, source status?]

---

## Next Steps

**GATE**: All four clarifications must be resolved before proceeding to Phase 1 design.

**To Proceed**:

1. Provide answers to Q1, Q2, Q3, Q4 above
2. Validate answers with project stakeholders
3. Update this file with findings
4. Run: `/speckit.clarify` to update plan.md with resolved decisions
5. Run: `/speckit.plan` Phase 1 to generate data-model.md, contracts/, quickstart.md

---

## Related Documents

- **Specification**: [spec.md](spec.md) - Feature requirements and success criteria
- **Implementation Plan**: [plan.md](plan.md) - Overall strategy and project structure
- **Sample Response**: [sample-response.md](sample-response.md) - Example data structure reference

---

**Version**: 0.1 | **Last Updated**: 2026-01-20 | **Status**: PENDING CLARIFICATION
