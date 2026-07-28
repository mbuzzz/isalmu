import React, { useState, useEffect } from 'react';
import { 
  LayoutDashboard, Database, Upload, Users, HardDrive, RefreshCw, 
  FileText, CheckCircle2, Play, LogOut, Trash2, ArrowLeft, Loader2, Plus, 
  MessageSquare, UserCircle, Edit, Save, X 
} from 'lucide-react';

const TABS = [
  { id: 'analytics', label: 'Analytics', icon: LayoutDashboard },
  { id: 'users', label: 'Manage Users', icon: Users },
  { id: 'status', label: 'Index Status', icon: Database },
  { id: 'upload', label: 'Upload Doc', icon: Upload }
];

export default function AdminDashboard() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [authError, setAuthError] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const [activeTab, setActiveTab] = useState('analytics');
  
  // Dashboard state variables
  const [collections, setCollections] = useState([]);
  const [isLoadingCollections, setIsLoadingCollections] = useState(false);
  
  // Analytics & Users state
  const [analytics, setAnalytics] = useState(null);
  const [users, setUsers] = useState([]);
  const [showUserModal, setShowUserModal] = useState(false);
  const [editUserForm, setEditUserForm] = useState({ id: null, username: '', email: '', password: '', role: 'user', is_active: true });
  
  // Upload doc state
  const [uploadType, setUploadType] = useState('text'); // 'text' or 'pdf'
  const [docTitle, setDocTitle] = useState('');
  const [textRawContent, setTextRawContent] = useState('');
  const [pdfFile, setPdfFile] = useState(null);
  const [targetCollection, setTargetCollection] = useState('tarjih_hpt_v1');
  const [chunkSize, setChunkSize] = useState(600);
  const [overlap, setOverlap] = useState(100);
  const [categoryMapping, setCategoryMapping] = useState(['Life & Rules']);
  
  const [jobId, setJobId] = useState(null);
  const [jobProgress, setJobProgress] = useState(null);
  const [isUploading, setIsUploading] = useState(false);

  // Hardcoded index status list for mockup visual completeness
  const [indexedDocs, setIndexedDocs] = useState([
    { name: 'Himpunan Putusan Tarjih Jilid 1', collection: 'tarjih_hpt_v1', chunks: 342, size: '2.3 MB', status: 'completed', date: '2026-07-15' },
    { name: 'Keputusan Himpunan Ulama Tarjih 2022', collection: 'khgt_v1', chunks: 289, size: '1.9 MB', status: 'completed', date: '2026-07-16' },
    { name: 'Artikel Fikih Pasar Modal Syariah', collection: 'articles_v1', chunks: 156, size: '3.1 MB', status: 'completed', date: '2026-07-17' }
  ]);

  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

  useEffect(() => {
    const token = localStorage.getItem('token');
    const user = JSON.parse(localStorage.getItem('user') || '{}');
    if (token && user.role === 'admin') {
      setIsAuthenticated(true);
    }
  }, []);

  useEffect(() => {
    if (isAuthenticated) {
      fetchAnalytics();
      fetchUsers();
      fetchCollections();
    }
  }, [isAuthenticated, activeTab]);

  const fetchAnalytics = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/admin/analytics`, { headers: { 'Authorization': `Bearer ${token}` } });
      if (res.ok) {
        const data = await res.json();
        setAnalytics(data);
      }
    } catch (e) {}
  };

  const fetchUsers = async () => {
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/admin/users`, { headers: { 'Authorization': `Bearer ${token}` } });
      if (res.ok) {
        const data = await res.json();
        setUsers(data);
      }
    } catch (e) {}
  };

  const fetchCollections = async () => {
    setIsLoadingCollections(true);
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/admin/collections`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setCollections(data.collections || []);
      }
    } catch (err) {} finally {
      setIsLoadingCollections(false);
    }
  };

  // Poll background indexing progress
  useEffect(() => {
    if (!jobId) return;
    const interval = setInterval(async () => {
      try {
        const token = localStorage.getItem('token');
        const res = await fetch(`${baseUrl}/api/v1/admin/index/status/${jobId}`, {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
          const data = await res.json();
          setJobProgress(data);
          if (data.status === 'completed' || data.status === 'failed') {
            setJobId(null);
            setIsUploading(false);
            fetchCollections();
            if (data.status === 'completed') {
              setIndexedDocs(prev => [
                { name: docTitle || 'Upload Baru', collection: targetCollection, chunks: data.progress?.total || 1, size: 'Kalkulasi...', status: 'completed', date: new Date().toISOString().split('T')[0] },
                ...prev
              ]);
            }
          }
        }
      } catch (err) {}
    }, 1500);
    return () => clearInterval(interval);
  }, [jobId]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setAuthError('');
    try {
      const res = await fetch(`${baseUrl}/api/v1/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email, password })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Login gagal');
      if (data.user.role !== 'admin') throw new Error('Akses ditolak. Anda bukan admin.');
      
      localStorage.setItem('token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
      setIsAuthenticated(true);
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
    window.location.hash = '#/';
  };

  const saveUser = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem('token');
      const isEdit = editUserForm.id !== null;
      const url = isEdit ? `${baseUrl}/api/v1/admin/users/${editUserForm.id}` : `${baseUrl}/api/v1/admin/users`;
      const payload = { ...editUserForm };
      if (isEdit && !payload.password) delete payload.password; // Do not send empty password if editing
      
      const res = await fetch(url, {
        method: isEdit ? 'PUT' : 'POST',
        headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        setShowUserModal(false);
        fetchUsers();
        fetchAnalytics();
      } else {
        const err = await res.json();
        alert(err.detail || 'Error menyimpan user');
      }
    } catch (e) {}
  };

  const deleteUser = async (id) => {
    if(!window.confirm("Hapus user ini permanent?")) return;
    try {
      const token = localStorage.getItem('token');
      const res = await fetch(`${baseUrl}/api/v1/admin/users/${id}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (res.ok) {
        fetchUsers();
        fetchAnalytics();
      } else {
        const err = await res.json();
        alert(err.detail || 'Error menghapus user');
      }
    } catch (e) {}
  };

  const handleCategoryToggle = (cat) => {
    if (categoryMapping.includes(cat)) {
      setCategoryMapping(prev => prev.filter(c => c !== cat));
    } else {
      setCategoryMapping(prev => [...prev, cat]);
    }
  };

  const handleUploadSubmit = async (e) => {
    e.preventDefault();
    setIsUploading(true);
    setJobProgress(null);
    const token = localStorage.getItem('token');

    try {
      if (uploadType === 'text') {
        const res = await fetch(`${baseUrl}/api/v1/admin/index/upload-text`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
          body: JSON.stringify({
            title: docTitle, content: textRawContent, collection: targetCollection,
            chunk_size: chunkSize, overlap: overlap, category_mapping: categoryMapping
          })
        });
        if (!res.ok) throw new Error('Gagal mengupload teks.');
        const data = await res.json();
        setJobId(data.job_id);
        setTextRawContent('');
      } else {
        if (!pdfFile) { alert('Pilih file PDF terlebih dahulu.'); setIsUploading(false); return; }
        const formData = new FormData();
        formData.append('file', pdfFile);
        formData.append('title', docTitle);
        formData.append('collection', targetCollection);
        formData.append('chunk_size', chunkSize.toString());
        formData.append('overlap', overlap.toString());
        formData.append('category_mapping', categoryMapping.join(','));

        const res = await fetch(`${baseUrl}/api/v1/admin/index/upload-pdf`, {
          method: 'POST',
          headers: { 'Authorization': `Bearer ${token}` },
          body: formData
        });
        if (!res.ok) throw new Error('Gagal mengupload PDF.');
        const data = await res.json();
        setJobId(data.job_id);
        setPdfFile(null);
      }
    } catch (err) {
      alert(err.message);
      setIsUploading(false);
    }
  };

  if (!isAuthenticated) {
    return (
      <div className="flex items-center justify-center min-h-screen px-4 bg-gray-50 dark:bg-gray-950">
        <div className="w-full max-w-md bg-white dark:bg-gray-900 rounded-3xl p-8 border border-gray-200 dark:border-gray-800 shadow-xl">
          <div className="text-center mb-6">
            <h2 className="text-2xl font-bold font-outfit text-gray-800 dark:text-white">Admin Dashboard</h2>
            <p className="text-xs text-gray-500 mt-1">Masukkan kredensial administrator platform isalmu</p>
          </div>
          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-gray-500 mb-1.5">Email Admin</label>
              <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="admin@isalmu.com" required className="w-full px-4 py-2.5 rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-sm" />
            </div>
            <div>
              <label className="block text-xs font-bold text-gray-500 mb-1.5">Password</label>
              <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required className="w-full px-4 py-2.5 rounded-xl border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-950 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500/50 text-sm" />
            </div>
            {authError && <p className="text-xs text-rose-500 font-bold bg-rose-50 dark:bg-rose-900/30 p-2 rounded-lg text-center">{authError}</p>}
            <button type="submit" disabled={isLoading} className="w-full py-3 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold text-sm transition shadow-lg shadow-emerald-600/20 flex justify-center">
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : 'Sign In as Admin'}
            </button>
            <a href="#/" className="block text-center text-xs font-bold text-gray-400 hover:text-gray-600 dark:hover:text-white pt-2 flex items-center justify-center gap-1">
              <ArrowLeft className="w-3.5 h-3.5" /> Kembali ke Chat
            </a>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950 text-gray-800 dark:text-gray-100 flex flex-col font-inter">
      {/* Admin header */}
      <header className="flex justify-between items-center px-6 py-4 bg-white dark:bg-gray-900 border-b border-gray-200 dark:border-gray-800 shadow-sm sticky top-0 z-10">
        <div className="flex items-center space-x-3">
          <a href="#/" className="p-2 rounded-lg bg-gray-100 dark:bg-gray-800 text-gray-500 hover:text-gray-900 dark:hover:text-white transition">
            <ArrowLeft className="w-4 h-4" />
          </a>
          <div>
            <h2 className="text-lg font-bold font-outfit flex items-center gap-2">
              <img src="/logo-light.png" alt="logo" className="h-5 dark:hidden" />
              <img src="/logo-dark.png" alt="logo" className="h-5 hidden dark:block" />
              isalmu Admin
            </h2>
          </div>
        </div>
        
        <button onClick={handleLogout} className="flex items-center space-x-1.5 px-3 py-2 border border-rose-200 dark:border-rose-900 text-rose-600 dark:text-rose-400 bg-rose-50/50 dark:bg-rose-900/20 rounded-xl text-xs font-bold hover:bg-rose-100 dark:hover:bg-rose-900/50 transition">
          <LogOut className="w-3.5 h-3.5" />
          <span className="hidden sm:inline-block">Keluar</span>
        </button>
      </header>

      {/* Main control container */}
      <div className="flex-1 max-w-7xl w-full mx-auto p-4 md:p-6 grid grid-cols-1 lg:grid-cols-4 gap-6">
        
        {/* Navigation Sidebar */}
        <aside className="lg:col-span-1 space-y-2">
          {TABS.map((t) => {
            const Icon = t.icon;
            const isActive = activeTab === t.id;
            return (
              <button
                key={t.id}
                onClick={() => setActiveTab(t.id)}
                className={`w-full flex items-center justify-between px-4 py-3.5 rounded-xl text-sm font-bold transition-all border ${
                  isActive
                    ? 'bg-white dark:bg-gray-800 text-emerald-600 dark:text-emerald-400 border-emerald-200 dark:border-emerald-800 shadow-sm'
                    : 'bg-transparent border-transparent text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800/50'
                }`}
              >
                <div className="flex items-center gap-3">
                   <Icon className="w-4 h-4" />
                   <span>{t.label}</span>
                </div>
              </button>
            )
          })}
        </aside>

        {/* Tab contents panel */}
        <main className="lg:col-span-3 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-3xl p-6 shadow-sm min-h-[500px]">
          
          {/* TAB 1: Analytics */}
          {activeTab === 'analytics' && (
            <div className="space-y-6 animate-in fade-in slide-in-bottom-4 duration-300">
              <h3 className="text-xl font-bold font-outfit">Platform Analytics</h3>
              
              {analytics ? (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-2xl border border-gray-100 dark:border-gray-700">
                    <div className="text-gray-500 dark:text-gray-400 text-xs font-bold uppercase mb-1">Total Users</div>
                    <div className="text-3xl font-black text-gray-900 dark:text-white flex items-center gap-2">
                      <Users className="text-emerald-500" size={24}/> {analytics.total_users}
                    </div>
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-2xl border border-gray-100 dark:border-gray-700">
                    <div className="text-gray-500 dark:text-gray-400 text-xs font-bold uppercase mb-1">Active Users</div>
                    <div className="text-3xl font-black text-emerald-600 dark:text-emerald-400 flex items-center gap-2">
                      <CheckCircle2 size={24}/> {analytics.active_users}
                    </div>
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-2xl border border-gray-100 dark:border-gray-700">
                    <div className="text-gray-500 dark:text-gray-400 text-xs font-bold uppercase mb-1">Total Chats</div>
                    <div className="text-3xl font-black text-gray-900 dark:text-white flex items-center gap-2">
                      <MessageSquare className="text-blue-500" size={24}/> {analytics.total_chats}
                    </div>
                  </div>
                  <div className="bg-gray-50 dark:bg-gray-800 p-4 rounded-2xl border border-gray-100 dark:border-gray-700">
                    <div className="text-gray-500 dark:text-gray-400 text-xs font-bold uppercase mb-1">Total Messages</div>
                    <div className="text-3xl font-black text-gray-900 dark:text-white flex items-center gap-2">
                      <FileText className="text-purple-500" size={24}/> {analytics.total_messages}
                    </div>
                  </div>
                  
                  {/* Pendaftar Terbaru */}
                  <div className="col-span-2 md:col-span-4 mt-4">
                    <h4 className="text-sm font-bold text-gray-700 dark:text-gray-300 mb-3">Pendaftar Terbaru</h4>
                    <div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-800 rounded-2xl overflow-hidden">
                      <table className="w-full text-left text-sm">
                        <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
                          <tr>
                            <th className="px-4 py-3 font-semibold text-gray-500">User</th>
                            <th className="px-4 py-3 font-semibold text-gray-500">Email</th>
                            <th className="px-4 py-3 font-semibold text-gray-500 text-center">Status</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                          {analytics.recent_users.map(u => (
                            <tr key={u.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                              <td className="px-4 py-3 font-medium text-gray-900 dark:text-white flex items-center gap-2">
                                <UserCircle size={16} className="text-gray-400" /> {u.username}
                                {u.role === 'admin' && <span className="bg-emerald-100 text-emerald-700 text-[10px] px-1.5 rounded">ADMIN</span>}
                              </td>
                              <td className="px-4 py-3 text-gray-500">{u.email}</td>
                              <td className="px-4 py-3 text-center">
                                {u.is_active ? <span className="w-2 h-2 rounded-full bg-emerald-500 inline-block"></span> : <span className="w-2 h-2 rounded-full bg-rose-500 inline-block"></span>}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="flex items-center justify-center py-10 text-gray-400"><Loader2 className="animate-spin" /></div>
              )}
            </div>
          )}

          {/* TAB 2: Users Management */}
          {activeTab === 'users' && (
            <div className="space-y-4 animate-in fade-in duration-300">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-xl font-bold font-outfit">User Management</h3>
                <button onClick={() => { setEditUserForm({ id: null, username: '', email: '', password: '', role: 'user', is_active: true }); setShowUserModal(true); }} className="flex items-center gap-1.5 bg-emerald-600 hover:bg-emerald-700 text-white px-4 py-2 rounded-xl text-sm font-bold transition shadow-sm">
                  <Plus size={16} /> User Baru
                </button>
              </div>

              <div className="border border-gray-200 dark:border-gray-800 rounded-2xl overflow-hidden">
                <table className="w-full text-left text-sm">
                  <thead className="bg-gray-50 dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
                    <tr>
                      <th className="px-4 py-3 font-semibold text-gray-500">ID</th>
                      <th className="px-4 py-3 font-semibold text-gray-500">Username</th>
                      <th className="px-4 py-3 font-semibold text-gray-500">Email</th>
                      <th className="px-4 py-3 font-semibold text-gray-500">Role</th>
                      <th className="px-4 py-3 font-semibold text-gray-500 text-center">Status</th>
                      <th className="px-4 py-3 font-semibold text-gray-500 text-right">Aksi</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-gray-100 dark:divide-gray-800">
                    {users.map(u => (
                      <tr key={u.id} className="hover:bg-gray-50 dark:hover:bg-gray-800/50">
                        <td className="px-4 py-3 text-gray-400 font-mono">{u.id}</td>
                        <td className="px-4 py-3 font-medium text-gray-900 dark:text-white">{u.username}</td>
                        <td className="px-4 py-3 text-gray-500">{u.email}</td>
                        <td className="px-4 py-3 uppercase text-[10px] font-bold"><span className={`px-2 py-1 rounded-md ${u.role === 'admin' ? 'bg-emerald-100 text-emerald-700' : 'bg-gray-100 text-gray-600 dark:bg-gray-800 dark:text-gray-400'}`}>{u.role}</span></td>
                        <td className="px-4 py-3 text-center">
                           {u.is_active ? <span className="bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 px-2 py-1 rounded text-xs font-bold">Aktif</span> : <span className="bg-rose-50 text-rose-600 px-2 py-1 rounded text-xs font-bold">Nonaktif</span>}
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button onClick={() => { setEditUserForm({ id: u.id, username: u.username, email: u.email, password: '', role: u.role, is_active: u.is_active }); setShowUserModal(true); }} className="p-1.5 text-blue-500 hover:bg-blue-50 rounded-lg transition mr-1">
                            <Edit size={16} />
                          </button>
                          <button onClick={() => deleteUser(u.id)} className="p-1.5 text-rose-500 hover:bg-rose-50 rounded-lg transition">
                            <Trash2 size={16} />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* TAB 3: Index Status */}
          {activeTab === 'status' && (
            <div className="space-y-4 animate-in fade-in duration-300">
              <div className="flex justify-between items-center mb-6">
                <h3 className="text-xl font-bold font-outfit">Status Index Corpus</h3>
                <button onClick={fetchCollections} className="flex items-center gap-1.5 bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white px-3 py-2 rounded-xl text-sm font-bold transition">
                  <RefreshCw size={14} className={isLoadingCollections ? 'animate-spin' : ''} /> Refresh
                </button>
              </div>

              <div className="grid gap-4 grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
                 {collections.map((c) => (
                    <div key={c.name} className="bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 p-5 rounded-2xl flex flex-col justify-between hover:border-emerald-300 dark:hover:border-emerald-700 transition">
                      <div>
                        <div className="flex justify-between items-start mb-2">
                          <span className="font-bold text-sm font-mono text-emerald-600 dark:text-emerald-400 break-all">{c.name}</span>
                        </div>
                        <p className="text-xs text-gray-500 dark:text-gray-400 font-medium mb-1">{c.metadata?.description || 'Koleksi data RAG'}</p>
                        {c.metadata?.source && (
                          <p className="text-[10px] text-gray-400 font-mono bg-white dark:bg-gray-900 px-2 py-1 rounded inline-block mt-2">{c.metadata.source}</p>
                        )}
                      </div>
                      <div className="mt-5 pt-3 border-t border-gray-200 dark:border-gray-700 flex justify-between items-center text-xs font-bold">
                        <span className="flex items-center gap-1.5"><Database size={14} className="text-emerald-500"/> {c.count} Chunks</span>
                        <span className="text-gray-400">OK</span>
                      </div>
                    </div>
                  ))}
                  {collections.length === 0 && !isLoadingCollections && (
                    <div className="col-span-3 text-center py-10 text-gray-400 text-sm">Belum ada database yang terindeks.</div>
                  )}
              </div>
            </div>
          )}

          {/* TAB 4: Upload Document */}
          {activeTab === 'upload' && (
            <div className="space-y-4 animate-in fade-in duration-300 max-w-2xl mx-auto">
              <h3 className="text-xl font-bold font-outfit text-center mb-6">Index Dokumen Baru</h3>
              
              {/* Type Switcher */}
              <div className="grid grid-cols-2 gap-2 p-1.5 bg-gray-100 dark:bg-gray-800 rounded-2xl mb-6">
                <button onClick={() => setUploadType('text')} className={`py-2 text-sm font-bold rounded-xl transition ${uploadType === 'text' ? 'bg-white dark:bg-gray-900 text-emerald-600 dark:text-emerald-400 shadow-sm' : 'text-gray-500'}`}>Teks Manual / MD</button>
                <button onClick={() => setUploadType('pdf')} className={`py-2 text-sm font-bold rounded-xl transition ${uploadType === 'pdf' ? 'bg-white dark:bg-gray-900 text-emerald-600 dark:text-emerald-400 shadow-sm' : 'text-gray-500'}`}>Upload PDF</button>
              </div>

              <form onSubmit={handleUploadSubmit} className="space-y-5 text-sm">
                <div>
                  <label className="block font-bold text-gray-700 dark:text-gray-300 mb-1.5">Judul Dokumen</label>
                  <input type="text" value={docTitle} onChange={(e) => setDocTitle(e.target.value)} required placeholder="Contoh: Fatwa Tarjih" className="w-full px-4 py-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 dark:text-white" />
                </div>

                {uploadType === 'text' ? (
                  <div>
                    <label className="block font-bold text-gray-700 dark:text-gray-300 mb-1.5">Isi Teks</label>
                    <textarea value={textRawContent} onChange={(e) => setTextRawContent(e.target.value)} required rows={8} placeholder="Tempel teks referensi keislaman Anda di sini..." className="w-full px-4 py-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 dark:text-white font-mono text-xs" />
                  </div>
                ) : (
                  <div>
                    <label className="block font-bold text-gray-700 dark:text-gray-300 mb-1.5">File PDF</label>
                    <input type="file" accept=".pdf" onChange={(e) => setPdfFile(e.target.files?.[0] || null)} required className="w-full px-4 py-10 rounded-xl border-2 border-dashed border-gray-300 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 text-center cursor-pointer hover:border-emerald-500 hover:bg-emerald-50 dark:hover:bg-gray-800 transition" />
                  </div>
                )}

                <div>
                  <label className="block font-bold text-gray-700 dark:text-gray-300 mb-1.5">Target Database</label>
                  <select value={targetCollection} onChange={(e) => setTargetCollection(e.target.value)} className="w-full px-4 py-3 rounded-xl border border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-800 focus:outline-none focus:ring-2 focus:ring-emerald-500 dark:text-white">
                    {collections.map(c => <option key={c.name} value={c.name}>{c.name}</option>)}
                    {collections.length === 0 && <option value="tarjih_hpt_v1">tarjih_hpt_v1</option>}
                  </select>
                </div>

                <div className="pt-4">
                  <button type="submit" disabled={isUploading} className="w-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold py-3.5 rounded-xl transition flex items-center justify-center gap-2 shadow-lg shadow-emerald-600/20 disabled:opacity-50">
                    {isUploading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Play className="w-5 h-5" />}
                    <span>Mulai Indexing Database</span>
                  </button>
                </div>
              </form>

              {jobProgress && (
                <div className="bg-gray-50 dark:bg-gray-800 p-5 rounded-2xl border border-gray-200 dark:border-gray-700 mt-6">
                  <div className="flex justify-between items-center text-sm mb-3">
                    <span className="font-bold text-gray-700 dark:text-gray-300">Progress Indexing</span>
                    <span className="font-black text-emerald-600 dark:text-emerald-400">{jobProgress.progress?.percentage || 0}%</span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-gray-700 h-3 rounded-full overflow-hidden mb-2">
                    <div className="bg-emerald-600 h-full transition-all duration-300 ease-out" style={{ width: `${jobProgress.progress?.percentage || 0}%` }} />
                  </div>
                  <p className="text-xs text-gray-500 font-mono text-center">
                    Status: {jobProgress.status} | Chunks: {jobProgress.progress?.current} / {jobProgress.progress?.total}
                  </p>
                </div>
              )}
            </div>
          )}
        </main>
      </div>

      {/* User CRUD Modal */}
      {showUserModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white dark:bg-gray-900 w-full max-w-md rounded-2xl shadow-xl overflow-hidden animate-in fade-in zoom-in duration-200">
            <div className="flex justify-between items-center p-4 border-b border-gray-100 dark:border-gray-800">
              <h2 className="text-lg font-bold text-gray-900 dark:text-white flex items-center gap-2">
                {editUserForm.id ? <Edit size={20} /> : <Plus size={20} />} {editUserForm.id ? 'Edit User' : 'Tambah User'}
              </h2>
              <button onClick={() => setShowUserModal(false)} className="text-gray-400 hover:text-gray-600 dark:hover:text-gray-200">
                <X size={20} />
              </button>
            </div>
            
            <form onSubmit={saveUser} className="p-6 space-y-4">
              <div>
                <label className="block text-xs font-bold text-gray-500 mb-1">Username</label>
                <input required type="text" value={editUserForm.username} onChange={e => setEditUserForm({...editUserForm, username: e.target.value})} className="w-full px-3 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:border-emerald-500 dark:text-white" />
              </div>
              <div>
                <label className="block text-xs font-bold text-gray-500 mb-1">Email</label>
                <input required type="email" value={editUserForm.email} onChange={e => setEditUserForm({...editUserForm, email: e.target.value})} className="w-full px-3 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:border-emerald-500 dark:text-white" />
              </div>
              <div>
                <label className="block text-xs font-bold text-gray-500 mb-1">{editUserForm.id ? 'Password Baru (Kosongkan jika tidak ubah)' : 'Password'}</label>
                <input required={!editUserForm.id} minLength={6} type="password" value={editUserForm.password} onChange={e => setEditUserForm({...editUserForm, password: e.target.value})} className="w-full px-3 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:border-emerald-500 dark:text-white" />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-bold text-gray-500 mb-1">Role</label>
                  <select value={editUserForm.role} onChange={e => setEditUserForm({...editUserForm, role: e.target.value})} className="w-full px-3 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:border-emerald-500 dark:text-white">
                    <option value="user">User</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold text-gray-500 mb-1">Status</label>
                  <select value={editUserForm.is_active ? 'true' : 'false'} onChange={e => setEditUserForm({...editUserForm, is_active: e.target.value === 'true'})} className="w-full px-3 py-2.5 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl text-sm outline-none focus:border-emerald-500 dark:text-white">
                    <option value="true">Aktif</option>
                    <option value="false">Nonaktif</option>
                  </select>
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-4">
                <button type="button" onClick={() => setShowUserModal(false)} className="px-4 py-2 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-800 text-sm font-bold rounded-xl transition">Batal</button>
                <button type="submit" className="px-4 py-2 bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-bold rounded-xl transition flex items-center gap-1.5"><Save size={16}/> Simpan</button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}