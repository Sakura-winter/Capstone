import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  LifeBuoy, 
  Search, 
  HelpCircle, 
  MessageCircle, 
  Mail, 
  Clock, 
  ShieldCheck, 
  ArrowRight, 
  FileText, 
  Send, 
  CheckCircle2, 
  AlertCircle,
  ExternalLink,
  ChevronDown,
  Layers,
  Sparkles
} from 'lucide-react';

export default function HelpDeskSection({ onNavigate, currentUser }) {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTopic, setSelectedTopic] = useState('all');
  const [ticketSubject, setTicketSubject] = useState('');
  const [ticketEmail, setTicketEmail] = useState(currentUser?.email || '');
  const [ticketCategory, setTicketCategory] = useState('general');
  const [ticketMessage, setTicketMessage] = useState('');
  const [ticketSubmitted, setTicketSubmitted] = useState(false);
  const [activeFaq, setActiveFaq] = useState(null);

  const articles = [
    {
      id: 1,
      category: 'account',
      title: 'How to verify your recruiter enterprise domain credentials',
      snippet: 'Learn how Hiredge verifies corporate work domains and activates your cryptographic hiring pipeline keys.',
      readTime: '2 min read'
    },
    {
      id: 2,
      category: 'privacy',
      title: 'Candidate PII Masking & EEOC Disparate Impact Ratio (DIR)',
      snippet: 'Deep dive into our automated algorithmic bias firewall that masks demographic markers before cognitive tests.',
      readTime: '4 min read'
    },
    {
      id: 3,
      category: 'account',
      title: 'Username change policy and 30-day cooldown rules',
      snippet: 'Understand the strike policy and security cooldown interval required before altering profile usernames.',
      readTime: '1 min read'
    },
    {
      id: 4,
      category: 'technical',
      title: 'Configuring 2FA two-factor authentication on mobile & email',
      snippet: 'Step-by-step instructions for resetting or confirming your 6-digit security OTP keys.',
      readTime: '3 min read'
    },
    {
      id: 5,
      category: 'technical',
      title: 'Resonance Index matching algorithm breakdown',
      snippet: 'Understanding multi-dimensional scoring beyond traditional ATS keyword scanning.',
      readTime: '5 min read'
    }
  ];

  const quickFaqs = [
    {
      q: 'What is the standard response time for support tickets?',
      a: 'Verified candidates and recruiter teams receive guaranteed human responses within 2 business hours. Urgent security/account lock inquiries are prioritized in under 30 minutes.'
    },
    {
      q: 'How do I report an algorithmic bias concern in evaluation results?',
      a: 'You can submit a ticket under "Bias Audit Review" or email support.hiredge@gmail.com directly with your session ID. Every flagged test triggers an automated DIR re-audit.'
    },
    {
      q: 'Can recruiters export candidate resumes without mutual acceptance?',
      a: 'No. Hiredge strictly enforces cryptographic consent. Contact details remain hidden until both recruiter and candidate mutually agree to connect.'
    }
  ];

  const filteredArticles = articles.filter(a => {
    const matchesSearch = a.title.toLowerCase().includes(searchQuery.toLowerCase()) || 
                          a.snippet.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesTopic = selectedTopic === 'all' || a.category === selectedTopic;
    return matchesSearch && matchesTopic;
  });

  const handleTicketSubmit = (e) => {
    e.preventDefault();
    if (!ticketMessage.trim() || !ticketEmail.trim()) return;

    setTicketSubmitted(true);
    setTimeout(() => {
      setTicketSubmitted(false);
      setTicketSubject('');
      setTicketMessage('');
    }, 4000);
  };

  return (
    <div className="w-full max-w-7xl mx-auto space-y-12 pb-20">
      
      {/* Header Banner */}
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <div 
          className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-bold"
          style={{ backgroundColor: 'rgba(193, 95, 60, 0.1)', color: '#C15F3C', border: '1px solid rgba(193, 95, 60, 0.25)' }}
        >
          <LifeBuoy className="w-3.5 h-3.5 text-[#C15F3C]" />
          <span>Hiredge Support & Empathy Desk</span>
        </div>
        <h1 className="text-3xl sm:text-5xl font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
          How Can We Help You Today?
        </h1>
        <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
          Search our knowledge base, review compliance documentation, or open a direct priority ticket with our engineering and empathy desk.
        </p>

        {/* Search Bar */}
        <div className="pt-4 max-w-xl mx-auto">
          <div className="relative">
            <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[#736B5E]" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Search guides, 2FA setup, DIR compliance, policies..."
              className="w-full pl-11 pr-4 py-3 rounded-2xl border text-sm font-medium focus:outline-none focus:border-[#C15F3C] shadow-sm transition-all"
              style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)', color: 'var(--app-text)' }}
            />
          </div>
        </div>
      </div>

      {/* Quick Channels Ribbon */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="rounded-3xl glass-cream-card-warm p-6 border shadow-xs space-y-2 text-center" style={{ borderColor: 'var(--card-border)' }}>
          <div className="w-12 h-12 rounded-2xl bg-[#C15F3C]/10 border border-[#C15F3C]/20 flex items-center justify-center text-[#C15F3C] mx-auto mb-3">
            <Mail className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-sm" style={{ color: 'var(--app-text)' }}>Direct Email Support</h3>
          <p className="text-xs font-semibold text-[#C15F3C]">support.hiredge@gmail.com</p>
          <a 
            href="mailto:support.hiredge@gmail.com" 
            className="inline-block text-[11px] font-semibold text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 hover:bg-emerald-500/20 px-2.5 py-0.5 rounded-full mt-1 transition-colors"
          >
            Email Support (2-Hour SLA)
          </a>
        </div>

        <div className="rounded-3xl glass-cream-card-warm p-6 border shadow-xs space-y-2 text-center" style={{ borderColor: 'var(--card-border)' }}>
          <div className="w-12 h-12 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-600 dark:text-emerald-400 mx-auto mb-3">
            <Clock className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-sm" style={{ color: 'var(--app-text)' }}>Live Desk Hours</h3>
          <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>Monday - Friday (24/5 GMT)</p>
          <span className="inline-block text-[11px] font-semibold text-[#C15F3C] bg-[#C15F3C]/10 px-2.5 py-0.5 rounded-full mt-1">
            Active Now
          </span>
        </div>

        <div className="rounded-3xl glass-cream-card-warm p-6 border shadow-xs space-y-2 text-center" style={{ borderColor: 'var(--card-border)' }}>
          <div className="w-12 h-12 rounded-2xl bg-sky-500/10 border border-sky-500/20 flex items-center justify-center text-sky-600 dark:text-sky-400 mx-auto mb-3">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="font-bold text-sm" style={{ color: 'var(--app-text)' }}>Security & Compliance</h3>
          <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>EEOC DIR · GDPR · SOC2</p>
          <span className="inline-block text-[11px] font-semibold text-sky-600 dark:text-sky-400 bg-sky-500/10 px-2.5 py-0.5 rounded-full mt-1">
            Audit-Grade
          </span>
        </div>
      </div>

      {/* Main Grid: Articles & Direct Ticket Form */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        
        {/* Knowledge Articles */}
        <div className="lg:col-span-7 space-y-5">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
              Knowledge Base & Guides
            </h2>
            
            {/* Filter Pills */}
            <div className="flex gap-1.5 text-xs font-bold">
              {['all', 'account', 'privacy', 'technical'].map(topic => (
                <button
                  key={topic}
                  onClick={() => setSelectedTopic(topic)}
                  className={`px-3 py-1 rounded-xl capitalize transition-all cursor-pointer ${
                    selectedTopic === topic
                      ? 'bg-[#C15F3C] text-white shadow-xs'
                      : 'border text-[#736B5E] dark:text-[#A3ABB8] hover:bg-black/5 dark:hover:bg-white/5'
                  }`}
                  style={{ borderColor: selectedTopic === topic ? '#C15F3C' : 'var(--card-border)' }}
                >
                  {topic}
                </button>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            {filteredArticles.map(article => (
              <div
                key={article.id}
                className="rounded-2xl glass-cream-card-warm p-5 border shadow-xs hover:border-[#C15F3C]/40 transition-all cursor-pointer group"
                style={{ borderColor: 'var(--card-border)' }}
              >
                <div className="flex items-center justify-between text-[11px] font-bold text-[#C15F3C] mb-1.5 uppercase tracking-wider">
                  <span>{article.category}</span>
                  <span className="text-[#736B5E] dark:text-[#A3ABB8] font-normal">{article.readTime}</span>
                </div>
                <h3 className="font-bold text-sm group-hover:text-[#C15F3C] transition-colors" style={{ color: 'var(--app-text)' }}>
                  {article.title}
                </h3>
                <p className="text-xs mt-1 leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
                  {article.snippet}
                </p>
              </div>
            ))}
          </div>

          {/* Collapsible Quick FAQs */}
          <div className="rounded-3xl glass-cream-card-warm p-6 border shadow-xs space-y-4 pt-6" style={{ borderColor: 'var(--card-border)' }}>
            <h3 className="font-bold text-sm tracking-tight" style={{ color: 'var(--app-text)' }}>
              Frequently Clarified Support Inquiries
            </h3>
            <div className="space-y-2.5">
              {quickFaqs.map((faq, idx) => (
                <div key={idx} className="rounded-xl border overflow-hidden" style={{ borderColor: 'var(--card-border)' }}>
                  <button
                    onClick={() => setActiveFaq(activeFaq === idx ? null : idx)}
                    className="w-full p-3.5 text-left text-xs font-bold flex items-center justify-between cursor-pointer hover:bg-black/5 dark:hover:bg-white/5 transition-colors"
                    style={{ color: 'var(--app-text)' }}
                  >
                    <span>{faq.q}</span>
                    <ChevronDown className={`w-4 h-4 transition-transform ${activeFaq === idx ? 'rotate-180 text-[#C15F3C]' : 'text-[#736B5E]'}`} />
                  </button>
                  {activeFaq === idx && (
                    <div className="px-3.5 pb-3.5 text-xs leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
                      {faq.a}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column: Open Priority Support Ticket */}
        <div className="lg:col-span-5 rounded-[32px] glass-cream-card-warm p-6 sm:p-8 border shadow-sm space-y-5" style={{ borderColor: 'var(--card-border)' }}>
          <div>
            <h2 className="text-lg font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
              Open a Support Ticket
            </h2>
            <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--app-text-muted)' }}>
              Get direct assistance from our engineering and empathy team.
            </p>
          </div>

          <form onSubmit={handleTicketSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                Your Email Address
              </label>
              <input
                type="email"
                value={ticketEmail}
                onChange={(e) => setTicketEmail(e.target.value)}
                placeholder="name@company.com"
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                required
              />
            </div>

            <div>
              <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                Topic / Category
              </label>
              <select
                value={ticketCategory}
                onChange={(e) => setTicketCategory(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors cursor-pointer"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
              >
                <option value="general">General Support</option>
                <option value="account">Account & Username Cooldown</option>
                <option value="recruiter">Recruiter 2FA Verification</option>
                <option value="bias">Bias Audit & DIR Compliance</option>
                <option value="technical">Technical Issue</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                Ticket Subject
              </label>
              <input
                type="text"
                value={ticketSubject}
                onChange={(e) => setTicketSubject(e.target.value)}
                placeholder="Brief summary of your inquiry"
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                required
              />
            </div>

            <div>
              <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                Message & Details
              </label>
              <textarea
                rows={4}
                value={ticketMessage}
                onChange={(e) => setTicketMessage(e.target.value)}
                placeholder="Please describe what you are trying to accomplish, any error messages, or questions you have..."
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors resize-none"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                required
              />
            </div>

            {ticketSubmitted && (
              <motion.div
                initial={{ opacity: 0, y: -6 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-2"
              >
                <CheckCircle2 className="w-4 h-4 shrink-0" />
                <span>Ticket #HD-8924 logged! A confirmation email and response will arrive within 2 hours.</span>
              </motion.div>
            )}

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              type="submit"
              className="w-full py-3 rounded-xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center justify-center gap-2"
            >
              <Send className="w-3.5 h-3.5" />
              <span>Submit Priority Ticket</span>
            </motion.button>
          </form>
        </div>

      </div>

    </div>
  );
}
