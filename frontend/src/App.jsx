import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import LandingPage from './components/LandingPage';
import AuthSection from './components/AuthSection';
import HiredgeDashboard from './components/HiredgeDashboard';
import SettingsModal from './components/SettingsModal';
import ProfileCustomizationSection from './components/ProfileCustomizationSection';
import WayfernFooter from './components/WayfernFooter';
import CompanyConsole from './components/CompanyConsole';
import CandidatePortal from './components/CandidatePortal';
import BiasAuditView from './components/BiasAuditView';
import AboutSection from './components/AboutSection';
import FAQSection from './components/FAQSection';
import FeedbackSection from './components/FeedbackSection';
import HelpDeskSection from './components/HelpDeskSection';
import SecurityGuard from './security/SecurityGuard';
import { validateSessionUser, enrichSessionUser } from './security/inputSanitizer';
import OceanWaterBackground from './components/OceanWaterBackground';

export default function App() {
  const [activeTab, setActiveTab] = useState('landing'); // 'landing' | 'auth' | 'dashboard' | 'company' | 'candidates' | 'bias' | 'about' | 'faq'
  
  // Persistent user state with session integrity validation
  const [currentUser, setCurrentUser] = useState(() => {
    try {
      const saved = localStorage.getItem('hiredge_user');
      if (!saved) return null;
      const parsed = JSON.parse(saved);
      if (validateSessionUser(parsed)) {
        return parsed;
      }
      localStorage.removeItem('hiredge_user');
      return null;
    } catch {
      return null;
    }
  });

  const [isSettingsOpen, setIsSettingsOpen] = useState(false);

  // Sync user state changes to localStorage
  useEffect(() => {
    if (currentUser) {
      try {
        localStorage.setItem('hiredge_user', JSON.stringify(currentUser));
      } catch (e) {
        console.error('Failed to store session in localStorage:', e);
      }
    } else {
      localStorage.removeItem('hiredge_user');
    }
  }, [currentUser]);

  const handleAuthSuccess = (userData) => {
    const rawUser = {
      ...userData,
      username: userData.username || userData.name || 'Harshit_Mehta',
    };
    const secureUser = enrichSessionUser(rawUser);
    setCurrentUser(secureUser);
    setActiveTab('dashboard');
  };

  const handleSignOut = () => {
    setCurrentUser(null);
    localStorage.removeItem('hiredge_user');
    setActiveTab('landing');
  };

  const handleUpdateUsername = (newUsername) => {
    setCurrentUser(prev => ({
      ...prev,
      username: newUsername,
      name: newUsername
    }));
  };

  const handleDeleteAccount = () => {
    setCurrentUser(null);
    localStorage.removeItem('hiredge_user');
    setActiveTab('landing');
  };

  // Synchronize scroll position smoothly to top when switching sections
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'instant' });
  }, [activeTab]);

  return (
    <SecurityGuard onSessionExpired={handleSignOut}>
      <div className="min-h-screen w-full flex flex-col font-sans transition-colors duration-300 relative" style={{ backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}>
        {/* Full-application ambient ocean water effect */}
        <OceanWaterBackground />

        <Navbar 
          activeTab={activeTab} 
          setActiveTab={setActiveTab} 
          currentUser={currentUser}
          onSignOut={handleSignOut}
          onOpenSettings={() => setIsSettingsOpen(true)}
        />

        <main className="flex-1 max-w-7xl w-full mx-auto px-4 lg:px-8 py-8">
          {activeTab === 'landing' && (
            <LandingPage 
              onNavigate={setActiveTab} 
              onOpenAuth={() => setActiveTab(currentUser ? 'dashboard' : 'auth')} 
            />
          )}
          {activeTab === 'auth' && (
            <AuthSection 
              onNavigateHome={() => setActiveTab('landing')} 
              onAuthSuccess={handleAuthSuccess}
            />
          )}
          {activeTab === 'dashboard' && (
            <HiredgeDashboard 
              user={currentUser} 
              onSignOut={handleSignOut} 
              onOpenSettings={() => setIsSettingsOpen(true)}
              onOpenProfileStudio={() => setActiveTab('profile-customization')}
            />
          )}
          {activeTab === 'profile-customization' && (
            <ProfileCustomizationSection 
              currentUser={currentUser}
              onUpdateProfile={(updatedUser) => {
                setCurrentUser(updatedUser);
                try {
                  localStorage.setItem('hiredge_user', JSON.stringify(updatedUser));
                } catch (e) {}
              }}
              onNavigateBack={() => setActiveTab('dashboard')}
            />
          )}
          {activeTab === 'company' && <CompanyConsole />}
          {activeTab === 'candidates' && <CandidatePortal />}
          {activeTab === 'bias' && <BiasAuditView />}
          {activeTab === 'about' && (
            <AboutSection onNavigate={setActiveTab} />
          )}
          {activeTab === 'faq' && (
            <FAQSection onNavigate={setActiveTab} />
          )}
          {activeTab === 'feedback' && (
            <FeedbackSection onNavigate={setActiveTab} currentUser={currentUser} />
          )}
          {activeTab === 'helpdesk' && (
            <HelpDeskSection onNavigate={setActiveTab} currentUser={currentUser} />
          )}
        </main>

        {/* Settings Modal (Change Username with 30-day policy & Close Account) */}
        <SettingsModal
          isOpen={isSettingsOpen}
          onClose={() => setIsSettingsOpen(false)}
          currentUser={currentUser}
          onUpdateUsername={handleUpdateUsername}
          onDeleteAccount={handleDeleteAccount}
        />

        {/* Elegant Wayfern-Style Serif Giant Footer */}
        <WayfernFooter />
      </div>
    </SecurityGuard>
  );
}
