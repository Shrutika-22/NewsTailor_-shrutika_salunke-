import React from 'react';
import { useNavigate } from 'react-router-dom';
import { formatDistanceToNow } from 'date-fns';
import VoteButtons from './VoteButtons';

const CATEGORY_COLORS = {
  politics: 'bg-purple-500/15 text-purple-400 border-purple-500/20',
  technology: 'bg-blue-500/15 text-blue-400 border-blue-500/20',
  sports: 'bg-green-500/15 text-green-400 border-green-500/20',
  health: 'bg-rose-500/15 text-rose-400 border-rose-500/20',
  science: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/20',
  business: 'bg-amber-500/15 text-amber-400 border-amber-500/20',
  entertainment: 'bg-pink-500/15 text-pink-400 border-pink-500/20',
};

const LEAN_CLASSES = {
  left: 'lean-left',
  'center-left': 'lean-center-left',
  center: 'lean-center',
  'center-right': 'lean-center-right',
  right: 'lean-right',
};

export default function ArticleCard({ article, onVote }) {
  const navigate = useNavigate();

  const handleClick = () => {
    navigate(`/article/${article.articleId}`);
  };

  const timeAgo = article.publishedAt
    ? formatDistanceToNow(new Date(article.publishedAt), { addSuffix: true })
    : '';

  const categoryStyle = CATEGORY_COLORS[article.category] || CATEGORY_COLORS.technology;
  const leanClass = LEAN_CLASSES[article.politicalLean] || LEAN_CLASSES.center;

  const fallbackImage = `https://picsum.photos/seed/${article.articleId}/800/400`;

  return (
    <div
      onClick={handleClick}
      className="glass-card-hover cursor-pointer overflow-hidden animate-fade-in group"
      id={`article-card-${article.articleId}`}
    >
      <div className="relative h-48 overflow-hidden">
        <img
          src={article.imageUrl || fallbackImage}
          alt={article.title}
          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          onError={(e) => {
            e.target.src = fallbackImage;
          }}
          loading="lazy"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-dark-900/80 via-transparent to-transparent" />

        <div className="absolute top-3 left-3 flex items-center gap-2">
          <span className={`badge border ${categoryStyle}`}>
            {article.category}
          </span>
          {article.injected && (
            <span className="badge bg-primary-500/20 text-primary-400 border border-primary-500/30">
              ✨ Diversity Pick
            </span>
          )}
        </div>

        {article.source && (
          <div className="absolute top-3 right-3">
            <span className="badge bg-dark-900/70 text-dark-200 backdrop-blur-sm border border-dark-600/30">
              {article.source}
            </span>
          </div>
        )}
      </div>

      <div className={`${leanClass} mx-4`} title={`Political Lean: ${article.politicalLean || 'center'}`} />

      <div className="p-4 space-y-3">
        <div className="flex items-center gap-2 text-xs text-dark-400">
          {timeAgo && <span>{timeAgo}</span>}
          {article.viewCount > 0 && (
            <>
              <span>·</span>
              <span>{article.viewCount.toLocaleString()} views</span>
            </>
          )}
        </div>

        <h2 className="text-lg font-semibold text-dark-100 line-clamp-2 group-hover:text-primary-300 transition-colors">
          {article.title}
        </h2>

        <p className="text-sm text-dark-400 line-clamp-3 leading-relaxed">
          {article.summary || article.body?.substring(0, 200)}
        </p>

        {article.tags && article.tags.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {article.tags.slice(0, 3).map((tag) => (
              <span
                key={tag}
                className="text-xs px-2 py-0.5 rounded-md bg-dark-800 text-dark-400 border border-dark-700"
              >
                #{tag}
              </span>
            ))}
          </div>
        )}

        <div className="flex items-center justify-between pt-2 border-t border-dark-800">
          <VoteButtons
            articleId={article.articleId}
            userVote={article._userVote || 0}
            likes={article.likes}
            dislikes={article.dislikes}
            onVote={onVote}
          />

          {article.hybridScore > 0 && (
            <div className="text-xs text-dark-500">
              Score: {(article.hybridScore * 100).toFixed(0)}%
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
