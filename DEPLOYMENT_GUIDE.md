# Deployment Guide: AI Building Management Platform

This guide outlines how to deploy the AI Building Management Platform in local and production environments.

## Local Development (Docker Compose)

The fastest way to boot the entire stack (FastAPI, Streamlit, PostgreSQL, Redis, MinIO, MCP Server, Digital Twin, and Observability) is using Docker Compose.

1. **Environment Setup**:
   ```bash
   cp .env.example .env
   # Edit .env with your specific API keys or local configurations
   ```

2. **Boot the Stack**:
   ```bash
   docker-compose up -d --build
   ```

3. **Access the Services**:
   - Dashboard: http://localhost:8501
   - API Docs: http://localhost:8000/docs
   - Grafana: http://localhost:3000
   - Prometheus: http://localhost:9090
   - Jaeger UI: http://localhost:16686
   - MinIO Console: http://localhost:9001

## Production Deployment (Kubernetes / Helm)

For production, we use Kubernetes to ensure high availability, scaling, and rolling updates.

1. **Cluster Preparation**:
   Ensure you have a running Kubernetes cluster and `kubectl` configured.
   ```bash
   kubectl apply -f deploy/kubernetes/namespace.yaml
   kubectl apply -f deploy/kubernetes/configmap.yaml
   kubectl apply -f deploy/kubernetes/secret.yaml
   ```

2. **Deploy via Helm**:
   ```bash
   helm upgrade --install ai-bms-platform ./deploy/helm/ai-bms-platform -n ai-bms
   ```

3. **CI/CD Integration**:
   The `.github/workflows/` directory contains workflows to automate Docker image builds and Helm deployments on push to the `main` branch.
