import { useQuery } from '@tanstack/react-query';
import { emailApi } from '@/api/emailApi';
import type { SearchFilters } from '@/types/email';

export const emailKeys = {
  all: ['emails'] as const,
  search: (filters: Partial<SearchFilters>) => [...emailKeys.all, 'search', filters] as const,
  detail: (id: number) => [...emailKeys.all, 'detail', id] as const,
  thread: (id: number) => [...emailKeys.all, 'thread', id] as const,
  labels: () => [...emailKeys.all, 'labels'] as const,
  stats: () => [...emailKeys.all, 'stats'] as const,
};

export function useEmailSearch(filters: Partial<SearchFilters>) {
  return useQuery({
    queryKey: emailKeys.search(filters),
    queryFn: () => emailApi.search(filters),
  });
}

export function useEmailDetail(id: number | null) {
  return useQuery({
    queryKey: emailKeys.detail(id!),
    queryFn: () => emailApi.getEmail(id!),
    enabled: id != null,
  });
}

export function useEmailThread(id: number | null) {
  return useQuery({
    queryKey: emailKeys.thread(id!),
    queryFn: () => emailApi.getThread(id!),
    enabled: id != null,
  });
}

export function useLabels() {
  return useQuery({
    queryKey: emailKeys.labels(),
    queryFn: emailApi.getLabels,
  });
}

export function useStats() {
  return useQuery({
    queryKey: emailKeys.stats(),
    queryFn: emailApi.getStats,
  });
}
