const mongoose = require('mongoose');

const ldaTopicSchema = new mongoose.Schema(
  {
    topicId: { type: Number, required: true },
    weight: { type: Number, required: true },
  },
  { _id: false }
);

const articleSchema = new mongoose.Schema(
  {
    articleId: {
      type: String,
      required: true,
      unique: true,
      index: true,
    },
    title: {
      type: String,
      required: [true, 'Title is required'],
      trim: true,
    },
    body: {
      type: String,
      required: [true, 'Body is required'],
    },
    summary: {
      type: String,
      default: '',
    },
    source: {
      type: String,
      default: '',
    },
    url: {
      type: String,
      default: '',
    },
    imageUrl: {
      type: String,
      default: '',
    },
    publishedAt: {
      type: Date,
      default: Date.now,
    },
    category: {
      type: String,
      required: true,
      enum: ['politics', 'technology', 'sports', 'health', 'science', 'business', 'entertainment'],
      index: true,
    },
    politicalLean: {
      type: String,
      default: 'center',
      enum: ['left', 'center-left', 'center', 'center-right', 'right'],
    },
    ldaTopics: {
      type: [ldaTopicSchema],
      default: [],
    },
    embeddingId: {
      type: Number,
      default: -1,
    },
    tags: {
      type: [String],
      default: [],
    },
    engagementScore: {
      type: Number,
      default: 0,
      index: true,
    },
    viewCount: {
      type: Number,
      default: 0,
    },
  },
  {
    timestamps: true,
  }
);

articleSchema.index({ title: 'text', body: 'text' });

articleSchema.statics.findByCategory = function (category, limit = 50) {
  return this.find({ category })
    .sort({ publishedAt: -1 })
    .limit(limit)
    .lean();
};

articleSchema.statics.getTrending = function (limit = 20) {
  return this.find()
    .sort({ engagementScore: -1 })
    .limit(limit)
    .lean();
};

module.exports = mongoose.model('Article', articleSchema);
