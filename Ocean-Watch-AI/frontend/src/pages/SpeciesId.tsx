import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function SpeciesId() {
  const [file, setFile] = useState<File|null>(null);
  const [result, setResult] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [msg, setMsg] = useState('');
  const load = () => { api.get('/species/classifications').then(setHistory).catch(()=>{}); };
  useEffect(load, []);
  const submit = async (e:any) => {
    e.preventDefault(); if(!file) return; setMsg('Running image analysis...');
    const form = new FormData(); form.append('file', file);
    try { const r = await api.upload('/species/identify', form); setResult(r); setMsg('Analysis complete. Result is UNVERIFIED.'); load(); }
    catch(e:any){ setMsg(e.message); }
  };
  return (
    <div>
      <PageHeader title="Species Identification" subtitle="AI-assisted visual similarity candidates. Outputs are unverified and must be confirmed by an expert." />
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Upload Marine Image</h3>
          <form onSubmit={submit} className="space-y-3">
            <input type="file" accept="image/*" className="input" onChange={e=>setFile(e.target.files?.[0]||null)} />
            <button className="btn" disabled={!file}>Analyze Image</button>
            {msg && <div className="text-sm text-slate-300">{msg}</div>}
          </form>
          {result && (
            <div className="mt-4 border-t border-slate-700 pt-4">
              <div className="text-sm text-amber-300 mb-2">Status: UNVERIFIED ? not a confirmed species identification.</div>
              <div className="text-xs text-slate-400 mb-2">Model: {result.result?.model_name} ({result.result?.model_version})</div>
              <div className="text-sm mb-2">{result.result?.message}</div>
              <ul className="space-y-1">
                {(result.result?.predictions||[]).map((p:any,i:number)=>(
                  <li key={i} className="flex justify-between text-sm bg-ocean-800/60 rounded px-2 py-1"><span>{p.label}</span><span className="text-teal-300">{(p.confidence*100).toFixed(1)}%</span></li>
                ))}
                {(!result.result?.predictions || result.result.predictions.length===0) && <li className="text-sm text-slate-400">No candidate predictions produced.</li>}
              </ul>
            </div>
          )}
        </div>
        <div className="card p-4 overflow-auto">
          <h3 className="font-medium mb-3">Classification History</h3>
          <table className="table">
            <thead><tr><th>Time</th><th>Top Candidate</th><th>Confidence</th><th>Status</th></tr></thead>
            <tbody>
              {history.map(h=>(
                <tr key={h.id}>
                  <td className="text-slate-400">{new Date(h.created_at).toLocaleString()}</td>
                  <td>{h.top_label || <span className="text-slate-500">None</span>}</td>
                  <td>{h.top_confidence!=null ? `${(h.top_confidence*100).toFixed(1)}%` : '-'}</td>
                  <td><Badge color={h.verification_status==='verified'?'green':'amber'}>{h.verification_status}</Badge></td>
                </tr>
              ))}
              {history.length===0 && <tr><td colSpan={4} className="text-slate-500 py-6 text-center">No classifications yet.</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
