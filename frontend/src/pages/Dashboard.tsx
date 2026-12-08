import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { PageHeader, StatCard } from '../components/Ui';
import { Eye, Fish, Trash2, AlertTriangle, Droplets, FolderKanban, Radio, Trees } from 'lucide-react';
import { ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid, BarChart, Bar } from 'recharts';

export default function Dashboard() {
  const [s, setS] = useState<any>({});
  const [trend, setTrend] = useState<any[]>([]);
  const [byType, setByType] = useState<any[]>([]);
  const [sev, setSev] = useState<any[]>([]);
  useEffect(() => {
    api.get('/analytics/summary').then(setS).catch(()=>{});
    api.get('/analytics/water-quality-trends?limit=60').then(setTrend).catch(()=>{});
    api.get('/analytics/observations-by-type').then(setByType).catch(()=>{});
    api.get('/analytics/pollution-by-severity').then(setSev).catch(()=>{});
  }, []);
  return (
    <div>
      <PageHeader title="Marine Intelligence Dashboard" subtitle="Live metrics from stored platform records. Sample records are labeled in source modules." />
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
        <StatCard label="Observations" value={s.total_observations ?? '-'} icon={<Eye size={18}/>} />
        <StatCard label="Verified Species Records" value={s.verified_species_records ?? '-'} icon={<Fish size={18}/>} tone="sky" />
        <StatCard label="Pollution Incidents" value={s.pollution_incidents ?? '-'} icon={<Trash2 size={18}/>} tone="amber" />
        <StatCard label="Open Alerts" value={s.open_alerts ?? '-'} icon={<AlertTriangle size={18}/>} tone="rose" />
        <StatCard label="Water-Quality Readings" value={s.water_quality_readings ?? '-'} icon={<Droplets size={18}/>} tone="sky" />
        <StatCard label="Active Projects" value={s.active_projects ?? '-'} icon={<FolderKanban size={18}/>} />
        <StatCard label="Sensors" value={s.sensors_total ?? '-'} icon={<Radio size={18}/>} />
        <StatCard label="Habitats Monitored" value={s.habitats_monitored ?? '-'} icon={<Trees size={18}/>} />
      </div>
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-4">
          <h3 className="font-medium mb-3">Water Quality Trends (stored readings)</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e3a5f" />
                <XAxis dataKey="recorded_at" tickFormatter={(v)=>new Date(v).toLocaleDateString()} stroke="#94a3b8" fontSize={11}/>
                <YAxis stroke="#94a3b8" fontSize={11}/>
                <Tooltip contentStyle={{background:'#0a1f33', border:'1px solid #334155'}} />
                <Area type="monotone" dataKey="temperature_c" stroke="#2dd4bf" fill="#2dd4bf33" name="Temp ?C" />
                <Area type="monotone" dataKey="dissolved_oxygen_mg_l" stroke="#60a5fa" fill="#60a5fa22" name="DO mg/L" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="card p-4">
          <h3 className="font-medium mb-3">Observations by Type</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={byType}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e3a5f" />
                <XAxis dataKey="type" stroke="#94a3b8" fontSize={11}/>
                <YAxis stroke="#94a3b8" fontSize={11}/>
                <Tooltip contentStyle={{background:'#0a1f33', border:'1px solid #334155'}} />
                <Bar dataKey="count" fill="#14b8a6" radius={[4,4,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
      <div className="card p-4 mt-6">
        <h3 className="font-medium mb-3">Pollution Incidents by Severity</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={sev}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e3a5f" />
              <XAxis dataKey="severity" stroke="#94a3b8" fontSize={11}/>
              <YAxis stroke="#94a3b8" fontSize={11}/>
              <Tooltip contentStyle={{background:'#0a1f33', border:'1px solid #334155'}} />
              <Bar dataKey="count" fill="#f59e0b" radius={[4,4,0,0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
