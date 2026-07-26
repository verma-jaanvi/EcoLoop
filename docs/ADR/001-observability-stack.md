# ADR 001: Observability Stack

## Status
Accepted

## Context
A production AI BMS needs deep observability into both traditional backend performance (latency, error rates) and AI specific metrics (agent reasoning time, tool execution success).

## Decision
We will adopt the Prometheus + Grafana stack for metrics and Jaeger (OpenTelemetry) for distributed tracing.
- **Prometheus**: Scrapes `/metrics` from FastAPI.
- **Grafana**: Acts as the primary visualization pane for infrastructure alerts.
- **Jaeger**: Allows us to trace a single control cycle across FastAPI -> Agent Framework -> MCP Server -> Digital Twin.

## Consequences
- Requires running 3 additional stateful/semi-stateful containers locally.
- Requires OpenTelemetry instrumentation to be added to FastAPI middlewares in the future.
