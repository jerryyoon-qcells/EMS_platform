# Sample API Response Reference

**Purpose**: Document the sample Twin Site Details API response structure for implementation reference

**Sample File**: [sample-sitedetails-response-1.json](../../../Downloads/sample-sitedetails-response-1.json)

## Response Overview

The sample response demonstrates a complete, realistic Twin Site Details API response for a data center with:

- **One Data Center** (Example N+1 Data Center)
- **Power Infrastructure**:
  - 2 Utility power feeds (Feed A, Feed B)
  - 3 UPS units in N+1 configuration (UPS1, UPS2 active; UPS3 redundant/standby)
  - 2 Generators in N+1 configuration (GEN1 active; GEN2 redundant/standby)
  - Energy storage: Virtual Battery (VB1) aggregating 2 physical batteries (BAT1, BAT2)
  - 2 associated value streams: peak shaving and demand response

- **Cooling Infrastructure**:
  - 3 CRAC cooling units in N+1 configuration (CRAC1, CRAC2 active; CRAC3 redundant/standby)

- **IT Equipment**:
  - Main IT Load (800 kW)
  - 1 Rack with telemetry

- **Redundancy Groups**:
  - UPS N+1 Group (2+1 configuration)
  - Generator N+1 Group (1+1 configuration)
  - Cooling N+1 Group (2+1 configuration)

## Key Features Demonstrated

### 1. Hierarchical Structure
- Data Center → Power System/Cooling System/IT Load
- Systems → Components (UPS, generators, cooling units, batteries)
- Components → Telemetry data

### 2. Status and Data Availability
- **Online/Active components**: Full telemetry with all fields populated
- **Standby/Redundant components**: Telemetry present but many values are 0 or null (e.g., UPS3 in standby has 0 output power, UPS mode is "eco_standby")
- **Offline components**: May have null or omitted telemetry fields

Example: CRAC3 (Redundant) in standby:
```json
{
  "status": "standby",
  "supply_air_temp_c": null,
  "return_air_temp_c": null,
  "airflow_cfm": 0,
  "fan_speed_percent": 0.0,
  "power_kw": 0.0
}
```

### 3. Timestamp Consistency
All telemetry data uses the same timestamp (2026-01-17T12:17:13-08:00), representing a snapshot at that moment.

### 4. Redundancy Metadata
Components explicitly flag their role:
- `isPrimaryComponent: true` - Active, serving load
- `isRedundantComponent: true` - Standby, provides redundancy
- `isRedundantFor: [...]` - List of components this redundant unit backs up

### 5. Complex Nested Data
- Power feeds include per-phase current data: `"current_a_per_phase": {"A": 590.0, "B": 605.0, "C": 600.0}`
- UPS battery data includes state, charge %, voltage, temp, runtime estimate
- Virtual Battery includes aggregated state of charge and power direction
- Value streams include operational parameters, program details, and economic metrics

### 6. Data Availability Patterns
- **Complete data**: Active, running components (UPS1, UPS2, CRAC1, CRAC2)
- **Partial data**: Standby/idle components with reduced metrics
- **No data**: Completely offline components may have null/absent fields

## Implementation Notes

1. **Response Completeness**: Implement logic to include all configured components in the response structure, but vary the completeness of telemetry fields based on component status.

2. **Timestamp Precision**: Maintain consistent timestamp precision across all telemetry readings (currently ISO 8601 with timezone offset).

3. **Numeric Type Consistency**: 
   - Percentages: `number` type (0-100 range)
   - Power/voltage/current: `number` type with decimal precision
   - Counts/integers: `integer` type where appropriate
   - Null handling: Use null for unavailable data rather than omitting fields

4. **Status Field Enumeration**: Establish consistent status values:
   - UPS: "online", "standby", "charging", "discharging"
   - Generators: "standby", "running", "maintenance"
   - Cooling: "running", "standby", "maintenance"
   - Batteries: "idle", "charging", "discharging"
   - Power feeds: "normal", "abnormal", "unavailable"

5. **Redundancy Representation**: Each redundancy group includes:
   - `requiredN`: Number of components needed for normal operation
   - `redundantCount`: Number of redundant components above required N
   - `hasMemberComponent`: Array of all component IDs in the group
   - `hasRedundancyScheme`: Reference to the scheme (N+1, 2N, etc.)

## Testing Scenarios

Use this sample response to validate:

1. **Complete data retrieval**: All components present with correct hierarchy
2. **Partial data handling**: Standby components have some fields set to 0/null
3. **Timestamp consistency**: All readings have matching timestamp
4. **Redundancy relationships**: Redundant components correctly reference primary components
5. **Value stream data**: Energy storage includes active value streams with program and economic data
6. **Power calculations**: Check power factor, real/reactive/apparent power relationships
7. **Thermal data**: Verify cooling system inlet/return temperatures align with IT load status

## Schema References

See the spec file's Data Dictionary section for field definitions and expected types.
