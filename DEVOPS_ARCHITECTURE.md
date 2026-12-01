# Hiredge — Docker, Kubernetes & CI/CD Architecture

This document describes the containerized architecture, local Docker Compose orchestration, production Kubernetes manifests, and automated CI/CD pipelines for the **Hiredge** platform.

---

## 1. End-to-End Architecture

```
Developer Push (main / resume_frontend)
   │
   ├──► GitHub Actions: ci.yml (Security & Build Gates)
   │       ├── Gitleaks Secret Scanner
   │       ├── .env Leak Audit
   │       ├── Frontend Vite Build & Oxlint
   │       └── Backend Maven Build & Test
   │
   └──► GitHub Actions: cd-docker-k8s.yml (Container & K8s Delivery)
           ├── 1. kubectl kustomize k8s/ validation
           ├── 2. Matrix Docker Build & Push → ghcr.io/harshit-mehta-dev/*
           │       ├── hiredge-frontend (Nginx + React 18 + Vite 8)
           │       ├── hiredge-backend (Java 21 + Spring Boot 3.3.4)
           │       └── hiredge-mongo-service (Node 20 + Express + MongoDB)
           └── 3. Kubernetes Rollout (kubectl apply -k k8s/)
```

---

## 2. Docker Images & Multi-Stage Builds

| Service | Dockerfile | Base Builder | Runtime Image | Port | Healthcheck |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Frontend** | `frontend/Dockerfile` | `node:20-alpine` | `nginx:1.27-alpine` | `80` | `GET /healthz` |
| **Backend** | `backend/Dockerfile` | `maven:3.9.9-eclipse-temurin-21-alpine` | `eclipse-temurin:21-jre-alpine` (non-root) | `8080` | `GET /api/v1/health` |
| **Mongo Service** | `server/Dockerfile` | — | `node:20-alpine` (non-root) | `5000` | `GET /health` |

### Local Orchestration (`docker-compose.yml`)

Run the entire 4-container stack (`frontend`, `backend`, `mongo-service`, `mongodb`) on a dedicated bridge network (`hiredge-net`):

```bash
# Build and start all services
docker compose up --build -d

# View container health & logs
docker compose ps
docker compose logs -f

# Stop and remove containers
docker compose down
```

- **Frontend**: `http://localhost` (Nginx serves the SPA and proxies `/api/*` to `http://backend:8080/api/*`)
- **Backend API**: `http://localhost:8080`
- **Mongo Service**: `http://localhost:5000`

---

## 3. Kubernetes Architecture (`k8s/`)

All Kubernetes resources live in the dedicated `hiredge` namespace and are managed via **Kustomize** (`k8s/kustomization.yaml`).

| Manifest | Resource | Purpose |
| :--- | :--- | :--- |
| `00-namespace.yaml` | `Namespace` | Isolates all Hiredge workloads in `hiredge` |
| `01-configmap.yaml` | `ConfigMap` | Non-sensitive runtime config (`SPRING_PROFILES_ACTIVE`, ports) |
| `02-secret.yaml` | `Secret` | Sensitive credentials (`MONGODB_URI`, `DEEPSEEK_API_KEY`) |
| `03-frontend.yaml` | `Deployment` + `Service` | 2-replica Nginx frontend with liveness/readiness probes |
| `04-backend.yaml` | `Deployment` + `Service` | 2-replica Spring Boot API with JVM container memory limits |
| `05-mongo-service.yaml` | `Deployment` + `Service` | Node.js MongoDB integration service |
| `06-ingress.yaml` | `Ingress` | NGINX Ingress routing `/` → `frontend` and `/api` → `backend` |
| `07-hpa.yaml` | `HorizontalPodAutoscaler` | Auto-scales `frontend` (2–6 pods) and `backend` (2–8 pods) |

### Deploying to Kubernetes

```bash
# Preview rendered manifests
kubectl kustomize k8s/

# Apply the entire stack
kubectl apply -k k8s/

# Verify pods, services, ingress, and HPA
kubectl get all -n hiredge
```

---

## 4. CI/CD Pipeline Integration

- **CI (`ci.yml`)**: Runs on every push/PR across `main`, `resume_frontend`, `frontend`, `backend`, and `server` branches. Enforces Gitleaks secret scanning, `.env` leak checks, frontend Vite build, and backend Maven tests.
- **CD (`cd-docker-k8s.yml`)**: Runs on pushes to `main` and `resume_frontend`. Validates `k8s/` with `kubectl kustomize`, builds & pushes all three Docker images to `ghcr.io` with GitHub Actions layer caching, and automatically deploys to Kubernetes if `KUBECONFIG_B64` is configured in repository secrets.

---

## 5. Nagios Monitoring, Puppet & Ansible Automation

### Nagios Core (`http://localhost:8082/nagios/`)
- **Docker Compose**: Runs `jasonrivers/nagios:latest` on port `8082` (`http://localhost:8082/nagios/`).
- **Host & Service Checks** (`monitoring/nagios/hiredge.cfg`): Monitors `hiredge-frontend` (`/healthz`), `hiredge-backend` (`/api/v1/health`), and `hiredge-mongo-service` (TCP `5000`).
- **Kubernetes**: Deployed via `k8s/08-nagios.yaml` inside the `hiredge` namespace.

### Puppet (`infra/puppet/manifests/site.pp`)
Enforces declarative node state: installs `docker.io`, `nagios-nrpe-server`, and `nagios-plugins`, keeps services running, and configures `/etc/nagios/nrpe.d/hiredge.cfg`.
```bash
puppet apply infra/puppet/manifests/site.pp
```

### Ansible (`infra/ansible/playbook.yml`)
Automates provisioning, brings up the full `docker-compose.yml` stack, and verifies `http://localhost:8082/nagios/` is reachable:
```bash
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbook.yml
```
