import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Habitats() {
  const [rows,setRows]=useState<any[]>([]);
  const [assess,setAssess]=useState<any[]>([]);
  const [form,setForm]=useState<any>({name:'',habitat_type:'coral_reef',description:'',condition:'unknown',is_sample:false});
  const [aform,setAform]=useState<any>({habitat_id:'',assessed_at:new Date().toISOString().slice(0,16),assessor_name:'',condition_score:'',condition_label:'fair',notes:'',is_sample:false});
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/habitats').then(setRows).catch(()=>{}); api.get('/habitats/assessments').then(setAssess).catch(()=>{}); };
  useEffect(load,[]);
  const submit=async(e:any)=>{e.preventDefault(); try{ await api.post('/habitats',form); setMsg('Habitat saved.'); load(); }catch(e:any){setMsg(e.message);} };
  const submitA=async(e:any)=>{e.preventDefault(); try{ await api.post('/habitats/assessments',{...aform, habitat_id:parseInt(aform.habitat_id), assessed_at:new Date(aform.assessed_at).toISOString(), condition_score:aform.condition_score===''?null:parseFloat(aform.condition_score)}); setMsg('Assessment saved.'); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="Habitat Management" subtitle="Register habitats and track condition assessments." />
      {msg && <div className="mb-4 text-sm text-teal-300">{msg}</div>}
      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">New Habitat</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Name</label><input className="input" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required/></div>
            <div><label className="label">Type</label><select className="input" value={form.habitat_type} onChange={e=>setForm({...form,habitat_type:e.target.value})}><option value="coral_reef">Coral reef</option><option value="seagrass">Seagrass</option><option value="mangrove">Mangrove</option><option value="other">Other</option></select></div>
            <div><label className="label">Description</label><textarea className="input" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></div>
            <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={form.is_sample} onChange={e=>setForm({...form,is_sample:e.target.checked})}/> Sample/demo</label>
            <button className="btn">Save Habitat</button>
          </form>
        </div>
        <div className="card p-4">
          <h3 className="font-medium mb-3">Add Assessment</h3>
          <form onSubmit={submitA} className="space-y-3">
            <div><label className="label">Habitat</label><select className="input" value={aform.habitat_id} onChange={e=>setAform({...aform,habitat_id:e.target.value})} required><option value="">Select...</option>{rows.map(r=><option key={r.id} value={r.id}>{r.name}</option>)}</select></div>
            <div><label className="label">Assessed at</label><input type="datetime-local" className="input" value={aform.assessed_at} onChange={e=>setAform({...aform,assessed_at:e.target.value})}/></div>
            <div className="grid grid-cols-2 gap-2"><div><label className="label">Score (0-100)</label><input className="input" value={aform.condition_score} onChange={e=>setAform({...aform,condition_score:e.target.value})}/></div><div><label className="label">Condition</label><select className="input" value={aform.condition_label} onChange={e=>setAform({...aform,condition_label:e.target.value})}><option>good</option><option>fair</option><option>poor</option><option>critical</option></select></div></div>
            <div><label className="label">Assessor</label><input className="input" value={aform.assessor_name} onChange={e=>setAform({...aform,assessor_name:e.target.value})}/></div>
            <button className="btn">Save Assessment</button>
          </form>
        </div>
      </div>
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4 overflow-auto">
          <h3 className="font-medium mb-3">Habitats</h3>
          <table className="table"><thead><tr><th>Name</th><th>Type</th><th>Condition</th></tr></thead>
            <tbody>{rows.map(r=>(<tr key={r.id}><td className="font-medium">{r.name}{r.is_sample&&<span className="text-[10px] text-amber-300 ml-2">SAMPLE</span>}</td><td>{r.habitat_type}</td><td><Badge color={r.condition==='good'?'green':r.condition==='fair'?'amber':r.condition==='poor'||r.condition==='critical'?'red':'slate'}>{r.condition}</Badge></td></tr>))}
            {rows.length===0 && <tr><td colSpan={3} className="text-slate-500 py-6 text-center">No habitats.</td></tr>}</tbody></table>
        </div>
        <div className="card p-4 overflow-auto">
          <h3 className="font-medium mb-3">Assessments</h3>
          <table className="table"><thead><tr><th>Date</th><th>Habitat ID</th><th>Score</th><th>Condition</th></tr></thead>
            <tbody>{assess.map(a=>(<tr key={a.id}><td className="text-slate-400">{new Date(a.assessed_at).toLocaleDateString()}</td><td>{a.habitat_id}</td><td>{a.condition_score ?? '-'}</td><td>{a.condition_label}</td></tr>))}
            {assess.length===0 && <tr><td colSpan={4} className="text-slate-500 py-6 text-center">No assessments.</td></tr>}</tbody></table>
        </div>
      </div>
    </div>
  );
}
