import React, { useCallback } from 'react';
import ArticleCard from './ArticleCard';
import DiversityBadge from './DiversityBadge';
import useInfiniteScroll from '../../hooks/useInfiniteScroll';

function SkeletonCard() {
  return (
    <div className="glass-card overflow-hidden animate-pulse">
      <div className="h-48 skeleton" />
      <div className="p-4 space-y-3">
        <div className="h-3 w-24 skeleton rounded" />
        <div className="h-5 w-3/4 skeleton rounded" />
        <div className="h-5 w-1/2 skeleton rounded" />
        <div className="space-y-2">
          <div className="h-3 w-full skeleton rounded" />
          <div className="h-3 w-5/6 skeleton rounded" />
          <div className="h-3 w-4/6 skeleton rounded" />
        </div>
        <div className="flex gap-2 pt-2">
          <div className="h-8 w-16 skeleton rounded-lg" />
          <div className="h-8 w-16 skeleton rounded-lg" />
        </div>
      </div>
    </div>
  );
}

export default function NewsFeed({
  articles,
  loading,
  hasMore,
  diversityScore,
  coldStart,
  onLoadMore,
  onVote,
}) {
  const loadMore = useCallback(() => {
    if (!loading && hasMore) {
      onLoadMore();
    }
  }, [loading, hasMore, onLoadMore]);

  const sentinelRef = useInfiniteScroll(loadMore);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <DiversityBadge score={diversityScore} coldStart={coldStart} />
        <span className="text-xs text-dark-500">
          {articles.length} articles loaded
        </span>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {articles.map((article) => (
          <ArticleCard
            key={article.articleId}
            article={article}
            onVote={onVote}
          />
        ))}

        {loading &&
          Array.from({ length: 4 }).map((_, i) => (
            <SkeletonCard key={`skeleton-${i}`} />
          ))}
      </div>

      {!loading && !hasMore && articles.length > 0 && (
        <div className="text-center py-12">
          <div className="glass-card inline-block px-8 py-4">
            <p className="text-dark-300 font-medium">🎉 You're all caught up!</p>
            <p className="text-dark-500 text-sm mt-1">Check back later for new recommendations</p>
          </div>
        </div>
      )}

      {!loading && articles.length === 0 && (
        <div className="text-center py-20">
          <div className="text-6xl mb-4">📰</div>
          <h3 className="text-xl font-semibold text-dark-200 mb-2">No articles yet</h3>
          <p className="text-dark-400">Start interacting to get personalized recommendations</p>
        </div>
      )}

      {hasMore && <div ref={sentinelRef} className="h-4" />}
    </div>
  );
}
