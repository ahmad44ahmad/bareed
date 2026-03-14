import { useLabels } from '@/hooks/useEmailSearch';
import { useSearchStore } from '@/stores/useSearchStore';

export function LabelTree() {
  const { data: labels, isLoading } = useLabels();
  const { filters, setFilter } = useSearchStore();

  if (isLoading) {
    return (
      <div className="space-y-2 p-2">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="h-6 bg-surface-alt animate-pulse rounded" />
        ))}
      </div>
    );
  }

  if (!labels || labels.length === 0) return null;

  // Build tree: top-level labels first, then children
  const topLevel = labels.filter((l) => !l.parent_name);
  const children = labels.filter((l) => l.parent_name);

  return (
    <div className="space-y-0.5">
      <h3 className="text-sm font-medium text-text-muted px-2 mb-2">التصنيفات</h3>
      <button
        onClick={() => setFilter('label', '')}
        className={`w-full text-start px-2 py-1.5 rounded text-sm transition-colors ${
          !filters.label ? 'bg-primary-50 text-primary font-medium' : 'hover:bg-surface-alt'
        }`}
      >
        الكل
      </button>
      {topLevel.map((label) => (
        <div key={label.id}>
          <button
            onClick={() => setFilter('label', label.name)}
            className={`w-full text-start px-2 py-1.5 rounded text-sm transition-colors flex justify-between ${
              filters.label === label.name
                ? 'bg-primary-50 text-primary font-medium'
                : 'hover:bg-surface-alt'
            }`}
          >
            <span>{label.name}</span>
            <span className="text-text-muted text-xs">{label.email_count.toLocaleString('ar-SA')}</span>
          </button>
          {children
            .filter((c) => c.parent_name === label.name)
            .map((child) => (
              <button
                key={child.id}
                onClick={() => setFilter('label', child.name)}
                className={`w-full text-start px-4 py-1 rounded text-sm transition-colors flex justify-between ${
                  filters.label === child.name
                    ? 'bg-primary-50 text-primary font-medium'
                    : 'hover:bg-surface-alt text-text-muted'
                }`}
              >
                <span>{child.name.split('/').pop()}</span>
                <span className="text-xs">{child.email_count.toLocaleString('ar-SA')}</span>
              </button>
            ))}
        </div>
      ))}
    </div>
  );
}
