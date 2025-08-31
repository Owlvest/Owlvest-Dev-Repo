import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import NavBar from './components/NavBar';
import NewsTicker from './components/NewsTicker';
import Hero from './sections/Hero';
import TokenForm from './sections/TokenForm';
import StatsPanel from './sections/StatsPanel';
import UtilityCards from './sections/UtilityCards';
import Tokenomics from './sections/Tokenomics';
import ComparisonTable from './sections/ComparisonTable';
import TeamSection from './sections/TeamSection';
import Features from './sections/Features';
import Roadmap from './sections/Roadmap';
import Faqs from './sections/Faqs';
import StickyFooter from './sections/StickyFooter';
import GlobalEnhancements from './components/GlobalEnhancements';
import SocialSidebar from './components/SocialSidebar';
import ConnectWalletPage from './pages/ConnectWalletPage';
import AboutUsPage from './pages/AboutUsPage';
import WhitepaperPage from './pages/WhitepaperPage';
import LegalPolicies from './pages/LegalPolicies';
import Partner from './pages/Partner';

export default function App() {
  const [isChatOpen, setIsChatOpen] = useState(false);

  return (
    <Router>
      <Routes>
        <Route
          path="/"
          element={
            <div className="pt-32 min-h-screen bg-gradient-to-br from-[#090E21] via-[#2A0E4D] to-[#18092C] text-white font-sans">
              <NewsTicker />
              <NavBar />
              <GlobalEnhancements />
              
              {/* Enhanced Chat with OwlVest Button */}
              <button
                className="fixed bottom-20 right-8 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-6 py-3 rounded-full shadow-lg z-50 transition-all duration-300 transform hover:scale-105 flex items-center gap-2"
                onClick={() => setIsChatOpen(true)}
                aria-label="Open OwlVest AI Assistant"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h4l4 4 4-4h4c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2z"/>
                </svg>
                Chat with OwlVest
              </button>

              {/* Chat Modal */}
              {isChatOpen && (
                <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
                  <div className="bg-white rounded-lg shadow-xl w-full max-w-5xl h-5/6 flex flex-col animate-slideIn">
                    {/* Header */}
                    <div className="flex justify-between items-center p-4 border-b bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-t-lg">
                      <div className="flex items-center gap-3">
                        <div className="w-8 h-8 bg-white rounded-full flex items-center justify-center">
                          <span className="text-blue-600 font-bold">🦉</span>
                        </div>
                        <h3 className="text-lg font-semibold">OwlVest AI Assistant</h3>
                      </div>
                      <button
                        onClick={() => setIsChatOpen(false)}
                        className="text-white hover:text-gray-200 text-xl font-bold w-8 h-8 flex items-center justify-center rounded hover:bg-white hover:bg-opacity-20 transition-all"
                      >
                        ✕
                      </button>
                    </div>
                    
                    {/* Chatbot iframe - FIXED URL */}
                    <iframe
                      src="https://owlvest-main-website-b28i.vercel.app/"
                      className="flex-1 w-full border-0"
                      title="OwlVest Knowledge Assistant"
                      allow="microphone; camera"
                    />
                    
                    {/* Footer */}
                    <div className="p-3 bg-gray-50 text-center text-sm text-gray-600 rounded-b-lg">
                      Powered by OwlVest AI • Ask anything about our services
                    </div>
                  </div>
                </div>
              )}

              <Hero />
              <SocialSidebar />
              <TokenForm />
              <StatsPanel />
              <UtilityCards />
              <Tokenomics />
              <ComparisonTable />
              <TeamSection />
              <Features />
              <Roadmap />
              <Faqs />
              <StickyFooter />
            </div>
          }
        />
        <Route path="/connect-wallet" element={<ConnectWalletPage />} />
        <Route path="/about-us" element={<AboutUsPage />} />
        <Route path="/whitepaper" element={<WhitepaperPage />} />
        <Route path="/legalpolicies" element={<LegalPolicies />} />
        <Route path="/partner" element={<Partner />} />
      </Routes>
    </Router>
  );
}