const mongoose = require('mongoose');

const interactionSchema = new mongoose.Schema(
  {
    userId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User',
      required: true,
    },
    articleId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Article',
      required: true,
    },
    vote: {
      type: Number,
      required: true,
      enum: [-1, 0, 1],
    },
    timestamp: {
      type: Date,
      default: Date.now,
    },
    sessionId: {
      type: String,
      default: '',
    },
    readDuration: {
      type: Number,
      default: 0,
      min: 0,
    },
    source: {
      type: String,
      default: 'feed',
      enum: ['feed', 'search', 'trending'],
    },
  },
  {
    timestamps: true,
  }
);

interactionSchema.index({ userId: 1, articleId: 1 }, { unique: true });
interactionSchema.index({ userId: 1, timestamp: -1 });
interactionSchema.index({ articleId: 1, vote: 1 });

interactionSchema.statics.getUserHistory = function (userId, limit = 50) {
  return this.find({ userId })
    .sort({ timestamp: -1 })
    .limit(limit)
    .populate('articleId', 'articleId title category source')
    .lean();
};

interactionSchema.statics.getArticleStats = async function (articleId) {
  const result = await this.aggregate([
    { $match: { articleId: new mongoose.Types.ObjectId(articleId) } },
    {
      $group: {
        _id: null,
        likes: { $sum: { $cond: [{ $eq: ['$vote', 1] }, 1, 0] } },
        dislikes: { $sum: { $cond: [{ $eq: ['$vote', -1] }, 1, 0] } },
        views: { $sum: { $cond: [{ $eq: ['$vote', 0] }, 1, 0] } },
        avgReadDuration: { $avg: '$readDuration' },
        totalInteractions: { $sum: 1 },
      },
    },
  ]);

  if (result.length === 0) {
    return { likes: 0, dislikes: 0, views: 0, avgReadDuration: 0, totalInteractions: 0 };
  }

  return {
    likes: result[0].likes,
    dislikes: result[0].dislikes,
    views: result[0].views,
    avgReadDuration: parseFloat((result[0].avgReadDuration || 0).toFixed(1)),
    totalInteractions: result[0].totalInteractions,
  };
};

module.exports = mongoose.model('Interaction', interactionSchema);
