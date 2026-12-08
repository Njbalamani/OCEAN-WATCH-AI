import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Projects() {
  const [rows,setRows]=useState<any[]>([]);
  const [surveys,setSurveys]=useState<any[]>([]);
  const [form,setForm]=useState<any>({name:'',description:'',status:'planned',is_sample:false});
  const [sform,setSform]=useState<any>({project_id:'',title:'',survey_date:new Date().toISOString().slice(0,16),location_name:'',findings:''});
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/projects').then(setRows).catch(()=>{}); api.get('/projects/surveys').then(setSurveys).catch(()=>{}); };
  useEffect(load,[]);
  const submit=async(e:any)=>{e.preventDefault(); try{ await api.post('/projects',{...form, objectives:[]}); setMsg('Project created.'); load(); }catch(e:any){setMsg(e.message);} };
  const submitS=async(e:any)=>{e.preventDefault(); try{ await api.post('/projects/surveys',{...sform, project_id:parseInt(sform.project_id), survey_date:new Date(sform.survey_date).toISOString(), team:[]}); setMsg('Survey saved.'); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="Conservation Projects" subtitle="Manage projects, objectives, and field surveys." />
      {msg && <div className="mb-4 text-sm text-teal-300">{msg}</div>}
      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">New Project</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Name</label><input className="input" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required/></div>
            <div><label className="label">Status</label><select className="input" value={form.status} onChange={e=>setForm({...form,status:e.target.value})}><option>planned</option><option>active</option><option>completed</option><option>on_hold</option></select></div>
            <div><label className="label">Description</label><textarea className="input" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></div>
            <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={form.is_sample} onChange={e=>setForm({...form,is_sample:e.target.checked})}/> Sample/demo</label>
            <button className="btn">Create Project</button>
          </form>
        </div>
        <div className="card p-4">
          <h3 className="font-medium mb-3">Add Field Survey</h3>
          <form onSubmit={submitS} className="space-y-3">
            <div><label className="label">Project</label><select className="input" value={sform.project_id} onChange={e=>setSform({...sform,project_id:e.target.value})} required><option value="">Select...</option>{rows.map(r=><option key={r.id} value={r.id}>{r.name}</option>)}</select></div>
            <div><label className="label">Title</label><input className="input" value={sform.title} onChange={e=>setSform({...sform,title:e.target.value})} required/></div>
            <div><label className="label">Survey date</label><input type="datetime-local" className="input" value={sform.survey_date} onChange={e=>setSform({...sform,survey_date:e.target.value})}/></div>
            <div><label className="label">Location name</label><input className="input" value={sform.location_name} onChange={e=>setSform({...sform,location_name:e.target.value})}/></div>
            <div><label className="label">Findings</label><textarea className="input" value={sform.findings} onChange={e=>setSform({...sform,findings:e.target.value})}/></div>
            <button className="btn">Save Survey</button>
          </form>
        </div>
      </div>
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4 overflow-auto">
          <h3 className="font-medium mb-3">Projects</h3>
          <table className="table"><thead><tr><th>Name</th><th>Status</th><th>Created</th></tr></thead>
            <tbody>{rows.map(r=>(<tr key={r.id}><td className="font-medium">{r.name}{r.is_sample&&<span className="text-[10px] text-amber-300 ml-2">SAMPLE</span>}</td><td><Badge color={r.status==='active'?'green':r.status==='completed'?'blue':'slate'}>{r.status}</Badge></td><td className="text-slate-400">{new Date(r.created_at).toLocaleDateString()}</td></tr>))}
            {rows.length===0 && <tr><td colSpan={3} className="text-slate-500 py-6 text-center">No projects.</td></tr>}</tbody></table>
        </div>
        <div className="card p-4 overflow-auto">
          <h3 className="font-medium mb-3">Field Surveys</h3>
          <table className="table"><thead><tr><th>Date</th><th>Title</th><th>Project</th><th>Location</th></tr></thead>
            <tbody>{surveys.map(s=>(<tr key={s.id}><td className="text-slate-400">{new Date(s.survey_date).toLocaleDateString()}</td><td>{s.title}</td><td>{s.project_id}</td><td>{s.location_name}</td></tr>))}
            {surveys.length===0 && <tr><td colSpan={4} className="text-slate-500 py-6 text-center">No surveys.</td></tr>}</tbody></table>
        </div>
      </div>
    </div>
  );
}
