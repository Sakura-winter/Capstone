import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Building2, 
  UserCheck, 
  Briefcase, 
  ShieldCheck, 
  Users, 
  LogOut,
  Calendar,
  Layers,
  Award,
  Sparkles,
  Inbox,
  Pencil,
  Plus,
  Search,
  Upload,
  FileText,
  CheckCircle2,
  Trophy,
  Cpu,
  ArrowRight,
  TrendingUp,
  UserPlus,
  Key,
  Lock,
  ExternalLink,
  ChevronRight,
  Filter,
  BarChart3
} from 'lucide-react';
import { IllosUploadDropzone } from './ui/illos-upload-dropzone';

export default function HiredgeDashboard({ user, onSignOut, onOpenSettings, onOpenProfileStudio }) {
  const isRecruiter = user?.role === 'recruiter';

  // ─────────────────────────────────────────────────────────────
  // RECRUITER STATE (Company Workspace)
  // ─────────────────────────────────────────────────────────────
  const [recruiterTab, setRecruiterTab] = useState('jobs'); // 'jobs' | 'employees' | 'leaderboard' | 'ranking'
  const [jobs, setJobs] = useState([
    {
      id: 'job-101',
      title: 'Senior Distributed Systems Engineer',
      department: 'Infrastructure',
      location: 'Remote (Pan-India)',
      type: 'Full-time',
      experience: '4+ Years',
      skills: ['Go', 'Kubernetes', 'gRPC', 'Distributed Systems'],
      status: 'Active',
      applicantsCount: 6
    },
    {
      id: 'job-102',
      title: 'Full Stack AI Product Engineer',
      department: 'Core Product',
      location: 'Pune / Hybrid',
      type: 'Full-time',
      experience: '2+ Years',
      skills: ['React', 'Java / Spring', 'PostgreSQL', 'DeepSeek API'],
      status: 'Active',
      applicantsCount: 4
    }
  ]);

  const [employees, setEmployees] = useState([
    {
      id: 'emp-1',
      name: user?.name || 'Harshit Mehta (Admin)',
      email: user?.email || 'admin@hiredge.ai',
      role: 'Recruiter Admin',
      permissions: ['Manage Jobs', 'Audit Bias', 'Review Candidates', 'Manage Team'],
      status: 'Verified'
    },
    {
      id: 'emp-2',
      name: 'Priya Sharma',
      email: 'priya.s@company.com',
      role: 'Hiring Lead',
      permissions: ['Manage Jobs', 'Review Candidates'],
      status: 'Active'
    }
  ]);

  // Candidate Leaderboard / Resume Ranking (DeepSeek-powered AI Matcher)
  const [rankedCandidates, setRankedCandidates] = useState([
    {
      rank: 1,
      name: 'Candidate #4819 (PII Masked)',
      roleTarget: 'Senior Distributed Systems Engineer',
      resonanceScore: 96,
      dirScore: 1.0, // perfect 100% EEOC parity
      matchedSkills: ['Kubernetes', 'Go', 'Distributed Consensus', 'Kafka'],
      aiInsight: 'Demonstrates deep architecture grasp in portfolio. 0% demographic bias detected.',
      recommendation: 'Top Recommended for Technical Dialogue'
    },
    {
      rank: 2,
      name: 'Candidate #9123 (PII Masked)',
      roleTarget: 'Full Stack AI Product Engineer',
      resonanceScore: 92,
      dirScore: 0.98,
      matchedSkills: ['React', 'Spring Boot', 'Vector Search', 'PostgreSQL'],
      aiInsight: 'Strong problem-solving track record with clean system design patterns.',
      recommendation: 'Highly Recommended'
    },
    {
      rank: 3,
      name: 'Candidate #2304 (PII Masked)',
      roleTarget: 'Full Stack AI Product Engineer',
      resonanceScore: 88,
      dirScore: 0.95,
      matchedSkills: ['TypeScript', 'Node.js', 'REST APIs'],
      aiInsight: 'Solid frontend fundamentals with high potential in backend scaling.',
      recommendation: 'Recommended'
    }
  ]);

  // Modal / Action states
  const [showNewJobModal, setShowNewJobModal] = useState(false);
  const [newJobForm, setNewJobForm] = useState({ title: '', department: 'Engineering', location: 'Remote', type: 'Full-time', skills: '' });
  const [showNewEmployeeModal, setShowNewEmployeeModal] = useState(false);
  const [newEmployeeForm, setNewEmployeeForm] = useState({ name: '', email: '', role: 'Hiring Lead' });

  // ─────────────────────────────────────────────────────────────
  // CANDIDATE / STUDENT STATE (Job Seeker Workspace)
  // ─────────────────────────────────────────────────────────────
  const [candidateTab, setCandidateTab] = useState('search'); // 'search' | 'applications' | 'resume' | 'deepseek'
  const [searchQuery, setSearchQuery] = useState('');
  const [appliedJobs, setAppliedJobs] = useState([]);
  const [uploadedResume, setUploadedResume] = useState(null);
  const [resumeAnalyzing, setResumeAnalyzing] = useState(false);
  const [aiFeedback, setAiFeedback] = useState(null);

  // Handlers
  const handleCreateJob = (e) => {
    e.preventDefault();
    if (!newJobForm.title.trim()) return;
    const newEntry = {
      id: `job-${Date.now()}`,
      title: newJobForm.title,
      department: newJobForm.department,
      location: newJobForm.location,
      type: newJobForm.type,
      experience: '2+ Years',
      skills: newJobForm.skills ? newJobForm.skills.split(',').map(s => s.trim()) : ['Problem Solving', 'Engineering'],
      status: 'Active',
      applicantsCount: 0
    };
    setJobs([newEntry, ...jobs]);
    setShowNewJobModal(false);
    setNewJobForm({ title: '', department: 'Engineering', location: 'Remote', type: 'Full-time', skills: '' });
  };

  const handleAddEmployee = (e) => {
    e.preventDefault();
    if (!newEmployeeForm.name.trim() || !newEmployeeForm.email.trim()) return;
    const newEntry = {
      id: `emp-${Date.now()}`,
      name: newEmployeeForm.name,
      email: newEmployeeForm.email,
      role: newEmployeeForm.role,
      permissions: ['Review Candidates', 'View Pipeline'],
      status: 'Invited'
    };
    setEmployees([...employees, newEntry]);
    setShowNewEmployeeModal(false);
    setNewEmployeeForm({ name: '', email: '', role: 'Hiring Lead' });
  };

  const handleApplyJob = (job) => {
    if (appliedJobs.some(j => j.id === job.id)) return;
    setAppliedJobs([...appliedJobs, { ...job, appliedAt: 'Just now', status: 'Under Review' }]);
  };

  const handleResumeUpload = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setUploadedResume({
        name: file.name,
        size: `${(file.size / 1024).toFixed(1)} KB`,
        uploadedAt: 'Just now'
      });
      // Simulate DeepSeek AI Resonance Analysis
      setResumeAnalyzing(true);
      setTimeout(() => {
        setResumeAnalyzing(false);
        setAiFeedback({
          overallScore: 94,
          dirParity: '100% Compliant (No Demographic Signals Found)',
          strengths: [
            'Clear cognitive problem-solving narratives with concrete deliverables',
            'Strong architecture proficiency in distributed backends and modern web stack',
            'Solid alignment with EEOC 4/5ths Disparate Impact Standards'
          ],
          gapAnalysis: [
            'Consider adding performance benchmark metrics (e.g. latency percentiles)',
            'Highlight cloud cost optimization and infrastructure scaling metrics'
          ],
          deepSeekSummary: 'Your resume possesses high structural resonance. You rank in the top 6% of verified candidates for Full Stack and Systems Engineering profiles.'
        });
      }, 1400);
    }
  };

  return (
    <div className="w-full max-w-7xl mx-auto space-y-8 pb-20">
      
      {/* ── Top Verified Profile Header Bar ── */}
      <div className="rounded-[32px] glass-cream-card-warm p-6 sm:p-8 flex flex-col md:flex-row md:items-center justify-between gap-6 shadow-sm border" style={{ borderColor: 'var(--card-border)' }}>
        <div className="flex items-center space-x-4">
          <div className="relative group shrink-0">
            <div 
              className="w-16 h-16 rounded-full overflow-hidden border bg-white shadow-xs" 
              style={{ 
                borderColor: user?.auraGlow === 'emerald' ? '#10B981' : user?.auraGlow === 'cyan' ? '#06B6D4' : '#C15F3C',
                boxShadow: user?.auraGlow ? '0 0 16px rgba(193, 95, 60, 0.35)' : undefined
              }}
            >
              <img src={user?.avatar || '/hiredge-logo.jpg'} alt="User Avatar" className="w-full h-full object-cover" />
            </div>
            
            <motion.button
              whileHover={{ scale: 1.15 }}
              whileTap={{ scale: 0.9 }}
              onClick={onOpenProfileStudio}
              className="absolute -bottom-1 -right-1 w-6 h-6 rounded-full bg-[#C15F3C] text-white flex items-center justify-center shadow-md border-2 border-white dark:border-gray-900 cursor-pointer"
              title="Customize Profile & Avatar"
            >
              <Pencil className="w-3 h-3" />
            </motion.button>
          </div>

          <div>
            <div className="flex items-center gap-2.5">
              <h2 className="text-2xl sm:text-3xl font-black tracking-tight" style={{ color: 'var(--app-text)' }}>
                {user?.name || user?.username || (isRecruiter ? 'Enterprise Talent Hub' : 'Candidate Workspace')}
              </h2>
              <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-bold" style={{ backgroundColor: isRecruiter ? 'rgba(193, 95, 60, 0.12)' : 'rgba(16, 185, 129, 0.12)', color: isRecruiter ? '#C15F3C' : '#059669' }}>
                {isRecruiter ? <Building2 className="w-3.5 h-3.5" /> : <UserCheck className="w-3.5 h-3.5" />}
                <span>{isRecruiter ? 'Recruiter Verified' : 'Active Candidate'}</span>
              </span>
            </div>

            <p className="text-xs font-medium mt-1" style={{ color: 'var(--app-text-muted)' }}>
              {isRecruiter 
                ? `Organization: ${user?.company || 'Corporate Partner'} • Domain Email: ${user?.email || 'recruiter@company.com'}`
                : `Account: ${user?.email || 'candidate@hiredge.ai'} • Identity Protected`}
            </p>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2.5">
          <motion.button
            whileHover={{ scale: 1.03 }}
            whileTap={{ scale: 0.97 }}
            onClick={onOpenProfileStudio}
            className="flex items-center gap-2 px-3.5 py-2.5 rounded-xl border text-xs font-bold transition-all hover:border-[#C15F3C] hover:text-[#C15F3C] cursor-pointer shadow-2xs"
            style={{ backgroundColor: 'var(--card-bg)', borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
            title="Open Profile Studio Customization"
          >
            <Pencil className="w-3.5 h-3.5 text-[#C15F3C]" />
            <span>Edit Profile</span>
          </motion.button>

          <button 
            onClick={onSignOut}
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl border text-xs font-bold transition-all hover:bg-rose-500/10 hover:border-rose-500/30 hover:text-rose-600 cursor-pointer"
            style={{ backgroundColor: 'var(--subtle-surface)', borderColor: 'var(--card-border)', color: 'var(--app-text)' }}
          >
            <LogOut className="w-4 h-4 text-rose-500" />
            <span>Sign Out</span>
          </button>
        </div>
      </div>

      {/* ───────────────────────────────────────────────────────────── */}
      {/* 🏢 RECRUITER / COMPANY WORKSPACE SECTION                      */}
      {/* ───────────────────────────────────────────────────────────── */}
      {isRecruiter ? (
        <div className="space-y-8">
          
          {/* Recruiter Navigation Bar */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b pb-4" style={{ borderColor: 'var(--card-border)' }}>
            <div className="flex items-center gap-2 p-1.5 rounded-2xl border" style={{ backgroundColor: 'var(--card-bg)', borderColor: 'var(--card-border)' }}>
              <button
                onClick={() => setRecruiterTab('jobs')}
                className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                  recruiterTab === 'jobs' ? 'bg-[#C15F3C] text-white shadow-xs' : 'hover:bg-black/5 dark:hover:bg-white/5'
                }`}
                style={{ color: recruiterTab === 'jobs' ? '#fff' : 'var(--app-text)' }}
              >
                <Briefcase className="w-4 h-4" />
                <span>Job Openings ({jobs.length})</span>
              </button>

              <button
                onClick={() => setRecruiterTab('employees')}
                className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                  recruiterTab === 'employees' ? 'bg-[#C15F3C] text-white shadow-xs' : 'hover:bg-black/5 dark:hover:bg-white/5'
                }`}
                style={{ color: recruiterTab === 'employees' ? '#fff' : 'var(--app-text)' }}
              >
                <Users className="w-4 h-4" />
                <span>Employees & Permissions ({employees.length})</span>
              </button>

              <button
                onClick={() => setRecruiterTab('leaderboard')}
                className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                  recruiterTab === 'leaderboard' ? 'bg-[#C15F3C] text-white shadow-xs' : 'hover:bg-black/5 dark:hover:bg-white/5'
                }`}
                style={{ color: recruiterTab === 'leaderboard' ? '#fff' : 'var(--app-text)' }}
              >
                <Trophy className="w-4 h-4" />
                <span>Resume Ranking & Leaderboard</span>
              </button>
            </div>

            {/* Quick Action Button */}
            {recruiterTab === 'jobs' && (
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => setShowNewJobModal(true)}
                className="px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-sm shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center gap-2"
              >
                <Plus className="w-4 h-4" />
                <span>Post New Job Requisition</span>
              </motion.button>
            )}

            {recruiterTab === 'employees' && (
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={() => setShowNewEmployeeModal(true)}
                className="px-5 py-2.5 rounded-xl text-xs font-bold text-white bg-[#C15F3C] hover:bg-[#A84B29] shadow-sm shadow-[#C15F3C]/25 transition-all cursor-pointer flex items-center gap-2"
              >
                <UserPlus className="w-4 h-4" />
                <span>Add Team Member</span>
              </motion.button>
            )}
          </div>

          {/* TAB 1: Company Job Openings */}
          {recruiterTab === 'jobs' && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                {jobs.map((job) => (
                  <div 
                    key={job.id} 
                    className="rounded-3xl glass-cream-card-warm p-6 border shadow-xs space-y-4 hover:border-[#C15F3C]/40 transition-all"
                    style={{ borderColor: 'var(--card-border)' }}
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <span className="text-[10px] font-bold uppercase tracking-wider text-[#C15F3C]">{job.department}</span>
                        <h3 className="text-base font-bold mt-0.5" style={{ color: 'var(--app-text)' }}>{job.title}</h3>
                        <p className="text-xs mt-1" style={{ color: 'var(--app-text-muted)' }}>{job.location} • {job.type}</p>
                      </div>
                      <span className="px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                        {job.status}
                      </span>
                    </div>

                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {job.skills.map((skill, sIdx) => (
                        <span key={sIdx} className="px-2.5 py-1 rounded-lg text-[11px] font-medium border bg-black/5 dark:bg-white/5" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}>
                          {skill}
                        </span>
                      ))}
                    </div>

                    <div className="flex items-center justify-between pt-3 border-t text-xs font-semibold" style={{ borderColor: 'var(--card-border)' }}>
                      <span style={{ color: 'var(--app-text-muted)' }}>Applicants: <strong className="text-[#C15F3C]">{job.applicantsCount} Resumes</strong></span>
                      <button 
                        onClick={() => setRecruiterTab('leaderboard')}
                        className="text-[#C15F3C] hover:underline inline-flex items-center gap-1 cursor-pointer"
                      >
                        <span>View AI Ranking</span>
                        <ChevronRight className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 2: Employees & Permissions Management */}
          {recruiterTab === 'employees' && (
            <div className="rounded-3xl glass-cream-card-warm p-6 sm:p-8 border shadow-sm space-y-6" style={{ borderColor: 'var(--card-border)' }}>
              <div>
                <h3 className="text-lg font-bold" style={{ color: 'var(--app-text)' }}>
                  Team Members & Access Control
                </h3>
                <p className="text-xs font-medium" style={{ color: 'var(--app-text-muted)' }}>
                  Manage hiring managers, recruiters, and role-based cryptographic permissions.
                </p>
              </div>

              <div className="space-y-3">
                {employees.map((emp) => (
                  <div key={emp.id} className="p-4 rounded-2xl border flex flex-col sm:flex-row sm:items-center justify-between gap-4" style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)' }}>
                    <div className="flex items-center gap-3.5">
                      <div className="w-10 h-10 rounded-xl bg-[#C15F3C]/10 border border-[#C15F3C]/20 flex items-center justify-center font-bold text-[#C15F3C]">
                        {emp.name.charAt(0)}
                      </div>
                      <div>
                        <div className="text-xs sm:text-sm font-bold flex items-center gap-2" style={{ color: 'var(--app-text)' }}>
                          <span>{emp.name}</span>
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
                            {emp.status}
                          </span>
                        </div>
                        <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>{emp.email} • <strong className="text-[#C15F3C]">{emp.role}</strong></p>
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-1.5">
                      {emp.permissions.map((perm, pIdx) => (
                        <span key={pIdx} className="px-2.5 py-1 rounded-md text-[10px] font-semibold bg-black/5 dark:bg-white/5 border" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text-muted)' }}>
                          {perm}
                        </span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 3: Leaderboard & AI Resume Ranking System */}
          {recruiterTab === 'leaderboard' && (
            <div className="space-y-6">
              <div className="rounded-3xl glass-cream-card-warm p-6 sm:p-8 border shadow-sm space-y-6" style={{ borderColor: 'var(--card-border)' }}>
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2 text-xs font-bold text-[#C15F3C] uppercase tracking-wider mb-1">
                      <Sparkles className="w-4 h-4" />
                      <span>DeepSeek Semantic Engine</span>
                    </div>
                    <h3 className="text-lg font-bold" style={{ color: 'var(--app-text)' }}>
                      Audited Resume Ranking & Talent Leaderboard
                    </h3>
                    <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>
                      Ranked without demographic bias. Candidates are measured by demonstrated competencies and problem-solving depth.
                    </p>
                  </div>
                  
                  <div className="px-3.5 py-1.5 rounded-xl border bg-emerald-500/10 border-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-xs font-bold flex items-center gap-2">
                    <ShieldCheck className="w-4 h-4" />
                    <span>EEOC DIR 4/5ths Calibrated</span>
                  </div>
                </div>

                <div className="space-y-4">
                  {rankedCandidates.map((c) => (
                    <div key={c.rank} className="p-5 rounded-2xl border space-y-3" style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)' }}>
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                        <div className="flex items-center gap-3">
                          <span className="w-8 h-8 rounded-xl bg-[#C15F3C] text-white flex items-center justify-center font-black text-sm">
                            #{c.rank}
                          </span>
                          <div>
                            <h4 className="font-bold text-sm" style={{ color: 'var(--app-text)' }}>{c.name}</h4>
                            <p className="text-xs text-[#C15F3C] font-medium">{c.roleTarget}</p>
                          </div>
                        </div>

                        <div className="flex items-center gap-4">
                          <div className="text-right">
                            <span className="text-[10px] font-bold text-gray-500 uppercase">Resonance Match</span>
                            <div className="text-lg font-black text-[#C15F3C]">{c.resonanceScore}%</div>
                          </div>
                          <div className="text-right">
                            <span className="text-[10px] font-bold text-gray-500 uppercase">DIR Compliance</span>
                            <div className="text-lg font-black text-emerald-600 dark:text-emerald-400">{c.dirScore}</div>
                          </div>
                        </div>
                      </div>

                      <div className="flex flex-wrap gap-1.5">
                        {c.matchedSkills.map((sk, sIdx) => (
                          <span key={sIdx} className="px-2.5 py-0.5 rounded-md text-[10px] font-bold bg-[#C15F3C]/10 text-[#C15F3C]">
                            {sk}
                          </span>
                        ))}
                      </div>

                      <div className="p-3 rounded-xl bg-black/5 dark:bg-white/5 border text-xs" style={{ borderColor: 'var(--card-border)' }}>
                        <p className="italic" style={{ color: 'var(--app-text-muted)' }}>
                          <strong>AI Audit Insight:</strong> {c.aiInsight}
                        </p>
                        <div className="mt-1 font-bold text-[#C15F3C] flex items-center gap-1.5">
                          <CheckCircle2 className="w-3.5 h-3.5" />
                          <span>{c.recommendation}</span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Modal: Create Job */}
          {showNewJobModal && (
            <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-xs">
              <div className="w-full max-w-lg rounded-3xl p-6 border shadow-2xl glass-cream-card-warm space-y-4" style={{ backgroundColor: 'var(--card-bg)', borderColor: 'var(--card-border)' }}>
                <h3 className="text-base font-bold" style={{ color: 'var(--app-text)' }}>Post New Job Requisition</h3>
                <form onSubmit={handleCreateJob} className="space-y-3.5">
                  <div>
                    <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Job Title</label>
                    <input 
                      type="text" 
                      required 
                      value={newJobForm.title} 
                      onChange={e => setNewJobForm({ ...newJobForm, title: e.target.value })}
                      placeholder="e.g. Lead Backend Engineer" 
                      className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                      style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Department</label>
                      <input 
                        type="text" 
                        value={newJobForm.department} 
                        onChange={e => setNewJobForm({ ...newJobForm, department: e.target.value })}
                        className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                        style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Location</label>
                      <input 
                        type="text" 
                        value={newJobForm.location} 
                        onChange={e => setNewJobForm({ ...newJobForm, location: e.target.value })}
                        className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                        style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                      />
                    </div>
                  </div>
                  <div>
                    <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Required Core Competencies (comma separated)</label>
                    <input 
                      type="text" 
                      value={newJobForm.skills} 
                      onChange={e => setNewJobForm({ ...newJobForm, skills: e.target.value })}
                      placeholder="e.g. Java, Spring Boot, Microservices, Kubernetes" 
                      className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                      style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                    />
                  </div>
                  <div className="flex justify-end gap-2.5 pt-2">
                    <button type="button" onClick={() => setShowNewJobModal(false)} className="px-4 py-2 rounded-xl border text-xs font-bold hover:bg-black/5" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}>Cancel</button>
                    <button type="submit" className="px-5 py-2 rounded-xl bg-[#C15F3C] text-white text-xs font-bold hover:bg-[#A84B29]">Publish Job</button>
                  </div>
                </form>
              </div>
            </div>
          )}

          {/* Modal: Add Employee */}
          {showNewEmployeeModal && (
            <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-xs">
              <div className="w-full max-w-md rounded-3xl p-6 border shadow-2xl glass-cream-card-warm space-y-4" style={{ backgroundColor: 'var(--card-bg)', borderColor: 'var(--card-border)' }}>
                <h3 className="text-base font-bold" style={{ color: 'var(--app-text)' }}>Invite Team Member</h3>
                <form onSubmit={handleAddEmployee} className="space-y-3.5">
                  <div>
                    <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Full Name</label>
                    <input 
                      type="text" 
                      required 
                      value={newEmployeeForm.name} 
                      onChange={e => setNewEmployeeForm({ ...newEmployeeForm, name: e.target.value })}
                      placeholder="e.g. Ananya Patel" 
                      className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                      style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Work Domain Email</label>
                    <input 
                      type="email" 
                      required 
                      value={newEmployeeForm.email} 
                      onChange={e => setNewEmployeeForm({ ...newEmployeeForm, email: e.target.value })}
                      placeholder="ananya@company.com" 
                      className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                      style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-bold mb-1" style={{ color: 'var(--app-text)' }}>Access Role</label>
                    <select
                      value={newEmployeeForm.role}
                      onChange={e => setNewEmployeeForm({ ...newEmployeeForm, role: e.target.value })}
                      className="w-full px-3 py-2 rounded-xl border text-xs font-medium focus:outline-none focus:border-[#C15F3C]"
                      style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}
                    >
                      <option value="Hiring Lead">Hiring Lead (Review & Match)</option>
                      <option value="Recruiter Admin">Recruiter Admin (Full Permissions)</option>
                      <option value="Technical Interviewer">Technical Interviewer (Feedback only)</option>
                    </select>
                  </div>
                  <div className="flex justify-end gap-2.5 pt-2">
                    <button type="button" onClick={() => setShowNewEmployeeModal(false)} className="px-4 py-2 rounded-xl border text-xs font-bold hover:bg-black/5" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}>Cancel</button>
                    <button type="submit" className="px-5 py-2 rounded-xl bg-[#C15F3C] text-white text-xs font-bold hover:bg-[#A84B29]">Send Invite</button>
                  </div>
                </form>
              </div>
            </div>
          )}

        </div>
      ) : (
        /* ───────────────────────────────────────────────────────────── */
        /* 🎓 CANDIDATE / STUDENT / JOB SEEKER WORKSPACE SECTION        */
        /* ───────────────────────────────────────────────────────────── */
        <div className="space-y-8">
          
          {/* Candidate Navigation Bar */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b pb-4" style={{ borderColor: 'var(--card-border)' }}>
            <div className="flex items-center gap-2 p-1.5 rounded-2xl border" style={{ backgroundColor: 'var(--card-bg)', borderColor: 'var(--card-border)' }}>
              <button
                onClick={() => setCandidateTab('search')}
                className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                  candidateTab === 'search' ? 'bg-[#C15F3C] text-white shadow-xs' : 'hover:bg-black/5 dark:hover:bg-white/5'
                }`}
                style={{ color: candidateTab === 'search' ? '#fff' : 'var(--app-text)' }}
              >
                <Search className="w-4 h-4" />
                <span>Job Search & Apply</span>
              </button>

              <button
                onClick={() => setCandidateTab('resume')}
                className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                  candidateTab === 'resume' ? 'bg-[#C15F3C] text-white shadow-xs' : 'hover:bg-black/5 dark:hover:bg-white/5'
                }`}
                style={{ color: candidateTab === 'resume' ? '#fff' : 'var(--app-text)' }}
              >
                <Upload className="w-4 h-4" />
                <span>Upload Resume & DeepSeek AI</span>
              </button>

              <button
                onClick={() => setCandidateTab('applications')}
                className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2 ${
                  candidateTab === 'applications' ? 'bg-[#C15F3C] text-white shadow-xs' : 'hover:bg-black/5 dark:hover:bg-white/5'
                }`}
                style={{ color: candidateTab === 'applications' ? '#fff' : 'var(--app-text)' }}
              >
                <Layers className="w-4 h-4" />
                <span>My Applications ({appliedJobs.length})</span>
              </button>
            </div>

            {uploadedResume && (
              <div className="px-3.5 py-1.5 rounded-xl border bg-emerald-500/10 border-emerald-500/20 text-emerald-600 dark:text-emerald-400 text-xs font-bold flex items-center gap-2">
                <FileText className="w-3.5 h-3.5" />
                <span>Resume: {uploadedResume.name}</span>
              </div>
            )}
          </div>

          {/* TAB 1: Job Search & 1-Click Apply */}
          {candidateTab === 'search' && (
            <div className="space-y-6">
              
              {/* Search filter bar */}
              <div className="relative max-w-xl">
                <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-[#736B5E]" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={e => setSearchQuery(e.target.value)}
                  placeholder="Search by job title, competencies, or skills..."
                  className="w-full pl-11 pr-4 py-3 rounded-2xl border text-xs sm:text-sm font-medium focus:outline-none focus:border-[#C15F3C]"
                  style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)', color: 'var(--app-text)' }}
                />
              </div>

              {/* Job Listings Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                {jobs
                  .filter(j => j.title.toLowerCase().includes(searchQuery.toLowerCase()) || j.skills.some(s => s.toLowerCase().includes(searchQuery.toLowerCase())))
                  .map(job => {
                    const isApplied = appliedJobs.some(a => a.id === job.id);
                    return (
                      <div 
                        key={job.id} 
                        className="rounded-3xl glass-cream-card-warm p-6 border shadow-xs space-y-4 hover:border-[#C15F3C]/40 transition-all flex flex-col justify-between"
                        style={{ borderColor: 'var(--card-border)' }}
                      >
                        <div className="space-y-2">
                          <div className="flex items-start justify-between">
                            <div>
                              <span className="text-[10px] font-bold uppercase tracking-wider text-[#C15F3C]">{job.department}</span>
                              <h3 className="text-base font-bold mt-0.5" style={{ color: 'var(--app-text)' }}>{job.title}</h3>
                              <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>{job.location} • {job.type}</p>
                            </div>
                            <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-[#C15F3C]/10 text-[#C15F3C]">
                              Hiredge Verified
                            </span>
                          </div>

                          <div className="flex flex-wrap gap-1.5 pt-2">
                            {job.skills.map((sk, sIdx) => (
                              <span key={sIdx} className="px-2.5 py-1 rounded-lg text-[11px] font-medium border bg-black/5 dark:bg-white/5" style={{ borderColor: 'var(--card-border)', color: 'var(--app-text)' }}>
                                {sk}
                              </span>
                            ))}
                          </div>
                        </div>

                        <div className="pt-4 border-t flex items-center justify-between" style={{ borderColor: 'var(--card-border)' }}>
                          <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400">
                            DIR Masked Application
                          </span>
                          <button
                            onClick={() => handleApplyJob(job)}
                            disabled={isApplied}
                            className={`px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-1.5 ${
                              isApplied 
                                ? 'bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 cursor-default'
                                : 'bg-[#C15F3C] hover:bg-[#A84B29] text-white shadow-xs'
                            }`}
                          >
                            {isApplied ? <CheckCircle2 className="w-3.5 h-3.5" /> : <ArrowRight className="w-3.5 h-3.5" />}
                            <span>{isApplied ? 'Applied' : 'Apply Now'}</span>
                          </button>
                        </div>
                      </div>
                    );
                  })}
              </div>
            </div>
          )}

          {/* TAB 2: Resume Upload & DeepSeek AI Analysis */}
          {candidateTab === 'resume' && (
            <div className="space-y-6">
              <div className="rounded-3xl glass-cream-card-warm p-6 sm:p-8 border shadow-sm space-y-6" style={{ borderColor: 'var(--card-border)' }}>
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="text-lg font-bold" style={{ color: 'var(--app-text)' }}>
                      Upload Resume & AI Portfolio Assessment
                    </h3>
                    <p className="text-xs font-medium" style={{ color: 'var(--app-text-muted)' }}>
                      Our DeepSeek API parsing engine extracts competencies, strips demographic identifiers for fairness, and scores market resonance.
                    </p>
                  </div>
                  <span className="px-3 py-1 rounded-full text-xs font-bold bg-[#C15F3C]/10 text-[#C15F3C]">
                    DeepSeek Powered
                  </span>
                </div>

                {/* Illos Animated Isometric Upload Dropzone */}
                <IllosUploadDropzone
                  accept=".pdf,.docx,.txt,image/*"
                  maxSizeMB={10}
                  isAnalyzing={resumeAnalyzing}
                  onFileSelect={(file) => {
                    setUploadedResume({
                      name: file.name,
                      size: `${(file.size / 1024).toFixed(1)} KB`,
                      uploadedAt: 'Just now'
                    });
                    setResumeAnalyzing(true);
                    setTimeout(() => {
                      setResumeAnalyzing(false);
                      setAiFeedback({
                        overallScore: 94,
                        dirParity: '100% Compliant (No Demographic Signals Found)',
                        strengths: [
                          'Zero demographic markers detected — 100% anonymized compliance',
                          'Robust core competency footprint in distributed architecture & system design',
                          'Proven impact metrics: quantified project scale and throughput velocity'
                        ],
                        gapAnalysis: [
                          'Add deeper portfolio links (GitHub, live deployed demos) to amplify technical proof',
                          'Expand microservices observability keywords (Prometheus, OpenTelemetry)'
                        ],
                        deepSeekSummary: 'Your resume demonstrates high technical rigor. Demographic data has been completely stripped, ensuring evaluation is 100% merit-based.'
                      });
                    }, 2200);
                  }}
                  onFileRemove={() => {
                    setUploadedResume(null);
                    setAiFeedback(null);
                  }}
                />

                {/* Loading state */}
                {resumeAnalyzing && (
                  <div className="p-4 rounded-2xl bg-[#C15F3C]/5 border border-[#C15F3C]/20 text-center space-y-2">
                    <div className="w-5 h-5 border-2 border-[#C15F3C] border-t-transparent rounded-full animate-spin mx-auto" />
                    <p className="text-xs font-bold text-[#C15F3C]">
                      DeepSeek AI is auditing resume for DIR parity and cognitive skill extraction...
                    </p>
                  </div>
                )}

                {/* DeepSeek Feedback & Recommendation Card */}
                {aiFeedback && (
                  <div className="p-6 rounded-2xl border space-y-5 bg-black/5 dark:bg-white/5" style={{ borderColor: 'var(--card-border)' }}>
                    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b pb-4" style={{ borderColor: 'var(--card-border)' }}>
                      <div>
                        <span className="text-[10px] font-bold text-[#C15F3C] uppercase tracking-wider">AI Assessment Results</span>
                        <h4 className="text-base font-bold" style={{ color: 'var(--app-text)' }}>
                          Resonance Profile: Verified
                        </h4>
                      </div>
                      <div className="flex items-center gap-4">
                        <div className="text-right">
                          <span className="text-[10px] text-gray-500 uppercase font-bold">Overall Score</span>
                          <div className="text-xl font-black text-[#C15F3C]">{aiFeedback.overallScore} / 100</div>
                        </div>
                      </div>
                    </div>

                    <div className="text-xs leading-relaxed" style={{ color: 'var(--app-text-muted)' }}>
                      <p className="font-semibold text-[#C15F3C] mb-1">DeepSeek Strategic Feedback:</p>
                      <p>{aiFeedback.deepSeekSummary}</p>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-1">
                      <div className="p-4 rounded-xl border bg-emerald-500/5 border-emerald-500/20 space-y-2">
                        <div className="text-xs font-bold text-emerald-600 dark:text-emerald-400 flex items-center gap-1.5">
                          <CheckCircle2 className="w-4 h-4" />
                          <span>Demonstrated Strengths</span>
                        </div>
                        <ul className="text-xs space-y-1 list-disc pl-4" style={{ color: 'var(--app-text-muted)' }}>
                          {aiFeedback.strengths.map((st, idx) => <li key={idx}>{st}</li>)}
                        </ul>
                      </div>

                      <div className="p-4 rounded-xl border bg-amber-500/5 border-amber-500/20 space-y-2">
                        <div className="text-xs font-bold text-amber-600 dark:text-amber-400 flex items-center gap-1.5">
                          <TrendingUp className="w-4 h-4" />
                          <span>Curriculum & Skill Realignment</span>
                        </div>
                        <ul className="text-xs space-y-1 list-disc pl-4" style={{ color: 'var(--app-text-muted)' }}>
                          {aiFeedback.gapAnalysis.map((gp, idx) => <li key={idx}>{gp}</li>)}
                        </ul>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* TAB 3: My Applications */}
          {candidateTab === 'applications' && (
            <div className="rounded-3xl glass-cream-card-warm p-6 sm:p-8 border shadow-sm space-y-5" style={{ borderColor: 'var(--card-border)' }}>
              <div>
                <h3 className="text-lg font-bold" style={{ color: 'var(--app-text)' }}>
                  Active Job Applications
                </h3>
                <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>
                  Track your direct submissions. Recruiter feedback is locked to your verified profile.
                </p>
              </div>

              {appliedJobs.length === 0 ? (
                <div className="py-12 text-center space-y-2">
                  <Inbox className="w-10 h-10 text-[#C15F3C] mx-auto opacity-70" />
                  <p className="text-xs font-bold" style={{ color: 'var(--app-text)' }}>No applications submitted yet.</p>
                  <p className="text-[11px]" style={{ color: 'var(--app-text-muted)' }}>Explore the Job Search tab to apply with bias-free protection.</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {appliedJobs.map((job) => (
                    <div key={job.id} className="p-4 rounded-2xl border flex items-center justify-between" style={{ borderColor: 'var(--card-border)', backgroundColor: 'var(--card-bg)' }}>
                      <div>
                        <h4 className="text-sm font-bold" style={{ color: 'var(--app-text)' }}>{job.title}</h4>
                        <p className="text-xs" style={{ color: 'var(--app-text-muted)' }}>{job.department} • Applied {job.appliedAt}</p>
                      </div>
                      <span className="px-3 py-1 rounded-full text-xs font-bold bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                        {job.status}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

        </div>
      )}

    </div>
  );
}
