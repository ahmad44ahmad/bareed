import { useSearchStore } from '@/stores/useSearchStore';
import { useEmailSearch } from '@/hooks/useEmailSearch';
import { formatDate } from '@/utils/arabic';

export function EmailList() {
  const { filters, setPage, selectEmail, selectedEmailId } = useSearchStore();
  const { data, isLoading, error } = useEmailSearch(filters);

  if (isLoading) {
    return (
      <div className="space-y-2">
        {Array.from({ length: 8 }).map((_, i) => (
          <div key={i} className="h-20 bg-surface rounded-lg animate-pulse" />
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 bg-red-50 text-red-700 rounded-lg">
        خطأ في تحميل النتائج: {error.message}
      </div>
    );
  }

  if (!data || data.results.length === 0) {
    return (
      <div className="p-8 text-center text-text-muted">
        لا توجد نتائج
      </div>
    );
  }

  return (
    <div className="space-y-1">
      <div className="text-sm text-text-muted mb-3">
        {data.total.toLocaleString('ar-SA')} نتيجة — صفحة {data.page.toLocaleString('ar-SA')}
      </div>

      {data.results.map((email) => (
        <button
          key={email.id}
          onClick={() => selectEmail(email.id)}
          className={`w-full text-start p-3 rounded-lg border transition-colors hover:bg-primary-50 ${
            selectedEmailId === email.id
              ? 'border-primary-600 bg-primary-50'
              : 'border-border bg-surface'
          }`}
        >
          <div className="flex justify-between items-start gap-2">
            <div className="flex-1 min-w-0">
              <div className="font-medium text-sm truncate">
                {email.sender_name || email.sender_email || 'غير معروف'}
              </div>
              <div className="text-sm truncate mt-0.5">
                {email.subject || '(بدون موضوع)'}
              </div>
              {email.snippet && (
                <div
                  className="text-xs text-text-muted mt-1 truncate"
                  dangerouslySetInnerHTML={{ __html: email.snippet }}
                />
              )}
            </div>
            <div className="flex flex-col items-end shrink-0 gap-1">
              <span className="text-xs text-text-muted">
                {formatDate(email.date_sent)}
              </span>
              {email.has_attachments && (
                <span className="text-xs">📎 {email.attachment_count}</span>
              )}
            </div>
          </div>
        </button>
      ))}

      {/* Pagination */}
      <div className="flex justify-center gap-2 pt-4">
        <button
          onClick={() => setPage(filters.page - 1)}
          disabled={filters.page <= 1}
          className="px-4 py-2 text-sm border border-border rounded-lg disabled:opacity-40 hover:bg-surface transition-colors"
        >
          السابق
        </button>
        <button
          onClick={() => setPage(filters.page + 1)}
          disabled={!data.has_more}
          className="px-4 py-2 text-sm border border-border rounded-lg disabled:opacity-40 hover:bg-surface transition-colors"
        >
          التالي
        </button>
      </div>
    </div>
  );
}
