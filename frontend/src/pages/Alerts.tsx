import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Alerts() {
  const [rows,setRows]=useState<any[]>([]);
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/alerts').then(setRows).catch(e=>setMsg(e.message)); };
  useEffect(load,[]);
  const setStatus=async(id:number,status:string)=>{ try{ await api.patch(`/alerts/${id}`,{status}); load(); }catch(e:any){setMsg(e.message);} };
  const sev=(s:string)=>s==='critical'||s==='high'?'red':s==='medium'?'amber':'slate';
  return (
    <div>
      <PageHeader title="Alert Management" subtitle="Every alert includes a reason derived from stored records/threshold rules." />
      {msg && <div className="text-sm text-rose-300 mb-3">{msg}</div>}
      <div className="card p-4 overflow-auto">
        <table className="table">
          <thead><tr><th>Time</th><th>Type</th><th>Severity</th><th>Title</th><th>Reason</th><th>Status</th><th>Action</th></tr></thead>
          <tbody>
            {rows.map(r=>(<tr key={r.id}>
              <td className="text-slate-400 whitespace-nowrap">{new Date(r.created_at).toLocaleString()}</td>
              <td>{r.alert_type}{r.is_sample&&<span className="text-[10px] text-amber-300 ml-1">SAMPLE</span>}</td>
              <td><Badge color={sev(r.severity)}>{r.severity}</Badge></td>
              <td className="font-medium">{r.title}</td>
              <td className="text-slate-300 text-xs max-w-md">{r.reason}</td>
              <td><Badge color={r.status==='open'?'red':r.status==='acknowledged'?'amber':'green'}>{r.status}</Badge></td>
              <td className="space-x-2 whitespace-nowrap">
                {r.status!=='acknowledged' && <button className="btn-secondary text-xs" onClick={()=>setStatus(r.id,'acknowledged')}>Ack</button>}
                {r.status!=='resolved' && <button className="btn-secondary text-xs" onClick={()=>setStatus(r.id,'resolved')}>Resolve</button>}
              </td>
            </tr>))}
            {rows.length===0 && <tr><td colSpan={7} className="text-slate-500 py-6 text-center">No alerts.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
