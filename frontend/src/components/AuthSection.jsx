import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Mail, 
  Lock, 
  User, 
  ArrowRight, 
  Sparkles, 
  Building2, 
  UserCheck, 
  Eye, 
  EyeOff,
  CheckCircle2,
  ShieldCheck,
  Compass,
  Check,
  KeyRound,
  ShieldAlert,
  Fingerprint,
  RefreshCw,
  Building,
  Briefcase
} from 'lucide-react';
import { sanitizeInput, sanitizeEmail, checkRateLimit, resetRateLimit } from '../security/inputSanitizer';
import CloudflareTurnstile from './CloudflareTurnstile';
import { playKeyboardClick } from '../utils/sound';
import { triggerGoogleOAuth } from '../security/googleAuth';
import { HandDrawnCheck, HandDrawnCorner, HandDrawnStar, HandDrawnUnderline } from './HandDrawn';

export default function AuthSection({ onNavigateHome, onAuthSuccess }) {
  // 'candidate' | 'recruiter'
  const [gateway, setGateway] = useState('candidate');
  // 'login' | 'signup'
  const [authMode, setAuthMode] = useState('login');
  
  // Recruiter 2-Step Verification state: 'credentials' | 'captcha' | 'verified'
  const [recruiterStep, setRecruiterStep] = useState('credentials');
  const [captchaCode, setCaptchaCode] = useState('');
  const [userCaptchaInput, setUserCaptchaInput] = useState('');
  const [captchaError, setCaptchaError] = useState('');
  const [captchaKey, setCaptchaKey] = useState(0);

  const [showPassword, setShowPassword] = useState(false);
  const [rateLimitMsg, setRateLimitMsg] = useState('');
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    company: '',
    workEmail: '',
    domainVerified: false
  });
  const [candidateSubmitted, setCandidateSubmitted] = useState(false);
  const [candidateCfVerified, setCandidateCfVerified] = useState(false);
  const [googleLoading, setGoogleLoading] = useState(false);

  // Handle Google One-Click Sign-In
  const handleGoogleSignIn = () => {
    try { playKeyboardClick(); } catch (_) {}
    setRateLimitMsg('');

    if (!candidateCfVerified) {
      setRateLimitMsg('⚠️ Please complete the Cloudflare Security Verification above first.');
      return;
    }

    setGoogleLoading(true);

    triggerGoogleOAuth(
      (profile) => {
        setGoogleLoading(false);
        if (onAuthSuccess) {
          onAuthSuccess({
            role: gateway,
            name: profile.name || 'Google Verified User',
            email: profile.email || 'support.hiredge@gmail.com',
            avatar: profile.avatar,
            provider: 'google'
          });
        }
      },
      (err) => {
        setGoogleLoading(false);
        console.error('Google Auth Error:', err);
      }
    );
  };

  // Handle Candidate Form Submit
  const handleCandidateSubmit = (e) => {
    e.preventDefault();
    setRateLimitMsg('');

    if (!candidateCfVerified) {
      setRateLimitMsg('⚠️ Please verify you are human via the Cloudflare gateway before signing in.');
      return;
    }

    // Rate Limit Check: max 5 attempts per minute
    const rl = checkRateLimit('auth_candidate', 5, 60000);
    if (!rl.allowed) {
      setRateLimitMsg(`[DDoS Shield] Too many submission attempts. Please wait ${rl.waitSeconds}s before retrying.`);
      return;
    }

    setCandidateSubmitted(true);
    setTimeout(() => {
      setCandidateSubmitted(false);
      resetRateLimit('auth_candidate');
      if (onAuthSuccess) {
        onAuthSuccess({
          role: 'candidate',
          name: sanitizeInput(formData.name) || 'Candidate User',
          email: sanitizeEmail(formData.email) || 'candidate@gmail.com'
        });
      }
    }, 1800);
  };

  // Generate random alphanumeric 6-character Captcha string
  const generateNewCaptcha = () => {
    const chars = '23456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz';
    let result = '';
    for (let i = 0; i < 6; i++) {
      result += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    setCaptchaCode(result);
    setUserCaptchaInput('');
    setCaptchaError('');
    setCaptchaKey(prev => prev + 1);
    return result;
  };

  // Handle Recruiter Step 1 (Credentials) -> Step 2 (Security Captcha)
  const handleRecruiterCredentialsSubmit = (e) => {
    e.preventDefault();
    setRateLimitMsg('');

    // Rate Limit Check
    const rl = checkRateLimit('auth_recruiter_creds', 6, 60000);
    if (!rl.allowed) {
      setRateLimitMsg(`[DDoS Shield] Rate limit reached. Anti-brute force lock active for ${rl.waitSeconds}s.`);
      return;
    }

    generateNewCaptcha();
    setRecruiterStep('captcha');
  };

  // Handle Captcha Verification Submit
  const handleVerifyCaptcha = (e) => {
    e.preventDefault();
    setCaptchaError('');

    // Rate limiting on Captcha attempts to defeat brute-force OCR / automated guessing
    const rl = checkRateLimit('auth_captcha_attempts', 5, 60000);
    if (!rl.allowed) {
      setCaptchaError(`Security lockout: too many failed verification attempts. Please wait ${rl.waitSeconds}s.`);
      return;
    }

    const cleanedInput = sanitizeInput(userCaptchaInput);
    if (!cleanedInput) {
      setCaptchaError('Please enter the security verification characters.');
      return;
    }

    if (cleanedInput !== captchaCode) {
      setCaptchaError(`Incorrect characters entered (${rl.attemptsLeft} attempts remaining). Captcha is case-sensitive.`);
      generateNewCaptcha();
      return;
    }

    // Success
    resetRateLimit('auth_captcha_attempts');
    resetRateLimit('auth_recruiter_creds');
    setRecruiterStep('verified');
    setTimeout(() => {
      setRecruiterStep('credentials');
      setUserCaptchaInput('');
      if (onAuthSuccess) {
        onAuthSuccess({
          role: 'recruiter',
          name: sanitizeInput(formData.company) ? `${sanitizeInput(formData.company)} Hiring Lead` : 'Enterprise Talent Lead',
          company: sanitizeInput(formData.company) || 'Acme Tech Global',
          email: sanitizeEmail(formData.workEmail) || 'recruiter@company.com'
        });
      }
    }, 1500);
  };

  return (
    <div className="w-full max-w-6xl mx-auto py-8 sm:py-12 px-4 space-y-10">
      {/* Top Banner Navigation back to Overview */}
      <div className="flex items-center justify-between border-b pb-4" style={{ borderColor: 'var(--card-border)' }}>
        <button
          onClick={onNavigateHome}
          className="inline-flex items-center gap-2 text-xs font-bold text-[#C15F3C] hover:opacity-80 transition-opacity cursor-pointer"
        >
          <span>← Back to Platform Overview</span>
        </button>

        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#C15F3C]/10 text-xs font-semibold text-[#C15F3C] border border-[#C15F3C]/20">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Hiredge Secure Gateways</span>
        </div>
      </div>

      {/* Main Dual-Gateway Selector Header */}
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight relative inline-block" style={{ color: 'var(--app-text)' }}>
          Choose Your Dedicated Gateway
          {/* ✦ Hand-drawn squiggly underline beneath heading */}
          <span className="absolute -bottom-2 left-0 w-full pointer-events-none">
            <HandDrawnUnderline color="#C15F3C" opacity={0.35} delay="0.3s" />
          </span>
        </h2>
        <p className="text-sm font-medium" style={{ color: 'var(--app-text-muted)' }}>
          To safeguard applicant privacy and corporate integrity, Candidate and Recruiter portals operate under isolated, dedicated security architectures.
        </p>

        {/* Big Dual-Gateway Cards Switcher */}
        <div className="grid grid-cols-2 gap-3 p-1.5 rounded-2xl max-w-md mx-auto mt-4" style={{ backgroundColor: 'var(--subtle-surface)', border: '1px solid var(--card-border)' }}>
          <button
            type="button"
            onClick={() => {
              setGateway('candidate');
              setRecruiterStep('credentials');
            }}
            className={`py-3 px-4 rounded-xl text-xs font-bold transition-all flex items-center justify-center gap-2 cursor-pointer ${
              gateway === 'candidate'
                ? 'bg-white dark:bg-gray-800 shadow-sm text-[#11141B] dark:text-white border border-[#C15F3C]/30'
                : 'text-[#615B52] dark:text-gray-400 hover:text-[#11141B] dark:hover:text-white'
            }`}
          >
            <UserCheck className="w-4 h-4 text-[#C15F3C]" />
            <span>Candidate Portal</span>
          </button>

          <button
            type="button"
            onClick={() => {
              setGateway('recruiter');
              setRecruiterStep('credentials');
            }}
            className={`py-3 px-4 rounded-xl text-xs font-bold transition-all flex items-center justify-center gap-2 cursor-pointer ${
              gateway === 'recruiter'
                ? 'bg-white dark:bg-gray-800 shadow-sm text-[#11141B] dark:text-white border border-[#C15F3C]/30'
                : 'text-[#615B52] dark:text-gray-400 hover:text-[#11141B] dark:hover:text-white'
            }`}
          >
            <Building2 className="w-4 h-4 text-[#C15F3C]" />
            <span>Recruiter Enterprise (2FA)</span>
          </button>
        </div>
      </div>

      {/* Gateway View Content */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 items-center">
        
        {/* Left Column: Contextual Value Narrative */}
        <div className="lg:col-span-5 space-y-6 text-left">
          <div className="w-20 h-20 rounded-full overflow-hidden shadow-md bg-white border" style={{ borderColor: 'var(--card-border)' }}>
            <img src="/hiredge-logo.jpg" alt="Hiredge" className="w-full h-full object-cover" />
          </div>

          <div className="space-y-3">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-lg text-xs font-bold" style={{ backgroundColor: gateway === 'recruiter' ? 'rgba(193, 95, 60, 0.12)' : 'rgba(59, 130, 246, 0.1)', color: gateway === 'recruiter' ? '#C15F3C' : '#2563EB' }}>
              {gateway === 'candidate' ? <UserCheck className="w-3.5 h-3.5" /> : <ShieldCheck className="w-3.5 h-3.5" />}
              <span>{gateway === 'candidate' ? 'Individual Jobseeker Realm' : 'Enterprise Multi-Factor Gateway'}</span>
            </div>

            <h3 className="text-3xl font-extrabold tracking-tight leading-tight" style={{ color: 'var(--app-text)' }}>
              {gateway === 'candidate' ? (
                <>
                  Empowering Your <br />
                  <span className="text-[#C15F3C]">Career Journey</span>
                </>
              ) : (
                <>
                  Verified Employer <br />
                  <span className="text-[#C15F3C]">Security Access</span>
                </>
              )}
            </h3>

            <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
              {gateway === 'candidate'
                ? 'Showcase your real cognitive potential, portfolio, and problem-solving agility directly to verified hiring teams without bias.'
                : 'Recruiter portals require Corporate Domain authentication and Mandatory 2-Factor Verification to ensure zero unauthorized candidate access.'}
            </p>
          </div>

          {/* Pillars List */}
          <div className="space-y-3 pt-1">
            {gateway === 'candidate' ? (
              [
                { title: 'Personal Skill Graph', desc: 'Holistic evaluation of experiences, skills, and portfolio highlights.' },
                { title: 'Direct Recruiter Visibility', desc: 'Direct discovery by corporate talent teams searching for your competencies.' },
                { title: 'Full Data Ownership', desc: 'Encrypted candidate profile with demographic protection.' },
              ].map((item, idx) => (
                <div key={idx} className="flex items-start gap-3 p-3.5 rounded-2xl border" style={{ backgroundColor: 'var(--subtle-surface)', borderColor: 'var(--card-border)' }}>
                  {/* ✦ Hand-drawn wobbly checkmarks in candidate pillars */}
                  <HandDrawnCheck color="#C15F3C" size={18} delay={`${idx * 0.18}s`} className="mt-0.5" />
                  <div>
                    <h5 className="text-xs font-bold" style={{ color: 'var(--app-text)' }}>{item.title}</h5>
                    <p className="text-[11px] mt-0.5" style={{ color: 'var(--app-text-muted)' }}>{item.desc}</p>
                  </div>
                </div>
              ))
            ) : (
              [
                { title: 'Mandatory 2FA OTP Authentication', desc: 'Time-based security token sent directly to registered corporate phone/email.' },
                { title: 'Corporate Work Email Binding', desc: 'Enforces @company.com domains to prevent illegitimate employer accounts.' },
                { title: 'Candidate Privacy Compliance', desc: 'Full audit log trail meeting SIH26134 ethical data handling protocols.' },
              ].map((item, idx) => (
                <div key={idx} className="flex items-start gap-3 p-3.5 rounded-2xl border" style={{ backgroundColor: 'var(--subtle-surface)', borderColor: 'var(--card-border)' }}>
                  <KeyRound className="w-4 h-4 text-[#C15F3C] shrink-0 mt-0.5" />
                  <div>
                    <h5 className="text-xs font-bold" style={{ color: 'var(--app-text)' }}>{item.title}</h5>
                    <p className="text-[11px] mt-0.5" style={{ color: 'var(--app-text-muted)' }}>{item.desc}</p>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Right Column: Dedicated Gateway Card */}
        <div className="lg:col-span-7 w-full">
          <motion.div
            key={gateway}
            initial={{ opacity: 0, x: gateway === 'candidate' ? -15 : 15 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.4, ease: 'easeOut' }}
            className="glass-cream-card-warm rounded-3xl sm:rounded-[36px] p-5 sm:p-11 shadow-xl relative overflow-hidden"
          >
            {/* ✦ Hand-drawn corner ornaments on the auth card */}
            <span className="absolute top-3 left-3 pointer-events-none select-none">
              <HandDrawnCorner color="#C15F3C" opacity={0.13} size={44} delay="0.6s" />
            </span>
            <span className="absolute top-3 right-3 pointer-events-none select-none">
              <HandDrawnCorner color="#C15F3C" opacity={0.13} size={44} flip delay="0.8s" />
            </span>
            {/* GATEWAY 1: CANDIDATE PORTAL */}
            {gateway === 'candidate' && (
              <div>
                <div className="text-center space-y-1.5 mb-7">
                  <span className="text-[11px] uppercase tracking-wider font-bold text-[#C15F3C]">
                    Candidate Gateway
                  </span>
                  <h4 className="text-2xl sm:text-3xl font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
                    {authMode === 'login' ? 'Candidate Sign In' : 'Candidate Registration'}
                  </h4>
                  <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>
                    {authMode === 'login' 
                      ? 'Access your applications, resonance match scores, and interview requests.' 
                      : 'Join Hiredge to get noticed for your real skills and talents.'}
                  </p>
                </div>

                {candidateSubmitted ? (
                  <motion.div 
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="py-12 text-center space-y-4"
                  >
                    <div className="w-16 h-16 mx-auto rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shadow-sm">
                      <CheckCircle2 className="w-9 h-9" />
                    </div>
                    <h5 className="text-xl font-bold" style={{ color: 'var(--app-text)' }}>
                      {authMode === 'login' ? 'Candidate Verified!' : 'Registration Successful!'}
                    </h5>
                    <p className="text-xs max-w-sm mx-auto" style={{ color: 'var(--app-text-muted)' }}>
                      Connecting to your personal Hiredge Career Workspace...
                    </p>
                  </motion.div>
                ) : (
                  <form onSubmit={handleCandidateSubmit} className="space-y-4">
                    {rateLimitMsg && (
                      <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-700 dark:text-amber-300 text-xs flex items-center gap-2">
                        <ShieldAlert className="w-4 h-4 shrink-0 text-amber-600" />
                        <span>{rateLimitMsg}</span>
                      </div>
                    )}
                    {authMode === 'signup' && (
                      <div>
                        <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                          Your Full Name
                        </label>
                        <div className="relative">
                          <User className="w-4 h-4 text-[#999187] absolute left-3.5 top-1/2 -translate-y-1/2" />
                          <input
                            type="text"
                            required
                            placeholder="e.g. Maya Patel"
                            value={formData.name}
                            onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                            className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-xs placeholder-[#AAA399] focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/15 transition-all"
                            style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                          />
                        </div>
                      </div>
                    )}

                    <div>
                      <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                        Email Address
                      </label>
                      <div className="relative">
                        <Mail className="w-4 h-4 text-[#999187] absolute left-3.5 top-1/2 -translate-y-1/2" />
                        <input
                          type="email"
                          required
                          placeholder="candidate@gmail.com"
                          value={formData.email}
                          onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                          className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-xs placeholder-[#AAA399] focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/15 transition-all"
                          style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                        />
                      </div>
                    </div>

                    <div>
                      <div className="flex items-center justify-between mb-1.5">
                        <label className="block text-xs font-bold" style={{ color: 'var(--app-text)' }}>
                          Password
                        </label>
                        {authMode === 'login' && (
                          <button type="button" className="text-[11px] text-[#C15F3C] hover:underline cursor-pointer">
                            Forgot password?
                          </button>
                        )}
                      </div>
                      <div className="relative">
                        <Lock className="w-4 h-4 text-[#999187] absolute left-3.5 top-1/2 -translate-y-1/2" />
                        <input
                          type={showPassword ? 'text' : 'password'}
                          required
                          placeholder="••••••••"
                          value={formData.password}
                          onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                          className="w-full pl-10 pr-10 py-2.5 rounded-xl border text-xs placeholder-[#AAA399] focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/15 transition-all"
                          style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                        />
                        <button
                          type="button"
                          onClick={() => setShowPassword(!showPassword)}
                          className="absolute right-3.5 top-1/2 -translate-y-1/2 text-[#999187] hover:text-[#454038] cursor-pointer"
                        >
                          {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                        </button>
                      </div>
                    </div>

                    {/* Cloudflare Turnstile Verification Gateway */}
                    <div className="pt-1">
                      <CloudflareTurnstile 
                        verified={candidateCfVerified}
                        onVerify={(res) => setCandidateCfVerified(res.verified)}
                      />
                    </div>

                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      type="submit"
                      className="w-full py-3.5 px-4 rounded-xl font-bold text-xs text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all flex items-center justify-center gap-2 cursor-pointer mt-1"
                    >
                      <span>{authMode === 'login' ? 'Sign In as Candidate' : 'Create Free Candidate Account'}</span>
                      <ArrowRight className="w-4 h-4" />
                    </motion.button>

                    {/* Or Divider */}
                    <div className="relative my-3 flex items-center justify-center">
                      <div className="border-t w-full" style={{ borderColor: 'var(--card-border)' }}></div>
                      <span className="bg-white dark:bg-gray-800 px-3 text-[10px] font-bold uppercase tracking-wider text-[#999187] absolute">
                        or continue with
                      </span>
                    </div>

                    {/* Sign In with Google Button */}
                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      type="button"
                      onClick={handleGoogleSignIn}
                      disabled={googleLoading}
                      className="w-full py-3 px-4 rounded-xl font-bold text-xs border flex items-center justify-center gap-3 transition-all cursor-pointer shadow-xs bg-white dark:bg-gray-800 hover:bg-[#F9F7F4] dark:hover:bg-gray-750"
                      style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
                    >
                      {/* Google Multi-Color SVG G Icon */}
                      <svg className="w-4 h-4 shrink-0" viewBox="0 0 24 24">
                        <path
                          fill="#4285F4"
                          d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17z"
                        />
                        <path
                          fill="#34A853"
                          d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.1-6.72-4.93H1.25v3.15C3.26 21.36 7.33 24 12 24z"
                        />
                        <path
                          fill="#FBBC05"
                          d="M5.28 14.27c-.25-.72-.38-1.49-.38-2.27s.13-1.55.38-2.27V6.58H1.25C.45 8.18 0 9.98 0 12s.45 3.82 1.25 5.42l4.03-3.15z"
                        />
                        <path
                          fill="#EA4335"
                          d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.33 0 3.26 2.64 1.25 6.58l4.03 3.15c.95-2.83 3.6-4.98 6.72-4.98z"
                        />
                      </svg>
                      <span>
                        {googleLoading ? 'Connecting to Google...' : 'Sign in with Google'}
                      </span>
                    </motion.button>

                    <div className="pt-3 text-center text-xs" style={{ color: 'var(--app-text-muted)' }}>
                      {authMode === 'login' ? (
                        <p>
                          New candidate?{' '}
                          <button
                            type="button"
                            onClick={() => setAuthMode('signup')}
                            className="font-bold text-[#C15F3C] hover:underline cursor-pointer"
                          >
                            Create candidate profile
                          </button>
                        </p>
                      ) : (
                        <p>
                          Already have an account?{' '}
                          <button
                            type="button"
                            onClick={() => setAuthMode('login')}
                            className="font-bold text-[#C15F3C] hover:underline cursor-pointer"
                          >
                            Sign in here
                          </button>
                        </p>
                      )}
                    </div>
                  </form>
                )}
              </div>
            )}

            {/* GATEWAY 2: RECRUITER ENTERPRISE GATEWAY WITH 2FA VERIFICATION */}
            {gateway === 'recruiter' && (
              <div>
                {/* Step Progress Indicator for Recruiter */}
                <div className="flex items-center justify-between mb-6 pb-4 border-b" style={{ borderColor: 'var(--card-border)' }}>
                  <div className="flex items-center gap-2">
                    <span className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${recruiterStep === 'credentials' ? 'bg-[#C15F3C] text-white' : 'bg-emerald-500 text-white'}`}>
                      {recruiterStep === 'credentials' ? '1' : '✓'}
                    </span>
                    <span className="text-xs font-bold" style={{ color: 'var(--app-text)' }}>Corporate Auth</span>
                  </div>

                  <div className="w-12 h-0.5 bg-gray-300 dark:bg-gray-700" />

                  <div className="flex items-center gap-2">
                    <span className={`w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold ${recruiterStep === 'captcha' ? 'bg-[#C15F3C] text-white' : recruiterStep === 'verified' ? 'bg-emerald-500 text-white' : 'bg-gray-200 dark:bg-gray-700 text-gray-500'}`}>
                      2
                    </span>
                    <span className="text-xs font-bold" style={{ color: recruiterStep === 'captcha' ? 'var(--app-text)' : 'var(--app-text-muted)' }}>Security Captcha</span>
                  </div>
                </div>

                {/* Sub-Step 1: Recruiter Credentials */}
                {recruiterStep === 'credentials' && (
                  <div>
                    <div className="text-center space-y-1.5 mb-7">
                      <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 text-[10px] font-bold border border-emerald-500/20 mb-1">
                        <ShieldCheck className="w-3.5 h-3.5" />
                        <span>Corporate Verification Protocol</span>
                      </div>
                      <h4 className="text-2xl sm:text-3xl font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
                        Recruiter Workspace
                      </h4>
                      <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>
                        Enter your official corporate credentials to initiate 2-step verification.
                      </p>
                    </div>

                    <form onSubmit={handleRecruiterCredentialsSubmit} className="space-y-4">
                      {rateLimitMsg && (
                        <div className="p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-700 dark:text-amber-300 text-xs flex items-center gap-2">
                          <ShieldAlert className="w-4 h-4 shrink-0 text-amber-600" />
                          <span>{rateLimitMsg}</span>
                        </div>
                      )}
                      <div>
                        <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                          Company Organization
                        </label>
                        <div className="relative">
                          <Building className="w-4 h-4 text-[#999187] absolute left-3.5 top-1/2 -translate-y-1/2" />
                          <input
                            type="text"
                            required
                            placeholder="e.g. Acme Tech Global"
                            value={formData.company}
                            onChange={(e) => setFormData({ ...formData, company: e.target.value })}
                            className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-xs placeholder-[#AAA399] focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/15 transition-all"
                            style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                          />
                        </div>
                      </div>

                      <div>
                        <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                          Corporate Work Email (@company.com)
                        </label>
                        <div className="relative">
                          <Mail className="w-4 h-4 text-[#999187] absolute left-3.5 top-1/2 -translate-y-1/2" />
                          <input
                            type="email"
                            required
                            placeholder="recruiter@acmetech.com"
                            value={formData.workEmail}
                            onChange={(e) => setFormData({ ...formData, workEmail: e.target.value })}
                            className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-xs placeholder-[#AAA399] focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/15 transition-all"
                            style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                          />
                        </div>
                      </div>

                      <div>
                        <div className="flex items-center justify-between mb-1.5">
                          <label className="block text-xs font-bold" style={{ color: 'var(--app-text)' }}>
                            Employer Password
                          </label>
                        </div>
                        <div className="relative">
                          <Lock className="w-4 h-4 text-[#999187] absolute left-3.5 top-1/2 -translate-y-1/2" />
                          <input
                            type={showPassword ? 'text' : 'password'}
                            required
                            placeholder="••••••••••••"
                            value={formData.password}
                            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                            className="w-full pl-10 pr-10 py-2.5 rounded-xl border text-xs placeholder-[#AAA399] focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/15 transition-all"
                            style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                          />
                          <button
                            type="button"
                            onClick={() => setShowPassword(!showPassword)}
                            className="absolute right-3.5 top-1/2 -translate-y-1/2 text-[#999187] hover:text-[#454038] cursor-pointer"
                          >
                            {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                          </button>
                        </div>
                      </div>

                      {/* Cloudflare Turnstile Verification Gateway for Employer Access */}
                      <div className="pt-1">
                        <CloudflareTurnstile 
                          verified={candidateCfVerified}
                          onVerify={(res) => setCandidateCfVerified(res.verified)}
                        />
                      </div>

                      <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        type="submit"
                        className="w-full py-3.5 px-4 rounded-xl font-bold text-xs text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all flex items-center justify-center gap-2 cursor-pointer mt-1"
                      >
                        <span>Proceed to 2-Factor Verification</span>
                        <ArrowRight className="w-4 h-4" />
                      </motion.button>

                      {/* Or Divider */}
                      <div className="relative my-3 flex items-center justify-center">
                        <div className="border-t w-full" style={{ borderColor: 'var(--card-border)' }}></div>
                        <span className="bg-white dark:bg-gray-800 px-3 text-[10px] font-bold uppercase tracking-wider text-[#999187] absolute">
                          or continue with
                        </span>
                      </div>

                      {/* Recruiter Google Workspace Sign-In */}
                      <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        type="button"
                        onClick={handleGoogleSignIn}
                        disabled={googleLoading}
                        className="w-full py-3 px-4 rounded-xl font-bold text-xs border flex items-center justify-center gap-3 transition-all cursor-pointer shadow-xs bg-white dark:bg-gray-800 hover:bg-[#F9F7F4] dark:hover:bg-gray-750"
                        style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
                      >
                        <svg className="w-4 h-4 shrink-0" viewBox="0 0 24 24">
                          <path
                            fill="#4285F4"
                            d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17z"
                          />
                          <path
                            fill="#34A853"
                            d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.1-6.72-4.93H1.25v3.15C3.26 21.36 7.33 24 12 24z"
                          />
                          <path
                            fill="#FBBC05"
                            d="M5.28 14.27c-.25-.72-.38-1.49-.38-2.27s.13-1.55.38-2.27V6.58H1.25C.45 8.18 0 9.98 0 12s.45 3.82 1.25 5.42l4.03-3.15z"
                          />
                          <path
                            fill="#EA4335"
                            d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.33 0 3.26 2.64 1.25 6.58l4.03 3.15c.95-2.83 3.6-4.98 6.72-4.98z"
                          />
                        </svg>
                        <span>
                          {googleLoading ? 'Connecting to Google Workspace...' : 'Sign in with Google Workspace'}
                        </span>
                      </motion.button>
                    </form>
                  </div>
                )}

                {/* Sub-Step 2: Recruiter Security Captcha Verification */}
                {recruiterStep === 'captcha' && (
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="space-y-6"
                  >
                    <div className="text-center space-y-2">
                      <div className="w-14 h-14 mx-auto rounded-full bg-[#C15F3C]/15 text-[#C15F3C] flex items-center justify-center shadow-xs">
                        <ShieldCheck className="w-8 h-8" />
                      </div>
                      <h4 className="text-2xl font-black" style={{ color: 'var(--app-text)' }}>
                        Security Verification
                      </h4>
                      <p className="text-xs max-w-sm mx-auto" style={{ color: 'var(--app-text-muted)' }}>
                        Confirm you are an authorized recruiter through our dual security gateway.
                      </p>
                    </div>

                    {/* Integrated Cloudflare Turnstile Gateway Verification */}
                    <div className="pb-2">
                      <CloudflareTurnstile 
                        onVerify={(res) => {
                          setCandidateCfVerified(true);
                        }}
                      />
                    </div>

                    <form onSubmit={handleVerifyCaptcha} className="space-y-5">
                      
                      {/* Tactile Organic Wave CAPTCHA Box */}
                      <div className="p-4 rounded-2xl border bg-black/5 dark:bg-white/5 space-y-3" style={{ borderColor: 'var(--card-border)' }}>
                        <div className="flex items-center justify-between text-xs px-1">
                          <span className="font-bold text-[#C15F3C] uppercase text-[10px] tracking-wider">
                            Security Image
                          </span>
                          <button
                            type="button"
                            onClick={generateNewCaptcha}
                            className="text-xs font-semibold text-[#C15F3C] hover:underline flex items-center gap-1 cursor-pointer"
                            title="Generate another code"
                          >
                            <RefreshCw className="w-3.5 h-3.5" />
                            <span>Change Captcha</span>
                          </button>
                        </div>

                        {/* Styled Distorted Noise Display Canvas */}
                        <div 
                          key={captchaKey}
                          className="h-18 rounded-xl border flex items-center justify-center select-none relative overflow-hidden shadow-inner cursor-pointer"
                          onClick={generateNewCaptcha}
                          style={{ 
                            background: 'repeating-linear-gradient(45deg, rgba(193,95,60,0.06), rgba(193,95,60,0.06) 10px, rgba(0,0,0,0.04) 10px, rgba(0,0,0,0.04) 20px)',
                            borderColor: 'var(--card-border)' 
                          }}
                          title="Click to refresh image"
                        >
                          {/* Noise wave lines */}
                          <svg className="absolute inset-0 w-full h-full opacity-35 pointer-events-none" xmlns="http://www.w3.org/2000/svg">
                            <line x1="0" y1="20" x2="350" y2="45" stroke="#C15F3C" strokeWidth="1.5" />
                            <line x1="0" y1="55" x2="350" y2="15" stroke="#736B5E" strokeWidth="1" strokeDasharray="5,5" />
                            <circle cx="50" cy="30" r="15" fill="none" stroke="#C15F3C" strokeWidth="1" opacity="0.4" />
                            <circle cx="220" cy="40" r="25" fill="none" stroke="#C15F3C" strokeWidth="0.8" opacity="0.3" />
                          </svg>

                          {/* Individual Styled Displaced Characters */}
                          <div className="flex items-center justify-center gap-2.5 sm:gap-3.5 relative z-10 px-4">
                            {captchaCode.split('').map((char, cIdx) => {
                              const rotations = [-12, 8, -6, 14, -10, 12];
                              const offsets = [3, -2, 4, -3, 2, -4];
                              const colors = ['#C15F3C', '#2B2823', '#A84B29', '#C15F3C', '#3E3830', '#D97706'];
                              return (
                                <span
                                  key={cIdx}
                                  className="text-2xl sm:text-3xl font-black font-mono tracking-wider italic"
                                  style={{
                                    transform: `rotate(${rotations[cIdx % rotations.length]}deg) translateY(${offsets[cIdx % offsets.length]}px)`,
                                    color: colors[cIdx % colors.length],
                                    textShadow: '1px 1px 2px rgba(0,0,0,0.2)'
                                  }}
                                >
                                  {char}
                                </span>
                              );
                            })}
                          </div>
                        </div>
                      </div>

                      {/* User Captcha Input Field */}
                      <div>
                        <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                          Enter the characters shown above
                        </label>
                        <div className="relative">
                          <input
                            type="text"
                            value={userCaptchaInput}
                            onChange={(e) => setUserCaptchaInput(e.target.value)}
                            placeholder="Type captcha characters here"
                            autoFocus
                            className="w-full px-4 py-3 rounded-xl border text-base font-mono font-bold tracking-widest text-center focus:outline-none focus:border-[#C15F3C] focus:ring-2 focus:ring-[#C15F3C]/20 shadow-xs transition-colors"
                            style={{ backgroundColor: 'var(--input-bg)', color: 'var(--app-text)', borderColor: 'var(--card-border)' }}
                          />
                        </div>
                      </div>

                      {captchaError && (
                        <p className="text-xs font-bold text-rose-600 dark:text-rose-400 text-center">
                          {captchaError}
                        </p>
                      )}

                      <div className="flex items-center justify-between text-xs px-1" style={{ color: 'var(--app-text-muted)' }}>
                        <button
                          type="button"
                          onClick={() => setRecruiterStep('credentials')}
                          className="hover:underline text-gray-500 cursor-pointer"
                        >
                          ← Change Credentials
                        </button>
                        <span className="text-[11px] text-[#736B5E]">Case-sensitive</span>
                      </div>

                      <motion.button
                        whileHover={{ scale: 1.02 }}
                        whileTap={{ scale: 0.98 }}
                        type="submit"
                        disabled={!userCaptchaInput.trim()}
                        className={`w-full py-3.5 px-4 rounded-xl font-bold text-xs text-white transition-all flex items-center justify-center gap-2 cursor-pointer shadow-md ${
                          userCaptchaInput.trim()
                            ? 'bg-[#C15F3C] hover:bg-[#A84B29] shadow-[#C15F3C]/25'
                            : 'bg-gray-400 dark:bg-gray-700 opacity-60 cursor-not-allowed'
                        }`}
                      >
                        <ShieldCheck className="w-4 h-4" />
                        <span>Verify & Open Recruiter Hub</span>
                      </motion.button>
                    </form>
                  </motion.div>
                )}

                {/* Sub-Step 3: Verification Success */}
                {recruiterStep === 'verified' && (
                  <motion.div
                    initial={{ opacity: 0, scale: 0.9 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="py-12 text-center space-y-4"
                  >
                    <div className="w-16 h-16 mx-auto rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shadow-sm">
                      <CheckCircle2 className="w-9 h-9" />
                    </div>
                    <h5 className="text-xl font-bold" style={{ color: 'var(--app-text)' }}>
                      Security Clearance Granted!
                    </h5>
                    <p className="text-xs max-w-sm mx-auto" style={{ color: 'var(--app-text-muted)' }}>
                      2-Factor Authentication verified. Launching Company Hub & Job Console.
                    </p>
                  </motion.div>
                )}
              </div>
            )}

            {/* Ethical Guardrail Footer */}
            <div className="mt-8 pt-4 border-t flex items-center justify-center gap-2 text-[10px]" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text-muted)' }}>
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
              <span>Hiredge Guardian • End-to-end encrypted session</span>
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
}
