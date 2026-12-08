import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader } from '../components/Ui';

export default function Reports() {
  const [summary,setSummary]=useState<any>({});
  const [docs,setDocs]=useState<any[]>([]);
  const [file,setFile]=useState<File|null>(null);
  const [title,setTitle]=useState('');
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/analytics/summary').then(setSummary).catch(()=>{}); api.get('/documents').then(setDocs).catch(()=>{}); };
  useEffect(load,[]);
  const upload=async(e:any)=>{e.preventDefault(); if(!file) return; const f=new FormData(); f.append('file', file);
    try{ await api.upload(`/documents?title=${encodeURIComponent(title||file.name)}`, f); setMsg('Document uploaded.'); setTitle(''); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="Research Reports & Documents" subtitle="Summary metrics are computed from stored records. Upload research documents." />
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Platform Summary (from DB)</h3>
          <div className="grid grid-cols-2 gap-3 text-sm">
            {Object.entries(summary).map(([k,v])=>(<div key={k} className="bg-ocean-800/60 rounded p-3"><div className="text-slate-400 text-xs">{k.replace(/_/g,' ')}</div><div className="text-lg font-semibold text-white">{String(v)}</div></div>))}
          </div>
          <p className="text-xs text-slate-500 mt-4">No values are fabricated; all metrics are aggregate counts from stored records.</p>
        </div>
        <div className="card p-4">
          <h3 className="font-medium mb-3">Upload Document</h3>
          <form onSubmit={upload} className="space-y-3">
            <div><label className="label">Title</label><input className="input" value={title} onChange={e=>setTitle(e.target.value)} /></div>
            <input type="file" className="input" onChange={e=>setFile(e.target.files?.[0]||null)} />
            <button className="btn" disabled={!file}>Upload</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
          <h4 className="font-medium mt-5 mb-2">Documents</h4>
          <ul className="space-y-2 text-sm">
            {docs.map(d=>(<li key={d.id} className="flex justify-between bg-ocean-800/50 rounded px-3 py-2"><span>{d.title}</span><span className="text-slate-500">{new Date(d.uploaded_at).toLocaleDateString()}</span></li>))}
            {docs.length===0 && <li className="text-slate-500">No documents.</li>}
          </ul>
        </div>
      </div>
    </div>
  );
}
