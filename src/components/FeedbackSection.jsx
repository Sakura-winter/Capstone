import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  MessageSquarePlus, 
  Star, 
  Send, 
  CheckCircle2, 
  Sparkles, 
  ThumbsUp, 
  Heart, 
  Lightbulb, 
  Bug, 
  Smile, 
  ShieldCheck,
  TrendingUp,
  MessageCircle,
  HelpCircle,
  UserCheck
} from 'lucide-react';

export default function FeedbackSection({ onNavigate, currentUser }) {
  const [category, setCategory] = useState('experience'); // 'experience' | 'idea' | 'bug' | 'resonance'
  const [rating, setRating] = useState(5);
  const [feedbackText, setFeedbackText] = useState('');
  const [name, setName] = useState(currentUser?.name || currentUser?.username || '');
  const [email, setEmail] = useState(currentUser?.email || '');
  const [submitted, setSubmitted] = useState(false);
  const [recentFeedbacks, setRecentFeedbacks] = useState([
    {
      id: 1,
      name: 'Aditya Verma',
      role: 'Staff ML Engineer',
      type: 'resonance',
      rating: 5,
      date: '2 hours ago',
      comment: 'The algorithmic masking in DIR assessment completely changes the hiring game. Real cognitive evaluation without superficial keywords!'
    },
    {
      id: 2,
      name: 'Sarah Jenkins',
      role: 'Talent Acquisition Director',
      type: 'experience',
      rating: 5,
      date: 'Yesterday',
      comment: 'The tactile FAQ drawer and recruiter 2FA verification process give our corporate team tremendous confidence in candidate data privacy.'
    },
    {
      id: 3,
      name: 'Priya Sharma',
      role: 'Full Stack Candidate',
      type: 'idea',
      rating: 5,
      date: '2 days ago',
      comment: 'Love the beta experience and dark mode contrast! Excited for Q2 2026 automated live coding benchmark release.'
    }
  ]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!feedbackText.trim()) return;

    const newEntry = {
      id: Date.now(),
      name: name.trim() || 'Anonymous Member',
      role: currentUser?.role === 'recruiter' ? 'Verified Recruiter' : 'Hiredge Member',
      type: category,
      rating,
      date: 'Just now',
      comment: feedbackText.trim()
    };

    setRecentFeedbacks([newEntry, ...recentFeedbacks]);
    setSubmitted(true);
    setTimeout(() => {
      setSubmitted(false);
      setFeedbackText('');
    }, 3000);
  };

  const categories = [
    { id: 'experience', label: 'Platform Experience', icon: Smile, color: '#C15F3C' },
    { id: 'idea', label: 'Feature Suggestion', icon: Lightbulb, color: '#D97706' },
    { id: 'resonance', label: 'DIR & Resonance Match', icon: Sparkles, color: '#059669' },
    { id: 'bug', label: 'Report Issue', icon: Bug, color: '#E11D48' }
  ];

  return (
    <div className="w-full max-w-7xl mx-auto space-y-12 pb-20">
      
      {/* Header Banner */}
      <div className="text-center max-w-2xl mx-auto space-y-3">
        <div 
          className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-bold"
          style={{ backgroundColor: 'rgba(193, 95, 60, 0.1)', color: '#C15F3C', border: '1px solid rgba(193, 95, 60, 0.25)' }}
        >
          <MessageSquarePlus className="w-3.5 h-3.5 text-[#C15F3C]" />
          <span>Community Voice & Product Feedback</span>
        </div>
        <h1 className="text-3xl sm:text-5xl font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
          Shape The Future of Hiredge
        </h1>
        <p className="text-sm font-medium leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
          Your honest impressions directly guide our 2026 roadmap. Whether sharing suggestions, rating our bias-free matching engine, or proposing enhancements — every voice counts.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        
        {/* Left Column: Interactive Feedback Form */}
        <div className="lg:col-span-7 rounded-[32px] glass-cream-card-warm p-6 sm:p-8 border shadow-sm space-y-6" style={{ borderColor: 'var(--card-border)' }}>
          <div>
            <h2 className="text-xl font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
              Submit Your Insights
            </h2>
            <p className="text-xs font-medium mt-0.5" style={{ color: 'var(--app-text-muted)' }}>
              Directly routed to the Hiredge core design and engineering guild.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Category Selector */}
            <div>
              <label className="block text-xs font-bold mb-2" style={{ color: 'var(--app-text)' }}>
                Select Category
              </label>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                {categories.map((c) => {
                  const Icon = c.icon;
                  const isSelected = category === c.id;
                  return (
                    <button
                      key={c.id}
                      type="button"
                      onClick={() => setCategory(c.id)}
                      className={`p-3 rounded-2xl border text-xs font-bold flex flex-col items-center gap-1.5 transition-all cursor-pointer ${
                        isSelected 
                          ? 'bg-[#C15F3C]/10 border-[#C15F3C] text-[#C15F3C] shadow-xs' 
                          : 'hover:bg-black/5 dark:hover:bg-white/5 border-transparent text-[#736B5E] dark:text-[#A3ABB8]'
                      }`}
                      style={{ borderColor: isSelected ? '#C15F3C' : 'var(--card-border)', backgroundColor: isSelected ? undefined : 'var(--card-bg)' }}
                    >
                      <Icon className="w-4 h-4" style={{ color: isSelected ? '#C15F3C' : c.color }} />
                      <span className="text-center line-clamp-1">{c.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Experience Rating */}
            <div>
              <label className="block text-xs font-bold mb-2" style={{ color: 'var(--app-text)' }}>
                Overall Experience Rating
              </label>
              <div className="flex items-center gap-2">
                {[1, 2, 3, 4, 5].map((star) => (
                  <button
                    key={star}
                    type="button"
                    onClick={() => setRating(star)}
                    className="p-1.5 transition-transform hover:scale-120 cursor-pointer"
                  >
                    <Star 
                      className={`w-6 h-6 transition-colors ${
                        star <= rating 
                          ? 'text-amber-500 fill-amber-500' 
                          : 'text-gray-300 dark:text-gray-600'
                      }`} 
                    />
                  </button>
                ))}
                <span className="text-xs font-bold ml-2 text-[#C15F3C]">
                  {rating === 5 ? 'Exceptional (5/5)' : rating === 4 ? 'Great (4/5)' : rating === 3 ? 'Good (3/5)' : 'Needs Improvement'}
                </span>
              </div>
            </div>

            {/* Name & Email inputs */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
              <div>
                <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                  Your Name / Handle
                </label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Harshit Mehta"
                  className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                  style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                />
              </div>

              <div>
                <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                  Email Address
                </label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@company.com"
                  className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                  style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                />
              </div>
            </div>

            {/* Feedback Message */}
            <div>
              <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                Your Thoughts & Feedback
              </label>
              <textarea
                rows={4}
                value={feedbackText}
                onChange={(e) => setFeedbackText(e.target.value)}
                placeholder="What do you love most about Hiredge? What features or improvements should we build next in 2026?"
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors resize-none"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                required
              />
            </div>

            {submitted && (
              <motion.div
                initial={{ opacity: 0, y: -6 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-2"
              >
                <CheckCircle2 className="w-4 h-4 shrink-0" />
                <span>Thank you! Your feedback has been recorded and submitted to the product council.</span>
              </motion.div>
            )}

            <div className="flex items-center justify-between pt-2">
              <span className="text-[11px] font-medium" style={{ color: 'var(--app-text-muted)' }}>
                Protected by Hiredge Privacy Shield
              </span>
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                type="submit"
                className="px-6 py-2.5 rounded-xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center gap-2"
              >
                <Send className="w-3.5 h-3.5" />
                <span>Submit Feedback</span>
              </motion.button>
            </div>
          </form>
        </div>

        {/* Right Column: Live Community Highlights & Product Metrics */}
        <div className="lg:col-span-5 space-y-6">
          
          {/* Quick Metrics Card */}
          <div className="rounded-[32px] glass-cream-card-warm p-6 border shadow-sm space-y-4" style={{ borderColor: 'var(--card-border)' }}>
            <h3 className="text-sm font-black uppercase tracking-wider text-[#C15F3C] flex items-center gap-1.5">
              <TrendingUp className="w-4 h-4" />
              <span>Platform Satisfaction</span>
            </h3>

            <div className="grid grid-cols-2 gap-3">
              <div className="p-3.5 rounded-2xl border bg-black/5 dark:bg-white/5 text-center" style={{ borderColor: 'var(--card-border)' }}>
                <div className="text-2xl font-black text-[#C15F3C]">98.4%</div>
                <div className="text-[10px] font-bold mt-0.5" style={{ color: 'var(--app-text-muted)' }}>Fairness Approval</div>
              </div>

              <div className="p-3.5 rounded-2xl border bg-black/5 dark:bg-white/5 text-center" style={{ borderColor: 'var(--card-border)' }}>
                <div className="text-2xl font-black text-emerald-600 dark:text-emerald-400">4.9 / 5</div>
                <div className="text-[10px] font-bold mt-0.5" style={{ color: 'var(--app-text-muted)' }}>Avg Experience Score</div>
              </div>
            </div>
          </div>

          {/* Recent Community Feedback Feed */}
          <div className="rounded-[32px] glass-cream-card-warm p-6 border shadow-sm space-y-4" style={{ borderColor: 'var(--card-border)' }}>
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
                Recent Community Reviews
              </h3>
              <span className="text-[10px] font-bold text-emerald-600 bg-emerald-500/10 px-2 py-0.5 rounded-md">
                Live Feed
              </span>
            </div>

            <div className="space-y-3">
              {recentFeedbacks.map((fb) => (
                <div 
                  key={fb.id} 
                  className="p-3.5 rounded-2xl border bg-black/5 dark:bg-white/5 space-y-2 transition-all"
                  style={{ borderColor: 'var(--card-border)' }}
                >
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="text-xs font-bold" style={{ color: 'var(--app-text)' }}>{fb.name}</div>
                      <div className="text-[10px]" style={{ color: 'var(--app-text-muted)' }}>{fb.role} • {fb.date}</div>
                    </div>
                    <div className="flex items-center">
                      {[...Array(fb.rating)].map((_, i) => (
                        <Star key={i} className="w-3 h-3 text-amber-500 fill-amber-500" />
                      ))}
                    </div>
                  </div>

                  <p className="text-xs italic leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
                    "{fb.comment}"
                  </p>
                </div>
              ))}
            </div>
          </div>

        </div>

      </div>

    </div>
  );
}
