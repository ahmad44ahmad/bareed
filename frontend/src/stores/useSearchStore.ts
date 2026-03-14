import { create } from 'zustand';
import type { SearchFilters } from '@/types/email';

interface SearchState {
  filters: SearchFilters;
  selectedEmailId: number | null;
  setQuery: (q: string) => void;
  setPage: (page: number) => void;
  setFilter: (key: keyof SearchFilters, value: string | number | boolean | null) => void;
  resetFilters: () => void;
  selectEmail: (id: number | null) => void;
}

const initialFilters: SearchFilters = {
  q: '',
  page: 1,
  per_page: 20,
  date_from: '',
  date_to: '',
  sender: '',
  label: '',
  has_attachments: null,
};

export const useSearchStore = create<SearchState>((set) => ({
  filters: { ...initialFilters },
  selectedEmailId: null,
  setQuery: (q) => set((s) => ({ filters: { ...s.filters, q, page: 1 } })),
  setPage: (page) => set((s) => ({ filters: { ...s.filters, page } })),
  setFilter: (key, value) =>
    set((s) => ({ filters: { ...s.filters, [key]: value, page: 1 } })),
  resetFilters: () => set({ filters: { ...initialFilters } }),
  selectEmail: (id) => set({ selectedEmailId: id }),
}));
