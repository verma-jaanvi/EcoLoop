# Autonomous AI Building Management System (AI-BMS)
## Comprehensive System Architecture Specification

---

## 1. System Architecture & Component Interactions

The AI-BMS platform is built using a **Hexagonal (Ports & Adapters) Architecture** operating within a microservices ecosystem. It decouples high-level cognitive decision-making, physical asset safety rules, and real-time telemetry processing from infrastructure primitives.

```
┌──────────────────────────────────────────────────────────────────────────┐
│                         Streamlit Dashboard UI                           │
│                   (Monitoring, Analytics, Human-in-the-Loop)            │
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │ HTTP REST (Port 8501 -> 8000)
┌────────────────────────────────────▼─────────────────────────────────────┐
│                          FastAPI Backend API                             │
│                  (Authentication, Ingestion, Dispatch)                   │
│   ┌────────────────┐ ┌────────────────┐ ┌───────────────────────────┐   │
│   │ Telemetry API  │ │ Commands API   │ │ Dashboard & Analytics API │   │
│   └───────┬────────┘ └───────┬────────┘ └─────────────┬─────────────┘   │
└───────────┼──────────────────┼────────────────────────┼──────────────────┘
            │ Telemetry Stream │ Outbound Commands      │ Cached State Query
┌───────────▼────────┐  ┌──────▼────────────┐    ┌──────▼──────────────────┐
│  Redis Hot Cache   │  │   Safety Engine   │    │  TimescaleDB (Postgres) │
│ & Event Stream Bus │  │ (Deterministic)   │    │   (Historical Audit)    │
└───────────┬────────┘  └──────▲────────────┘    └─────────────────────────┘
            │                  │ Evaluates Proposed Plan
┌───────────▼──────────────────┴───────────────────────────────────────────┐
│                           Agent Framework                                │
│          (Sense -> Model -> Plan -> Reason -> Guard -> Act -> Reflect)   │
└───────────┬───────────────────────────────────┬──────────────────────────┘
            │ Tool Calls (MCP Protocol)         │ Simulation Requests
┌───────────▼────────┐                    ┌─────▼──────────────────────────┐
│     MCP Server     │                    │      Digital Twin Service      │
│  (11 BMS Tools)    │                    │     (EnergyPlus Engine)        │
└────────────────────┘                    └────────────────────────────────┘
```

### Component Interaction Flow

1. **Telemetry Ingestion**: Physical or simulated BACnet sensors push telemetry to the `FastAPI Backend`. The backend validates values against physical bounds, writes the hot-state to `Redis`, and queues historical data to `TimescaleDB`.
2. **Cognitive Loop (Agent Framework)**:
   - **Sense**: Reads live zone telemetry and comfort bounds via the `ITelemetryRepository` interface.
   - **Model**: Requests a multi-step thermal forecast from the `Digital Twin Service` (EnergyPlus engine).
   - **Plan & Reason**: Prompts the LLM (via `vLLM`) to generate an energy-optimal actuation plan.
   - **Guard**: Outbound commands pass through the `Safety Engine` for deterministic verification (ASHRAE 55/62.1 comfort bounds, equipment limits, and ramp rates).
   - **Act**: Validated setpoints are dispatched to BACnet devices via `IBACnetGateway`.
   - **Reflect**: The resulting state is evaluated and logged into the `ExperienceStore` for continuous agent reflection.

---

## 2. Prompt Engineering Strategy

The LLM Agent operates as a high-integrity decision maker using structured System Prompts, Dynamic Context Assemblies, and JSON-constrained output schemas.

### 2.1 Prompt Architecture & Versioning
- **System Prompts**: Maintained in a versioned `PromptRegistry` with fallback defaults. System instructions mandate chain-of-thought reasoning prior to tool selection.
- **Dynamic Context Builder**: Dynamically constructs the active context window by fetching:
  1. Live zone states (temperature, humidity, CO2, occupancy).
  2. Tariff schedule & grid demand response signals.
  3. Building physical constraints and active safety policies.
  4. Memory buffer (recent control cycles and reflections).

