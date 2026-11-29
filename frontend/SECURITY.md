# Hiredge Platform Security Architecture & Protocols
**Specification Document: Multi-Layer Defense-in-Depth Implementation**  
**Compliance Standard:** SIH26134 Ethical & Secure Hiring Architecture  
**Revision:** 2026.1-STABLE  

---

## 1. Executive Summary & Security Philosophy

Hiredge implements a strict **Zero-Trust Defense-in-Depth** model designed to safeguard applicant biographical privacy, candidate cognitive assessment integrity, and corporate proprietary recruiter data. Because modern applications operate across browser boundaries and cloud environments, security is applied layer-by-layer: from client-side sanitization to reverse proxy WAF policies and transport encryption.

```
+------------------------------------------------------------------------------------+
|                                  USER / BROWSER                                    |
|                                                                                    |
|  [ Layer 1: Frontend Input Sanitization & Anti-XSS (inputSanitizer.js) ]           |
|  [ Layer 2: Client-Side Rate Limiter & Anti-Brute-Force (SessionStorage) ]         |
|  [ Layer 3: Anti-Clickjacking & CSP Meta Guards (SecurityGuard.jsx) ]              |
|  [ Layer 4: Session Integrity Watchdog & 8h Expiry Enforcer ]                      |
|  [ Layer 5: Interactive 2FA / Dynamic Distortion CAPTCHA Gateway ]                 |
+------------------------------------------------------------------------------------+
                                         |  HTTPS / TLS 1.3 (Strict HSTS)
                                         v
+------------------------------------------------------------------------------------+
|                         EDGE / CDN & CLOUD DEFENSE                                 |
|                                                                                    |
|  [ Layer 6: Web Application Firewall (WAF) - OWASP Top 10 Ruleset ]               |
|  [ Layer 7: DDoS Mitigation & Global Anycast CDN (Cloudflare / AWS Shield) ]       |
+------------------------------------------------------------------------------------+
                                         |  Encrypted Micro-Tunnel
                                         v
+------------------------------------------------------------------------------------+
|                         BACKEND & DATA LAYER (ISOLATED)                            |
|                                                                                    |
|  [ Layer 8: Spring Boot REST Endpoints (Parameterized Queries / ORM) ]             |
|  [ Layer 9: ClamAV / Malware Scanner on File / Resume Uploads ]                    |
|  [ Layer 10: AES-256 Storage Encryption & Row-Level Authorization (X-Actor-Id) ]  |
+------------------------------------------------------------------------------------+
```

---

## 2. Layer 1: Input Sanitization & SQL Injection Protection

### Frontend Defense (`src/security/inputSanitizer.js`)
Even though SQL queries execute in the backend, the frontend actively neutralizes all structured query strings, comment operators, and injection vectors before constructing payload bodies.

