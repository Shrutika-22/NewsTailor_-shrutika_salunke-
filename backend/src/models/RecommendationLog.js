const mongoose = require('mongoose');

const recommendedArticleSchema = new mongoose.Schema(
  {
    articleId: { type: String, required: true },
    cfScore: { type: Number, default: 0 },
    cbfScore: { type: Number, default: 0 },
    hybridScore: { type: Number, default: 0 },
    rank: { type: Number, default: 0 },
    topicId: { type: Number, default: 0 },
    injected: { type: Boolean, default: false },
  },
  { _id: false }
);

const recommendationLogSchema = new mongoose.Schema(
  {
    userId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: true,
    },
    timestamp: {
      type: Date,
      default: Date.now,
    },
    recommendedArticles: {
      type: [recommendedArticleSchema],
      default: [],
    },
    diversityScore: {
      type: Number,
      default: 0,
      min: 0,
      max: 1,
    },
    ndcgScore: {
      type: Number,
      default: 0,
      min: 0,
      max: 1,
    },
    engineWeights: {
      cfWeight: { type: Number, default: 0.7 },
      cbfWeight: { type: Number, default: 0.3 },
    },
    coldStart: {
      type: Boolean,
      default: false,
    },
  },
  {
    timestamps: true,
  }
);

recommendationLogSchema.index({ userId: 1, timestamp: -1 });

recommendationLogSchema.statics.getUserMetricsHistory = function (userId, days = 30) {
  const cutoff = new Date();
  cutoff.setDate(cutoff.getDate() - days);

  return this.find({
    userId,
    timestamp: { $gte: cutoff },
  })
    .sort({ timestamp: -1 })
    .select('timestamp diversityScore ndcgScore engineWeights coldStart recommendedArticles')
    .lean();
};

module.exports = mongoose.model('RecommendationLog', recommendationLogSchema);
