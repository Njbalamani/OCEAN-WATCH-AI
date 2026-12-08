import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Observations() {
  const [rows, setRows] = useState<any[]>([]);
  const [form, setForm] = useState<any>({ observation_type:'species', title:'', notes:'', observer_name:'', observed_at:new Date().toISOString().slice(0,16), latitude:'', longitude:'', is_sample:false });
  const [msg, setMsg] = useState('');
  const load = () => { api.get('/observations').then(setRows).catch(e=>setMsg(e.message)); };
  useEffect(load, []);
  const submit = async (e:any) => {
    e.preventDefault(); setMsg('');
    try {
      await api.post('/observations', { ...form, observed_at: new Date(form.observed_at).toISOString(), latitude: parseFloat(form.latitude), longitude: parseFloat(form.longitude) });
      setMsg('Observation created.'); setForm({ ...form, title:'', notes:'' }); load();
    } catch(e:any){ setMsg(e.message); }
  };
  return (
    <div>
      <PageHeader title="Observation Explorer" subtitle="Register and review marine observations. AI outputs remain unverified until reviewed." />
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-4 lg:col-span-1">
          <h3 className="font-medium mb-3">New Observation</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Type</label><select className="input" value={form.observation_type} onChange={e=>setForm({...form,observation_type:e.target.value})}><option>species</option><option>pollution</option><option>habitat</option><option>water_quality</option><option>other</option></select></div>
            <div><label className="label">Title</label><input className="input" value={form.title} onChange={e=>setForm({...form,title:e.target.value})} required/></div>
            <div className="grid grid-cols-2 gap-2">
              <div><label className="label">Latitude</label><input className="input" value={form.latitude} onChange={e=>setForm({...form,latitude:e.target.value})} required/></div>
              <div><label className="label">Longitude</label><input className="input" value={form.longitude} onChange={e=>setForm({...form,longitude:e.target.value})} required/></div>
            </div>
            <div><label className="label">Observed at</label><input type="datetime-local" className="input" value={form.observed_at} onChange={e=>setForm({...form,observed_at:e.target.value})} required/></div>
            <div><label className="label">Observer</label><input className="input" value={form.observer_name} onChange={e=>setForm({...form,observer_name:e.target.value})}/></div>
            <div><label className="label">Notes</label><textarea className="input" value={form.notes} onChange={e=>setForm({...form,notes:e.target.value})}/></div>
            <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={form.is_sample} onChange={e=>setForm({...form,is_sample:e.target.checked})}/> Mark as sample/demo record</label>
            <button className="btn w-full justify-center">Save Observation</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
        </div>
        <div className="card p-4 lg:col-span-2 overflow-auto">
          <h3 className="font-medium mb-3">Recent Observations</h3>
          <table className="table">
            <thead><tr><th>Title</th><th>Type</th><th>Location</th><th>Observed</th><th>Status</th></tr></thead>
            <tbody>
              {rows.map(r=>(
                <tr key={r.id}>
                  <td><div className="font-medium">{r.title}</div>{r.is_sample && <span className="text-[10px] text-amber-300">SAMPLE</span>}</td>
                  <td>{r.observation_type}</td>
                  <td className="text-slate-400">{r.latitude.toFixed(3)}, {r.longitude.toFixed(3)}</td>
                  <td className="text-slate-400">{new Date(r.observed_at).toLocaleString()}</td>
                  <td><Badge color={r.verification_status==='verified'?'green':r.verification_status==='pending_review'?'amber':'slate'}>{r.verification_status}</Badge></td>
                </tr>
              ))}
              {rows.length===0 && <tr><td colSpan={5} className="text-slate-500 py-6 text-center">No observations yet.</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
