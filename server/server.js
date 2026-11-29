import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { connectToMongoDB, getDatabase, disconnectFromMongoDB } from './db.js';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

// Security Middleware: CORS configured to allow local frontend access
app.use(cors({
  origin: ['http://localhost:5173', 'http://127.0.0.1:5173', 'http://localhost:3000'],
  methods: ['GET', 'POST', 'PATCH', 'PUT', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-Requested-With']
}));

// Parse JSON request bodies up to 2MB (prevents payload DoS)
app.use(express.json({ limit: '2mb' }));

// Input validation helper
function sanitizeString(str) {
  if (typeof str !== 'string') return '';
  return str.trim().substring(0, 2048);
}

// ─────────────────────────────────────────────────────────────────────────────
// 1. Health & Connection Verification Route
// ─────────────────────────────────────────────────────────────────────────────
app.get('/api/health', async (req, res) => {
  try {
    const db = getDatabase();
    await db.command({ ping: 1 });
    res.json({
      status: 'UP',
      database: 'MongoDB Atlas',
      cluster: 'clusterhiredge.e3dvx4a.mongodb.net',
      dbName: process.env.DB_NAME || 'hiredge_db',
      timestamp: new Date().toISOString()
    });
  } catch (err) {
    res.status(503).json({
      status: 'DOWN',
      error: 'Database communication error',
      timestamp: new Date().toISOString()
    });
  }
});

// ─────────────────────────────────────────────────────────────────────────────
// 2. Feedback Collection Routes (FeedbackSection.jsx integration)
// ─────────────────────────────────────────────────────────────────────────────
app.post('/api/feedback', async (req, res) => {
  try {
    const { rating, category, message, name, email } = req.body;
    
    if (!rating || !category || !message) {
      return res.status(400).json({ error: 'Rating, category, and message are required fields.' });
    }

    const db = getDatabase();
    const feedbackCollection = db.collection('feedbacks');

    const document = {
      rating: Number(rating),
      category: sanitizeString(category),
      message: sanitizeString(message),
      name: sanitizeString(name) || 'Anonymous User',
      email: sanitizeString(email) || '',
      createdAt: new Date(),
      status: 'new'
    };

    const result = await feedbackCollection.insertOne(document);

    res.status(201).json({
      success: true,
      id: result.insertedId,
      message: 'Feedback securely submitted to MongoDB Atlas!'
    });
  } catch (err) {
    console.error('Error inserting feedback:', err);
    res.status(500).json({ error: 'Failed to record feedback.' });
  }
});

app.get('/api/feedback', async (req, res) => {
  try {
    const db = getDatabase();
    const feedbacks = await db.collection('feedbacks')
      .find({})
      .sort({ createdAt: -1 })
      .limit(20)
      .toArray();

    res.json(feedbacks);
  } catch (err) {
    console.error('Error fetching feedbacks:', err);
    res.status(500).json({ error: 'Failed to fetch feedback records.' });
  }
});

// ─────────────────────────────────────────────────────────────────────────────
// 3. Support Tickets Collection Routes (HelpDeskSection.jsx integration)
// ─────────────────────────────────────────────────────────────────────────────
app.post('/api/tickets', async (req, res) => {
  try {
    const { subject, category, message, email, priority } = req.body;

    if (!subject || !message || !email) {
      return res.status(400).json({ error: 'Subject, message, and contact email are required.' });
    }

    const db = getDatabase();
    const ticketsCollection = db.collection('support_tickets');

    const document = {
      ticketNumber: 'TKT-' + Math.floor(100000 + Math.random() * 900000),
      subject: sanitizeString(subject),
      category: sanitizeString(category) || 'general',
      message: sanitizeString(message),
      email: sanitizeString(email),
      priority: sanitizeString(priority) || 'medium',
      createdAt: new Date(),
      status: 'open',
      assignedTo: 'support.hiredge@gmail.com'
    };

    const result = await ticketsCollection.insertOne(document);

    res.status(201).json({
      success: true,
      ticketNumber: document.ticketNumber,
      id: result.insertedId,
      message: 'Support ticket registered in MongoDB Atlas!'
    });
  } catch (err) {
    console.error('Error inserting ticket:', err);
    res.status(500).json({ error: 'Failed to log support ticket.' });
  }
});

// ─────────────────────────────────────────────────────────────────────────────
// 4. Candidate & Profile Customizations Collection Routes
// ─────────────────────────────────────────────────────────────────────────────
app.post('/api/profiles/sync', async (req, res) => {
  try {
    const { username, email, role, avatar, bio, headline, aura, banner } = req.body;

    if (!email) {
      return res.status(400).json({ error: 'Email is required to sync profile state.' });
    }

    const db = getDatabase();
    const profiles = db.collection('user_profiles');

    const updateDoc = {
      $set: {
        username: sanitizeString(username),
        role: sanitizeString(role) || 'candidate',
        avatar: sanitizeString(avatar),
        bio: sanitizeString(bio),
        headline: sanitizeString(headline),
        aura: sanitizeString(aura),
        banner: sanitizeString(banner),
        updatedAt: new Date()
      },
      $setOnInsert: {
        createdAt: new Date()
      }
    };

    const result = await profiles.updateOne(
      { email: sanitizeString(email) },
      updateDoc,
      { upsert: true }
    );

    res.json({
      success: true,
      matchedCount: result.matchedCount,
      upsertedId: result.upsertedId,
      message: 'Profile synchronized with MongoDB Atlas cloud.'
    });
  } catch (err) {
    console.error('Error syncing profile:', err);
    res.status(500).json({ error: 'Failed to synchronize profile.' });
  }
});

// ─────────────────────────────────────────────────────────────────────────────
// Server Initialization with Database Connection Handshake
// ─────────────────────────────────────────────────────────────────────────────
async function startServer() {
  try {
    await connectToMongoDB();
    const server = app.listen(PORT, () => {
      console.log(`[Hiredge MongoDB Service] Running securely on http://localhost:${PORT}`);
    });

    // Handle termination cleanly
    const shutdown = async () => {
      console.log('\nShutting down server gracefully...');
      server.close(async () => {
        await disconnectFromMongoDB();
        process.exit(0);
      });
    };

    process.on('SIGINT', shutdown);
    process.on('SIGTERM', shutdown);
  } catch (err) {
    console.error('Failed to initialize server due to database connection error:', err);
    process.exit(1);
  }
}

// Start server if executed directly
if (process.env.NODE_ENV !== 'test') {
  startServer();
}

export default app;