### 2.2 Structured Reasoning Schema
The agent must produce JSON responses adhering to the following structure:
```json
{
  "thought_process": [
    "Peak electricity pricing starts at 14:00.",
    "Zone 1 North Open Office is currently 21.5°C (Comfort range: 21.0°C - 25.0°C).",
    "Pre-cooling the thermal mass by 1.5°C before 14:00 will reduce peak chiller demand by 35 kW."
  ],
  "proposed_actions": [
    {
      "target_device_id": "VAV_DAMPER_01",
      "parameter": "COOLING_SETPOINT",
      "current_value": 23.0,
      "target_value": 21.5,
      "reasoning": "Pre-cooling zone prior to grid peak event",
      "origin": "AUTONOMOUS"
    }
  ],
  "confidence_score": 0.94
}
```

---

## 3. Latency & Performance Strategy

Buildings are physical systems with dynamic thermal dynamics. While thermal time constants are relatively slow (minutes to hours), system responsiveness and API latency must remain sub-second for user interaction and deterministic guardrails.

### 3.1 Asynchronous Execution Pipelines
- **Non-blocking Telemetry Ingestion**: Uses `asyncio` and `uvloop` inside FastAPI to accept sensor readings with sub-5ms response times.
- **Event-Driven Architecture**: Telemetry processing, logging, and audit tracking run asynchronously via `Redis Streams` and non-blocking background tasks.

### 3.2 Caching Strategy
- **Hot Telemetry Cache**: Redis Key-Value pairs with a 300-second TTL store the latest reading per zone (`telemetry:{zone_id}:latest`).
- **MCP Tool Caching**: Deterministic tool operations (e.g., `CalculatePMV`) cache results based on input parameter hashes to prevent redundant math evaluations.

### 3.3 Model Serving & Quantization
- **vLLM Inference Engine**: Local LLM serving utilizes PagedAttention via `vLLM` to maximize GPU token throughput and handle concurrent agent reasoning threads.
- **Timeout & Circuit Breaking**:
  - MCP Tool calls enforce strict timeouts (default: 30s).
  - If a simulation or LLM call times out, the `Safety Engine` activates a `PIDFallback` controller to ensure continuous, safe building operations without interruption.

---

## 4. Log Management & Observability

Enterprise operations require end-to-end auditability for security, troubleshooting, and compliance.

### 4.1 Structured JSON Logging
All microservices emit structured JSON logs to standard output:
```json
{
  "timestamp": "2026-07-26T23:14:00.123Z",
  "level": "INFO",
  "logger": "src.use_cases.dispatch_command",
  "message": "command_dispatched device=VAV_01 target=22.0",
  "correlation_id": "9c1119f8-0849-428f-ba65-ca31e4dd5610"
}
```

### 4.2 Distributed Request Tracing (Correlation IDs)
- Every HTTP request or control cycle is assigned a unique `X-Correlation-ID` header (or UUID4).
- The `CorrelationIdMiddleware` propagates this ID through Python `contextvars`.
- Every log line across FastAPI, MCP Server, and Safety Engine includes the correlation ID, enabling single-trace filtering in OpenTelemetry/Jaeger.

### 4.3 Immutable Audit Trail
- All dispatched actuation setpoints and human operator overrides (`APPROVE` / `REJECT`) are written to PostgreSQL (`PostgresAuditRepository`).
- Audit records store the full decision payload, LLM confidence score, safety verdict, and operator rationale for compliance auditing.

---

## 5. Summary Matrix

| Metric / Dimension | Target / Implementation |
|--------------------|-------------------------|
| **Architecture Pattern** | Hexagonal (Ports & Adapters), DDD |
| **API Throughput** | > 2,000 req/sec (uvloop + ORJSON) |
| **Safety Assurance** | 100% Deterministic Interception via Safety Engine |
| **Audit Compliance** | Full JSON structured log + TimescaleDB audit trail |
| **Fallback Mechanism** | Automated PID Controller fallback on timeout/fault |
