const RecommendationLog = require('../models/RecommendationLog');
const Interaction = require('../models/Interaction');
const User = require('../models/User');

exports.getUserMetrics = async (req, res, next) => {
  try {
    const userId = req.user.id;
    const days = parseInt(req.query.days) || 30;

    const [metricsHistory, user, totalInteractions] = await Promise.all([
      RecommendationLog.getUserMetricsHistory(userId, days),
      User.findById(userId).select('-passwordHash').lean(),
      Interaction.countDocuments({ userId }),
    ]);

    const diversityOverTime = metricsHistory.map((m) => ({
      timestamp: m.timestamp,
      diversityScore: m.diversityScore,
      ndcgScore: m.ndcgScore,
      coldStart: m.coldStart,
    }));

    const topicCounts = {};
    metricsHistory.forEach((m) => {
      if (m.recommendedArticles) {
        m.recommendedArticles.forEach((a) => {
          const tid = a.topicId || 0;
          topicCounts[tid] = (topicCounts[tid] || 0) + 1;
        });
      }
    });

    const topicDistribution = Object.entries(topicCounts).map(([topicId, count]) => ({
      topicId: parseInt(topicId),
      count,
      percentage: 0,
    }));

    const totalTopicCount = topicDistribution.reduce((s, t) => s + t.count, 0);
    topicDistribution.forEach((t) => {
      t.percentage = totalTopicCount > 0 ? parseFloat(((t.count / totalTopicCount) * 100).toFixed(1)) : 0;
    });

    const avgDiversity = metricsHistory.length > 0
      ? parseFloat((metricsHistory.reduce((s, m) => s + m.diversityScore, 0) / metricsHistory.length).toFixed(4))
      : 0;

    const avgNdcg = metricsHistory.length > 0
      ? parseFloat((metricsHistory.reduce((s, m) => s + m.ndcgScore, 0) / metricsHistory.length).toFixed(4))
      : 0;

    const injectedCount = metricsHistory.reduce((s, m) => {
      if (m.recommendedArticles) {
        return s + m.recommendedArticles.filter((a) => a.injected).length;
      }
      return s;
    }, 0);

    res.status(200).json({
      success: true,
      metrics: {
        totalArticlesRead: totalInteractions,
        totalRecommendations: metricsHistory.length,
        averageDiversityScore: avgDiversity,
        averageNdcgScore: avgNdcg,
        injectedArticlesCount: injectedCount,
        engineWeights: user ? user.weights : { cfWeight: 0.7, cbfWeight: 0.3 },
        coldStartComplete: user ? user.coldStartComplete : false,
        favoriteTopics: user && user.preferences ? user.preferences.topics : [],
        diversityOverTime,
        topicDistribution,
      },
    });
  } catch (err) {
    next(err);
  }
};
