import React, { useState, useRef, useEffect } from 'react';
import { 
  MessageSquare, ShieldAlert, Sparkles, Send, Moon, Sun, 
  BookOpen, Compass, ExternalLink, HelpCircle, Loader2, 
  Menu, Plus, Settings, User, LogOut, FileText, ChevronDown, Check, Trash2, LayoutDashboard, X, Share, ChevronLeft, ChevronRight, CheckCircle2, Copy, CopyCheck 
} from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

const PERSONAS = [
  { name: 'Casual Chat', icon: MessageSquare, label: 'Casual', desc: 'Santai & inspiratif' },
  { name: 'Life & Rules', icon: Compass, label: 'Life Rules', desc: 'Hukum Islam praktis' },
  { name: 'Mindset & Ethics', icon: Sparkles, label: 'Mindset', desc: 'Akhlak & etika' },
  { name: 'Deep Insight', icon: BookOpen, label: 'Deep Study', desc: 'Tafsir & sejarah' },
  { name: 'Critical Thinking', icon: HelpCircle, label: 'Critical', desc: 'Logika & sains' }
];

function CopyButton({ text }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {}
  };

  return (
    <button
      onClick={handleCopy}
      className="p-1.5 rounded-lg text-gray-400 hover:text-emerald-600 hover:bg-gray-100 dark:hover:bg-gray-800 transition opacity-0 group-hover:opacity-100"
      title="Salin jawaban"
    >
      {copied ? <CopyCheck size={14} className="text-emerald-500" /> : <Copy size={14} />}
    </button>
  );
}

