# AI Building Management System (AI-BMS)

An autonomous, LLM-powered building management platform that optimizes HVAC, lighting, and energy systems in real-time using digital twins, reinforcement learning, and deterministic safety guardrails.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Dashboard                       │
│              (Real-time Monitoring & Control)                │
└──────────────────────┬──────────────────────────────────────┘
                       │ HTTP/REST
┌──────────────────────▼──────────────────────────────────────┐
│                    FastAPI Backend                            │
│         (API Gateway, Auth, Telemetry, Commands)             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │Telemetry │ │Commands  │ │Dashboard │ │Buildings │       │
│  │Router    │ │Router    │ │Router    │ │Router    │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘       │
└──┬──────────────┬──────────────┬────────────────────────────┘
   │              │              │
   ▼              ▼              ▼
┌──────┐   ┌──────────┐   ┌──────────────┐
│Redis │   │Postgres  │   │Agent         │
│Cache │   │TimescaleDB│   │Framework     │
│& Bus │   │          │   │(LLM + Rules) │
└──────┘   └──────────┘   └──────┬───────┘
                                  │
                    ┌─────────────┼─────────────┐
                    ▼             ▼             ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │MCP Server│ │Digital   │ │Safety    │
              │(Tools)   │ │Twin (E+) │ │Engine    │
              └──────────┘ └──────────┘ └──────────┘
```

## System Design

The platform follows **Hexagonal Architecture** (Ports & Adapters) with strict separation between domain logic and infrastructure:

| Layer | Purpose |
|-------|---------|
| **`domain/`** | Core business entities, value objects, and domain events |
| **`ports/`** | Abstract interfaces (contracts) that define system boundaries |
| **`adapters/`** | Concrete implementations of ports (Redis, PostgreSQL, BACnet) |
| **`use_cases/`** | Application-level orchestration logic |
| **`infrastructure/`** | Framework-specific code (routers, middleware, DI) |

### Agent Control Loop

The autonomous agent follows a rigid **Sense → Model → Plan → Reason → Guard → Act → Reflect** cycle:

1. **Sense**: Read live telemetry from BACnet sensors via Redis cache
2. **Model**: Run EnergyPlus digital twin forecast simulation
3. **Plan**: LLM generates an optimal actuation plan
4. **Reason**: LLM evaluates trade-offs and validates the plan
5. **Guard**: Deterministic safety engine enforces ASHRAE limits, equipment bounds, and ramp rates
6. **Act**: Approved commands are dispatched to BACnet actuators
7. **Reflect**: Agent stores outcome in experience memory for continuous improvement

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend API** | FastAPI + Uvicorn | Async REST API, telemetry ingestion, command dispatch |
| **Dashboard** | Streamlit + Plotly | Real-time monitoring, charts, agent observability |
| **Database** | TimescaleDB (PostgreSQL) | Time-series telemetry storage, audit trails |
| **Cache / Bus** | Redis 7 | Hot-state cache, event bus, pub/sub |
| **Object Storage** | MinIO | S3-compatible storage for models and reports |
| **LLM Inference** | vLLM (OpenAI-compatible) | Local LLM serving for autonomous reasoning |
| **Digital Twin** | EnergyPlus | Physics-based building energy simulation |
| **Tracing** | Jaeger (OpenTelemetry) | Distributed tracing across microservices |
| **Metrics** | Prometheus + Grafana | System metrics collection and visualization |
| **Orchestration** | Docker Compose / Kubernetes | Container orchestration and deployment |
| **CI/CD** | GitHub Actions | Automated linting, testing, and deployment |
| **Auth** | JWT (python-jose) | Role-based access control (RBAC) |

---

## Project Structure

```
ai-bms-platform/
├── src/
│   ├── services/
│   │   ├── fastapi_backend/        # Core API service
│   │   │   └── src/
│   │   │       ├── adapters/       # Redis, PostgreSQL, BACnet implementations
│   │   │       ├── domain/         # Telemetry validation, business rules
│   │   │       ├── ports/          # Abstract interfaces (IBACnetGateway)
│   │   │       ├── use_cases/      # Ingest telemetry, dispatch commands
│   │   │       └── infrastructure/ # Routers, middleware, DI container
│   │   ├── streamlit_dashboard/    # Monitoring UI
│   │   │   ├── core/              # API client, session state
│   │   │   ├── components/        # Reusable UI components
│   │   │   └── pages/            # Multi-page app (Dashboard, Sim, Agent, Reports)
│   │   ├── mcp_server/            # Model Context Protocol tool server
│   │   │   └── src/
│   │   │       ├── domain/        # Base tool classes, prompts, security
│   │   │       ├── ports/         # Tool interfaces
│   │   │       ├── adapters/      # Tool implementations (ReadSensors, RunSim, etc.)
│   │   │       └── use_cases/     # Registry, discovery, execution pipeline
│   │   ├── digital_twin/          # EnergyPlus integration service
│   │   │   └── src/
│   │   │       ├── domain/        # Simulation DTOs, configuration
│   │   │       ├── ports/         # IEnergyPlusRunner interface
│   │   │       ├── adapters/      # EnergyPlus process runner
│   │   │       └── use_cases/     # Co-simulation orchestration
│   │   └── safety_engine/         # Deterministic safety guardrails
│   │       └── src/
│   │           ├── domain/        # Anomaly detection, comfort evaluation
│   │           ├── adapters/      # Redis state reader, twin validator
│   │           └── use_cases/     # Plan evaluation, PID fallback
│   ├── agent_framework/           # Autonomous AI agent core
│   │   ├── ports/                 # Abstract agent interfaces
│   │   ├── domain/                # Base classes, state management
│   │   ├── adapters/              # LLM client, memory store, execution
│   │   └── use_cases/             # Policy engine, decision engine, BMS agent
│   └── shared/                    # Shared kernel
│       ├── domain/                # Entities, enums, events, exceptions
│       ├── ports/                 # Repository interfaces
│       ├── schemas/               # Pydantic DTOs (telemetry, commands)
│       └── utils/                 # Logger, correlation ID, time utilities
├── deploy/
│   ├── kubernetes/                # K8s manifests (namespace, deployments, services)
│   ├── helm/                      # Helm chart (Chart.yaml, values.yaml)
│   └── observability/             # Prometheus + Grafana configs
├── docs/ADR/                      # Architecture Decision Records
├── .github/workflows/             # CI/CD pipelines
├── docker-compose.yml             # Full local development stack
├── .env.example                   # Environment variable template
└── DEPLOYMENT_GUIDE.md            # Deployment instructions
```

---

## Quick Start

### Prerequisites
- Python 3.12+
- Docker & Docker Compose
- Node.js (optional, for frontend tooling)

### 1. Local Development (without Docker)

```bash
# Clone and enter
git clone <repo-url>
cd ai-bms-platform

