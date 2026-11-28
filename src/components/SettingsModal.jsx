import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  X, 
  User, 
  Trash2, 
  AlertTriangle, 
  ShieldAlert, 
  CheckCircle2, 
  Lock, 
  KeyRound, 
  ArrowRight,
  ShieldCheck,
  Calendar,
  Sparkles
} from 'lucide-react';

export default function SettingsModal({ isOpen, onClose, currentUser, onUpdateUsername, onDeleteAccount }) {
  const [activeTab, setActiveTab] = useState('username'); // 'username' | 'delete'
  
  // Change username state
  const currentUsername = currentUser?.username || currentUser?.name || 'Harshit_Mehta';
  const [newUsername, setNewUsername] = useState('');
  const [password, setPassword] = useState('');
  const [usernameSuccess, setUsernameSuccess] = useState(false);
  const [usernameError, setUsernameError] = useState('');

  // Delete account state
  const [deleteConfirmation, setDeleteConfirmation] = useState('');
  const [deletePassword, setDeletePassword] = useState('');
  const [deleteError, setDeleteError] = useState('');
  const [isDeleting, setIsDeleting] = useState(false);

  if (!isOpen) return null;

  const handleUpdateUsername = (e) => {
    e.preventDefault();
    setUsernameError('');
    if (!newUsername.trim()) {
      setUsernameError('Please enter your new desired username.');
      return;
    }
    if (!password) {
      setUsernameError('Please enter your existing password to authorize changes.');
      return;
    }
    if (newUsername.trim().toLowerCase() === currentUsername.toLowerCase()) {
      setUsernameError('New username must be different from current username.');
      return;
    }

    // Call update callback
    if (onUpdateUsername) {
      onUpdateUsername(newUsername.trim());
    }
    setUsernameSuccess(true);
    setTimeout(() => {
      setUsernameSuccess(false);
      onClose();
    }, 1800);
  };

  const handleDeleteAccount = (e) => {
    e.preventDefault();
    setDeleteError('');
    if (deleteConfirmation !== 'DELETE PERMANENTLY') {
      setDeleteError('Please type "DELETE PERMANENTLY" exactly to confirm.');
      return;
    }
    if (!deletePassword) {
      setDeleteError('Please enter your password to confirm permanent deletion.');
      return;
    }

    setIsDeleting(true);
    setTimeout(() => {
      if (onDeleteAccount) {
        onDeleteAccount();
      }
      setIsDeleting(false);
      onClose();
    }, 1200);
  };

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 overflow-y-auto">
        {/* Backdrop */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
          className="fixed inset-0 bg-black/60 backdrop-blur-md transition-opacity"
        />

        {/* Modal Window */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 15 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 15 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className="relative w-full max-w-2xl rounded-3xl overflow-hidden border shadow-2xl z-10 glass-cream-card-warm my-8"
          style={{ backgroundColor: 'var(--card-bg)', borderColor: 'var(--card-border)' }}
        >
          {/* Header */}
          <div className="flex items-center justify-between px-6 py-5 border-b" style={{ borderColor: 'var(--card-border)' }}>
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-2xl bg-[#C15F3C]/10 border border-[#C15F3C]/20 flex items-center justify-center text-[#C15F3C]">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-lg font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
                  Hiredge Account Settings
                </h3>
                <p className="text-xs font-medium" style={{ color: 'var(--app-text-muted)' }}>
                  Manage your credentials, username frequency, and account state
                </p>
              </div>
            </div>

            <button
              onClick={onClose}
              className="p-2 rounded-xl text-[#736B5E] hover:text-[#11141B] dark:hover:text-white hover:bg-black/5 dark:hover:bg-white/5 transition-all cursor-pointer"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Navigation Tabs */}
          <div className="flex border-b px-6 gap-2 pt-2" style={{ borderColor: 'var(--card-border)' }}>
            <button
              onClick={() => setActiveTab('username')}
              className={`pb-3 px-3 text-xs font-bold transition-all relative cursor-pointer flex items-center gap-2 ${
                activeTab === 'username'
                  ? 'text-[#C15F3C]'
                  : 'text-[#736B5E] dark:text-[#A3ABB8] hover:text-[#11141B] dark:hover:text-white'
              }`}
            >
              <User className="w-4 h-4" />
              <span>Change Username</span>
              {activeTab === 'username' && (
                <motion.div
                  layoutId="activeSettingTab"
                  className="absolute bottom-0 left-0 right-0 h-0.5 bg-[#C15F3C]"
                />
              )}
            </button>

            <button
              onClick={() => setActiveTab('delete')}
              className={`pb-3 px-3 text-xs font-bold transition-all relative cursor-pointer flex items-center gap-2 ${
                activeTab === 'delete'
                  ? 'text-rose-600 dark:text-rose-400'
                  : 'text-[#736B5E] dark:text-[#A3ABB8] hover:text-rose-600'
              }`}
            >
              <Trash2 className="w-4 h-4" />
              <span>Close Your Account</span>
              {activeTab === 'delete' && (
                <motion.div
                  layoutId="activeSettingTab"
                  className="absolute bottom-0 left-0 right-0 h-0.5 bg-rose-600"
                />
              )}
            </button>
          </div>

          {/* Tab Content */}
          <div className="p-6 sm:p-8">
            {activeTab === 'username' && (
              <div className="space-y-6">
                {/* Guidelines Notice */}
                <div className="rounded-2xl p-4 border bg-[#C15F3C]/5 border-[#C15F3C]/20 flex items-start gap-3">
                  <AlertTriangle className="w-5 h-5 text-[#C15F3C] shrink-0 mt-0.5" />
                  <div className="text-xs space-y-1">
                    <p className="font-bold text-[#C15F3C]">Username Policy & Guidelines</p>
                    <ul className="list-disc pl-4 space-y-0.5" style={{ color: 'var(--app-text-muted)' }}>
                      <li>Users with an active strike can't change their username.</li>
                      <li>Usernames can only be changed once every 30 days.</li>
                    </ul>
                  </div>
                </div>

                <form onSubmit={handleUpdateUsername} className="space-y-6">
                  {/* STEP 1: Current Username */}
                  <div className="p-5 rounded-2xl border" style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)' }}>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-[10px] font-black uppercase tracking-wider text-[#C15F3C]">
                        STEP 1
                      </span>
                      <span className="text-[11px] font-medium" style={{ color: 'var(--app-text-muted)' }}>
                        30-Day Cooldown Active
                      </span>
                    </div>

                    <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>
                      Current Username
                    </label>
                    <div className="p-3.5 rounded-xl border bg-black/5 dark:bg-white/5 font-mono text-sm font-bold flex items-center justify-between" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}>
                      <span>{currentUsername}</span>
                      <span className="text-[10px] uppercase font-bold text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded-md">
                        Verified
                      </span>
                    </div>
                    <p className="text-[11px] font-medium mt-2" style={{ color: 'var(--app-text-muted)' }}>
                      You can update your username once verified.
                    </p>
                  </div>

                  {/* STEP 2: New Username & Existing Password */}
                  <div className="p-5 rounded-2xl border space-y-4" style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)' }}>
                    <div className="flex items-center justify-between">
                      <span className="text-[10px] font-black uppercase tracking-wider text-[#C15F3C]">
                        STEP 2
                      </span>
                      <span className="text-[11px] font-medium" style={{ color: 'var(--app-text-muted)' }}>
                        Authorization Required
                      </span>
                    </div>

                    <div>
                      <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                        New Username
                      </label>
                      <div className="relative">
                        <User className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[#736B5E]" />
                        <input
                          type="text"
                          value={newUsername}
                          onChange={(e) => setNewUsername(e.target.value)}
                          placeholder="Enter your new username"
                          className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-sm font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                          style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                        />
                      </div>
                    </div>

                    <div>
                      <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                        Existing Password
                      </label>
                      <div className="relative">
                        <KeyRound className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[#736B5E]" />
                        <input
                          type="password"
                          value={password}
                          onChange={(e) => setPassword(e.target.value)}
                          placeholder="Enter your password"
                          className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-sm font-medium focus:outline-none focus:border-[#C15F3C] transition-colors"
                          style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                        />
                      </div>
                    </div>
                  </div>

                  {usernameError && (
                    <p className="text-xs font-bold text-rose-600 dark:text-rose-400">
                      {usernameError}
                    </p>
                  )}

                  {usernameSuccess && (
                    <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-xs font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-2">
                      <CheckCircle2 className="w-4 h-4" />
                      <span>Username updated successfully to "{newUsername}"!</span>
                    </div>
                  )}

                  <div className="flex justify-end gap-3 pt-2">
                    <button
                      type="button"
                      onClick={onClose}
                      className="px-5 py-2.5 rounded-xl border text-xs font-bold hover:bg-black/5 dark:hover:bg-white/5 transition-all cursor-pointer"
                      style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
                    >
                      Cancel
                    </button>
                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      type="submit"
                      className="px-6 py-2.5 rounded-xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-md shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center gap-2"
                    >
                      <span>Update Username</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </motion.button>
                  </div>
                </form>
              </div>
            )}

            {activeTab === 'delete' && (
              <div className="space-y-6">
                <div className="rounded-2xl p-5 border bg-rose-500/5 border-rose-500/25 space-y-3">
                  <div className="flex items-center gap-2.5 text-rose-600 dark:text-rose-400 font-black text-sm">
                    <ShieldAlert className="w-5 h-5" />
                    <span>Permanently Close Your Hiredge Account</span>
                  </div>
                  <p className="text-xs leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
                    Closing your account will permanently purge your profile, resonance evaluations, DIR compliance certifications, and recruiter connection history. 
                    <strong className="text-rose-600 dark:text-rose-400 ml-1">This action cannot be undone.</strong>
                  </p>
                </div>

                <form onSubmit={handleDeleteAccount} className="space-y-4">
                  <div>
                    <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                      To confirm deletion, type <span className="text-rose-600 font-mono">DELETE PERMANENTLY</span> below:
                    </label>
                    <input
                      type="text"
                      value={deleteConfirmation}
                      onChange={(e) => setDeleteConfirmation(e.target.value)}
                      placeholder="DELETE PERMANENTLY"
                      className="w-full px-4 py-2.5 rounded-xl border text-sm font-mono focus:outline-none focus:border-rose-600 transition-colors"
                      style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-bold mb-1.5" style={{ color: 'var(--app-text)' }}>
                      Confirm Your Password
                    </label>
                    <div className="relative">
                      <Lock className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-[#736B5E]" />
                      <input
                        type="password"
                        value={deletePassword}
                        onChange={(e) => setDeletePassword(e.target.value)}
                        placeholder="Enter your password to verify ownership"
                        className="w-full pl-10 pr-4 py-2.5 rounded-xl border text-sm font-medium focus:outline-none focus:border-rose-600 transition-colors"
                        style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                      />
                    </div>
                  </div>

                  {deleteError && (
                    <p className="text-xs font-bold text-rose-600 dark:text-rose-400">
                      {deleteError}
                    </p>
                  )}

                  <div className="flex justify-end gap-3 pt-4 border-t" style={{ borderColor: 'var(--card-border)' }}>
                    <button
                      type="button"
                      onClick={onClose}
                      className="px-5 py-2.5 rounded-xl border text-xs font-bold hover:bg-black/5 dark:hover:bg-white/5 transition-all cursor-pointer"
                      style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
                    >
                      Keep Account
                    </button>
                    <motion.button
                      whileHover={{ scale: 1.02 }}
                      whileTap={{ scale: 0.98 }}
                      type="submit"
                      disabled={isDeleting}
                      className="px-6 py-2.5 rounded-xl text-xs font-bold text-white bg-rose-600 hover:bg-rose-700 shadow-md shadow-rose-600/25 transition-all cursor-pointer flex items-center gap-2"
                    >
                      <Trash2 className="w-3.5 h-3.5" />
                      <span>{isDeleting ? 'Deleting Account...' : 'Permanently Close Account'}</span>
                    </motion.button>
                  </div>
                </form>
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
}
