import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchMetricsThunk } from '../store/slices/metricsSlice';
import MetricsDashboard from '../components/dashboard/MetricsDashboard';
import TopicDistribution from '../components/dashboard/TopicDistribution';

export default function DashboardPage() {
  const dispatch = useDispatch();
  const { data: metrics, loading } = useSelector((state) => state.metrics);

  useEffect(() => {
    dispatch(fetchMetricsThunk(30));
  }, [dispatch]);

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-display font-bold text-dark-100">
          Analytics Dashboard
        </h1>
        <p className="text-dark-400 mt-2">
          Track your recommendation quality, diversity metrics, and reading patterns
        </p>
      </div>

      {loading && !metrics ? (
        <div className="flex items-center justify-center py-20">
          <div className="flex flex-col items-center gap-4">
            <div className="w-12 h-12 border-4 border-primary-500/30 border-t-primary-500 rounded-full animate-spin" />
            <p className="text-dark-400">Loading metrics...</p>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <MetricsDashboard metrics={metrics} />
          </div>
          <div>
            <TopicDistribution
              topicDistribution={metrics?.topicDistribution}
              injectedCount={metrics?.injectedArticlesCount}
            />
          </div>
        </div>
      )}
    </div>
  );
}