# Set up environment
cp .env.example .env

# Install backend dependencies
cd src/services/fastapi_backend
pip install -r requirements.txt

# Start the backend (gracefully runs without Redis/PostgreSQL)
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# In a new terminal, start the dashboard
cd src/services/streamlit_dashboard
pip install -r requirements.txt
streamlit run app.py
```

### 2. Full Stack (Docker Compose)

```bash
cp .env.example .env
docker-compose up -d --build
```

| Service | URL |
|---------|-----|
| Dashboard | http://localhost:8501 |
| API Docs | http://localhost:8000/docs |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |
| Jaeger | http://localhost:16686 |
| MinIO Console | http://localhost:9001 |

---

## API Endpoints

### Core APIs (`/api/v1/`)
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/telemetry/` | Ingest single zone telemetry |
| POST | `/telemetry/batch` | Ingest batch telemetry |
| GET | `/telemetry/{zone_id}/latest` | Get latest cached reading |
| POST | `/commands/dispatch` | Dispatch actuation commands |
| POST | `/commands/override` | Human operator override |
| GET | `/buildings/` | List managed buildings |
| GET | `/buildings/{id}/zones` | List zones in a building |

### Dashboard APIs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/dashboard/metrics/live` | Live KPI metrics |
| GET | `/dashboard/energy/summary` | Energy timeseries |
| GET | `/dashboard/comfort/summary` | Comfort (PMV) timeseries |
| GET | `/simulation/status` | Digital twin runtime status |
| GET | `/agent/activity/logs` | Agent reasoning trace |

### Infrastructure
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Liveness probe |
| GET | `/ready` | Readiness probe (checks Redis + PostgreSQL) |
| GET | `/metrics` | Prometheus-compatible metrics |

---

## Design Principles

- **SOLID**: Every service adheres to Single Responsibility, Open/Closed, and Dependency Inversion
- **Clean Architecture**: Inner layers never depend on outer layers
- **DDD**: Domain entities are framework-agnostic and immutable
- **Event-Driven**: Domain events propagate state changes via Redis Pub/Sub
- **Safety-First**: All autonomous actions pass through deterministic guardrails before execution
- **Graceful Degradation**: Backend starts and serves dashboard routes even without Redis/PostgreSQL

---

## License

Proprietary — Honeywell Building Technologies
