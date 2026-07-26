# ADR 002: Kubernetes Deployment Strategy

## Status
Accepted

## Context
The AI BMS platform consists of microservices with vastly different scaling profiles. The Streamlit dashboard requires low resources, the FastAPI backend requires medium resources and high concurrency, and the vLLM inference engine requires dedicated GPU node scheduling.

## Decision
We will use Kubernetes (K8s) as the production orchestrator, managed via Helm.
- Services will be split into independent Deployments.
- Inference services will use `nodeSelector` or `tolerations` to ensure scheduling on GPU-enabled nodes.
- Secrets and configurations will be injected via `ConfigMap` and `Secret` resources to decouple config from images.

## Consequences
- Increases operational complexity compared to a monolith.
- Requires CI/CD pipelines to build multiple container images and push them to a registry before triggering a Helm upgrade.
