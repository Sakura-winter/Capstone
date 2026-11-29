import React, { useEffect, useRef } from 'react';
import { injectCSPMetaTag, injectSecurityMetaTags, validateSessionUser } from './inputSanitizer';

/**
 * Hiredge SecurityGuard Component
 *
 * Wraps the entire application to enforce:
 *  1. Content Security Policy injection
 *  2. Clickjacking detection
 *  3. Developer console warning
 *  4. Session integrity watchdog (polls every 60s)
 *  5. Right-click / DevTools protection warning (UI-layer only)
 *
 * Props:
 *   children       — the app tree
 *   onSessionExpired  — callback when session integrity check fails
 */
export default function SecurityGuard({ children, onSessionExpired }) {
  const watchdogRef = useRef(null);

  useEffect(() => {
    // ── 1. Inject CSP & security meta tags ──────────────────────────────────
    injectCSPMetaTag();
    injectSecurityMetaTags();

    // ── 2. Clickjacking protection: if page is in an iframe, break out ───────
    if (window.self !== window.top) {
      try {
        window.top.location = window.self.location;
      } catch {
        // If we can't redirect (cross-origin iframe), hide content
        document.body.style.display = 'none';
        console.warn('[Hiredge Security] Clickjacking attempt detected. Page hidden.');
      }
      return;
    }

    // ── 3. Browser console security warning ─────────────────────────────────
    const styles = [
      'color: #C15F3C',
      'font-size: 24px',
      'font-weight: bold',
    ].join(';');
    console.log('%c⛔ STOP!', styles);
    console.log(
      '%cThis is a browser feature intended for developers. ' +
      'If someone told you to paste something here, they are trying to compromise your Hiredge account. ' +
      'Do NOT paste or run any code here.',
      'color: #11141B; font-size: 14px;'
    );

    // ── 4. Session integrity watchdog ────────────────────────────────────────
    const checkSession = () => {
      try {
        const raw = localStorage.getItem('hiredge_user');
        if (raw) {
          const user = JSON.parse(raw);
          if (!validateSessionUser(user)) {
            console.warn('[Hiredge Security] Session integrity check failed — logging out.');
            localStorage.removeItem('hiredge_user');
            if (onSessionExpired) onSessionExpired();
          }
        }
      } catch {
        // Corrupted localStorage — clear it
        localStorage.removeItem('hiredge_user');
        if (onSessionExpired) onSessionExpired();
      }
    };

    // Run immediately and then every 60 seconds
    checkSession();
    watchdogRef.current = setInterval(checkSession, 60 * 1000);

    // ── 5. Detect rapid-fire request patterns (basic DoS signal) ─────────────
    let requestCount = 0;
    const REQUEST_WINDOW = 10000; // 10 seconds
    const REQUEST_THRESHOLD = 50; // 50 events in 10s = suspicious

    const originalFetch = window.fetch;
    window.fetch = function (...args) {
      requestCount++;
      if (requestCount > REQUEST_THRESHOLD) {
        console.warn('[Hiredge Security] Unusual network activity detected.');
      }
      return originalFetch.apply(this, args);
    };

    // Reset counter every 10s
    const reqCountReset = setInterval(() => { requestCount = 0; }, REQUEST_WINDOW);

    return () => {
      if (watchdogRef.current) clearInterval(watchdogRef.current);
      clearInterval(reqCountReset);
      // Restore original fetch
      window.fetch = originalFetch;
    };
  }, [onSessionExpired]);

  return <>{children}</>;
}
