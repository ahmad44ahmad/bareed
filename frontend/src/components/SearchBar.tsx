import { useState, useCallback } from 'react';
import { useSearchStore } from '@/stores/useSearchStore';

export function SearchBar() {
  const { filters, setQuery } = useSearchStore();
  const [input, setInput] = useState(filters.q);

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault();
      setQuery(input);
    },
    [input, setQuery],
  );

  return (
    <form onSubmit={handleSubmit} className="flex gap-2">
      <input
        type="search"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="ابحث في البريد..."
        className="flex-1 h-12 px-4 rounded-lg border border-border bg-surface text-text text-lg focus:outline-none focus:ring-2 focus:ring-primary-600"
        dir="auto"
      />
      <button
        type="submit"
        className="h-12 px-6 bg-primary text-white rounded-lg font-medium hover:bg-primary-700 transition-colors"
      >
        بحث
      </button>
    </form>
  );
}
