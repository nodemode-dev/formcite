import { api } from './api';
import { keyHeaders } from './window-key';

export interface NetService { name: string; host: string; purpose: string; docs: string; interval: number; enabled: boolean }
export interface NetOverview { enabled: boolean; forced_offline: boolean; services_off: string[]; contact: string | null; services: NetService[] }
export interface NetLogEntry { time: string; service: string; host: string; path: string; status: number | null; error: string | null; ms: number }
export interface NetLog { file: string; entries: NetLogEntry[] }
export interface LibraryInfo { name: string; root: string; db_path: string; files_dir: string }

export const readNetwork = (): Promise<NetOverview> => api.get<NetOverview>('/network/services');
export const setNetworkEnabled = (enabled: boolean): Promise<NetOverview> => api.put<NetOverview>('/network/enabled', { enabled });
export const setServiceEnabled = (name: string, enabled: boolean): Promise<NetOverview> => api.put<NetOverview>(`/network/services/${encodeURIComponent(name)}`, { enabled });
export const setContact = (contact: string | null): Promise<NetOverview> => api.put<NetOverview>('/network/contact', { contact });
export const readNetLog = (limit: number): Promise<NetLog> => api.get<NetLog>(`/network/log?limit=${limit}`);

export const readLibraries = (): Promise<LibraryInfo[]> => api.get<LibraryInfo[]>('/library/libraries');
export const readCurrentLibrary = (): Promise<LibraryInfo> => api.get<LibraryInfo>('/library/libraries/current');
export const createLibrary = (name: string): Promise<LibraryInfo> => api.post<LibraryInfo>('/library/libraries', { name });

export async function useLibrary(name: string): Promise<LibraryInfo> {
  const res = await fetch('/api/library/libraries/current', {
    method: 'POST',
    headers: { 'content-type': 'application/json', ...keyHeaders() },
    body: JSON.stringify({ name }),
  });
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = String((await res.json()).detail ?? detail); } catch { void 0; }
    throw new Error(detail);
  }
  return (await res.json()) as LibraryInfo;
}
