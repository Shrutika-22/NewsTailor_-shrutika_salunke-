import React from 'react';

const CATEGORIES = [
  { id: 'all', label: 'All Topics', icon: '🌐' },
  { id: 'politics', label: 'Politics', icon: '🏛️' },
  { id: 'technology', label: 'Technology', icon: '💻' },
  { id: 'sports', label: 'Sports', icon: '⚽' },
  { id: 'health', label: 'Health', icon: '🏥' },
  { id: 'science', label: 'Science', icon: '🔬' },
  { id: 'business', label: 'Business', icon: '📈' },
  { id: 'entertainment', label: 'Entertainment', icon: '🎬' },
];

const SOURCES = [
  'BBC News', 'CNN', 'Reuters', 'The Guardian', 'Bloomberg',
  'TechCrunch', 'ESPN', 'NPR', 'Fox News', 'The Economist',
];

export default function Sidebar({ selectedCategory, onCategoryChange, selectedSources, onSourceToggle }) {
  return (
    <aside className="w-64 shrink-0 hidden lg:block">
      <div className="sticky top-20 space-y-6">
        <div className="glass-card p-4">
          <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-3">
            Topics
          </h3>
          <div className="space-y-1">
            {CATEGORIES.map((cat) => (
              <button
                key={cat.id}
                onClick={() => onCategoryChange?.(cat.id)}
                className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                  selectedCategory === cat.id
                    ? 'bg-primary-500/10 text-primary-400 border border-primary-500/20'
                    : 'text-dark-400 hover:text-dark-200 hover:bg-dark-800/50'
                }`}
              >
                <span className="text-base">{cat.icon}</span>
                <span>{cat.label}</span>
              </button>
            ))}
          </div>
        </div>

        <div className="glass-card p-4">
          <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-3">
            Sources
          </h3>
          <div className="space-y-1 max-h-64 overflow-y-auto">
            {SOURCES.map((source) => (
              <label
                key={source}
                className="flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm cursor-pointer text-dark-400 hover:text-dark-200 hover:bg-dark-800/50 transition-all"
              >
                <input
                  type="checkbox"
                  checked={selectedSources?.includes(source) || false}
                  onChange={() => onSourceToggle?.(source)}
                  className="w-3.5 h-3.5 rounded border-dark-500 text-primary-500 focus:ring-primary-500/50 bg-dark-800"
                />
                <span>{source}</span>
              </label>
            ))}
          </div>
        </div>

        <div className="glass-card p-4">
          <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-3">
            About NewsTailor
          </h3>
          <p className="text-xs text-dark-400 leading-relaxed">
            AI-powered news recommendations with bias mitigation. We use hybrid
            recommendation algorithms and diversity injection to keep your news feed
            balanced and informative.
          </p>
        </div>
      </div>
    </aside>
  );
}
