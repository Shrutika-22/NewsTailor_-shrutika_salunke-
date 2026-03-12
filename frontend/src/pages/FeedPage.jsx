import React, { useEffect, useState } from 'react';
import NewsFeed from '../components/feed/NewsFeed';
import Sidebar from '../components/layout/Sidebar';
import useFeed from '../hooks/useFeed';
import { useSelector } from 'react-redux';

export default function FeedPage() {
  const { articles, loading, hasMore, diversityScore, coldStart, loadFeed, vote, page } = useFeed();
  const { user } = useSelector((state) => state.auth);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedSources, setSelectedSources] = useState([]);

  useEffect(() => {
    if (articles.length === 0 && !loading) {
      loadFeed(1);
    }
  }, [loadFeed]); // eslint-disable-line react-hooks/exhaustive-deps

  const handleLoadMore = () => {
    if (!loading && hasMore) {
      loadFeed(page);
    }
  };

  const handleSourceToggle = (source) => {
    setSelectedSources((prev) =>
      prev.includes(source) ? prev.filter((s) => s !== source) : [...prev, source]
    );
  };

  const filteredArticles = articles.filter((a) => {
    if (selectedCategory !== 'all' && a.category !== selectedCategory) return false;
    if (selectedSources.length > 0 && !selectedSources.includes(a.source)) return false;
    return true;
  });

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      <div className="flex gap-6">
        <Sidebar
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          selectedSources={selectedSources}
          onSourceToggle={handleSourceToggle}
        />

        <main className="flex-1 min-w-0">
          <div className="mb-6">
            <h1 className="text-2xl font-display font-bold text-dark-100">
              Your Feed
            </h1>
            <p className="text-dark-400 text-sm mt-1">
              Personalized recommendations powered by hybrid AI
              {coldStart && (
                <span className="ml-2 px-2 py-0.5 text-xs rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/20">
                  🌱 Building your profile...
                </span>
              )}
            </p>
          </div>

          <NewsFeed
            articles={filteredArticles}
            loading={loading}
            hasMore={hasMore && selectedCategory === 'all' && selectedSources.length === 0}
            diversityScore={diversityScore}
            coldStart={coldStart}
            onLoadMore={handleLoadMore}
            onVote={vote}
          />
        </main>

        <aside className="w-72 shrink-0 hidden xl:block">
          <div className="sticky top-20 space-y-6">
            <div className="glass-card p-4">
              <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-3">
                Quick Stats
              </h3>
              <div className="space-y-3">
                <div className="flex justify-between text-sm">
                  <span className="text-dark-400">Articles in feed</span>
                  <span className="text-dark-200 font-medium">{articles.length}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-dark-400">Interactions</span>
                  <span className="text-dark-200 font-medium">{user?.interactionCount || 0}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-dark-400">Diversity</span>
                  <span className={`font-medium ${diversityScore >= 0.7 ? 'text-emerald-400' : diversityScore >= 0.4 ? 'text-amber-400' : 'text-red-400'}`}>
                    {(diversityScore * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>

            <div className="glass-card p-4">
              <h3 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-3">
                🔥 Trending
              </h3>
              <div className="space-y-3">
                {articles
                  .filter((a) => !a.injected)
                  .sort((a, b) => (b.engagementScore || 0) - (a.engagementScore || 0))
                  .slice(0, 5)
                  .map((a) => (
                    <div key={a.articleId} className="text-sm">
                      <p className="text-dark-300 line-clamp-2 hover:text-primary-400 cursor-pointer transition-colors">
                        {a.title}
                      </p>
                      <span className="text-xs text-dark-500">{a.source}</span>
                    </div>
                  ))}
              </div>
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}
