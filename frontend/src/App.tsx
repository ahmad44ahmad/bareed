import { useState } from 'react';
import { SearchBar } from '@/components/SearchBar';
import { FilterPanel } from '@/components/FilterPanel';
import { EmailList } from '@/components/EmailList';
import { EmailView } from '@/components/EmailView';
import { LabelTree } from '@/components/LabelTree';
import { useStats } from '@/hooks/useEmailSearch';
import { useSearchStore } from '@/stores/useSearchStore';

function StatsBar() {
  const { data: stats } = useStats();
  if (!stats) return null;

  return (
    <div className="flex gap-4 text-xs text-text-muted">
      <span>{stats.total_emails.toLocaleString('ar-SA')} رسالة</span>
      <span>{stats.total_attachments.toLocaleString('ar-SA')} مرفق</span>
      <span>{stats.label_count.toLocaleString('ar-SA')} تصنيف</span>
      {stats.date_range_start && stats.date_range_end && (
        <span>
          {new Date(stats.date_range_start).getFullYear()} — {new Date(stats.date_range_end).getFullYear()}
        </span>
      )}
    </div>
  );
}

export default function App() {
  const [darkMode, setDarkMode] = useState(false);
  const selectedEmailId = useSearchStore((s) => s.selectedEmailId);

  return (
    <div className={darkMode ? 'dark' : ''}>
      <div className="min-h-screen bg-surface-alt text-text">
        {/* Top bar */}
        <header className="bg-primary text-white px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-bold">بريد</h1>
            <span className="text-sm opacity-70">Bareed — أرشيف البريد الإلكتروني</span>
          </div>
          <div className="flex items-center gap-3">
            <StatsBar />
            <button
              onClick={() => setDarkMode(!darkMode)}
              className="p-2 rounded hover:bg-white/10 transition-colors"
              aria-label="تبديل الوضع"
            >
              {darkMode ? '☀️' : '🌙'}
            </button>
          </div>
        </header>

        {/* Search */}
        <div className="px-4 py-3 bg-surface border-b border-border space-y-3">
          <SearchBar />
          <FilterPanel />
        </div>

        {/* Main layout */}
        <div className="flex h-[calc(100vh-160px)]">
          {/* Sidebar — Labels */}
          <aside className="w-56 border-l border-border bg-surface overflow-auto p-2 hidden lg:block shrink-0">
            <LabelTree />
          </aside>

          {/* Email list */}
          <div
            className={`w-full lg:w-96 border-l border-border overflow-auto p-2 shrink-0 ${
              selectedEmailId ? 'hidden lg:block' : ''
            }`}
          >
            <EmailList />
          </div>

          {/* Email view */}
          <div
            className={`flex-1 bg-surface overflow-hidden ${
              !selectedEmailId ? 'hidden lg:flex' : 'flex'
            }`}
          >
            <div className="w-full">
              <EmailView />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
