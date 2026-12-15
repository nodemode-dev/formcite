import { api } from './api';

export interface Provider { id: string; kind: 'preset' | 'custom'; name: string; base_url: string; model: string; key_ref: string }
export interface Providers { active: string; list: Provider[] }
export interface KeyView { id: string; present: boolean; last4: string | null }
export interface ProviderState { providers: Providers; keys: KeyView[]; assistant: { enabled: boolean }; ready: string[] }
export interface ModelRow { id: string; messages: boolean }
export interface ToolCall { id: string; name: string; args: Record<string, unknown> }
export interface Turn { id: string; text: string; calls: ToolCall[]; provider?: string; model?: string }
export interface ToolSpec { name: string; description: string; schema: Record<string, unknown> }

export const LOCAL_PRESETS = new Set(['ollama', 'lmstudio']);

const listeners = new Set<(s: ProviderState) => void>();
let last: ProviderState | null = null;

function told(s: ProviderState): ProviderState {
  last = s;
  for (const fn of listeners) fn(s);
  return s;
}

export function onProviders(fn: (s: ProviderState) => void): () => void {
  listeners.add(fn);
  if (last) fn(last);
  return () => { listeners.delete(fn); };
}

export const providerState = (): ProviderState | null => last;
export const readProviders = async (): Promise<ProviderState> => told(await api.get<ProviderState>('/providers'));
export const saveProviders = async (p: Providers): Promise<ProviderState> => told(await api.put<ProviderState>('/providers', p));
export const setProviderKey = async (id: string, key: string): Promise<ProviderState> => told(await api.put<ProviderState>(`/providers/${encodeURIComponent(id)}/key`, { key }));
export const clearProviderKey = async (id: string): Promise<ProviderState> => told(await api.del<ProviderState>(`/providers/${encodeURIComponent(id)}/key`));
export const listModels = async (id: string): Promise<ModelRow[]> => (await api.get<{ models: ModelRow[] }>(`/providers/${encodeURIComponent(id)}/models`)).models;

export async function setAssistant(enabled: boolean): Promise<ProviderState> {
  await api.put<{ enabled: boolean }>('/assistant', { enabled });
  return readProviders();
}

export const startTurn = (question: string, tools: ToolSpec[]): Promise<Turn> => api.post<Turn>('/assistant/turn', { question, tools });
export const answerTurn = (id: string, results: Array<{ id: string; text: string }>): Promise<Turn> => api.post<Turn>(`/assistant/turn/${encodeURIComponent(id)}`, { results });
