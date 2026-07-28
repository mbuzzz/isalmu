import React, { useState, useEffect } from 'react'
import ChatInterface from './components/ChatInterface'
import AdminDashboard from './components/AdminDashboard'
import ShareChat from './components/ShareChat'

function App() {
  const [currentPath, setCurrentPath] = useState(window.location.hash || '#/')

  useEffect(() => {
    const handleHashChange = () => {
      setCurrentPath(window.location.hash || '#/')
    }
    
    window.addEventListener('hashchange', handleHashChange)
    return () => window.removeEventListener('hashchange', handleHashChange)
  }, [])

  // Basic dark mode loader
  useEffect(() => {
    const isDark = localStorage.getItem('theme') === 'dark' || 
      (!localStorage.getItem('theme') && window.matchMedia('(prefers-color-scheme: dark)').matches)
    
    if (isDark) {
      document.body.classList.add('dark')
    } else {
      document.body.classList.remove('dark')
    }
  }, [])

  // Router logic
  const renderPage = () => {
    if (currentPath === '#/admin') {
      return <AdminDashboard />;
    }
    if (currentPath.startsWith('#/share/')) {
      return <ShareChat />;
    }
    return <ChatInterface />;
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 transition-colors duration-200">
      {renderPage()}
    </div>
  )
}

export default App
