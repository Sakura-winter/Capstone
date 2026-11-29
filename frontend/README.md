<div align="center">

  <img src="https://hiredge.pages.dev/favicon.svg" alt="Hiredge Logo" width="110" height="110" style="border-radius: 50%;" />

  # 🌟 HIREDGE (v2.0)
  ### *Thoughtful, Human-Centered Career & Talent Intelligence*

  [![Cloudflare Pages](https://img.shields.io/badge/Deployed%20with-Cloudflare%20Pages-F38020?style=for-the-badge&logo=cloudflare&logoColor=white)](https://hiredge.pages.dev)
  [![Vite 8](https://img.shields.io/badge/Vite-8.3-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
  [![React 19](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
  [![Tailwind CSS v4](https://img.shields.io/badge/Tailwind-v4.3-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)
  [![License](https://img.shields.io/badge/Security-Hiredge%20Guardian-C15F3C?style=for-the-badge)](https://hiredge.pages.dev)

  <p align="center">
    <b>🌐 Live Production URL:</b> <a href="https://hiredge.pages.dev">https://hiredge.pages.dev</a>
  </p>

</div>

---

## 📖 Table of Contents
- [✨ Overview & Philosophy](#-overview--philosophy)
- [🔥 Core Highlights](#-core-highlights)
- [🛡️ Security & Privacy Architecture](#️-security--privacy-architecture)
- [📂 Project Directory Structure](#-project-directory-structure)
- [🚀 Quick Start & Local Run](#-quick-start--local-run)
- [📱 Mobile & Desktop Adaptive Design](#-mobile--desktop-adaptive-design)
- [☁️ Cloudflare Pages Direct Deployment](#️-cloudflare-pages-direct-deployment)
- [🤝 Contributing & Git Hooks](#-contributing--git-hooks)

---

## ✨ Overview & Philosophy

**Hiredge** bridges the gap between ambitious jobseekers and corporate talent acquisition teams through **deep understanding, authentic dialogue, and transparent evaluation**. 

Instead of treating candidates like rows in a database or evaluating resumes purely via cold, rigid keyword scanners:
* **For Candidates:** Unlocks a holistic *Personal Skill Graph*, portfolio visibility, and demographic bias protection.
* **For Employers:** Multi-Factor authenticated corporate portal providing verified talent intelligence and audit-proof candidate privacy.

---

## 🔥 Core Highlights

| Feature | Description |
| :--- | :--- |
| **🔐 Dual Dedicated Gateways** | Independent security realms: **Candidate Portal** and **Recruiter Enterprise Gateway (2FA)**. |
| **🌐 Google OAuth 2.0 Integration** | Fast, one-click sign in for candidates and recruiters with official Google Identity popups. |
| **🛡️ Cloudflare Turnstile Human Gateway** | Bot detection and anti-abuse verification gateway protecting all authentication endpoints. |
| **🔊 Real-Time Tactile Switch Audio** | Web Audio API mechanical keyboard feedback on all navigation tabs, buttons, and switches. |
| **📱 Mobile Responsive Engine** | Horizontal touch scrolling navigation, responsive card viewports, and zero distortion across phones & 4K screens. |
| **🌓 Fluid Theme Switcher** | Instant toggle between warm cream light mode and midnight dark mode. |

---

## 🛡️ Security & Privacy Architecture

Hiredge operates with an **8-Layer Zero-Trust Security Protocol**:

```
[Incoming Request] ──► [Cloudflare Edge WAF & SSL]
                              │
                              ▼
                      [Hiredge Guardian]
  ┌────────────────────────────────────────────────────────┐
  │  1. In-Browser Dynamic Content Security Policy (CSP)    │
  │  2. Frame-Busting Anti-Clickjacking Watchdog           │
  │  3. Real-Time Regex XSS / SQLi Sanitizer Interceptors │
  │  4. Client-Side Leaky-Bucket Rate Limiter (Anti-DDoS)  │
  │  5. Cloudflare Turnstile Human Proof Verification     │
  │  6. Session Hash Integrity & Token Expiration Timer    │
  └────────────────────────────────────────────────────────┘
```

---

## 📂 Project Directory Structure

```
frontend/
├── public/
│   ├── favicon.svg             # Circular brand SVG favicon with warm border
│   ├── hiredge-logo.jpg        # Official Hiredge lightbulb logo
│   └── _redirects              # Cloudflare SPA routing fallback (/* -> /index.html 200)
├── src/
│   ├── api/
│   │   └── client.js           # Axios REST client with auto-sanitization interceptors
│   ├── components/
│   │   ├── AuthSection.jsx     # Dual-Gateway (Candidate / Recruiter) login & signup
│   │   ├── CloudflareTurnstile.jsx # Interactive Cloudflare Turnstile widget
│   │   ├── Navbar.jsx          # Glassmorphic header with mechanical sound feedback
│   │   ├── LandingPage.jsx     # Platform philosophy & dynamic narrative
│   │   ├── AboutSection.jsx    # Vision, ethics & architectural mission
│   │   ├── FAQSection.jsx      # Tactile accordion knowledge base
│   │   ├── FeedbackSection.jsx # Community reviews & feedback submission
│   │   └── HelpDeskSection.jsx # Priority support ticketing & live status
│   ├── security/
│   │   ├── googleAuth.js       # Google OAuth 2.0 popup handler
│   │   ├── inputSanitizer.js   # XSS/SQLi sanitization, session validator & rate limiter
│   │   └── SecurityGuard.jsx   # Top-level CSP injector & clickjacking watchdog
│   ├── utils/
│   │   └── sound.js            # Native Web Audio API mechanical switch synthesizer
│   ├── App.jsx                 # Ecosystem master orchestrator
│   └── main.jsx                # React 19 application entry point
├── index.html                  # HTML5 base template with circular favicon
├── vite.config.js              # Vite 8 build configurations
└── package.json                # Dependencies and scripts
```

---

## 🚀 Quick Start & Local Run

### 1. Prerequisites
- **Node.js**: `v20+` or `v22+`
- **npm**: `v10+`

### 2. Setup
```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Launch development server
npm run dev
```

Visit **`http://localhost:5173`** in your browser.

### 3. Production Build
```bash
npm run build
```
Generates an optimized, minified production build in the `dist/` directory ready for deployment.

---

## 📱 Mobile & Desktop Adaptive Design

Hiredge is engineered with adaptive viewports:
* **Desktop / Laptop (> 1024px):** Spacious glassmorphic header, expansive side-by-side authentication gateway, and full navigation labels.
* **Mobile Phones (< 768px):** 
  * Header nav automatically transforms into an **interactive horizontal touch scroll**.
  * Gateway cards collapse into responsive, thumb-friendly touch pads.
  * Desktop frame integrity is completely preserved without breaking aspect ratios.

---

## ☁️ Cloudflare Pages Direct Deployment

To push your latest build directly to production:
1. Run `npm run build` inside `frontend/`.
2. Open your Cloudflare Pages dashboard (**Workers & Pages** -> **`hiredge`**).
3. Click **Create deployment**.
4. Drag and drop the `dist/` folder into the upload window.
5. Live within seconds at **[https://hiredge.pages.dev](https://hiredge.pages.dev)**!

---

<div align="center">
  <sub>Protected by <b>Hiredge Guardian</b> • End-to-end encrypted session integrity</sub>
</div>
