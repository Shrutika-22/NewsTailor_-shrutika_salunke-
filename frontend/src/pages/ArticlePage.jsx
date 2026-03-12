import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { formatDistanceToNow, format } from 'date-fns';
import { getArticleAPI } from '../api/feedAPI';
import VoteButtons from '../components/feed/VoteButtons';
import useFeed from '../hooks/useFeed';

const LEAN_LABELS = {
  left: { label: 'Left', color: 'text-blue-400 bg-blue-500/10 border-blue-500/20' },
  'center-left': { label: 'Center-Left', color: 'text-sky-400 bg-sky-500/10 border-sky-500/20' },
  center: { label: 'Center', color: 'text-gray-400 bg-gray-500/10 border-gray-500/20' },
  'center-right': { label: 'Center-Right', color: 'text-orange-400 bg-orange-500/10 border-orange-500/20' },
  right: { label: 'Right', color: 'text-red-400 bg-red-500/10 border-red-500/20' },
};

export default function ArticlePage() {
  const { id } = useParams();
  const { vote } = useFeed();
  const [article, setArticle] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchArticle = async () => {
      try {
        setLoading(true);
        const response = await getArticleAPI(id);
        setArticle(response.data.article);
      } catch (err) {
        setError(err.response?.data?.message || 'Failed to load article');
      } finally {
        setLoading(false);
      }
    };
    fetchArticle();
  }, [id]);

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12">
        <div className="space-y-6 animate-pulse">
          <div className="h-8 w-3/4 skeleton rounded" />
          <div className="h-4 w-1/3 skeleton rounded" />
          <div className="h-64 skeleton rounded-2xl" />
          <div className="space-y-3">
            <div className="h-4 w-full skeleton rounded" />
            <div className="h-4 w-5/6 skeleton rounded" />
            <div className="h-4 w-4/6 skeleton rounded" />
          </div>
        </div>
      </div>
    );
  }

  if (error || !article) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-20 text-center">
        <div className="text-5xl mb-4">😕</div>
        <h2 className="text-xl font-semibold text-dark-200 mb-2">Article Not Found</h2>
        <p className="text-dark-400 mb-6">{error || 'This article does not exist.'}</p>
        <Link to="/feed" className="btn-primary">Back to Feed</Link>
      </div>
    );
  }

  const leanInfo = LEAN_LABELS[article.politicalLean] || LEAN_LABELS.center;

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <Link to="/feed" className="inline-flex items-center gap-2 text-sm text-dark-400 hover:text-primary-400 transition-colors mb-6">
        ← Back to Feed
      </Link>

      <article className="glass-card overflow-hidden">
        {article.imageUrl && (
          <div className="h-72 sm:h-96 overflow-hidden">
            <img
              src={article.imageUrl}
              alt={article.title}
              className="w-full h-full object-cover"
              onError={(e) => {
                e.target.src = `https://picsum.photos/seed/${article.articleId}/800/400`;
              }}
            />
          </div>
        )}

        <div className="p-6 sm:p-8 space-y-6">
          <div className="flex flex-wrap items-center gap-2">
            <span className="badge bg-primary-500/15 text-primary-400 border border-primary-500/20">
              {article.category}
            </span>
            <span className={`badge border ${leanInfo.color}`}>
              {leanInfo.label}
            </span>
            {article.source && (
              <span className="badge bg-dark-800 text-dark-300 border border-dark-600">
                {article.source}
              </span>
            )}
          </div>

          <h1 className="text-2xl sm:text-3xl font-display font-bold text-dark-100 leading-tight">
            {article.title}
          </h1>

          <div className="flex items-center gap-4 text-sm text-dark-400">
            {article.publishedAt && (
              <>
                <span>{format(new Date(article.publishedAt), 'MMMM dd, yyyy')}</span>
                <span>·</span>
                <span>{formatDistanceToNow(new Date(article.publishedAt), { addSuffix: true })}</span>
              </>
            )}
            {article.viewCount > 0 && (
              <>
                <span>·</span>
                <span>{article.viewCount.toLocaleString()} views</span>
              </>
            )}
          </div>

          <div className="text-dark-300 leading-relaxed whitespace-pre-line text-base">
            {article.body}
          </div>

          {article.tags && article.tags.length > 0 && (
            <div className="flex flex-wrap gap-2 pt-4 border-t border-dark-800">
              {article.tags.map((tag) => (
                <span
                  key={tag}
                  className="text-xs px-3 py-1 rounded-lg bg-dark-800 text-dark-400 border border-dark-700"
                >
                  #{tag}
                </span>
              ))}
            </div>
          )}

          <div className="flex items-center justify-between pt-4 border-t border-dark-800">
            <VoteButtons
              articleId={article.articleId}
              userVote={0}
              likes={article.engagementScore > 0 ? article.engagementScore : 0}
              dislikes={0}
              onVote={vote}
            />
            <div className="text-xs text-dark-500">
              Engagement: {article.engagementScore || 0}
            </div>
          </div>
        </div>
      </article>
    </div>
  );
}
