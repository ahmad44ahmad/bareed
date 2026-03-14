import { useSearchStore } from '@/stores/useSearchStore';

export function FilterPanel() {
  const { filters, setFilter, resetFilters } = useSearchStore();

  return (
    <div className="flex flex-wrap gap-3 items-end">
      <div className="flex flex-col gap-1">
        <label className="text-xs text-text-muted">من تاريخ</label>
        <input
          type="date"
          value={filters.date_from}
          onChange={(e) => setFilter('date_from', e.target.value)}
          className="h-9 px-3 rounded border border-border bg-surface text-sm"
        />
      </div>
      <div className="flex flex-col gap-1">
        <label className="text-xs text-text-muted">إلى تاريخ</label>
        <input
          type="date"
          value={filters.date_to}
          onChange={(e) => setFilter('date_to', e.target.value)}
          className="h-9 px-3 rounded border border-border bg-surface text-sm"
        />
      </div>
      <div className="flex flex-col gap-1">
        <label className="text-xs text-text-muted">المرسل</label>
        <input
          type="text"
          value={filters.sender}
          onChange={(e) => setFilter('sender', e.target.value)}
          placeholder="اسم أو بريد..."
          className="h-9 px-3 rounded border border-border bg-surface text-sm w-48"
          dir="auto"
        />
      </div>
      <label className="flex items-center gap-2 h-9 cursor-pointer">
        <input
          type="checkbox"
          checked={filters.has_attachments === true}
          onChange={(e) => setFilter('has_attachments', e.target.checked ? true : null)}
          className="w-4 h-4 rounded"
        />
        <span className="text-sm">مرفقات فقط</span>
      </label>
      <button
        onClick={resetFilters}
        className="h-9 px-3 text-sm text-text-muted hover:text-text transition-colors"
      >
        مسح الفلاتر
      </button>
    </div>
  );
}
