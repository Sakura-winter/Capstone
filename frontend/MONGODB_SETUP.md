# Hiredge MongoDB Atlas Integration & Architecture Guide

**Security Classification:** Strict Environment Isolation (Zero Secret Leakage)  
**Cluster:** `clusterhiredge.e3dvx4a.mongodb.net`  
**Database:** `hiredge_db`  
**Driver:** Official MongoDB Node.js Driver (`v6.12.0+`)  
**Architecture Pattern:** Dedicated Backend Service Isolation Layer  

---

## 1. Security Architecture & Threat Model

In modern cloud security, **MongoDB connection strings with credentials must NEVER be placed in client-side React/Vite frontend code**. If imported into frontend code, connection strings become visible in compiled production JavaScript bundles and browser DevTools network tabs.

To protect your cluster:
1. **Isolated Service Layer:** All MongoDB database operations run inside a dedicated Node.js service (`server/`).
2. **Environment Variable Shielding:** The MongoDB connection string and credentials reside exclusively in server `.env` files.
3. **Git Hygiene:** Both `.env` files and `node_modules` are permanently ignored via `.gitignore` in both the server and frontend repositories.
4. **Sanitized REST Endpoints:** The frontend communicates with MongoDB through clean, rate-limited REST endpoints over `http://localhost:5000/api/*`.
5. **DNS Resilience:** Configured Google Public DNS resolvers (`8.8.8.8`, `1.1.1.1`) inside `server/db.js` to guarantee seamless `mongodb+srv://` SRV record resolution across all network topologies.

```
+---------------------------+         +-------------------------------+         +--------------------------------+
|                           |  HTTP   |                               | TLS 1.3 |                                |
|    Hiredge Frontend       | ------> |    Hiredge Node Service       | ------> |    MongoDB Atlas Cloud         |
|   (React 18 / Vite 8.3)   |  JSON   |    (Express / mongodb v6)     | Wire    | (clusterhiredge.e3dvx4a.net)   |
|                           |         |     [ENV: MONGODB_URI]        | Proto   |                                |
+---------------------------+         +-------------------------------+         +--------------------------------+
      Port: 5173                                  Port: 5000                              hiredge_db
```

---

## 2. Directory Structure & Key Files

```
Resume-App/
├── server/
│   ├── .env                    # Actual credentials (NEVER committed to git)
│   ├── .env.example            # Sanitized template for team members
│   ├── .gitignore              # Ignores .env and node_modules
│   ├── package.json            # Node service dependencies (mongodb, express, cors, dotenv)
│   ├── db.js                   # Connection pool manager with connectToMongoDB & disconnect
│   └── server.js               # REST API endpoints for feedbacks, tickets, and user profiles
├── frontend/
│   └── src/api/client.js       # Client bindings (api.mongo.*)
└── MONGODB_SETUP.md            # This documentation file
```

---

## 3. Database Connection Implementation (`server/db.js`)

```javascript
import dns from 'dns';
import { MongoClient, ServerApiVersion } from 'mongodb';
import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

dotenv.config({ path: path.join(__dirname, '.env') });

// Guarantee reliable SRV DNS resolution
try {
  dns.setServers(['8.8.8.8', '1.1.1.1', '8.8.4.4']);
} catch (e) {}

const uri = process.env.MONGODB_URI;
const dbName = process.env.DB_NAME || 'hiredge_db';

const client = new MongoClient(uri, {
  serverApi: {
    version: ServerApiVersion.v1,
    strict: true,
    deprecationErrors: true,
  },
  connectTimeoutMS: 15000,
  socketTimeoutMS: 45000,
});

let dbInstance = null;

export async function connectToMongoDB() {
  try {
    if (dbInstance) return { client, db: dbInstance };
    await client.connect();
    await client.db(dbName).command({ ping: 1 });
    console.log("You successfully connected to MongoDB!");
    dbInstance = client.db(dbName);
    return { client, db: dbInstance };
  } catch (err) {
    console.error("MongoDB Connection Failed:", err.message);
    throw err;
  }
}

export async function disconnectFromMongoDB() {
  await client.close();
  dbInstance = null;
  console.log("MongoDB connection closed cleanly.");
}
```

---

## 4. Collections Design

### 1. `feedbacks` Collection
Stores user reviews, star ratings, and platform improvement notes submitted via the Feedback section.
- `rating` (Number): 1 to 5 stars
- `category` (String): e.g. "Platform Experience", "Algorithm Fairness", "UI/UX"
- `message` (String): Cleaned user review text
- `name` (String): User's display name or 'Anonymous'
- `email` (String): Contact email
- `createdAt` (ISODate): Submission timestamp
- `status` (String): "new" | "reviewed"

### 2. `support_tickets` Collection
Captures inquiries submitted via the Help Desk or assigned to `support.hiredge@gmail.com`.
- `ticketNumber` (String): e.g. "TKT-489123"
- `subject` (String): Ticket subject
- `category` (String): "general" | "bias_review" | "2fa_auth" | "account"
- `message` (String): Problem description
- `email` (String): Requester email
- `priority` (String): "low" | "medium" | "high" | "urgent"
- `assignedTo` (String): `support.hiredge@gmail.com`
- `createdAt` (ISODate): Creation timestamp
- `status` (String): "open" | "in_progress" | "resolved"

### 3. `user_profiles` Collection
Maintains candidate aura, bio, banner, and demographic protection settings synced from the Profile Customization Studio.
- `email` (String, Unique Index): Account identifier
- `username` (String): User handle
- `role` (String): "candidate" | "recruiter"
- `avatar` (String): Active avatar selection or base64
- `headline` (String): Professional summary
- `aura` (String): Cognitive aura glow selection
- `banner` (String): Selected cover style
- `updatedAt` (ISODate): Last sync timestamp

---

## 5. Starting the Service

1. Open a terminal in `Resume-App/server`:
   ```bash
   cd server
   npm install
   npm start
   ```
2. Verify the connection:
   ```bash
   # Output should indicate:
   # You successfully connected to MongoDB!
   # [Hiredge MongoDB Service] Running securely on http://localhost:5000
   ```
3. Test Health Endpoint in browser or curl:
   ```bash
   curl http://localhost:5000/api/health
   # Returns: {"status":"UP","database":"MongoDB Atlas", ...}
   ```
