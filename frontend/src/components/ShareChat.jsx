import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { BookOpen, FileText, Loader2, ArrowLeft } from 'lucide-react';

export default function ShareChat() {
  const [chat, setChat] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Extract share_id from URL hash (e.g. #/share/12345)
  const hash = window.location.hash;
  const shareId = hash.split('/')[2];

  useEffect(() => {
    if (!shareId) {
      setError('Invalid link');
      setLoading(false);
      return;
    }
    fetchSharedChat();
  }, [shareId]);

  const fetchSharedChat = async () => {
    try {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const res = await fetch(`${baseUrl}/api/v1/history/shared/${shareId}`);
      if (res.ok) {
        const data = await res.json();
        setChat(data);
      } else {
        setError('Percakapan tidak ditemukan atau tautan sudah kadaluarsa.');
      }
    } catch (e) {
      setError('Gagal memuat percakapan.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="flex h-screen items-center justify-center bg-gray-50 dark:bg-gray-950 text-emerald-600"><Loader2 className="animate-spin" size={32} /></div>;
  }

  if (error || !chat) {
    return (
      <div className="flex flex-col h-screen items-center justify-center bg-gray-50 dark:bg-gray-950 px-4">
        <div className="bg-white dark:bg-gray-900 p-8 rounded-3xl shadow-xl text-center max-w-md border border-gray-100 dark:border-gray-800">
          <div className="text-4xl mb-4">🔗</div>
          <h1 className="text-xl font-bold text-gray-900 dark:text-white mb-2 font-outfit">Link Tidak Valid</h1>
          <p className="text-gray-500 dark:text-gray-400 text-sm mb-6">{error}</p>
          <a href="#/" className="inline-flex items-center gap-2 bg-emerald-600 text-white px-5 py-2.5 rounded-xl font-bold hover:bg-emerald-700 transition"><ArrowLeft size={16}/> Kembali ke isalmu.com</a>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-white dark:bg-gray-950 text-gray-800 dark:text-gray-200 font-inter">
      <header className="h-16 flex items-center justify-between px-4 sm:px-8 border-b border-gray-100 dark:border-gray-800/80 bg-white/80 dark:bg-gray-950/80 backdrop-blur sticky top-0 z-10">
        <div className="flex items-center gap-3">
          <img src="/logo-light.png" alt="logo" className="h-6 dark:hidden" />
          <img src="/logo-dark.png" alt="logo" className="h-6 hidden dark:block" />
          <span className="font-outfit font-bold text-lg hidden sm:inline-block text-gray-900 dark:text-white">isalmu<span className="text-emerald-600">.com</span></span>
        </div>
        <div className="flex items-center gap-3">
          <span className="bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 px-3 py-1 rounded-full text-xs font-bold font-mono border border-gray-200 dark:border-gray-700">SHARED CHAT</span>
          <a href="#/" className="text-xs font-bold bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-1.5 rounded-lg transition shadow-md shadow-emerald-500/20">Buat Chat Baru</a>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-8 pb-20 space-y-8">
        <div className="text-center mb-10">
          <h1 className="text-2xl sm:text-3xl font-bold font-outfit text-gray-900 dark:text-white mb-3">{chat.title}</h1>
          <p className="text-sm text-gray-500 font-medium">Dibagikan secara publik dari isalmu.com • Mode: {chat.persona}</p>
        </div>

        {chat.messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {msg.role === 'assistant' && (
              <div className="w-8 h-8 rounded-full bg-emerald-100 dark:bg-emerald-900/40 flex items-center justify-center text-emerald-600 dark:text-emerald-400 mr-3 shrink-0 mt-1 border border-emerald-200 dark:border-emerald-800 shadow-sm">
                <img src="/logo-light.png" className="h-4 dark:hidden object-contain" />
                <img src="/logo-dark.png" className="h-4 hidden dark:block object-contain" />
              </div>
            )}
            
            <div className={`max-w-[85%] ${msg.role === 'user' ? 'bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-gray-100 rounded-3xl rounded-tr-sm px-5 py-3 shadow-sm border border-gray-200/50 dark:border-gray-700/50' : 'text-gray-800 dark:text-gray-200'}`}>
              <div className={`prose dark:prose-invert prose-emerald max-w-none text-[15px] leading-relaxed ${msg.role === 'user' ? 'prose-p:m-0' : ''}`}>
                <ReactMarkdown remarkPlugins={[remarkGfm]}>
                  {msg.content}
                </ReactMarkdown>
              </div>
              
              {/* Citations */}
              {msg.citations && msg.citations.length > 0 && (
                <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-800">
                  <div className="flex items-center gap-1.5 text-xs font-bold text-gray-500 dark:text-gray-400 mb-3 uppercase tracking-wider">
                    <FileText size={14} /> Referensi & Rujukan
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {msg.citations.map((cit, idx) => (
                      <div key={idx} className="bg-gray-50 dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-lg p-3 text-xs max-w-full shadow-sm">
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
      </main>
    </div>
  );
}