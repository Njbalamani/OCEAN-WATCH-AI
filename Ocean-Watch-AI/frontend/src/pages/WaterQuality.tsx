import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader } from '../components/Ui';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts';

export default function WaterQuality() {
  const [rows, setRows] = useState<any[]>([]);
  const [form, setForm] = useState<any>({recorded_at:new Date().toISOString().slice(0,16), latitude:'', longitude:'', temperature_c:'', ph:'', dissolved_oxygen_mg_l:'', salinity_psu:'', turbidity_ntu:'', source:'manual', is_sample:false});
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/water-quality').then(setRows).catch(()=>{}); };
  useEffect(load,[]);
  const submit=async(e:any)=>{e.preventDefault(); setMsg('');
    const payload:any = {recorded_at:new Date(form.recorded_at).toISOString(), source:form.source, is_sample:form.is_sample};
    ['latitude','longitude','temperature_c','ph','dissolved_oxygen_mg_l','salinity_psu','turbidity_ntu'].forEach(k=>{ if(form[k]!=='' && form[k]!==null) payload[k]=parseFloat(form[k]); });
    try{ await api.post('/water-quality', payload); setMsg('Reading saved. Threshold alerts evaluated.'); load(); }catch(e:any){setMsg(e.message);} };
  const chart = [...rows].reverse().slice(-100);
  return (
    <div>
      <PageHeader title="Water Quality Monitoring" subtitle="Manual and sensor-ingested readings with threshold-based alerts." />
      <div className="card p-4 mb-6">
        <h3 className="font-medium mb-3">Trend (stored readings)</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chart}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e3a5f" />
              <XAxis dataKey="recorded_at" tickFormatter={(v)=>new Date(v).toLocaleDateString()} stroke="#94a3b8" fontSize={11}/>
              <YAxis stroke="#94a3b8" fontSize={11}/>
              <Tooltip contentStyle={{background:'#0a1f33', border:'1px solid #334155'}} />
              <Line type="monotone" dataKey="temperature_c" stroke="#2dd4bf" dot={false} name="Temp ?C"/>
              <Line type="monotone" dataKey="ph" stroke="#f59e0b" dot={false} name="pH"/>
              <Line type="monotone" dataKey="dissolved_oxygen_mg_l" stroke="#60a5fa" dot={false} name="DO mg/L"/>
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Add Reading</h3>
          <form onSubmit={submit} className="space-y-2">
            <div><label className="label">Recorded at</label><input type="datetime-local" className="input" value={form.recorded_at} onChange={e=>setForm({...form,recorded_at:e.target.value})}/></div>
            <div className="grid grid-cols-2 gap-2"><div><label className="label">Lat</label><input className="input" value={form.latitude} onChange={e=>setForm({...form,latitude:e.target.value})}/></div><div><label className="label">Lon</label><input className="input" value={form.longitude} onChange={e=>setForm({...form,longitude:e.target.value})}/></div></div>
            <div className="grid grid-cols-2 gap-2"><div><label className="label">Temp ?C</label><input className="input" value={form.temperature_c} onChange={e=>setForm({...form,temperature_c:e.target.value})}/></div><div><label className="label">pH</label><input className="input" value={form.ph} onChange={e=>setForm({...form,ph:e.target.value})}/></div></div>
            <div className="grid grid-cols-2 gap-2"><div><label className="label">DO mg/L</label><input className="input" value={form.dissolved_oxygen_mg_l} onChange={e=>setForm({...form,dissolved_oxygen_mg_l:e.target.value})}/></div><div><label className="label">Salinity PSU</label><input className="input" value={form.salinity_psu} onChange={e=>setForm({...form,salinity_psu:e.target.value})}/></div></div>
            <div><label className="label">Turbidity NTU</label><input className="input" value={form.turbidity_ntu} onChange={e=>setForm({...form,turbidity_ntu:e.target.value})}/></div>
            <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={form.is_sample} onChange={e=>setForm({...form,is_sample:e.target.checked})}/> Sample/demo record</label>
            <button className="btn w-full justify-center">Save Reading</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
        </div>
        <div className="card p-4 lg:col-span-2 overflow-auto">
          <h3 className="font-medium mb-3">Readings</h3>
          <table className="table">
            <thead><tr><th>Time</th><th>Temp</th><th>pH</th><th>DO</th><th>Salinity</th><th>Turbidity</th><th>Source</th></tr></thead>
            <tbody>
              {rows.map(r=>(<tr key={r.id}><td className="text-slate-400">{new Date(r.recorded_at).toLocaleString()}</td><td>{r.temperature_c ?? '-'}</td><td>{r.ph ?? '-'}</td><td>{r.dissolved_oxygen_mg_l ?? '-'}</td><td>{r.salinity_psu ?? '-'}</td><td>{r.turbidity_ntu ?? '-'}</td><td>{r.source}{r.is_sample&&' (sample)'}</td></tr>))}
              {rows.length===0 && <tr><td colSpan={7} className="text-slate-500 py-6 text-center">No readings.</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
