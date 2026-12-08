import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader } from '../components/Ui';

export default function Audit() {
  const [rows,setRows]=useState<any[]>([]);
  const [err,setErr]=useState('');
  useEffect(()=>{ api.get('/admin/audit-logs').then(setRows).catch(e=>setErr(e.message)); },[]);
  return (
    <div>
      <PageHeader title="Audit Logs" subtitle="Security and activity audit trail (admin/scientist access)." />
      {err && <div className="text-rose-300 text-sm mb-3">{err}</div>}
      <div className="card p-4 overflow-auto">
        <table className="table">
          <thead><tr><th>Time</th><th>User</th><th>Action</th><th>Resource</th><th>ID</th><th>Detail</th></tr></thead>
          <tbody>
            {rows.map(r=>(<tr key={r.id}><td className="text-slate-400 whitespace-nowrap">{new Date(r.created_at).toLocaleString()}</td><td>{r.user_id}</td><td>{r.action}</td><td>{r.resource_type}</td><td>{r.resource_id}</td><td className="text-xs text-slate-400 max-w-sm truncate">{r.detail?JSON.stringify(r.detail):''}</td></tr>))}
            {rows.length===0 && <tr><td colSpan={6} className="text-slate-500 py-6 text-center">No logs or insufficient permissions.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
