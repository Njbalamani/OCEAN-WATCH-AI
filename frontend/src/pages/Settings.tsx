import { useEffect, useState } from 'react';
import { api, getRole, getName } from '../lib/api';
import { PageHeader } from '../components/Ui';

export default function Settings() {
  const [orgs,setOrgs]=useState<any[]>([]);
  const [name,setName]=useState(''); const [type,setType]=useState('Research Institute'); const [country,setCountry]=useState('');
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/admin/organizations').then(setOrgs).catch(()=>{}); };
  useEffect(load,[]);
  const create=async(e:any)=>{e.preventDefault(); try{ await api.post('/admin/organizations',{name,org_type:type,country}); setMsg('Organization created.'); setName(''); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="System Settings" subtitle="Organization and system configuration." />
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Session</h3>
          <div className="text-sm text-slate-300 space-y-1"><div>User: <span className="text-white">{getName()}</span></div><div>Role: <span className="text-teal-300">{getRole()}</span></div></div>
          <div className="mt-4 text-xs text-slate-400 space-y-2">
            <p>Data integrity: AI predictions are stored as unverified. Sample/demo records are labeled. No live sensor connectivity is claimed unless configured.</p>
            <p>API base: {import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'}</p>
          </div>
        </div>
        <div className="card p-4">
          <h3 className="font-medium mb-3">Research Organizations (admin)</h3>
          <form onSubmit={create} className="space-y-3 mb-4">
            <input className="input" placeholder="Organization name" value={name} onChange={e=>setName(e.target.value)} />
            <div className="grid grid-cols-2 gap-2"><input className="input" placeholder="Type" value={type} onChange={e=>setType(e.target.value)} /><input className="input" placeholder="Country" value={country} onChange={e=>setCountry(e.target.value)} /></div>
            <button className="btn">Create Organization</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
          <ul className="space-y-2 text-sm">{orgs.map(o=>(<li key={o.id} className="bg-ocean-800/50 rounded px-3 py-2 flex justify-between"><span>{o.name}</span><span className="text-slate-500">{o.country}</span></li>))}</ul>
        </div>
      </div>
    </div>
  );
}