- **Blocked SQL Injection Tokens:**
  - Common SQL commands: `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `DROP`, `CREATE`, `ALTER`, `TRUNCATE`, `EXEC`, `UNION`, `HAVING`, `CAST`, `CONVERT`, `DECLARE`
  - Comment truncators: `--`, `/*`, `#`
  - Tautological attacks: `OR 1=1`, `AND '1'='1'`
  - Stacked queries: `; DROP`, `; DELETE`
  - Hex & time-delay functions: `0x...`, `SLEEP()`, `BENCHMARK()`
- **Anti-XSS Vector Elimination:**
  - Eliminates `<script>`, `<iframe>`, `<object>`, `<embed>`, `<link>`
  - Strips `javascript:`, `vbscript:`, `data:text/html` schemes
  - Strips dynamic inline event handlers (`onload=`, `onerror=`, `onclick=`, `onfocus=`, etc.)
  - Strips `eval()`, `expression()`, `document.cookie`, `document.write`
  - Encodes remaining characters (`<`, `>`, `"`, `'`, `/`, `&`) into safe HTML entities
- **API Client Hook (`src/api/client.js`):**
  - An Axios request interceptor automatically applies recursive `sanitizeObject()` to every outgoing payload body.
  - Automatically suppresses internal SQL or stacktrace errors in responses to prevent reconnaissance leakage.

---

## 3. Layer 2: DDoS & Rate Limiting Defense

### Client-Side Rate-Limiter
- Implemented in `src/security/inputSanitizer.js` via `checkRateLimit()`:
  - **Candidate Gateway:** 5 submission attempts per 60 seconds.
  - **Recruiter Gateway:** 6 credential attempts per 60 seconds.
  - **Captcha 2FA Verification:** 5 validation attempts per 60 seconds.
- **Lockout Mechanism:** If attempts exceed thresholds, the application automatically triggers an anti-brute force cooldown lockout (2x window period) and displays countdown timers in the UI.

### Edge/Server-Side DDoS Mitigation Guidance
In production deployments, Cloudflare or AWS CloudFront + AWS Shield must be configured:
- **Rate Limit Rule:** Maximum 120 requests/minute per source IP for `/api/v1/*`.
- **Auth Endpoint Rule:** Maximum 10 requests/minute per source IP for `/api/v1/auth/*`.
- **Burst Protection:** Drop or issue managed JS-challenge to requests exceeding 50 req/sec.

---

## 4. Layer 3: SSL / TLS Certificates & HTTPS Enforcement

### Requirements
- **Protocol:** TLS 1.3 only (TLS 1.2 minimum acceptable; TLS 1.0/1.1 disabled).
- **Cipher Suites:** ECDHE-ECDSA-AES128-GCM-SHA256, ECDHE-RSA-AES128-GCM-SHA256, ECDHE-ECDSA-AES256-GCM-SHA384, ECDHE-RSA-AES256-GCM-SHA384.
- **HSTS:** `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`

### Nginx Production Configuration Snippet
```nginx
server {
    listen 80;
    server_name hiredge.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name hiredge.example.com;

    ssl_certificate /etc/letsencrypt/live/hiredge.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/hiredge.example.com/privkey.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers on;
    ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305';

    # Security Headers
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Content-Security-Policy "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; img-src 'self' data: blob: https:; connect-src 'self' https://api.hiredge.example.com; frame-ancestors 'none';" always;

    root /var/www/hiredge/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/v1/ {
        proxy_pass http://127.0.0.1:8080/api/v1/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
    }
}
```

---

## 5. Layer 4: Web Application Firewall (WAF) Specification

### Recommended WAF Rules (Cloudflare / AWS WAF / Azure Front Door)
1. **OWASP Core Rule Set (CRS 3.3+):**
   - REQUEST-941: Cross-Site Scripting (XSS)
   - REQUEST-942: SQL Injection (SQLi)
   - REQUEST-930: Local/Remote File Inclusion (LFI/RFI)
   - REQUEST-932: Remote Code Execution (RCE)
2. **Custom Hiredge WAF Rules:**
   - **Block Known Bad Bots:** Block automated scrapers, headless tools without valid browser User-Agents.
   - **Block Geographic Anomalies:** Restrict recruiter admin consoles if outside approved operating regions.
   - **HTTP Protocol Enforcement:** Reject HTTP methods other than `GET`, `POST`, `PATCH`, `DELETE`, `OPTIONS`.

---

## 6. Layer 5: Malware Scanning & Secure File Ingestion

Candidate resumes (`.pdf`, `.docx`) are rich vectors for malicious payload delivery (macros, embedded exploits, PDF JavaScript triggers).

### Ingestion Protocol
1. **MIME-Type & Extension Whitelisting:**
   - Allow exclusively: `application/pdf`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.
   - Reject any executable extensions (`.exe`, `.bat`, `.sh`, `.js`, `.vbs`, `.msi`).
2. **File Size Hard Ceiling:** Maximum 10MB per uploaded resume.
3. **Automated Antivirus Scanning:**
   - Pass uploaded byte stream through ClamAV daemon (`clamd`) before disk storage or S3 bucket placement.
   - Files testing positive for heuristic threats or signature matches are immediately purged and the originating IP logged.
4. **PDF Sanitization:** Strip embedded `/JavaScript`, `/Launch`, `/EmbeddedFiles` actions from PDF structure.

---

## 7. Layer 6: Strong Access Controls & Two-Factor Authentication

### Identity Separation
- **Candidate Gateway:** Independent identity pool focused on candidate demographic shielding (DIR - Demographic Information Redaction).
- **Recruiter Gateway:** Enterprise gateway requiring corporate email domain binding and mandatory 2-Factor Verification.

### Recruiter 2FA Implementation
- **Dynamic Distortion CAPTCHA Engine:**
  - High-entropy 6-character random alphanumeric challenge drawn with canvas noise, random angle arcs, multi-colored distortion grid lines, and character jitter.
  - Case-sensitive verification with rate limiting to prevent optical character recognition (OCR) and automated dictionary bypass.
- **Actor Isolation:** Recruiter requests transmit `X-Actor-Employee-Id` ensuring row-level multi-tenant isolation across enterprise organizations.

---

## 8. Layer 7: Session Integrity & Client-Side Watchdogs

### SecurityGuard Component (`src/security/SecurityGuard.jsx`)
- **Meta Tag Injection:** Injects runtime CSP, Referrer-Policy, and X-Content-Type-Options headers.
- **Clickjacking Protection:** Detects if application is running within an `<iframe>` and breaks out to `window.top` or blanks the viewport if frame-busting is obstructed.
- **DevTools Security Console Warning:** Warns users against Self-XSS attacks.
- **Watchdog Timer:** Periodically verifies that `hiredge_user` session state hasn't been tampered with or expired (hard 8-hour timeout enforcement).

---

## 9. Layer 8: Vulnerability Audit & Code Review Checklist

| Check Item | Status | Verification Method |
|---|---|---|
| No `dangerouslySetInnerHTML` with raw input | PASS | Clean AST scan across `src/` |
| No `eval()` or dynamic `Function()` execution | PASS | Sanitizer strictly removes instances |
| No hardcoded secrets, passwords or API tokens | PASS | Environment variable abstraction |
| Prototype pollution protection | PASS | Checked in `validateSessionUser()` |
| Memory leaks on background intervals | PASS | Clean-up hooks on `useEffect` unmounts |
| Proper CSP meta injection | PASS | Enforced in `SecurityGuard` |
| Form submit rate limiting | PASS | Enforced on Candidate, Recruiter & Captcha forms |

---

*Hiredge Engineering Security Taskforce — SIH26134 Compliant.*
