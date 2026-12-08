import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { LayoutDashboard, Eye, Fish, FlaskConical, Trash2, ScanSearch, Droplets, Radio, Map, Trees, FolderKanban, Bell, FileText, ScrollText, Settings, LogOut, Waves } from 'lucide-react';
import { clearToken, getName, getRole } from '../lib/api';

const nav = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/observations', label: 'Observations', icon: Eye },
  { to: '/species-id', label: 'Species ID', icon: ScanSearch },
  { to: '/species-catalogue', label: 'Species Catalogue', icon: Fish },
  { to: '/pollution', label: 'Pollution', icon: Trash2 },
  { to: '/detection', label: 'Detection Workspace', icon: FlaskConical },
  { to: '/water-quality', label: 'Water Quality', icon: Droplets },
  { to: '/sensors', label: 'Sensors', icon: Radio },
  { to: '/map', label: 'GIS Map', icon: Map },
  { to: '/habitats', label: 'Habitats', icon: Trees },
  { to: '/projects', label: 'Conservation Projects', icon: FolderKanban },
  { to: '/alerts', label: 'Alerts', icon: Bell },
  { to: '/reports', label: 'Reports', icon: FileText },
  { to: '/audit', label: 'Audit Logs', icon: ScrollText },
  { to: '/settings', label: 'Settings', icon: Settings },
];

export default function Layout() {
  const navg = useNavigate();
  const name = getName();
  const role = getRole();
  return (
    <div className="min-h-screen flex bg-ocean-950 text-slate-100">
      <aside className="w-64 bg-ocean-900/90 border-r border-slate-800 flex flex-col">
        <div className="px-5 py-5 border-b border-slate-800 flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-teal-600 flex items-center justify-center"><Waves size={20} /></div>
          <div>
            <div className="font-semibold tracking-tight">OceanWatch AI</div>
            <div className="text-[11px] text-teal-300/80">Marine Intelligence</div>
          </div>
        </div>
        <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-0.5">
          {nav.map(item => {
            const Icon = item.icon;
            return (
              <NavLink key={item.to} to={item.to} end={item.to === '/'}
                className={({isActive}) => `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition ${isActive ? 'bg-teal-600/20 text-teal-300 border border-teal-700/40' : 'text-slate-300 hover:bg-slate-800/70 hover:text-white'}`}>
                <Icon size={16} /> {item.label}
              </NavLink>
            );
          })}
        </nav>
        <div className="p-4 border-t border-slate-800">
          <div className="text-sm font-medium truncate">{name || 'User'}</div>
          <div className="text-xs text-slate-400 mb-2 capitalize">{role || 'role'}</div>
          <button className="btn-secondary w-full justify-center" onClick={() => { clearToken(); navg('/login'); }}><LogOut size={14}/>Sign out</button>
        </div>
      </aside>
      <main className="flex-1 min-w-0 overflow-auto">
        <div className="p-6 max-w-[1600px] mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
