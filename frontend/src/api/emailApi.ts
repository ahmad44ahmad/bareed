import type { SearchResponse, EmailDetail, Label, StatsResponse, SearchFilters } from '@/types/email';

const BASE = '/api';

async function fetchJSON<T>(url: string): Promise<T> {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export function buildSearchParams(filters: Partial<SearchFilters>): string {
  const params = new URLSearchParams();
  if (filters.q) params.set('q', filters.q);
  if (filters.page) params.set('page', String(filters.page));
  if (filters.per_page) params.set('per_page', String(filters.per_page));
  if (filters.date_from) params.set('date_from', filters.date_from);
  if (filters.date_to) params.set('date_to', filters.date_to);
  if (filters.sender) params.set('sender', filters.sender);
  if (filters.label) params.set('label', filters.label);
  if (filters.has_attachments != null) params.set('has_attachments', String(filters.has_attachments));
  return params.toString();
}

export const emailApi = {
  search: (filters: Partial<SearchFilters>) =>
    fetchJSON<SearchResponse>(`${BASE}/search?${buildSearchParams(filters)}`),

  getEmail: (id: number) =>
    fetchJSON<EmailDetail>(`${BASE}/emails/${id}`),

  getThread: (id: number) =>
    fetchJSON<EmailDetail[]>(`${BASE}/emails/${id}/thread`),

  getLabels: () =>
    fetchJSON<Label[]>(`${BASE}/labels`),

  getStats: () =>
    fetchJSON<StatsResponse>(`${BASE}/stats`),

  getAttachmentUrl: (id: number) =>
    `${BASE}/attachments/${id}/download`,
};
