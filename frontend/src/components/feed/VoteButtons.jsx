import React, { useState } from 'react';

export default function VoteButtons({ articleId, userVote, likes, dislikes, onVote }) {
  const [toast, setToast] = useState(null);

  const handleVote = (vote) => {
    const newVote = userVote === vote ? 0 : vote;
    onVote(articleId, newVote);
    if (newVote === 1) {
      showToast('Liked! 👍');
    } else if (newVote === -1) {
      showToast('Disliked 👎');
    }
  };

  const showToast = (message) => {
    setToast(message);
    setTimeout(() => setToast(null), 2000);
  };

  return (
    <div className="relative flex items-center gap-2">
      <button
        onClick={(e) => {
          e.stopPropagation();
          handleVote(1);
        }}
        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 ${
          userVote === 1
            ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30'
            : 'text-dark-400 hover:text-emerald-400 hover:bg-dark-700/50 border border-transparent'
        }`}
        aria-label="Like article"
        id={`vote-up-${articleId}`}
      >
        <span className="text-base">👍</span>
        {likes !== undefined && <span>{likes}</span>}
      </button>

      <button
        onClick={(e) => {
          e.stopPropagation();
          handleVote(-1);
        }}
        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-sm font-medium transition-all duration-200 ${
          userVote === -1
            ? 'bg-red-500/20 text-red-400 border border-red-500/30'
            : 'text-dark-400 hover:text-red-400 hover:bg-dark-700/50 border border-transparent'
        }`}
        aria-label="Dislike article"
        id={`vote-down-${articleId}`}
      >
        <span className="text-base">👎</span>
        {dislikes !== undefined && <span>{dislikes}</span>}
      </button>

      {toast && (
        <div className="absolute -top-10 left-1/2 -translate-x-1/2 px-3 py-1 bg-dark-700 text-dark-100 text-xs rounded-lg shadow-lg animate-fade-in whitespace-nowrap">
          {toast}
        </div>
      )}
    </div>
  );
}
