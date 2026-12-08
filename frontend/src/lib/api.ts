const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

export function getToken() { return localStorage.getItem('ow_token'); }
export function setToken(t: string) { localStorage.setItem('ow_token', t); }
export function clearToken() { localStorage.removeItem('ow_token'); localStorage.removeItem('ow_role'); localStorage.removeItem('ow_name'); }
export function getRole() { return localStorage.getItem('ow_role') || ''; }
export function getName() { return localStorage.getItem('ow_name') || ''; }

async function request(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers: Record<string, string> = { ...(options.headers as any || {}) };
  if (!(options.body instanceof FormData)) headers['Content-Type'] = headers['Content-Type'] || 'application/json';
  if (token) headers['Authorization'] = `Bearer ${token}`;
  const res = await fetch(`${BASE}${path}`, { ...options, headers });
  if (res.status === 401) { clearToken(); window.location.href = '/login'; throw new Error('Unauthorized'); }
  if (!res.ok) {
    let msg = res.statusText;
    try { const j = await res.json(); msg = j.detail || JSON.stringify(j); } catch {}
    throw new Error(msg);
  }
  const ct = res.headers.get('content-type') || '';
  if (ct.includes('application/json')) return res.json();
  return res.text();
}

export const api = {
  get: (p: string) => request(p),
  post: (p: string, body?: any) => request(p, { method: 'POST', body: body instanceof FormData ? body : JSON.stringify(body) }),
  patch: (p: string, body?: any) => request(p, { method: 'PATCH', body: JSON.stringify(body) }),
  del: (p: string) => request(p, { method: 'DELETE' }),
  upload: (p: string, form: FormData) => request(p, { method: 'POST', body: form }),
};
