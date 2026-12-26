# Azure AKS MLOps Platform

![CI](https://github.com/MrDjiego/azure-aks-mlops-platform/actions/workflows/ci.yml/badge.svg)

Production-style MLOps inference platform built on **Kubernetes (AKS & kind)**, **Helm**, **Terraform**, **Prometheus/Grafana**, and **FastAPI**. Designed with a local-first development workflow (`$0` cost) and validated live on Azure with passwordless **ACR** integration.

## Architecture

* **ML Inference API (`app/`):** FastAPI + `scikit-learn` (`HistGradientBoostingClassifier`) in a hardened non-root Docker image (`python:3.11-slim`), with Liveness (`/healthz`), Readiness (`/readyz`), and custom Prometheus metrics (`/metrics`).
* **Kubernetes Packaging (`charts/ml-inference/`):** Reusable Helm Chart with zero-downtime `RollingUpdate`, CPU/RAM limits, **HPA** autoscaling (`1`–`4` replicas at 50% CPU), and optional `ServiceMonitor`.
* **Infrastructure as Code (`infra/`):** Modular Terraform provisioning **AKS** (Free tier control plane, `Standard_B2s_v2`) + **ACR** (Basic) with **Managed Identity** (`AcrPull` RBAC).
* **CI Pipeline (`.github/workflows/ci.yml`):** Automated `helm lint`, `terraform fmt`/`validate`, and `docker build`.

## Validation Results

| Phase | Environment | Verified Outcomes |
| :--- | :--- | :--- |
| **Local Dev & Load Test** | `kind` (v1.32.0) + `metrics-server` + `kube-prometheus-stack` | ~60 RPS peak (16 workers), ~208 ms P95 latency, HPA CPU tracking & Grafana PromQL dashboards. |
| **Cloud Validation** | Azure AKS (`v1.36.6`, `canadacentral`) + ACR | Passwordless `AcrPull` deploy, live `/readyz` & `/predict` (1.39 ms), torn down via `terraform destroy` (`$0` idle cost). |

## Quickstart

### Local (`kind`)
```bash
kind create cluster --name mlops-local
docker build -t ml-inference:1.0.0 ./app
kind load docker-image ml-inference:1.0.0 --name mlops-local
helm upgrade --install ml-inference ./charts/ml-inference \
  --namespace mlops --create-namespace \
  --set serviceMonitor.enabled=false
```

### Cloud (AKS + Terraform)
```bash
cd infra/environments/dev
export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
terraform init && terraform apply
terraform destroy
```
