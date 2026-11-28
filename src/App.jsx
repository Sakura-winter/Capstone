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

export default function App() {
  const [activeTab, setActiveTab] = useState('landing'); // 'landing' | 'auth' | 'dashboard' | 'company' | 'candidates' | 'bias' | 'about' | 'faq'
  
  // Persistent user state: Never lose login / signup state on page refresh
  const [currentUser, setCurrentUser] = useState(() => {
    try {
      const saved = localStorage.getItem('hiredge_user');
      return saved ? JSON.parse(saved) : null;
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
    const enrichedUser = {
      ...userData,
      username: userData.username || userData.name || 'Harshit_Mehta',
    };
    setCurrentUser(enrichedUser);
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
    handleSignOut();
  };

  return (
    <div className="min-h-screen w-full flex flex-col font-sans transition-colors duration-300" style={{ backgroundColor: 'var(--app-bg)', color: 'var(--app-text)' }}>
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
  );
}
