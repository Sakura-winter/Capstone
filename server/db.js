import dns from 'dns';
import { MongoClient, ServerApiVersion } from 'mongodb';
import dotenv from 'dotenv';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Ensure .env is loaded from server directory
dotenv.config({ path: path.join(__dirname, '.env') });

// Configure custom DNS resolution to public reliable resolvers (8.8.8.8, 1.1.1.1)
// to prevent local ISP/Windows SRV query timeouts
try {
  dns.setServers(['8.8.8.8', '1.1.1.1', '8.8.4.4']);
} catch (e) {
  console.warn('DNS resolver override warning:', e.message);
}

const uri = process.env.MONGODB_URI;
const dbName = process.env.DB_NAME || 'hiredge_db';

if (!uri) {
  console.error("FATAL: MONGODB_URI environment variable is not defined in .env");
}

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

/**
 * connectToMongoDB
 * Connects to MongoDB Atlas cluster securely and verifies connectivity.
 */
export async function connectToMongoDB() {
  try {
    if (dbInstance) {
      return { client, db: dbInstance };
    }
    await client.connect();
    // Verify connection with ping
    await client.db(dbName).command({ ping: 1 });
    console.log("You successfully connected to MongoDB!");
    dbInstance = client.db(dbName);
    return { client, db: dbInstance };
  } catch (err) {
    console.error("MongoDB Connection Failed:", err.message);
    throw err;
  }
}

/**
 * getDatabase
 * Returns the active MongoDB database instance.
 */
export function getDatabase() {
  if (!dbInstance) {
    return client.db(dbName);
  }
  return dbInstance;
}

/**
 * disconnectFromMongoDB
 * Gracefully terminates client connection pool.
 */
export async function disconnectFromMongoDB() {
  try {
    await client.close();
    dbInstance = null;
    console.log("MongoDB connection closed cleanly.");
  } catch (err) {
    console.error("Error closing MongoDB connection:", err);
  }
}
