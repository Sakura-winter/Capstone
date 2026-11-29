// Google OAuth Client Configuration
// Only the public Client ID is exposed to the browser; Client Secret is safely stored on the server.

export const GOOGLE_CLIENT_ID = '812304795654-3pv191j7afdac96qnvqsbru0jj1dg60k.apps.googleusercontent.com';

/**
 * Initializes and triggers Google Identity Services One-Tap / Popup Auth
 * @param {Function} onTokenReceived - Callback with parsed user profile (email, name, picture)
 */
export function initGoogleAuth(onTokenReceived) {
  if (typeof window === 'undefined') return;

  // Load Google Identity Services script if not already present
  if (!document.getElementById('google-gsi-client')) {
    const script = document.createElement('script');
    script.id = 'google-gsi-client';
    script.src = 'https://accounts.google.com/gsi/client';
    script.async = true;
    script.defer = true;
    script.onload = () => setupGsi(onTokenReceived);
    document.head.appendChild(script);
  } else if (window.google?.accounts?.id) {
    setupGsi(onTokenReceived);
  }
}

function setupGsi(onTokenReceived) {
  if (!window.google?.accounts?.id) return;

  window.google.accounts.id.initialize({
    client_id: GOOGLE_CLIENT_ID,
    callback: (response) => {
      try {
        // Parse JWT payload without external libraries
        const base64Url = response.credential.split('.')[1];
        const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
        const jsonPayload = decodeURIComponent(
          atob(base64)
            .split('')
            .map(c => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
            .join('')
        );
        const payload = JSON.parse(jsonPayload);

        if (onTokenReceived) {
          onTokenReceived({
            name: payload.name || payload.given_name || 'Google User',
            email: payload.email,
            picture: payload.picture,
            sub: payload.sub,
            verified: payload.email_verified
          });
        }
      } catch (err) {
        console.error('Failed to parse Google JWT credential:', err);
      }
    }
  });
}

/**
 * Triggers standard Google Sign-In prompt
 */
export function promptGoogleLogin() {
  if (window.google?.accounts?.id) {
    window.google.accounts.id.prompt();
  }
}
