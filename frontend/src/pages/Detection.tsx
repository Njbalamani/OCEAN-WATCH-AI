import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Detection() {
  const [file, setFile] = useState<File|null>(null);
  const [result, setResult] = useState<any>(null);
  const [rows, setRows] = useState<any[]>([]);
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/pollution/detections').then(setRows).catch(()=>{}); };
  useEffect(load,[]);
  const run = async (e:any)=>{ e.preventDefault(); if(!file) return; setMsg('Running debris detection pipeline...');
    const f = new FormData(); f.append('file', file);
    try{ const r = await api.upload('/pollution/detect', f); setResult(r); setMsg('Detection complete. Results are UNVERIFIED heuristic candidates.'); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="Image Detection Workspace" subtitle="Marine debris candidate detection using an OpenCV heuristic pipeline. Results are unverified; plug a trained YOLO/Detectron2 model for production." />
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Run Detection</h3>
          <form onSubmit={run} className="space-y-3">
            <input type="file" accept="image/*" className="input" onChange={e=>setFile(e.target.files?.[0]||null)}/>
            <button className="btn" disabled={!file}>Detect Debris</button>
            {msg && <div className="text-sm text-slate-300">{msg}</div>}
          </form>
          {result && (
            <div className="mt-4 border-t border-slate-700 pt-4 space-y-2">
              <div className="text-amber-300 text-sm">UNVERIFIED ? heuristic candidate detections, not model-confirmed.</div>
              <div className="text-xs text-slate-400">Model: {result.result?.model_name} v{result.result?.model_version}</div>
              <div className="text-sm">{result.result?.message}</div>
              <div className="text-sm">Detections: <span className="text-teal-300 font-semibold">{result.result?.detection_count ?? 0}</span></div>
              <div className="max-h-48 overflow-auto space-y-1">
                {(result.result?.detections||[]).map((d:any,i:number)=>(
                  <div key={i} className="text-xs bg-ocean-800/60 rounded px-2 py-1 flex justify-between"><span>{d.label} bbox={JSON.stringify(d.bbox)}</span><span className="text-teal-300">{(d.confidence*100).toFixed(1)}% (heuristic)</span></div>
                ))}
              </div>
            </div>
          )}
        </div>
        <div className="card p-4 overflow-auto">
          <h3 className="font-medium mb-3">Detection History</h3>
          <table className="table">
            <thead><tr><th>Time</th><th>Model</th><th>Count</th><th>Status</th></tr></thead>
            <tbody>
              {rows.map(r=>(<tr key={r.id}><td className="text-slate-400">{new Date(r.created_at).toLocaleString()}</td><td>{r.model_name}</td><td>{r.detection_count}</td><td><Badge color={r.verification_status==='verified'?'green':'amber'}>{r.verification_status}</Badge></td></tr>))}
              {rows.length===0 && <tr><td colSpan={4} className="text-slate-500 py-6 text-center">No detections yet.</td></tr>}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
