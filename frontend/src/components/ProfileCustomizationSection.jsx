import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ArrowLeft, 
  Camera, 
  Sparkles, 
  Check, 
  Upload, 
  Palette, 
  Smile, 
  ShieldCheck, 
  User, 
  Briefcase, 
  Code, 
  Flame, 
  Award, 
  Zap, 
  Globe, 
  Eye, 
  Heart,
  CheckCircle2,
  RefreshCw,
  Sliders,
  Cpu
} from 'lucide-react';

export default function ProfileCustomizationSection({ currentUser, onUpdateProfile, onNavigateBack }) {
  // Avatars preset library
  const avatarPresets = [
    { id: 'default', src: '/hiredge-logo.jpg', label: 'Default Beta Mascot' },
    { id: 'avatar1', src: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=250&q=80', label: 'Creative Tech' },
    { id: 'avatar2', src: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=250&q=80', label: 'Systems Engineer' },
    { id: 'avatar3', src: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=250&q=80', label: 'Product Lead' },
    { id: 'avatar4', src: 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=250&q=80', label: 'Cognitive Architect' },
    { id: 'avatar5', src: 'https://images.unsplash.com/photo-1573496359142-b8d87734a5a2?auto=format&fit=crop&w=250&q=80', label: 'Talent Director' }
  ];

  // Customization State
  const [avatar, setAvatar] = useState(currentUser?.avatar || '/hiredge-logo.jpg');
  const [headline, setHeadline] = useState(currentUser?.headline || 'Senior Full-Stack & Cognitive Systems Architect');
  const [bio, setBio] = useState(currentUser?.bio || 'Building human-centered AI systems with zero demographic bias.');
  const [auraGlow, setAuraGlow] = useState(currentUser?.auraGlow || 'terracotta'); // 'terracotta' | 'emerald' | 'cyan' | 'purple' | 'gold'
  const [badgeEmoji, setBadgeEmoji] = useState(currentUser?.badgeEmoji || '🚀');
  const [customBannerGradient, setCustomBannerGradient] = useState(currentUser?.bannerGradient || 'sunrise');
  const [anonymousMasking, setAnonymousMasking] = useState(currentUser?.anonymousMasking ?? true);
  const [cognitiveVibe, setCognitiveVibe] = useState(currentUser?.cognitiveVibe || 'Analytical Builder');
  const [portfolioLink, setPortfolioLink] = useState(currentUser?.portfolioLink || 'https://github.com/hiredge-pioneer');
  const [isSaved, setIsSaved] = useState(false);

  const auraGlowOptions = [
    { id: 'terracotta', name: 'Terracotta Pulse', color: '#C15F3C', glow: 'rgba(193, 95, 60, 0.45)' },
    { id: 'emerald', name: 'Bio-Emerald', color: '#10B981', glow: 'rgba(16, 185, 129, 0.45)' },
    { id: 'cyan', name: 'Quantum Cyan', color: '#06B6D4', glow: 'rgba(6, 182, 212, 0.45)' },
    { id: 'purple', name: 'Neural Violet', color: '#8B5CF6', glow: 'rgba(139, 92, 246, 0.45)' },
    { id: 'gold', name: 'Resonance Gold', color: '#F59E0B', glow: 'rgba(245, 158, 11, 0.45)' },
  ];

  const bannerPresets = [
    { id: 'sunrise', name: 'Terracotta Dawn', bg: 'linear-gradient(135deg, #C15F3C 0%, #D36C47 50%, #F3C3A6 100%)' },
    { id: 'neural', name: 'Deep Cyberpunk', bg: 'linear-gradient(135deg, #0F172A 0%, #1E1B4B 50%, #4338CA 100%)' },
    { id: 'forest', name: 'Emerald Canopy', bg: 'linear-gradient(135deg, #064E3B 0%, #047857 50%, #10B981 100%)' },
    { id: 'cream', name: 'Warm Parchment', bg: 'linear-gradient(135deg, #FAF7F2 0%, #EAE4D7 50%, #D8CFC0 100%)' },
  ];

  const emojis = ['🚀', '⚡', '🧠', '🛠️', '💎', '🔥', '🛡️', '🎯', '✨', '🌐'];

  const handleFileUpload = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (uploadEvent) => {
        if (uploadEvent.target?.result) {
          setAvatar(uploadEvent.target.result);
        }
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSave = () => {
    const updated = {
      ...currentUser,
      avatar,
      headline,
      bio,
      auraGlow,
      badgeEmoji,
      bannerGradient: customBannerGradient,
      anonymousMasking,
      cognitiveVibe,
      portfolioLink
    };

    if (onUpdateProfile) {
      onUpdateProfile(updated);
    }
    setIsSaved(true);
    setTimeout(() => {
      setIsSaved(false);
      if (onNavigateBack) onNavigateBack();
    }, 1500);
  };

  const selectedAura = auraGlowOptions.find(a => a.id === auraGlow) || auraGlowOptions[0];
  const selectedBanner = bannerPresets.find(b => b.id === customBannerGradient) || bannerPresets[0];

  return (
    <motion.div 
      initial={{ opacity: 0, y: 25, scale: 0.98 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.45, ease: 'easeOut' }}
      className="w-full max-w-6xl mx-auto space-y-8 pb-20"
    >
      
      {/* Top Navigation Bar with Back Button */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <button
          onClick={onNavigateBack}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-2xl border text-xs font-bold hover:bg-black/5 dark:hover:bg-white/5 transition-all cursor-pointer w-fit"
          style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
        >
          <ArrowLeft className="w-4 h-4 text-[#C15F3C]" />
          <span>Back to Dashboard</span>
        </button>

        <div className="flex items-center gap-3">
          <span className="text-xs font-semibold" style={{ color: 'var(--app-text-muted)' }}>
            Changes sync live across recruiter & candidate views
          </span>
          <motion.button
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.97 }}
            onClick={handleSave}
            className="px-6 py-2.5 rounded-2xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center gap-2"
          >
            <Check className="w-4 h-4" />
            <span>Save Profile</span>
          </motion.button>
        </div>
      </div>

      {/* Live Profile Card Preview Banner */}
      <div className="rounded-[36px] overflow-hidden border shadow-lg relative glass-cream-card-warm" style={{ borderColor: 'var(--card-border)' }}>
        
        {/* Dynamic Header Banner */}
        <div 
          className="h-44 sm:h-52 w-full transition-all duration-500 relative flex items-end p-6 sm:p-8"
          style={{ background: selectedBanner.bg }}
        >
          <div className="absolute top-4 right-4 px-3 py-1 rounded-full bg-black/40 backdrop-blur-md text-[10px] font-bold text-white flex items-center gap-1.5 border border-white/20">
            <Sparkles className="w-3 h-3 text-[#F3C3A6]" />
            <span>Live Interactive Preview</span>
          </div>
        </div>

        {/* Profile Details Container */}
        <div className="p-6 sm:p-8 pt-0 relative -mt-16 sm:-mt-20">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-6 pb-6 border-b" style={{ borderColor: 'var(--card-border)' }}>
            
            {/* Avatar with Custom Aura Glow */}
            <div className="relative group">
              <div 
                className="w-28 h-28 sm:w-32 sm:h-32 rounded-3xl overflow-hidden border-4 bg-white dark:bg-gray-800 shadow-xl transition-all duration-300 relative"
                style={{ 
                  borderColor: selectedAura.color,
                  boxShadow: `0 0 35px ${selectedAura.glow}`
                }}
              >
                <img src={avatar} alt="Avatar Preview" className="w-full h-full object-cover" />
                
                {/* Upload overlay */}
                <label className="absolute inset-0 bg-black/50 backdrop-blur-xs opacity-0 group-hover:opacity-100 transition-opacity flex flex-col items-center justify-center cursor-pointer text-white text-[11px] font-bold gap-1">
                  <Camera className="w-5 h-5" />
                  <span>Upload Photo</span>
                  <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
                </label>
              </div>

              {/* Status Badge Emoji */}
              <div 
                className="absolute -bottom-2 -right-2 w-9 h-9 rounded-2xl flex items-center justify-center text-lg shadow-md border bg-white dark:bg-gray-900"
                style={{ borderColor: 'var(--card-border)' }}
              >
                {badgeEmoji}
              </div>
            </div>

            {/* Title & Identity */}
            <div className="flex-1 space-y-1">
              <div className="flex flex-wrap items-center gap-3">
                <h1 className="text-2xl sm:text-3xl font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
                  {currentUser?.name || currentUser?.username || 'Harshit_Mehta'}
                </h1>
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-[#C15F3C]/10 text-[#C15F3C] border border-[#C15F3C]/20 flex items-center gap-1">
                  <Zap className="w-3 h-3" />
                  <span>{cognitiveVibe}</span>
                </span>
                {anonymousMasking && (
                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
                    <ShieldCheck className="w-3 h-3" />
                    <span>DIR Shield Masked</span>
                  </span>
                )}
              </div>
              <p className="text-sm font-semibold text-[#C15F3C]">
                {headline}
              </p>
              <p className="text-xs font-medium max-w-2xl leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
                {bio}
              </p>
            </div>
          </div>
        </div>

      </div>

      {/* Profile Studio Customization Modules Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        
        {/* Left Column: Avatar & Aesthetic Studio */}
        <div className="lg:col-span-7 space-y-6">
          
          {/* Avatar Presets & Upload */}
          <div className="rounded-[32px] glass-cream-card-warm p-6 sm:p-7 border shadow-sm space-y-4" style={{ borderColor: 'var(--card-border)' }}>
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-base font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
                  1. Profile Photo & Curated Avatars
                </h3>
                <p className="text-xs font-medium" style={{ color: 'var(--app-text-muted)' }}>
                  Select from crafted avatars or upload your custom portrait
                </p>
              </div>

              {/* Upload Button */}
              <label className="px-3.5 py-1.5 rounded-xl border text-xs font-bold hover:bg-[#C15F3C]/10 hover:border-[#C15F3C] hover:text-[#C15F3C] transition-all cursor-pointer flex items-center gap-1.5" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}>
                <Upload className="w-3.5 h-3.5" />
                <span>Upload</span>
                <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
              </label>
            </div>

            <div className="grid grid-cols-3 sm:grid-cols-6 gap-3 pt-2">
              {avatarPresets.map((preset) => {
                const isSelected = avatar === preset.src;
                return (
                  <button
                    key={preset.id}
                    onClick={() => setAvatar(preset.src)}
                    className={`relative rounded-2xl overflow-hidden aspect-square border-2 transition-all cursor-pointer group ${
                      isSelected ? 'ring-2 ring-offset-2 ring-[#C15F3C]' : 'opacity-85 hover:opacity-100'
                    }`}
                    style={{ borderColor: isSelected ? '#C15F3C' : 'var(--card-border)' }}
                  >
                    <img src={preset.src} alt={preset.label} className="w-full h-full object-cover group-hover:scale-110 transition-transform" />
                    {isSelected && (
                      <div className="absolute inset-0 bg-[#C15F3C]/30 flex items-center justify-center">
                        <Check className="w-5 h-5 text-white" />
                      </div>
                    )}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Aura Glow & Bio-Resonance Shader */}
          <div className="rounded-[32px] glass-cream-card-warm p-6 sm:p-7 border shadow-sm space-y-4" style={{ borderColor: 'var(--card-border)' }}>
            <div>
              <h3 className="text-base font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
                2. Cognitive Aura Glow
              </h3>
              <p className="text-xs font-medium" style={{ color: 'var(--app-text-muted)' }}>
                Dynamic ambient glow rendered on your verified profile card
              </p>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              {auraGlowOptions.map((aura) => {
                const isSelected = auraGlow === aura.id;
                return (
                  <button
                    key={aura.id}
                    onClick={() => setAuraGlow(aura.id)}
                    className={`p-3.5 rounded-2xl border text-xs font-bold flex items-center gap-2.5 transition-all cursor-pointer ${
                      isSelected ? 'border-[#C15F3C] shadow-sm' : 'border-transparent hover:bg-black/5 dark:hover:bg-white/5'
                    }`}
                    style={{ 
                      borderColor: isSelected ? aura.color : 'var(--card-border)',
                      backgroundColor: isSelected ? `${aura.color}15` : 'var(--card-bg)',
                      color: 'var(--app-text)'
                    }}
                  >
                    <div 
                      className="w-4 h-4 rounded-full shrink-0 shadow-xs" 
                      style={{ backgroundColor: aura.color, boxShadow: `0 0 10px ${aura.glow}` }} 
                    />
                    <span className="line-clamp-1">{aura.name}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Banner Gradient Presets */}
          <div className="rounded-[32px] glass-cream-card-warm p-6 sm:p-7 border shadow-sm space-y-4" style={{ borderColor: 'var(--card-border)' }}>
            <div>
              <h3 className="text-base font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
                3. Profile Cover Canvas
              </h3>
              <p className="text-xs font-medium" style={{ color: 'var(--app-text-muted)' }}>
                Choose the backdrop canvas representing your engineering style
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              {bannerPresets.map((banner) => {
                const isSelected = customBannerGradient === banner.id;
                return (
                  <button
                    key={banner.id}
                    onClick={() => setCustomBannerGradient(banner.id)}
                    className={`h-16 rounded-2xl p-3 flex flex-col justify-end text-left border-2 transition-all cursor-pointer ${
                      isSelected ? 'ring-2 ring-offset-2 ring-[#C15F3C]' : 'opacity-85 hover:opacity-100'
                    }`}
                    style={{ 
                      background: banner.bg,
                      borderColor: isSelected ? '#C15F3C' : 'rgba(255,255,255,0.2)' 
                    }}
                  >
                    <span className="text-xs font-bold text-white drop-shadow-sm">
                      {banner.name}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>

        </div>

        {/* Right Column: Bio, Cognitive Vibe & Identity Controls */}
        <div className="lg:col-span-5 space-y-6">
          
          <div className="rounded-[32px] glass-cream-card-warm p-6 sm:p-7 border shadow-sm space-y-5" style={{ borderColor: 'var(--card-border)' }}>
            <h3 className="text-base font-bold tracking-tight" style={{ color: 'var(--app-text)' }}>
              4. Professional Identity & Narrative
            </h3>

            <div>
              <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                Headline / Specialization
              </label>
              <input
                type="text"
                value={headline}
                onChange={(e) => setHeadline(e.target.value)}
                placeholder="e.g. Distributed Systems & ML Infrastructure Lead"
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
              />
            </div>

            <div>
              <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                Short Bio / Philosophy
              </label>
              <textarea
                rows={3}
                value={bio}
                onChange={(e) => setBio(e.target.value)}
                placeholder="Tell recruiters and peers your core engineering approach..."
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors resize-none"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
              />
            </div>

            <div>
              <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                Cognitive Archetype / Vibe
              </label>
              <select
                value={cognitiveVibe}
                onChange={(e) => setCognitiveVibe(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors cursor-pointer"
                style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
              >
                <option value="Analytical Builder">Analytical Builder</option>
                <option value="System Architect">System Architect</option>
                <option value="Rapid Prototyper">Rapid Prototyper</option>
                <option value="Product Strategist">Product Strategist</option>
                <option value="Neural Researcher">Neural Researcher</option>
              </select>
            </div>

            {/* Status Emoji Selector */}
            <div>
              <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                Status Icon / Micro Badge
              </label>
              <div className="flex flex-wrap gap-2">
                {emojis.map((emoji) => (
                  <button
                    key={emoji}
                    type="button"
                    onClick={() => setBadgeEmoji(emoji)}
                    className={`w-9 h-9 rounded-xl border text-base flex items-center justify-center transition-all cursor-pointer ${
                      badgeEmoji === emoji 
                        ? 'border-[#C15F3C] bg-[#C15F3C]/10 scale-110' 
                        : 'border-transparent hover:bg-black/5 dark:hover:bg-white/5'
                    }`}
                    style={{ borderColor: badgeEmoji === emoji ? '#C15F3C' : 'var(--card-border)' }}
                  >
                    {emoji}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                Verified Portfolio Link
              </label>
              <div className="relative">
                <Globe className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#736B5E]" />
                <input
                  type="url"
                  value={portfolioLink}
                  onChange={(e) => setPortfolioLink(e.target.value)}
                  placeholder="https://github.com/your-username"
                  className="w-full pl-9 pr-3.5 py-2.5 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                  style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                />
              </div>
            </div>

            {/* Privacy Shield Toggle */}
            <div className="pt-2 border-t" style={{ borderColor: 'var(--card-border)' }}>
              <div className="flex items-center justify-between">
                <div>
                  <div className="text-xs font-bold" style={{ color: 'var(--app-text)' }}>
                    EEOC DIR Demographic Masking
                  </div>
                  <div className="text-[11px]" style={{ color: 'var(--app-text-muted)' }}>
                    Protect candidate identity until mutual acceptance
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => setAnonymousMasking(!anonymousMasking)}
                  className={`w-12 h-6 rounded-full transition-colors relative cursor-pointer ${
                    anonymousMasking ? 'bg-emerald-600' : 'bg-gray-300 dark:bg-gray-700'
                  }`}
                >
                  <motion.div
                    animate={{ x: anonymousMasking ? 26 : 2 }}
                    className="w-5 h-5 rounded-full bg-white shadow-xs absolute top-0.5"
                  />
                </button>
              </div>
            </div>

          </div>

          {/* Action Button */}
          {isSaved && (
            <div className="p-3.5 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 text-xs font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" />
              <span>Profile studio preferences saved successfully!</span>
            </div>
          )}

          <motion.button
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleSave}
            className="w-full py-3.5 rounded-2xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center justify-center gap-2"
          >
            <Check className="w-4 h-4" />
            <span>Apply Customizations</span>
          </motion.button>

        </div>

      </div>

    </motion.div>
  );
}
