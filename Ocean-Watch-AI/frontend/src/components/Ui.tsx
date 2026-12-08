export function StatCard({ label, value, icon, tone='teal' }: { label: string; value: string|number; icon?: React.ReactNode; tone?: string }) {
  const toneMap: any = { teal:'text-teal-300', amber:'text-amber-300', rose:'text-rose-300', sky:'text-sky-300' };
  return (
    <div className="card p-4">
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs text-slate-400 uppercase tracking-wide">{label}</span>
        <span className={toneMap[tone] || 'text-teal-300'}>{icon}</span>
      </div>
      <div className="text-2xl font-semibold text-white">{value}</div>
    </div>
  );
}

export function PageHeader({ title, subtitle, right }: { title: string; subtitle?: string; right?: React.ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-4 mb-6">
      <div>
        <h1 className="text-2xl font-semibold text-white tracking-tight">{title}</h1>
        {subtitle && <p className="text-sm text-slate-400 mt-1">{subtitle}</p>}
      </div>
      {right}
    </div>
  );
}

export function Badge({ children, color='slate' }: { children: React.ReactNode; color?: string }) {
  const m: any = { slate:'bg-slate-700 text-slate-200', green:'bg-emerald-700/40 text-emerald-300', amber:'bg-amber-700/40 text-amber-300', red:'bg-rose-700/40 text-rose-300', blue:'bg-sky-700/40 text-sky-300', teal:'bg-teal-700/40 text-teal-300' };
  return <span className={`badge ${m[color]||m.slate}`}>{children}</span>;
}
