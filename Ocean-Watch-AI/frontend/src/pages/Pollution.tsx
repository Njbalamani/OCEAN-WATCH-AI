import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Pollution() {
  const [rows, setRows] = useState<any[]>([]);
  const [form, setForm] = useState<any>({title:'', incident_type:'plastic', description:'', severity:'medium', status:'reported', latitude:'', longitude:'', observed_at:new Date().toISOString().slice(0,16), is_sample:false});
  const [msg,setMsg]=useState('');
  const load = ()=>{ api.get('/pollution/incidents').then(setRows).catch(e=>setMsg(e.message)); };
  useEffect(load,[]);
  const submit = async (e:any)=>{ e.preventDefault(); setMsg('');
    try{ await api.post('/pollution/incidents',{...form, latitude:parseFloat(form.latitude), longitude:parseFloat(form.longitude), observed_at:new Date(form.observed_at).toISOString()}); setMsg('Incident reported.'); load(); }catch(e:any){setMsg(e.message);} };
  const sevColor=(s:string)=> s==='critical'?'red':s==='high'?'amber':s==='medium'?'blue':'slate';
  return (
    <div>
      <PageHeader title="Pollution Monitoring" subtitle="Track pollution incidents and response status. Alerts are generated from stored incident records." />
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Report Incident</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Title</label><input className="input" value={form.title} onChange={e=>setForm({...form,title:e.target.value})} required/></div>
            <div><label className="label">Type</label><select className="input" value={form.incident_type} onChange={e=>setForm({...form,incident_type:e.target.value})}><option value="plastic">Plastic debris</option><option value="oil_spill">Oil spill</option><option value="floating_waste">Floating waste</option><option value="coastal">Coastal pollution</option></select></div>
            <div><label className="label">Severity</label><select className="input" value={form.severity} onChange={e=>setForm({...form,severity:e.target.value})}><option>low</option><option>medium</option><option>high</option><option>critical</option></select></div>
            <div className="grid grid-cols-2 gap-2"><div><label className="label">Lat</label><input className="input" value={form.latitude} onChange={e=>setForm({...form,latitude:e.target.value})} required/></div><div><label className="label">Lon</label><input className="input" value={form.longitude} onChange={e=>setForm({...form,longitude:e.target.value})} required/></div></div>
            <div><label className="label">Observed at</label><input type="datetime-local" className="input" value={form.observed_at} onChange={e=>setForm({...form,observed_at:e.target.value})}/></div>
            <div><label className="label">Description</label><textarea className="input" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></div>
            <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={form.is_sample} onChange={e=>setForm({...form,is_sample:e.target.checked})}/> Mark as sample/demo</label>
            <button className="btn w-full justify-center">Report Incident</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
        </div>
        <div className="card p-4 lg:col-span-2 overflow-auto">
          <h3 className="font-medium mb-3">Incidents</h3>
          <table className="table">
            <thead><tr><th>Title</th><th>Type</th><th>Severity</th><th>Status</th><th>Location</th></tr></thead>
            <tbody>
              {rows.map(r=>(<tr key={r.id}><td><div className="font-medium">{r.title}</div>{r.is_sample&&<span className="text-[10px] text-amber-300">SAMPLE</span>}</td><td>{r.incident_type}</td><td><Badge color={sevColor(r.severity)}>{r.severity}</Badge></td><td><Badge color={r.status==='resolved'?'green':'slate'}>{r.status}</Badge></td><td className="text-slate-400">{r.latitude.toFixed(3)}, {r.longitude.toFixed(3)}</td></tr>))}
              {rows.length===0 && <tr><td colSpan={5} className="text-slate-500 py-6 text-center">No incidents.</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
