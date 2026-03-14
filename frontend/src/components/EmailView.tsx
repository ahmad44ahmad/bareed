import { useRef, useEffect } from 'react';
import DOMPurify from 'dompurify';
import { useSearchStore } from '@/stores/useSearchStore';
import { useEmailDetail, useEmailThread } from '@/hooks/useEmailSearch';
import { emailApi } from '@/api/emailApi';
import { formatDate, formatFileSize } from '@/utils/arabic';

export function EmailView() {
  const { selectedEmailId, selectEmail } = useSearchStore();
  const { data: email, isLoading } = useEmailDetail(selectedEmailId);
  const { data: thread } = useEmailThread(selectedEmailId);
  const iframeRef = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    if (!email?.body_html || !iframeRef.current) return;
    const sanitized = DOMPurify.sanitize(email.body_html, {
      FORBID_TAGS: ['script', 'style'],
      FORBID_ATTR: ['onerror', 'onclick', 'onload'],
    });
    const doc = iframeRef.current.contentDocument;
    if (doc) {
      doc.open();
      doc.write(`<!doctype html><html dir="auto"><head><style>
        body { font-family: 'Tajawal', sans-serif; font-size: 14px; color: #1e293b; padding: 16px; direction: rtl; }
        img { max-width: 100%; }
      </style></head><body>${sanitized}</body></html>`);
      doc.close();
    }
  }, [email?.body_html]);

  if (!selectedEmailId) {
    return (
      <div className="flex items-center justify-center h-full text-text-muted">
        اختر رسالة لعرضها
      </div>
    );
  }

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        <div className="h-8 w-3/4 bg-surface-alt animate-pulse rounded" />
        <div className="h-4 w-1/2 bg-surface-alt animate-pulse rounded" />
        <div className="h-64 bg-surface-alt animate-pulse rounded" />
      </div>
    );
  }

  if (!email) return null;

  const recipients = email.recipients ? JSON.parse(email.recipients) : [];

  return (
    <div className="h-full flex flex-col overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-border shrink-0">
        <button
          onClick={() => selectEmail(null)}
          className="text-sm text-primary-600 hover:underline mb-2 lg:hidden"
        >
          → العودة
        </button>
        <h2 className="text-lg font-bold">{email.subject || '(بدون موضوع)'}</h2>
        <div className="flex flex-wrap gap-x-4 gap-y-1 mt-2 text-sm">
          <span>
            <span className="text-text-muted">من:</span>{' '}
            {email.sender_name || email.sender_email}
            {email.sender_name && (
              <span className="text-text-muted mr-1">&lt;{email.sender_email}&gt;</span>
            )}
          </span>
          <span className="text-text-muted">{formatDate(email.date_sent)}</span>
        </div>
        {recipients.length > 0 && (
          <div className="text-sm mt-1">
            <span className="text-text-muted">إلى:</span>{' '}
            {recipients.map((r: { name: string; email: string }, i: number) => (
              <span key={i}>
                {r.name || r.email}
                {i < recipients.length - 1 ? '، ' : ''}
              </span>
            ))}
          </div>
        )}
        {email.gmail_labels && (
          <div className="flex flex-wrap gap-1 mt-2">
            {email.gmail_labels.split(',').map((label: string) => (
              <span
                key={label}
                className="text-xs px-2 py-0.5 bg-secondary-50 text-secondary rounded-full"
              >
                {label.trim()}
              </span>
            ))}
          </div>
        )}
      </div>

      {/* Body */}
      <div className="flex-1 overflow-auto p-4">
        {email.body_html ? (
          <iframe
            ref={iframeRef}
            sandbox="allow-same-origin"
            className="w-full min-h-[400px] border-0"
            title="email body"
          />
        ) : (
          <pre className="whitespace-pre-wrap text-sm leading-relaxed" dir="auto">
            {email.body_text}
          </pre>
        )}
      </div>

      {/* Attachments */}
      {email.attachments.length > 0 && (
        <div className="p-4 border-t border-border shrink-0">
          <h3 className="text-sm font-medium mb-2">المرفقات ({email.attachment_count})</h3>
          <div className="flex flex-wrap gap-2">
            {email.attachments.map((att) => (
              <a
                key={att.id}
                href={emailApi.getAttachmentUrl(att.id)}
                download
                className="flex items-center gap-2 px-3 py-2 bg-surface-alt border border-border rounded-lg text-sm hover:bg-primary-50 transition-colors"
              >
                <span>📎</span>
                <span>{att.filename}</span>
                <span className="text-text-muted">{formatFileSize(att.size)}</span>
              </a>
            ))}
          </div>
        </div>
      )}

      {/* Thread */}
      {thread && thread.length > 1 && (
        <div className="p-4 border-t border-border shrink-0 max-h-48 overflow-auto">
          <h3 className="text-sm font-medium mb-2">
            سلسلة المحادثة ({thread.length} رسائل)
          </h3>
          <div className="space-y-1">
            {thread.map((t) => (
              <button
                key={t.id}
                onClick={() => selectEmail(t.id)}
                className={`w-full text-start p-2 rounded text-sm hover:bg-primary-50 transition-colors ${
                  t.id === email.id ? 'bg-primary-50 font-medium' : ''
                }`}
              >
                <span>{t.sender_name || t.sender_email}</span>
                <span className="text-text-muted mx-2">—</span>
                <span className="text-text-muted">{formatDate(t.date_sent)}</span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
