import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader } from '../components/Ui';

export default function SpeciesCatalogue() {
  const [rows, setRows] = useState<any[]>([]);
  const [q, setQ] = useState('');
  const [form, setForm] = useState({scientific_name:'', common_name:'', category:'fish', conservation_status:'', description:''});
  const [msg,setMsg]=useState('');
  const load = () => { api.get(`/species${q?`?q=${encodeURIComponent(q)}`:''}`).then(setRows).catch(()=>{}); };
  useEffect(load, [q]);
  const submit = async (e:any)=>{ e.preventDefault(); setMsg('');
    try{ await api.post('/species', form); setForm({scientific_name:'',common_name:'',category:'fish',conservation_status:'',description:''}); setMsg('Saved.'); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="Species Catalogue" subtitle="Reference catalogue used for verified observations and expert review." />
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Add Species</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Scientific name</label><input className="input" value={form.scientific_name} onChange={e=>setForm({...form,scientific_name:e.target.value})} required/></div>
            <div><label className="label">Common name</label><input className="input" value={form.common_name} onChange={e=>setForm({...form,common_name:e.target.value})}/></div>
            <div><label className="label">Category</label><select className="input" value={form.category} onChange={e=>setForm({...form,category:e.target.value})}><option>fish</option><option>mammal</option><option>reptile</option><option>coral</option><option>invertebrate</option><option>bird</option><option>plant</option></select></div>
            <div><label className="label">Conservation status</label><input className="input" value={form.conservation_status} onChange={e=>setForm({...form,conservation_status:e.target.value})}/></div>
            <div><label className="label">Description</label><textarea className="input" value={form.description} onChange={e=>setForm({...form,description:e.target.value})}/></div>
            <button className="btn w-full justify-center">Add Species</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
        </div>
        <div className="card p-4 lg:col-span-2 overflow-auto">
          <div className="flex gap-3 mb-3"><input className="input" placeholder="Search species..." value={q} onChange={e=>setQ(e.target.value)} /></div>
          <table className="table">
            <thead><tr><th>Scientific name</th><th>Common name</th><th>Category</th><th>Status</th></tr></thead>
            <tbody>
              {rows.map(r=>(<tr key={r.id}><td className="font-medium italic">{r.scientific_name}</td><td>{r.common_name}</td><td>{r.category}</td><td>{r.conservation_status}</td></tr>))}
              {rows.length===0 && <tr><td colSpan={4} className="text-slate-500 py-6 text-center">No species found.</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
