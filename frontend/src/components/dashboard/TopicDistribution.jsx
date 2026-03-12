import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const TOPIC_COLORS = [
  '#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899',
  '#f43f5e', '#f97316', '#eab308', '#22c55e', '#06b6d4',
];

const TOPIC_NAMES = {
  0: 'Topic 0',
  1: 'Topic 1',
  2: 'Topic 2',
  3: 'Topic 3',
  4: 'Topic 4',
  5: 'Topic 5',
  6: 'Topic 6',
  7: 'Topic 7',
  8: 'Topic 8',
  9: 'Topic 9',
};

const CustomTooltip = ({ active, payload }) => {
  if (!active || !payload?.length) return null;
  const data = payload[0].payload;
  return (
    <div className="glass-card px-3 py-2 text-xs">
      <p className="text-dark-200 font-medium">{data.name}</p>
      <p className="text-dark-400">Count: {data.count}</p>
      <p className="text-dark-400">{data.percentage.toFixed(1)}%</p>
    </div>
  );
};

const CustomLegend = ({ payload }) => {
  return (
    <div className="flex flex-wrap justify-center gap-x-4 gap-y-1 mt-4">
      {payload.map((entry) => (
        <div key={entry.value} className="flex items-center gap-1.5 text-xs text-dark-400">
          <span
            className="w-2.5 h-2.5 rounded-full"
            style={{ backgroundColor: entry.color }}
          />
          <span>{entry.value}</span>
        </div>
      ))}
    </div>
  );
};

export default function TopicDistribution({ topicDistribution, injectedCount }) {
  if (!topicDistribution || topicDistribution.length === 0) {
    return (
      <div className="glass-card p-6 text-center">
        <div className="text-4xl mb-3">📊</div>
        <p className="text-dark-400 text-sm">No topic data available yet</p>
      </div>
    );
  }

  const chartData = topicDistribution.map((t) => ({
    name: TOPIC_NAMES[t.topicId] || `Topic ${t.topicId}`,
    count: t.count,
    percentage: t.percentage,
  }));

  return (
    <div className="glass-card p-6">
      <div className="flex items-center justify-between mb-4">
        <h4 className="text-sm font-semibold text-dark-300 uppercase tracking-wider">
          Topic Distribution
        </h4>
        {injectedCount > 0 && (
          <span className="badge bg-primary-500/10 text-primary-400 border border-primary-500/20">
            ✨ {injectedCount} diversity picks
          </span>
        )}
      </div>

      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={60}
            outerRadius={110}
            paddingAngle={2}
            dataKey="count"
          >
            {chartData.map((_, index) => (
              <Cell
                key={`cell-${index}`}
                fill={TOPIC_COLORS[index % TOPIC_COLORS.length]}
                opacity={0.85}
              />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
          <Legend content={<CustomLegend />} />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
