import React from 'react';
import {
  LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend,
} from 'recharts';
import { format } from 'date-fns';

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass-card px-3 py-2 text-xs">
      <p className="text-dark-300 mb-1">{label}</p>
      {payload.map((entry) => (
        <p key={entry.name} style={{ color: entry.color }}>
          {entry.name}: {(entry.value * 100).toFixed(1)}%
        </p>
      ))}
    </div>
  );
};

export default function MetricsDashboard({ metrics }) {
  if (!metrics) {
    return (
      <div className="space-y-6">
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="glass-card p-6">
            <div className="h-4 w-32 skeleton rounded mb-4" />
            <div className="h-48 skeleton rounded" />
          </div>
        ))}
      </div>
    );
  }

  const diversityData = (metrics.diversityOverTime || [])
    .slice(0, 30)
    .map((d) => ({
      date: format(new Date(d.timestamp), 'MMM dd'),
      diversity: d.diversityScore,
      ndcg: d.ndcgScore,
    }))
    .reverse();

  const ndcgData = diversityData.map((d) => ({
    date: d.date,
    ndcg: d.ndcg,
  }));

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="glass-card p-4">
          <div className="text-xs text-dark-400 uppercase tracking-wider">Articles Read</div>
          <div className="text-2xl font-bold text-dark-100 mt-1">
            {metrics.totalArticlesRead || 0}
          </div>
        </div>
        <div className="glass-card p-4">
          <div className="text-xs text-dark-400 uppercase tracking-wider">Avg Diversity</div>
          <div className="text-2xl font-bold text-emerald-400 mt-1">
            {((metrics.averageDiversityScore || 0) * 100).toFixed(1)}%
          </div>
        </div>
        <div className="glass-card p-4">
          <div className="text-xs text-dark-400 uppercase tracking-wider">Avg NDCG@10</div>
          <div className="text-2xl font-bold text-primary-400 mt-1">
            {((metrics.averageNdcgScore || 0) * 100).toFixed(1)}%
          </div>
        </div>
        <div className="glass-card p-4">
          <div className="text-xs text-dark-400 uppercase tracking-wider">Diversity Picks</div>
          <div className="text-2xl font-bold text-amber-400 mt-1">
            {metrics.injectedArticlesCount || 0}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="glass-card p-4">
          <h4 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-1">
            Favorite Topics
          </h4>
          <div className="flex flex-wrap gap-2 mt-2">
            {(metrics.favoriteTopics || []).map((topic) => (
              <span key={topic} className="badge bg-primary-500/15 text-primary-400 border border-primary-500/20">
                {topic}
              </span>
            ))}
            {(!metrics.favoriteTopics || metrics.favoriteTopics.length === 0) && (
              <span className="text-dark-500 text-sm">No preferences set</span>
            )}
          </div>
        </div>
        <div className="glass-card p-4">
          <h4 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-1">
            Engine Weights
          </h4>
          <div className="space-y-3 mt-2">
            <div>
              <div className="flex justify-between text-xs text-dark-400 mb-1">
                <span>Collaborative Filter</span>
                <span>{((metrics.engineWeights?.cfWeight || 0.7) * 100).toFixed(0)}%</span>
              </div>
              <div className="h-2 bg-dark-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-primary-500 to-purple-500 rounded-full transition-all duration-500"
                  style={{ width: `${(metrics.engineWeights?.cfWeight || 0.7) * 100}%` }}
                />
              </div>
            </div>
            <div>
              <div className="flex justify-between text-xs text-dark-400 mb-1">
                <span>Content-Based Filter</span>
                <span>{((metrics.engineWeights?.cbfWeight || 0.3) * 100).toFixed(0)}%</span>
              </div>
              <div className="h-2 bg-dark-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-cyan-500 to-emerald-500 rounded-full transition-all duration-500"
                  style={{ width: `${(metrics.engineWeights?.cbfWeight || 0.3) * 100}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      </div>

      {diversityData.length > 0 && (
        <div className="glass-card p-6">
          <h4 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-4">
            Diversity Score Over Time
          </h4>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={diversityData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
              <YAxis stroke="#64748b" fontSize={11} domain={[0, 1]} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
              <Tooltip content={<CustomTooltip />} />
              <Legend />
              <Line type="monotone" dataKey="diversity" stroke="#10b981" name="Diversity" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="ndcg" stroke="#6366f1" name="NDCG@10" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {ndcgData.length > 0 && (
        <div className="glass-card p-6">
          <h4 className="text-sm font-semibold text-dark-300 uppercase tracking-wider mb-4">
            NDCG@10 Scores
          </h4>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={ndcgData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="date" stroke="#64748b" fontSize={11} />
              <YAxis stroke="#64748b" fontSize={11} domain={[0, 1]} tickFormatter={(v) => `${(v * 100).toFixed(0)}%`} />
              <Tooltip content={<CustomTooltip />} />
              <Bar dataKey="ndcg" fill="#818cf8" name="NDCG@10" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      <div className="glass-card p-4">
        <div className="flex items-center gap-2">
          <span className="text-xs text-dark-400">Cold Start Status:</span>
          <span className={`badge ${metrics.coldStartComplete ? 'bg-emerald-500/15 text-emerald-400 border border-emerald-500/20' : 'bg-amber-500/15 text-amber-400 border border-amber-500/20'}`}>
            {metrics.coldStartComplete ? 'Complete ✓' : 'In Progress (need more interactions)'}
          </span>
        </div>
      </div>
    </div>
  );
}
