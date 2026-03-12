import React, { useState } from 'react';

export default function DiversityBadge({ score, coldStart }) {
  const [showModal, setShowModal] = useState(false);

  let color, bgColor, borderColor, label, icon;

  if (score >= 0.7) {
    color = 'text-emerald-400';
    bgColor = 'bg-emerald-500/10';
    borderColor = 'border-emerald-500/20';
    label = 'Diverse Feed';
    icon = '✓';
  } else if (score >= 0.4) {
    color = 'text-amber-400';
    bgColor = 'bg-amber-500/10';
    borderColor = 'border-amber-500/20';
    label = 'Moderately Diverse';
    icon = '◐';
  } else {
    color = 'text-red-400';
    bgColor = 'bg-red-500/10';
    borderColor = 'border-red-500/20';
    label = 'Filter Bubble Detected';
    icon = '⚠️';
  }

  return (
    <>
      <button
        onClick={() => setShowModal(true)}
        className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium border transition-all duration-200 hover:scale-105 ${bgColor} ${borderColor} ${color}`}
        id="diversity-badge"
      >
        <span>{icon}</span>
        <span>{label}</span>
        <span className="text-xs opacity-70">({(score * 100).toFixed(0)}%)</span>
        {coldStart && (
          <span className="ml-1 px-2 py-0.5 text-xs rounded-full bg-blue-500/20 text-blue-400 border border-blue-500/20">
            Cold Start
          </span>
        )}
      </button>

      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-fade-in">
          <div className="glass-card max-w-md w-full p-6 animate-slide-up">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-dark-100">Diversity Score Explained</h3>
              <button
                onClick={() => setShowModal(false)}
                className="w-8 h-8 rounded-lg bg-dark-800 flex items-center justify-center text-dark-400 hover:text-dark-200 transition-colors"
              >
                ✕
              </button>
            </div>

            <div className="space-y-4 text-sm text-dark-300">
              <p>
                The <strong className="text-dark-100">Diversity Score</strong> measures how varied
                your news feed is across different topics and perspectives.
              </p>

              <div className="space-y-2">
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-emerald-400" />
                  <span><strong className="text-emerald-400">70%+</strong> — Your feed covers a wide range of topics. Great diversity!</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-amber-400" />
                  <span><strong className="text-amber-400">40-70%</strong> — Moderate diversity. Some topics may be underrepresented.</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="w-2 h-2 rounded-full bg-red-400" />
                  <span><strong className="text-red-400">&lt;40%</strong> — Filter bubble detected! Our AI will inject diverse content.</span>
                </div>
              </div>

              <div className="p-3 bg-dark-800/50 rounded-lg border border-dark-700">
                <p className="text-xs text-dark-400">
                  <strong className="text-dark-300">How it works:</strong> We calculate Shannon
                  entropy (H = -Σ p·log₂(p)) across the topic distribution of your recommended
                  articles. Higher entropy means more uniform coverage across topics, indicating
                  lower bias and greater information diversity.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
