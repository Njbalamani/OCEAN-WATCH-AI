import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, Badge } from '../components/Ui';

export default function Sensors() {
  const [sensors,setSensors]=useState<any[]>([]);
  const [events,setEvents]=useState<any[]>([]);
  const [form,setForm]=useState<any>({name:'',sensor_type:'buoy',manufacturer:'',status:'active',latitude:'',longitude:'',is_sample:false});
  const [msg,setMsg]=useState('');
  const load=()=>{ api.get('/sensors').then(setSensors).catch(()=>{}); api.get('/sensors/events').then(setEvents).catch(()=>{}); };
  useEffect(load,[]);
  const submit=async(e:any)=>{e.preventDefault(); setMsg(''); try{ const p={...form}; if(p.latitude==='')p.latitude=null; else p.latitude=parseFloat(p.latitude); if(p.longitude==='')p.longitude=null; else p.longitude=parseFloat(p.longitude); await api.post('/sensors',p); setMsg('Sensor saved.'); load(); }catch(e:any){setMsg(e.message);} };
  return (
    <div>
      <PageHeader title="Sensor Management" subtitle="Register monitoring sensors and review health events. No live sensor connectivity is assumed." />
      <div className="grid lg:grid-cols-3 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Add Sensor</h3>
          <form onSubmit={submit} className="space-y-3">
            <div><label className="label">Name</label><input className="input" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} required/></div>
            <div><label className="label">Type</label><select className="input" value={form.sensor_type} onChange={e=>setForm({...form,sensor_type:e.target.value})}><option value="buoy">Buoy</option><option value="coastal_station">Coastal station</option><option value="ctd">CTD</option><option value="other">Other</option></select></div>
            <div><label className="label">Manufacturer</label><input className="input" value={form.manufacturer} onChange={e=>setForm({...form,manufacturer:e.target.value})}/></div>
            <div className="grid grid-cols-2 gap-2"><div><label className="label">Lat</label><input className="input" value={form.latitude} onChange={e=>setForm({...form,latitude:e.target.value})}/></div><div><label className="label">Lon</label><input className="input" value={form.longitude} onChange={e=>setForm({...form,longitude:e.target.value})}/></div></div>
            <label className="flex items-center gap-2 text-sm text-slate-300"><input type="checkbox" checked={form.is_sample} onChange={e=>setForm({...form,is_sample:e.target.checked})}/> Sample/demo</label>
            <button className="btn w-full justify-center">Save Sensor</button>
            {msg && <div className="text-xs text-slate-300">{msg}</div>}
          </form>
        </div>
        <div className="lg:col-span-2 space-y-6">
          <div className="card p-4 overflow-auto">
            <h3 className="font-medium mb-3">Sensors</h3>
            <table className="table"><thead><tr><th>Name</th><th>Type</th><th>Status</th><th>Location</th></tr></thead>
              <tbody>{sensors.map(s=>(<tr key={s.id}><td className="font-medium">{s.name}{s.is_sample&&<span className="text-[10px] text-amber-300 ml-2">SAMPLE</span>}</td><td>{s.sensor_type}</td><td><Badge color={s.status==='active'?'green':s.status==='offline'?'red':'amber'}>{s.status}</Badge></td><td className="text-slate-400">{s.latitude!=null?`${s.latitude.toFixed(3)}, ${s.longitude.toFixed(3)}`:'-'}</td></tr>))}
              {sensors.length===0 && <tr><td colSpan={4} className="text-slate-500 py-6 text-center">No sensors.</td></tr>}</tbody></table>
          </div>
          <div className="card p-4 overflow-auto">
            <h3 className="font-medium mb-3">Sensor Events</h3>
            <table className="table"><thead><tr><th>Time</th><th>Sensor ID</th><th>Type</th><th>Severity</th><th>Message</th></tr></thead>
              <tbody>{events.map(e=>(<tr key={e.id}><td className="text-slate-400">{new Date(e.created_at).toLocaleString()}</td><td>{e.sensor_id}</td><td>{e.event_type}</td><td><Badge color={e.severity==='critical'||e.severity==='high'?'red':'amber'}>{e.severity}</Badge></td><td>{e.message}</td></tr>))}
              {events.length===0 && <tr><td colSpan={5} className="text-slate-500 py-6 text-center">No events.</td></tr>}</tbody></table>
          </div>
        </div>
      </div>
    </div>
  );
}
