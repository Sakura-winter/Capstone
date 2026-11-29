/**
 * Hiredge Security Layer — Input Sanitizer & Rate Limiter
 * Layer 1: XSS Prevention, SQL Injection Guards, Rate Limiting
 *
 * All sanitization happens client-side BEFORE data reaches state or API calls.
 * This is defense-in-depth — the backend should also validate, but frontend
 * guards protect against common injection, XSS, and brute-force patterns.
 */

// ─────────────────────────────────────────────────────────────────────────────
// XSS & HTML Injection Patterns
// ─────────────────────────────────────────────────────────────────────────────
const XSS_PATTERNS = [
  /<script[\s\S]*?>[\s\S]*?<\/script>/gi,
  /<iframe[\s\S]*?>[\s\S]*?<\/iframe>/gi,
  /<object[\s\S]*?>[\s\S]*?<\/object>/gi,
  /<embed[\s\S]*?>/gi,
  /<link[\s\S]*?>/gi,
  /javascript\s*:/gi,
  /vbscript\s*:/gi,
  /data\s*:\s*text\/html/gi,
  /on\w+\s*=\s*["'][^"']*["']/gi,   // onerror=, onclick=, onload= etc.
  /on\w+\s*=\s*[^\s>]*/gi,
  /eval\s*\(/gi,
  /expression\s*\(/gi,
  /document\s*\.\s*cookie/gi,
  /document\s*\.\s*write/gi,
  /window\s*\.\s*location/gi,
  /<[^>]*src\s*=\s*["']?\s*javascript/gi,
  /<[^>]*href\s*=\s*["']?\s*javascript/gi,
  /<!--[\s\S]*?-->/g,               // HTML comments (can carry injections)
  /<[^>]*(onfocus|onblur|onchange|onsubmit|onreset|onselect|onkeydown|onkeypress|onkeyup|onmousedown|onmousemove|onmouseout|onmouseover|onmouseup)[^>]*>/gi,
];

// ─────────────────────────────────────────────────────────────────────────────
// SQL Injection Patterns
// ─────────────────────────────────────────────────────────────────────────────
const SQL_PATTERNS = [
  /(\s|'|")?(--|\#|\/\*)/g,            // SQL comment starters
  /\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|TRUNCATE|EXEC|EXECUTE|UNION|HAVING|CAST|CONVERT|DECLARE|FETCH|OPEN|KILL|BACKUP|RESTORE|GRANT|REVOKE)\b/gi,
  /\b(OR|AND)\s+['"]?\d+['"]?\s*=\s*['"]?\d+['"]?/gi, // OR 1=1, AND '1'='1'
  /'\s*(OR|AND)\s+'/gi,
  /;\s*(DROP|DELETE|UPDATE|INSERT|EXEC)/gi,
  /xp_\w+/gi,                          // SQL Server extended procs
  /INFORMATION_SCHEMA/gi,
  /sys\.\w+/gi,
  /char\(\d+\)/gi,                     // CHAR() injection
  /0x[0-9a-fA-F]+/g,                  // Hex encoded SQL
  /SLEEP\s*\(\d+\)/gi,                 // Time-based blind SQLi
  /BENCHMARK\s*\(\d+/gi,              // MySQL benchmark injection
  /LOAD_FILE\s*\(/gi,
  /INTO\s+(OUTFILE|DUMPFILE)/gi,
];

// ─────────────────────────────────────────────────────────────────────────────
// Path Traversal Patterns
// ─────────────────────────────────────────────────────────────────────────────
const PATH_TRAVERSAL_PATTERNS = [
  /\.\.\//g,
  /\.\.\\/g,
  /%2e%2e%2f/gi,
  /%2e%2e%5c/gi,
  /\.\.%2f/gi,
  /\.\.%5c/gi,
];

// ─────────────────────────────────────────────────────────────────────────────
// Core Sanitization Functions
// ─────────────────────────────────────────────────────────────────────────────

/**
 * sanitizeInput(str)
 * Strips XSS vectors, SQL injection patterns, and path traversal from any string.
 * Returns cleaned string safe to place into React state and API payloads.
 */
export function sanitizeInput(str) {
  if (str === null || str === undefined) return '';
  if (typeof str !== 'string') str = String(str);

  let clean = str;

  // Strip XSS patterns
  for (const pattern of XSS_PATTERNS) {
    clean = clean.replace(pattern, '');
  }

  // Strip SQL injection patterns
  for (const pattern of SQL_PATTERNS) {
    clean = clean.replace(pattern, '');
  }

  // Strip path traversal
  for (const pattern of PATH_TRAVERSAL_PATTERNS) {
    clean = clean.replace(pattern, '');
  }

  // HTML-encode remaining angle brackets (belt + suspenders)
  clean = clean
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;');

  // Trim and limit length to prevent DoS via huge payloads
  return clean.trim().substring(0, 2048);
}

/**
 * sanitizeInputLoose(str)
 * Lighter sanitizer for fields like bio/description that allow some punctuation.
 * Only strips dangerous executable patterns, not regular punctuation.
 */
export function sanitizeInputLoose(str) {
  if (!str) return '';
  if (typeof str !== 'string') str = String(str);

  let clean = str;

  // Only strip the truly dangerous XSS / execution patterns
  const dangerous = [
    /<script[\s\S]*?>[\s\S]*?<\/script>/gi,
    /javascript\s*:/gi,
    /eval\s*\(/gi,
    /on\w+\s*=\s*["'][^"']*["']/gi,
    /document\s*\.\s*cookie/gi,
  ];
  for (const p of dangerous) {
    clean = clean.replace(p, '');
  }

  return clean.trim().substring(0, 4096);
}

/**
 * sanitizeEmail(email)
 * RFC 5322 simplified email validation + sanitization.
 * Returns the sanitized email string, or empty string if invalid.
 */
export function sanitizeEmail(email) {
  if (!email) return '';
  const stripped = sanitizeInput(email);
  // RFC5322-ish regex
  const RFC5322 = /^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*\.[a-zA-Z]{2,}$/;
  const decoded = stripped.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&#x2F;/g, '/');
  return RFC5322.test(decoded.trim()) ? decoded.trim().toLowerCase() : '';
}

/**
 * sanitizeUsername(username)
 * Only alphanumeric, underscores, hyphens. 3-30 chars.
 */
export function sanitizeUsername(username) {
  if (!username) return '';
  return username.replace(/[^a-zA-Z0-9_\-]/g, '').substring(0, 30);
}

/**
 * sanitizeObject(obj)
 * Recursively sanitizes all string values in a plain object.
 * Safe to use on API request payloads.
 */
export function sanitizeObject(obj) {
  if (!obj || typeof obj !== 'object') return obj;
  const result = {};
  for (const [key, value] of Object.entries(obj)) {
    if (typeof value === 'string') {
      result[key] = sanitizeInput(value);
    } else if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
      result[key] = sanitizeObject(value);
    } else if (Array.isArray(value)) {
      result[key] = value.map(v => typeof v === 'string' ? sanitizeInput(v) : v);
    } else {
      result[key] = value;
    }
  }
  return result;
}

// ─────────────────────────────────────────────────────────────────────────────
// Rate Limiting (Session-Based, In-Memory + sessionStorage)
// ─────────────────────────────────────────────────────────────────────────────

/**
 * checkRateLimit(key, maxAttempts, windowMs)
 *
 * Tracks attempt counts per key in sessionStorage.
 * Returns: { allowed: bool, attemptsLeft: number, lockoutEndsAt: number|null, waitSeconds: number }
 *
 * Example:
 *   checkRateLimit('auth_login', 5, 60000)  → allow up to 5 attempts per 60s
 */
export function checkRateLimit(key, maxAttempts = 5, windowMs = 60000) {
  const storageKey = `rl_${key}`;
  const now = Date.now();

  let record;
  try {
    const raw = sessionStorage.getItem(storageKey);
    record = raw ? JSON.parse(raw) : null;
  } catch {
    record = null;
  }

  // Reset if window expired
  if (!record || now > record.windowEnd) {
    record = {
      count: 0,
      windowEnd: now + windowMs,
      lockoutUntil: null,
    };
  }

  // Check if currently locked out
  if (record.lockoutUntil && now < record.lockoutUntil) {
    const waitSeconds = Math.ceil((record.lockoutUntil - now) / 1000);
    return {
      allowed: false,
      attemptsLeft: 0,
      lockoutEndsAt: record.lockoutUntil,
      waitSeconds,
    };
  }

  // Clear expired lockout
  if (record.lockoutUntil && now >= record.lockoutUntil) {
    record.lockoutUntil = null;
    record.count = 0;
    record.windowEnd = now + windowMs;
  }

  // Increment count
  record.count += 1;

  // Check if over limit
  if (record.count > maxAttempts) {
    // Lock out for 2x the window period
    record.lockoutUntil = now + windowMs * 2;
    try { sessionStorage.setItem(storageKey, JSON.stringify(record)); } catch {}
    const waitSeconds = Math.ceil(windowMs * 2 / 1000);
    return {
      allowed: false,
      attemptsLeft: 0,
      lockoutEndsAt: record.lockoutUntil,
      waitSeconds,
    };
  }

  try { sessionStorage.setItem(storageKey, JSON.stringify(record)); } catch {}

  return {
    allowed: true,
    attemptsLeft: maxAttempts - record.count,
    lockoutEndsAt: null,
    waitSeconds: 0,
  };
}

/**
 * resetRateLimit(key)
 * Resets the rate limit counter for a given key (call on successful auth).
 */
export function resetRateLimit(key) {
  try {
    sessionStorage.removeItem(`rl_${key}`);
  } catch {}
}

// ─────────────────────────────────────────────────────────────────────────────
// Session Integrity Validator
// ─────────────────────────────────────────────────────────────────────────────

/**
 * validateSessionUser(user)
 * Returns true if the localStorage user object has the expected shape.
 * Prevents session tampering / prototype pollution attacks.
 */
export function validateSessionUser(user) {
  if (!user || typeof user !== 'object') return false;
  if (Array.isArray(user)) return false;

  // Must have role
  const validRoles = ['candidate', 'recruiter'];
  if (!validRoles.includes(user.role)) return false;

  // Must have string name/username
  if (typeof user.name !== 'string' && typeof user.username !== 'string') return false;

  // Check for prototype pollution signatures
  const forbidden = ['__proto__', 'constructor', 'prototype'];
  for (const key of forbidden) {
    if (key in user) return false;
  }

  // Session expiry: 8 hours
  if (user.loginTimestamp) {
    const EIGHT_HOURS = 8 * 60 * 60 * 1000;
    if (Date.now() - user.loginTimestamp > EIGHT_HOURS) return false;
  }

  return true;
}

/**
 * enrichSessionUser(user)
 * Attaches security metadata (loginTimestamp, sessionId) to user on login.
 */
export function enrichSessionUser(user) {
  return {
    ...user,
    loginTimestamp: Date.now(),
    sessionId: crypto.getRandomValues
      ? Array.from(crypto.getRandomValues(new Uint8Array(16))).map(b => b.toString(16).padStart(2, '0')).join('')
      : Math.random().toString(36).substring(2),
  };
}

// ─────────────────────────────────────────────────────────────────────────────
// Content Security Policy Meta Tag Injector
// ─────────────────────────────────────────────────────────────────────────────

/**
 * injectCSPMetaTag()
 * Injects a Content-Security-Policy <meta> tag into <head>.
 * Run once at app startup. This is a best-effort CSP for SPAs —
 * for production, configure CSP as an HTTP response header in your server/CDN.
 */
export function injectCSPMetaTag() {
  if (typeof document === 'undefined') return;

  // Remove any existing CSP meta tag
  const existing = document.querySelector('meta[http-equiv="Content-Security-Policy"]');
  if (existing) existing.remove();

  const csp = [
    "default-src 'self'",
    "script-src 'self' 'unsafe-inline' 'unsafe-eval'", // Vite dev requires unsafe-inline; for prod build, remove unsafe-eval
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
    "font-src 'self' https://fonts.gstatic.com data:",
    "img-src 'self' data: blob: https:",
    "connect-src 'self' http://localhost:8080 https://localhost:8080",
    "frame-ancestors 'none'",           // Clickjacking protection
    "form-action 'self'",
    "base-uri 'self'",
    "object-src 'none'",
    "media-src 'self' blob:",
    "worker-src 'self' blob:",
  ].join('; ');

  const meta = document.createElement('meta');
  meta.httpEquiv = 'Content-Security-Policy';
  meta.content = csp;
  document.head.prepend(meta);
}

/**
 * injectSecurityMetaTags()
 * Injects additional security-related meta tags (X-Frame-Options equivalent, referrer, etc.)
 */
export function injectSecurityMetaTags() {
  if (typeof document === 'undefined') return;

  const securityMetas = [
    { name: 'referrer', content: 'strict-origin-when-cross-origin' },
    { httpEquiv: 'X-Content-Type-Options', content: 'nosniff' },
    { httpEquiv: 'Permissions-Policy', content: 'geolocation=(), microphone=(), camera=()' },
    { name: 'robots', content: 'noindex, nofollow' }, // Prevent indexing of auth/dashboard pages
  ];

  for (const attrs of securityMetas) {
    const selector = attrs.name
      ? `meta[name="${attrs.name}"]`
      : `meta[http-equiv="${attrs.httpEquiv}"]`;

    if (!document.querySelector(selector)) {
      const meta = document.createElement('meta');
      if (attrs.name) meta.name = attrs.name;
      if (attrs.httpEquiv) meta.httpEquiv = attrs.httpEquiv;
      meta.content = attrs.content;
      document.head.appendChild(meta);
    }
  }
}