export default function ChatInterface({ initialChatId }) {
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      text: 'Assalamualaikum! Saya asisten studi Islam AI Anda. Silakan mulai chat dengan bertanya seputar kehidupan, hukum, akhlak, atau sains di bawah.',
      citations: [],
      meta: null,
      truncated: false
    }
  ]);
  const [input, setInput] = useState('');
  const [selectedPersona, setSelectedPersona] = useState('Life & Rules');
  const [showPersonaMenu, setShowPersonaMenu] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [darkMode, setDarkMode] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [sidebarMinimized, setSidebarMinimized] = useState(false);
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [showLogin, setShowLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [username, setUsername] = useState('');
  const [isRegistering, setIsRegistering] = useState(false);
  const [authError, setAuthError] = useState('');
  const [userProfile, setUserProfile] = useState({});
  const [editUsername, setEditUsername] = useState('');
  const [editPassword, setEditPassword] = useState('');
  const [settingsSuccess, setSettingsSuccess] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [currentChatId, setCurrentChatId] = useState(null);
  const [shareLink, setShareLink] = useState('');
  const [isSharing, setIsSharing] = useState(false);
  const [streamingText, setStreamingText] = useState('');
  const [streamingCitations, setStreamingCitations] = useState([]);
  const [streamTruncated, setStreamTruncated] = useState(false);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  useEffect(() => {
    if (initialChatId && initialChatId !== currentChatId && isAuthenticated) {
      loadChat(initialChatId);
    } else if (!initialChatId && currentChatId) {
      // If URL is #/ but we have a chat loaded, clear it
      setCurrentChatId(null);
      setMessages([{
        id: 'welcome', role: 'assistant', citations: [], meta: null, truncated: false,
        text: 'Percakapan baru dimulai. Ada yang bisa saya bantu?'
      }]);
    }
  }, [initialChatId, isAuthenticated]);

  useEffect(() => {
    const isDark = document.body.classList.contains('dark');
    setDarkMode(isDark);
    const token = localStorage.getItem('token');
    const u = JSON.parse(localStorage.getItem('user') || '{}');
    if (token) {
      setIsAuthenticated(true);
      setUserProfile(u);
      setEditUsername(u.username || '');
      fetchHistory(token);
    }
  }, []);

  useEffect(() => {
    if (sidebarMinimized) setSidebarOpen(false);
  }, [sidebarMinimized]);

  const fetchHistory = async (token) => {
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const res = await fetch(`${baseUrl}/api/v1/history/chats`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setChatHistory(data);
      }
    } catch (e) {
      console.error("Gagal load history:", e);
    }
  };

  const loadChat = async (id) => {
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/history/chats/${id}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setCurrentChatId(data.id);
        window.location.hash = `#/c/${data.id}`;
        setSelectedPersona(data.persona || 'Life & Rules');
        setMessages(data.messages.map(m => ({
          id: m.id, role: m.role, text: m.content, citations: m.citations, truncated: false
        })));
        if(window.innerWidth < 768) setSidebarOpen(false);
        setShareLink('');
      }
    } catch (e) {
      console.error("Gagal buka chat:", e);
    }
  };

  const deleteChat = async (id, e) => {
    e.stopPropagation();
    if(!window.confirm("Hapus percakapan ini?")) return;
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/history/chats/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        setChatHistory(prev => prev.filter(c => c.id !== id));
        if(currentChatId === id) {
          window.location.hash = '#/';
        }
      }
    } catch (e) {
      console.error("Gagal hapus chat:", e);
    }
  };

  const shareCurrentChat = async () => {
    if (!currentChatId) return;
    setIsSharing(true);
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/history/share`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ chat_id: currentChatId })
      });
      if (res.ok) {
        const data = await res.json();
        const fullUrl = `${window.location.origin}/#/share/${data.share_id}`;
        setShareLink(fullUrl);
        navigator.clipboard.writeText(fullUrl);
        alert("Link tersalin: " + fullUrl);
      }
    } catch (e) {
      console.error("Gagal share chat:", e);
    } finally {
      setIsSharing(false);
    }
  };

  const updateProfile = async (e) => {
    e.preventDefault();
    setSettingsSuccess('');
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');
      const payload = {};
      if (editUsername !== userProfile.username) payload.username = editUsername;
      if (editPassword) payload.password = editPassword;
      if (Object.keys(payload).length === 0) return;
      const res = await fetch(`${baseUrl}/api/v1/auth/me`, {
        method: 'PUT',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}` 
        },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        const updatedUser = await res.json();
        setUserProfile(updatedUser);
        localStorage.setItem('user', JSON.stringify(updatedUser));
        setSettingsSuccess('Profil berhasil diperbarui!');
        setEditPassword('');
      } else {
        const err = await res.json();
        alert(err.detail || 'Gagal update profil');
      }
    } catch (e) {
      console.error(e);
    }
  };

  const startNewChat = () => {
    window.location.hash = '#/';
    if(window.innerWidth < 768) setSidebarOpen(false);
  };

  const toggleDarkMode = () => {
    if (darkMode) {
      document.body.classList.remove('dark');
      localStorage.setItem('theme', 'light');
      setDarkMode(false);
    } else {
      document.body.classList.add('dark');
      localStorage.setItem('theme', 'dark');
      setDarkMode(true);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => scrollToBottom(), [messages, streamingText]);

  const handleAuth = async (e) => {
    e.preventDefault();
    setAuthError('');
    setIsLoading(true);
    const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
    const endpoint = isRegistering ? '/api/v1/auth/register' : '/api/v1/auth/login';
    try {
      const res = await fetch(`${baseUrl}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(isRegistering 
          ? { email, username, password } 
          : { email, password }
        )
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Authentication failed');
      if (isRegistering) {
        setIsRegistering(false);
        setAuthError('Registrasi berhasil! Silakan login.');
      } else {
        localStorage.setItem('token', data.access_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        setIsAuthenticated(true);
        setUserProfile(data.user);
        setEditUsername(data.user.username);
        setShowLogin(false);
        fetchHistory(data.access_token);
      }
    } catch (err) {
      setAuthError(err.message);
    } finally {
      setIsLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setIsAuthenticated(false);
    setUserProfile({});
    setShowLogin(true);
    setChatHistory([]);
  };

  const handleSend = async (e, continueText) => {
    e.preventDefault();
    const userQuery = continueText || input.trim();
    if (!userQuery || isLoading) return;

    if (!continueText) {
      setInput('');
    }
    setIsLoading(true);
    setStreamingText('');
    setStreamingCitations([]);
    setStreamTruncated(false);

    if (!continueText) {
      setMessages(prev => [...prev, { id: `user_${Date.now()}`, role: 'user', text: userQuery }]);
    }

    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');

      const response = await fetch(`${baseUrl}/api/v1/chat/stream`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          message: userQuery,
          persona: selectedPersona,
          chat_id: currentChatId,
          options: {
            top_k: 5,
            similarity_threshold: 0.25,
            max_output_tokens: 100000,
            temperature: 0.3
          }
        })
      });

      if (response.status === 401 || response.status === 403) {
        handleLogout();
        throw new Error('Sesi Anda telah habis. Silakan login kembali.');
      }

      if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let accumulatedTokens = [];
      let finalCitations = [];
      let currentEvent = '';
      let isTruncated = false;

      const lastMsg = messages[messages.length - 1];
      let baseText = '';
      if (continueText && lastMsg && lastMsg.role === 'assistant') {
        baseText = lastMsg.text;
      }

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          const trimmedLine = line.trim();
          if (!trimmedLine) continue;

          if (trimmedLine.startsWith('event:')) {
            currentEvent = trimmedLine.slice(6).trim();
            continue;
          }

          if (trimmedLine.startsWith('data:')) {
            const rawData = trimmedLine.slice(5).trim();
            if (rawData === '[DONE]' || !rawData) continue;

            try {
              const parsed = JSON.parse(rawData);

              if (currentEvent === 'token') {
                accumulatedTokens.push(parsed);
                const fullStream = (baseText ? baseText + '\n\n--- Lanjutan ---\n\n' : '') + accumulatedTokens.join('');
                setStreamingText(fullStream);
              } else if (currentEvent === 'citations') {
                setStreamingCitations(parsed);
                finalCitations = parsed;
              } else if (currentEvent === 'error') {
                setStreamingText(parsed.message || 'Terjadi kesalahan.');
              } else if (currentEvent === 'done') {
                if (parsed.truncated) {
                  isTruncated = true;
                  setStreamTruncated(true);
                }
                if(parsed.chat_id && parsed.chat_id !== currentChatId) {
                   setCurrentChatId(parsed.chat_id);
                   window.location.hash = `#/c/${parsed.chat_id}`;
                   fetchHistory(token);
                }
              }
            } catch (err) {
              if (currentEvent === 'token') {
                const cleanToken = rawData.startsWith('"') && rawData.endsWith('"') 
                  ? rawData.slice(1, -1).replace(/\\n/g, '\n') : rawData;
                accumulatedTokens.push(cleanToken);
                const fullStream = (baseText ? baseText + '\n\n--- Lanjutan ---\n\n' : '') + accumulatedTokens.join('');
                setStreamingText(fullStream);
              }
            }
          }
        }
      }

      const finalText = accumulatedTokens.join('');
      const displayText = baseText ? baseText + '\n\n--- Lanjutan ---\n\n' + finalText : finalText || 'Maaf, sistem tidak memberikan respon.';

      if (continueText && lastMsg && lastMsg.role === 'assistant') {
        setMessages(prev => {
          const updated = [...prev];
          updated[updated.length - 1] = { ...lastMsg, text: displayText, truncated: isTruncated };
          return updated;
        });
      } else {
        setMessages(prev => [...prev, {
          id: `assistant_${Date.now()}`,
          role: 'assistant',
          text: displayText,
          citations: finalCitations,
          truncated: isTruncated
        }]);
      }

    } catch (error) {
      setMessages(prev => [...prev, {
        id: `err_${Date.now()}`,
        role: 'assistant',
        text: `⚠️ ${error.message}`,
        citations: [],
        truncated: false
      }]);
    } finally {
      setIsLoading(false);
      setStreamingText('');
      setStreamingCitations([]);
    }
  };

  const handleContinue = () => {
    const lastMsg = messages[messages.length - 1];
    handleSend({ preventDefault: () => {} }, `Lanjutkan jawaban sebelumnya: ${lastMsg.text.slice(-200)}`);
  };

  if (!isAuthenticated && showLogin) {
    return (
      <div className="flex h-screen w-full items-center justify-center bg-gray-50 dark:bg-gray-950 transition-colors">
        <div className="w-full max-w-sm p-8 bg-white dark:bg-gray-900 rounded-3xl shadow-xl border border-gray-100 dark:border-gray-800">
          <div className="text-center mb-8 flex flex-col items-center">
            <img src={darkMode ? "/logo-dark.png" : "/logo-light.png"} alt="isalmu.com Logo" className="h-16 object-contain mb-3" />
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white font-outfit">isalmu.com</h1>
            <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">Platform Studi Islam AI RAG</p>
          </div>
          <form onSubmit={handleAuth} className="space-y-4">
            {isRegistering && (
              <div>
                <label className="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-1.5">Username</label>
                <input 
                  type="text" required value={username} onChange={e => setUsername(e.target.value)}
                  className="w-full px-4 py-2.5 rounded-xl border border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-950 focus:ring-2 focus:ring-emerald-500 focus:outline-none dark:text-white text-sm"
                  placeholder="fulan123"
                />
              </div>
            )}
            <div>
              <label className="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-1.5">Email</label>
              <input 
                type="email" required value={email} onChange={e => setEmail(e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-950 focus:ring-2 focus:ring-emerald-500 focus:outline-none dark:text-white text-sm"
                placeholder="fulan@example.com"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-600 dark:text-gray-400 mb-1.5">Password</label>
              <input 
                type="password" required minLength={6} value={password} onChange={e => setPassword(e.target.value)}
                className="w-full px-4 py-2.5 rounded-xl border border-gray-200 dark:border-gray-800 bg-gray-50 dark:bg-gray-950 focus:ring-2 focus:ring-emerald-500 focus:outline-none dark:text-white text-sm"
                placeholder="••••••••"
              />
            </div>
            {authError && (
              <div className="text-xs text-rose-500 bg-rose-50 dark:bg-rose-500/10 p-3 rounded-lg font-medium">{authError}</div>
            )}
            <button type="submit" disabled={isLoading} className="w-full py-3 px-4 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold transition flex justify-center shadow-lg shadow-emerald-500/20 text-sm">
              {isLoading ? <Loader2 className="animate-spin h-5 w-5" /> : (isRegistering ? 'Daftar Sekarang' : 'Masuk')}
            </button>
          </form>
          <div className="mt-6 text-center text-xs text-gray-500 dark:text-gray-400">
            {isRegistering ? 'Sudah punya akun? ' : 'Belum punya akun? '}
            <button onClick={() => { setIsRegistering(!isRegistering); setAuthError(''); }} className="text-emerald-600 hover:text-emerald-500 font-bold hover:underline">
              {isRegistering ? 'Login di sini' : 'Daftar di sini'}
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-white dark:bg-gray-900 text-gray-800 dark:text-gray-100 font-inter transition-colors duration-200 overflow-hidden relative">
      
      {/* Sidebar */}
      <aside className={`
        ${sidebarMinimized ? 'md:w-0 md:opacity-0 md:-translate-x-full overflow-hidden border-r-0' : 'md:w-[260px] w-[260px] opacity-100 border-r'} 
        ${sidebarOpen ? 'translate-x-0' : '-translate-x-full md:hidden'} 
        bg-gray-50 dark:bg-gray-950 border-gray-200 dark:border-gray-800 transition-all duration-300 flex flex-col h-full absolute md:relative z-20 shrink-0
      `}>
        <div className="p-3 flex items-center justify-between">
          <button onClick={startNewChat} className="flex-1 flex items-center justify-center gap-2 px-3 py-2.5 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-xl hover:bg-gray-100 dark:hover:bg-gray-800 transition text-sm font-semibold shadow-sm">
            <Plus size={16} /> Chat Baru
          </button>
          <button onClick={() => setSidebarMinimized(true)} className="hidden md:flex p-2.5 ml-2 text-gray-500 hover:bg-gray-200 dark:hover:bg-gray-800 rounded-xl transition" title="Minimalkan sidebar">
            <ChevronLeft size={18} />
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto px-3 pb-4 scrollbar-thin">
          <div className="text-[10px] font-bold text-gray-400 dark:text-gray-500 mt-2 mb-2 px-2 uppercase tracking-wider">Riwayat Hari Ini</div>
          {chatHistory.length === 0 ? (
             <div className="text-xs text-gray-400 px-2 italic">Belum ada riwayat</div>
          ) : (
             chatHistory.map(chat => (
               <div key={chat.id} className="group relative w-full flex items-center mb-1">
                 <button 
                   onClick={() => loadChat(chat.id)}
                   className={`flex-1 flex items-center gap-2 px-3 py-2.5 rounded-xl text-sm transition text-left truncate ${currentChatId === chat.id ? 'bg-gray-200/60 dark:bg-gray-800 font-medium' : 'hover:bg-gray-100 dark:hover:bg-gray-800/50 text-gray-600 dark:text-gray-300'}`}
                 >
                   <span className="truncate flex-1">{chat.title}</span>
                 </button>
                 <button onClick={(e) => deleteChat(chat.id, e)} className="absolute right-2 p-1.5 opacity-0 group-hover:opacity-100 text-gray-400 hover:text-rose-500 rounded-md hover:bg-white dark:hover:bg-gray-700 transition">
                   <Trash2 size={14} />
                 </button>
               </div>
             ))
          )}
        </div>
        
        <div className="p-3 border-t border-gray-200 dark:border-gray-800">
          <div onClick={() => setShowSettingsModal(true)} className="flex items-center gap-2 p-2 hover:bg-gray-200/50 dark:hover:bg-gray-800 rounded-xl cursor-pointer transition">
            <div className="w-8 h-8 rounded-full bg-emerald-600 text-white flex items-center justify-center text-xs font-bold shadow-inner overflow-hidden">
              {userProfile?.avatar_url ? (
                <img src={userProfile.avatar_url} alt="Avatar" className="w-full h-full object-cover" />
              ) : (
                userProfile?.username?.charAt(0).toUpperCase() || 'U'
              )}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-bold truncate">{userProfile?.username || 'User'}</div>
              <div className="text-xs text-gray-500 truncate">{userProfile?.email}</div>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className="flex-1 flex flex-col h-full relative overflow-hidden">
        <header className="h-14 flex items-center justify-between px-4 border-b border-gray-100 dark:border-gray-800/50 bg-white/80 dark:bg-gray-900/80 backdrop-blur z-10 sticky top-0">
          <div className="flex items-center gap-2">
            {sidebarMinimized ? (
              <button onClick={() => setSidebarMinimized(false)} className="hidden md:flex p-1.5 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg" title="Tampilkan sidebar">
                <ChevronRight size={20} />
              </button>
            ) : (
              <button onClick={() => setSidebarMinimized(true)} className="hidden md:flex p-1.5 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg" title="Minimalkan sidebar">
                <ChevronLeft size={20} />
              </button>
            )}
            <button onClick={() => setSidebarOpen(!sidebarOpen)} className="p-1.5 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 rounded-lg md:hidden">
              <Menu size={20} />
            </button>
            <div className="font-outfit font-bold text-lg flex items-center gap-2">
              <img src={darkMode ? "/logo-dark.png" : "/logo-light.png"} alt="isalmu" className="h-5 object-contain" />
              <span className="hidden sm:inline-block">isalmu<span className="text-emerald-600 dark:text-emerald-400">.com</span></span>
              <span className="px-1.5 py-0.5 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 text-[10px] rounded border border-emerald-200 dark:border-emerald-800 font-mono font-bold uppercase">Beta</span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {currentChatId && (
              <button onClick={shareCurrentChat} disabled={isSharing} className="text-xs font-semibold text-gray-600 dark:text-gray-300 hover:text-emerald-600 dark:hover:text-emerald-400 px-3 py-1.5 rounded-lg border border-gray-200 dark:border-gray-800 hover:border-emerald-200 dark:hover:border-emerald-800 transition flex items-center gap-1.5">
                {isSharing ? <Loader2 size={14} className="animate-spin" /> : <Share size={14} />} 
                <span className="hidden sm:inline-block">Bagikan</span>
              </button>
            )}
            {userProfile?.role === 'admin' && (
              <a href="#/admin" className="text-xs font-bold text-emerald-600 hover:text-white hover:bg-emerald-600 px-3 py-1.5 rounded-lg border border-emerald-200 dark:border-emerald-800 transition hidden sm:inline-flex items-center gap-1">
                 <LayoutDashboard size={14} /> Admin
              </a>
            )}
          </div>
        </header>

        <div className="flex-1 overflow-y-auto px-4 py-6 scrollbar-thin" onClick={() => setShowPersonaMenu(false)}>
          <div className="max-w-3xl mx-auto space-y-6 pb-40">
            {messages.map((msg, i) => (
              <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                {msg.role === 'assistant' && (
                  <div className="w-8 h-8 rounded-full bg-emerald-100 dark:bg-emerald-900/40 flex items-center justify-center text-emerald-600 dark:text-emerald-400 mr-3 shrink-0 mt-1 border border-emerald-200 dark:border-emerald-800 shadow-sm">
                    <img src={darkMode ? "/logo-dark.png" : "/logo-light.png"} className="h-4 object-contain" />
                  </div>
                )}
                
                <div className={`max-w-[85%] group ${msg.role === 'user' ? 'bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-3xl rounded-tr-sm px-5 py-3 shadow-sm border border-gray-200/50 dark:border-gray-700/50' : 'text-gray-800 dark:text-gray-200'}`}>
                  <div className="relative">
                    <div className={`prose dark:prose-invert prose-emerald max-w-none text-[15px] leading-relaxed ${msg.role === 'user' ? 'prose-p:m-0' : ''}`}>
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>
                        {msg.text}
                      </ReactMarkdown>
                    </div>
                    {msg.role === 'assistant' && msg.id !== 'welcome' && (
                      <div className="absolute top-0 right-0 flex items-center gap-1">
                        <CopyButton text={msg.text} />
                      </div>
                    )}
                  </div>
                  
                  {/* Continue button for truncated responses */}
                  {msg.truncated && (
                    <div className="mt-4 flex justify-center">
                      <button
                        onClick={handleContinue}
                        disabled={isLoading}
                        className="px-6 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-bold rounded-xl transition flex items-center gap-2 shadow-md shadow-emerald-500/20 disabled:opacity-50"
                      >
                        {isLoading ? <Loader2 size={16} className="animate-spin" /> : <ChevronDown size={16} />}
                        Lanjutkan Jawaban
                      </button>
                    </div>
                  )}

                  {msg.citations && msg.citations.length > 0 && (
                    <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-800">
                      <div className="flex items-center gap-1.5 text-xs font-semibold text-gray-500 dark:text-gray-400 mb-3">
                        <FileText size={14} /> Referensi & Rujukan
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {msg.citations.map((cit, idx) => (
                          <div key={idx} className="bg-gray-50 dark:bg-gray-950 border border-gray-200 dark:border-gray-800 rounded-lg p-2.5 text-xs max-w-full shadow-sm">
                            <span className="font-bold text-emerald-600 dark:text-emerald-400">{cit.source_type}</span>
                            <span className="mx-1 text-gray-400">•</span>
                            <span className="font-medium text-gray-700 dark:text-gray-300">{cit.source_name}</span>
                            {cit.page && <span className="ml-1 text-gray-500">(Hal. {cit.page})</span>}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {(isLoading && streamingText) && (
              <div className="flex justify-start">
                <div className="w-8 h-8 rounded-full bg-emerald-100 dark:bg-emerald-900/40 flex items-center justify-center text-emerald-600 dark:text-emerald-400 mr-3 shrink-0 mt-1 border border-emerald-200 dark:border-emerald-800 shadow-sm">
                   <img src={darkMode ? "/logo-dark.png" : "/logo-light.png"} className="h-4 object-contain" />
                </div>
                <div className="max-w-[85%] text-gray-800 dark:text-gray-200">
                  <div className="prose dark:prose-invert prose-emerald max-w-none text-[15px] leading-relaxed">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {streamingText}
                    </ReactMarkdown>
                    <span className="inline-block w-2 h-4 bg-emerald-500 ml-1 animate-pulse"></span>
                  </div>
                  {streamTruncated && (
                    <div className="mt-2 text-xs text-amber-600 dark:text-amber-400 font-semibold flex items-center gap-1">
                      <span className="inline-block w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span>
                      Mendekati batas karakter...
                    </div>
                  )}
                </div>
              </div>
            )}
            
            {(isLoading && !streamingText) && (
              <div className="flex justify-start items-center text-gray-400 gap-2 px-11 py-2">
                <Loader2 size={16} className="animate-spin text-emerald-500" />
                <span className="text-sm font-medium">Berpikir...</span>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </div>

        <div className="p-4 bg-gradient-to-t from-white via-white to-transparent dark:from-gray-900 dark:via-gray-900 pb-6 w-full max-w-3xl mx-auto absolute bottom-0 left-0 right-0">
          
          <div className="relative mb-2 w-fit">
            <button 
              onClick={(e) => { e.stopPropagation(); setShowPersonaMenu(!showPersonaMenu); }}
              className="flex items-center gap-1.5 px-3 py-1.5 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-full text-xs font-semibold text-gray-600 dark:text-gray-300 shadow-sm hover:bg-gray-50 dark:hover:bg-gray-750 transition"
            >
              <span className="text-emerald-600 dark:text-emerald-400 font-bold">Mode:</span> {selectedPersona}
              <ChevronDown size={14} className="text-gray-400" />
            </button>

            {showPersonaMenu && (
              <div className="absolute bottom-full left-0 mb-2 w-56 bg-white dark:bg-gray-800 rounded-2xl shadow-xl border border-gray-100 dark:border-gray-700 p-1.5 z-50 transform origin-bottom-left transition-all">
                <div className="px-2 py-1.5 text-[10px] font-bold text-gray-400 uppercase tracking-wider">Kategori Studi</div>
                {PERSONAS.map(p => {
                  const Icon = p.icon;
                  const active = selectedPersona === p.name;
                  return (
                    <button 
                      key={p.name} 
                      onClick={() => { setSelectedPersona(p.name); setShowPersonaMenu(false); }}
                      className={`w-full flex items-center justify-between px-2.5 py-2 rounded-xl text-sm transition mb-0.5 ${active ? 'bg-emerald-50 dark:bg-emerald-900/30' : 'hover:bg-gray-50 dark:hover:bg-gray-700'}`}
                    >
                      <div className="flex items-center gap-2.5">
                        <Icon size={16} className={active ? 'text-emerald-600 dark:text-emerald-400' : 'text-gray-500'} />
                        <div className="text-left">
                           <div className={`font-semibold ${active ? 'text-emerald-700 dark:text-emerald-300' : 'text-gray-700 dark:text-gray-200'}`}>{p.label}</div>
                           <div className="text-[10px] text-gray-500">{p.desc}</div>
                        </div>
                      </div>
                      {active && <Check size={16} className="text-emerald-600 dark:text-emerald-400" />}
                    </button>
                  )
                })}
              </div>
            )}
          </div>

          <form onSubmit={(e) => handleSend(e, null)} className="relative flex items-end w-full rounded-[24px] bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 shadow-sm focus-within:ring-2 focus-within:ring-emerald-500/20 transition-all">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="Kirim pertanyaan ke isalmu..."
              className="w-full bg-transparent border-0 outline-none text-[15px] resize-none px-5 py-4 max-h-48 min-h-[56px] text-gray-800 dark:text-gray-100 placeholder-gray-400 scrollbar-thin"
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  handleSend(e, null);
                }
              }}
              disabled={isLoading}
            />
            <div className="absolute right-2 bottom-2">
              <button
                type="submit"
                disabled={!input.trim() || isLoading}
                className="p-2.5 rounded-full bg-emerald-600 text-white disabled:bg-gray-300 dark:disabled:bg-gray-700 disabled:text-gray-500 transition-colors shadow-md shadow-emerald-500/20"
              >
                <Send size={18} className="translate-x-[1px] translate-y-[-1px]" />
              </button>
            </div>
          </form>
          <div className="text-center mt-2 text-[11px] text-gray-400 font-medium">
            isalmu AI dapat membuat kekeliruan. Cek kembali rujukan yang diberikan.
          </div>
        </div>
      </main>
      
      {showSettingsModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-gray-900 w-full max-w-md rounded-2xl shadow-xl overflow-hidden animate-in fade-in zoom-in duration-200">
            <div className="flex justify-between items-center p-4 border-b border-gray-100 dark:border-gray-800">
              <h2 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
                <Settings size={20} /> Pengaturan Akun
              </h2>
              <button onClick={() => setShowSettingsModal(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
                <X size={20} />
              </button>
            </div>
            
            <form onSubmit={updateProfile} className="p-6 space-y-4">
              <div className="flex items-center gap-4 p-4 bg-gray-50 dark:bg-gray-800/50 rounded-xl">
                <div className="w-16 h-16 rounded-full bg-emerald-600 text-white flex items-center justify-center text-2xl font-bold shadow-inner overflow-hidden">
                  {userProfile?.avatar_url ? (
                    <img src={userProfile.avatar_url} alt="Avatar" className="w-full h-full object-cover" />
                  ) : (
                    userProfile?.username?.charAt(0).toUpperCase() || 'U'
                  )}
                </div>
                <div>
                  <div className="text-sm font-bold text-gray-900 dark:text-white">{userProfile?.username || 'User'}</div>
                  <div className="text-xs text-gray-500">{userProfile?.email}</div>
                  <div className="text-[10px] uppercase font-bold tracking-wider text-emerald-600 mt-1">Role: {userProfile?.role}</div>
                </div>
              </div>
              
              {settingsSuccess && <div className="p-2 bg-emerald-50 text-emerald-600 rounded-lg text-xs font-bold text-center border border-emerald-100">{settingsSuccess}</div>}

              <div>
                <label className="block text-xs font-semibold text-gray-500 mb-1">Ubah Username</label>
                <input type="text" value={editUsername} onChange={e => setEditUsername(e.target.value)} className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-950 border border-gray-200 dark:border-gray-800 rounded-lg text-sm outline-none focus:border-emerald-500 dark:text-white" />
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-500 mb-1">Ganti Password (Opsional)</label>
                <input type="password" value={editPassword} onChange={e => setEditPassword(e.target.value)} placeholder="Biarkan kosong jika tidak ingin ganti" className="w-full px-3 py-2 bg-gray-50 dark:bg-gray-950 border border-gray-200 dark:border-gray-800 rounded-lg text-sm outline-none focus:border-emerald-500 dark:text-white" />
              </div>

              <div className="flex justify-between items-center gap-2 pt-4">
                <div className="flex gap-2">
                   <button type="button" onClick={toggleDarkMode} className="p-2.5 bg-gray-100 hover:bg-gray-200 dark:bg-gray-800 dark:hover:bg-gray-700 text-gray-600 dark:text-gray-300 rounded-lg transition">
                     {darkMode ? <Sun size={16} /> : <Moon size={16} />}
                   </button>
                   <button type="button" onClick={handleLogout} className="p-2.5 bg-rose-50 hover:bg-rose-100 dark:bg-rose-900/30 dark:hover:bg-rose-900/50 text-rose-600 dark:text-rose-400 rounded-lg transition">
                     <LogOut size={16} />
                   </button>
                </div>
                <button type="submit" className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-bold rounded-lg transition">
                  Simpan Perubahan
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}
