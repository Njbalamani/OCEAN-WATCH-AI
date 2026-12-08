import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Waves } from 'lucide-react';
import { api, setToken } from '../lib/api';

export default function Login() {
  const [email, setEmail] = useState('admin@oceanwatch.local');
  const [password, setPassword] = useState('AdminPass123!');
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);
  const nav = useNavigate();
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setErr(''); setLoading(true);
    try {
      const res = await api.post('/auth/login', { email, password });
      setToken(res.access_token);
      localStorage.setItem('ow_role', res.role);
      localStorage.setItem('ow_name', res.full_name);
      nav('/');
    } catch (e: any) { setErr(e.message || 'Login failed'); }
    finally { setLoading(false); }
  };
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-b from-ocean-950 via-ocean-900 to-ocean-950 p-6">
      <div className="w-full max-w-md card p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-11 h-11 rounded-xl bg-teal-600 flex items-center justify-center"><Waves /></div>
          <div>
            <h1 className="text-xl font-semibold">OceanWatch AI</h1>
            <p className="text-xs text-slate-400">Marine biodiversity & conservation intelligence</p>
          </div>
        </div>
        <form onSubmit={submit} className="space-y-4">
          <div><label className="label">Email</label><input className="input" value={email} onChange={e=>setEmail(e.target.value)} /></div>
          <div><label className="label">Password</label><input type="password" className="input" value={password} onChange={e=>setPassword(e.target.value)} /></div>
          {err && <div className="text-sm text-rose-300 bg-rose-950/40 border border-rose-800 rounded p-2">{err}</div>}
          <button className="btn w-full justify-center" disabled={loading}>{loading ? 'Signing in...' : 'Sign in'}</button>
        </form>
        <p className="text-xs text-slate-500 mt-4">Demo users after seeding: admin@oceanwatch.local / AdminPass123!</p>
      </div>
    </div>
  );
}
