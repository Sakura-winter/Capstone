<div align="center">

  # ⚙️ HIREDGE — Backend Infrastructure & Microservices
  ### *High-Reliability Enterprise REST API & Database Services*

  [![Node.js](https://img.shields.io/badge/Node.js-v20%2B-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)
  [![Express.js](https://img.shields.io/badge/Express-4.x-000000?style=for-the-badge&logo=express&logoColor=white)](https://expressjs.com/)
  [![MongoDB Atlas](https://img.shields.io/badge/MongoDB-Atlas%20Cluster-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/atlas)
  [![Java Spring Boot](https://img.shields.io/badge/Spring%20Boot-3.x-6DB33F?style=for-the-badge&logo=springboot&logoColor=white)](https://spring.io/projects/spring-boot)

</div>

---

## 📖 Table of Contents
- [✨ Architecture Overview](#-architecture-overview)
- [📦 Directory Structure](#-directory-structure)
- [🍃 MongoDB Service (`server/`)](#-mongodb-service-server)
- [☕ Java Spring Boot Matching Engine (`backend/`)](#-java-spring-boot-matching-engine-backend)
- [🔒 Security & Secret Management](#-security--secret-management)
- [🚀 Quick Start & Operations](#-quick-start--operations)

---

## ✨ Architecture Overview

The **Hiredge Backend** features a dual-service architecture designed for maximum performance, compliance, and zero data leakage:

```
[Hiredge Frontend Client]
          │
          ├───► [Node / Express Service (Port 5000)]
          │         │
          │         └───► [MongoDB Atlas Cloud Cluster]
          │               ├── User Profiles & Sessions
          │               ├── Feedback & Testimonials
          │               └── Priority Help Desk Tickets
          │
          └───► [Java Spring Boot Core Engine (Port 8080)]
                    │
                    └───► Cognitive Resume-Job Matching & Bias Audit
```

---

## 📦 Directory Structure

```
Resume-App/
├── server/                         # Node.js + Express MongoDB Microservice
│   ├── db.js                       # MongoDB connection pool & custom DNS resolver
│   ├── server.js                   # REST API routes & health monitoring
│   ├── .env                        # Local secrets (NEVER committed to git)
│   ├── .env.example                # Safe environment template
│   └── package.json                # Dependencies (mongodb, express, cors, dotenv)
│
└── backend/                        # Java Spring Boot Core Engine
    ├── src/main/java/              # Enterprise matching & bias auditing logic
    ├── src/main/resources/         # Application properties & config
    ├── pom.xml                     # Maven build specifications
    └── README.md                   # Spring Boot documentation
```

---

## 🍃 MongoDB Service (`server/`)

### Endpoints Overview

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Live service health & MongoDB connection status. |
| `GET` | `/api/feedback` | Retrieve approved user reviews and testimonials. |
| `POST` | `/api/feedback` | Submit new feedback or platform rating. |
| `POST` | `/api/tickets` | Log an encrypted priority support ticket. |
| `POST` | `/api/profiles/sync` | Securely synchronize candidate/recruiter session data. |

---

## ☕ Java Spring Boot Matching Engine (`backend/`)

The Java service handles heavy machine learning & algorithmic bias evaluations:
* **Resume Parsing & Skill Extraction:** Semantic entity extraction from uploaded resumes.
* **Algorithmic Bias Auditing:** Validates that scoring algorithms remain blind to demographic, gender, age, and geographical indicators.
* **Resonance Scoring:** Calculates candidate-job affinity beyond simple keyword matches.

---

## 🔒 Security & Secret Management

* **Zero Tracked Secrets:** All real MongoDB URIs, Google OAuth Client Secrets, and Cloudflare tokens are excluded via `.gitignore` and audited on every pull request by **Gitleaks**.
* **DNS Resolver Hardening:** Custom DNS servers (`8.8.8.8`, `1.1.1.1`) are hardcoded in `db.js` to guarantee high availability during ISP SRV lookup disruptions.
* **Environment Configuration:**
  ```env
  PORT=5000
  NODE_ENV=development
  MONGODB_URI=mongodb+srv://<username>:<password>@clusterhiredge.e3dvx4a.mongodb.net/
  DB_NAME=hiredge_db
  GOOGLE_CLIENT_ID=<client_id>
  GOOGLE_CLIENT_SECRET=<client_secret>
  ```

---

## 🚀 Quick Start & Operations

### 1. Running the Node MongoDB Service
```bash
cd server
npm install
node server.js
```
The server will start on **`http://localhost:5000`** and log:
```
🍃 Connected to MongoDB Atlas: hiredge_db
🚀 Hiredge Server running at http://localhost:5000
```

### 2. Running the Java Spring Boot Engine
```bash
cd backend
mvn clean spring-boot:run
```
Available at **`http://localhost:8080/api/v1/`**.

---

<div align="center">
  <sub>Protected by <b>Hiredge Guardian</b> • Zero-Trust Database Infrastructure</sub>
</div>
